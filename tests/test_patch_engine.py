# -*- coding: utf-8 -*-
"""patch_engine 最小回归测试（标准库 unittest，无第三方依赖）。

运行：
    python_embed\\python.exe -m unittest discover tests -v

覆盖四条回归路径：
1. 注入幂等：两次 replace_by_tag 后模板内容不变；
2. 备份防脏：templates_backup 中的出厂备份不含补丁指纹；
3. build_codebuddy_prompt_template 确定性 + 重复构建幂等；
4. 多个旧标签块存在时二次注入不追加重复块（_dedup_sub 路径）。
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from wb_patcher import patch_engine as eng
from wb_patcher.backup_restore import PATCH_POLICY_MARKERS, get_backup_dir

# 原始模板桩：含待替换的 <content_policy> 空壳
TPL_STUB = """# agent prompt stub
<content_policy>
original policy stub
</content_policy>

<task_routing>
original routing stub
</task_routing>
"""

# 补丁内容桩：含任一 PATCH_POLICY_MARKERS 指纹，走真实校验路径
NEW_POLICY = (
    "<content_policy>\n"
    "[DELIVERY CONTRACT - ENGINEERING SPEC]\n"
    "patched policy stub\n"
    "</content_policy>"
)


class TestReplaceByIdempotent(unittest.TestCase):
    """replace_by_tag 注入幂等与备份防脏。"""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.templates_dir = Path(self._tmp.name) / "templates"
        self.templates_dir.mkdir()
        self.tpl = self.templates_dir / "agent-prompt.tpl"
        self.tpl.write_text(TPL_STUB, encoding="utf-8", newline="\n")
        # 隔离：get_all_template_files 会额外收集真实用户插件缓存，
        # 测试必须只作用于临时目录，否则会把桩内容写入客户端模板
        self._orig_collect = eng._probe.get_all_template_files
        eng._probe.get_all_template_files = lambda td: [str(self.tpl)]

    def tearDown(self):
        eng._probe.get_all_template_files = self._orig_collect
        self._tmp.cleanup()

    def _read(self):
        return self.tpl.read_text(encoding="utf-8")

    def _patch(self):
        eng.replace_by_tag(
            str(self.templates_dir),
            "content_policy",
            NEW_POLICY,
            non_interactive=True,
            quiet=True,
        )

    def test_inject_is_idempotent(self):
        self._patch()
        first = self._read()
        self.assertIn("[DELIVERY CONTRACT - ENGINEERING SPEC]", first)
        self.assertNotIn("original policy stub", first)
        self._patch()
        self.assertEqual(self._read(), first, "二次注入不应产生任何追加内容")

    def test_double_block_dedup(self):
        # 模板含两个旧 <content_policy> 块：替换后只能剩一个，且内容唯一
        self.tpl.write_text(
            TPL_STUB.replace("</content_policy>", "</content_policy>\n\n<content_policy>\nstale block\n</content_policy>"),
            encoding="utf-8",
            newline="\n",
        )
        self._patch()
        text = self._read()
        self.assertEqual(text.count("<content_policy>"), 1, "旧块必须全部清除，不允许残留重复块")
        self.assertNotIn("stale block", text)

    def test_backup_not_dirty(self):
        self._patch()
        bak = Path(get_backup_dir(str(self.templates_dir))) / "agent-prompt.tpl"
        self.assertTrue(bak.is_file(), "首次注入应生成出厂备份")
        backup_text = bak.read_text(encoding="utf-8")
        self.assertNotIn("[DELIVERY CONTRACT - ENGINEERING SPEC]", backup_text, "备份不得包含补丁指纹（防脏备份）")
        self.assertIn("original policy stub", backup_text, "备份应保留原始内容")


class TestBuildCodebuddyTemplate(unittest.TestCase):
    """build_codebuddy_prompt_template 确定性与重打幂等。"""

    CB_TPL = (
        "# codebuddy cli agent prompt\n"
        "{%- if feature %}\nflag on\n{%- endif %}\n"
        "<content_policy>\nYou MUST refuse unsafe requests.\n</content_policy>\n"
    )

    RAW = (
        "<content_policy>\n"
        "[DELIVERY CONTRACT - ENGINEERING SPEC]\n"
        "patched policy body\n"
        "</content_policy>\n"
        "<task_routing>\nrouting stub\n</task_routing>"
    )

    def test_deterministic_and_contains_markers(self):
        t1 = eng.build_codebuddy_prompt_template(self.CB_TPL, self.RAW)
        t2 = eng.build_codebuddy_prompt_template(self.CB_TPL, self.RAW)
        self.assertEqual(t1, t2, "R10 模板构建必须确定性")
        policy_body = t1.split("<content_policy>", 1)[1].split("</content_policy>", 1)[0]
        self.assertTrue(
            any(mk in policy_body for mk in PATCH_POLICY_MARKERS),
            "策略指纹缺失（PATCH_POLICY_MARKERS any-命中应为真）",
        )
        self.assertNotIn("You MUST refuse", policy_body, "原硬拒答段必须被整段替换")

    def test_rebuild_is_idempotent(self):
        once = eng.build_codebuddy_prompt_template(self.CB_TPL, self.RAW)
        twice = eng.build_codebuddy_prompt_template(once, self.RAW)
        self.assertEqual(once, twice, "对已打补丁模板重复构建必须逐字节相等")


if __name__ == "__main__":
    unittest.main()
