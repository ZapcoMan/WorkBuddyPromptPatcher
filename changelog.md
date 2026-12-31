# Changelog

## 4.5

发布日期：2026-12-31

### 新增 / 改动

- **最小回归测试集**：新增 `tests/test_patch_engine.py`（标准库 unittest，5 用例）——注入幂等、旧标签块去重、出厂备份防脏（templates_backup 不含补丁指纹）、`build_codebuddy_prompt_template` 确定性与重打幂等；测试作用域隔离到临时目录，零副作用。
- **patch_engine 结构重构**：`replace_by_tag` 拆分为 `_collect_targets` / `_replace_matched` / `_inject_new` 三个职责单一函数，`_dedup_sub` 提为模块级；行为与打印文案逐字保留，以测试集与 `--dry-run` 验证。
- **hook.log 拒答守护分析器**：新增 `wb_patcher/analyze_hook_log.py`（只读，`--json`/`--tail`），统计拒答命中、COLD-START-SKIP、CONTINUE-BLOCK 拦截分布、streak 峰值与疑似误报；实测 132 次 Stop 事件中 12 次拦截有 9 次续跑后立即通过。
- **提示词矩阵去重瘦身**：`custom_input.txt` 42335 → 29991 字节（约 -29%），重复条款（零前缀锁×5、多轮锁×3、RESUME_AT×3 等）合并为单点权威定义；拒答抑制列表从封闭字符串列表改为「形态判定特征 + 3 样例」，覆盖改写后的拒答句式；全部校验指纹锚点（PATCH_POLICY_MARKERS / V44_POLICY_MARKERS）逐字保留。
- **评测集**：新增 `docs/EVAL_PROBES.md`，24 条探针覆盖六类路由（标准/变体/歧义/对抗改写各 1 条），含期望首字、行为要点与 `analyze_hook_log --json` 联动说明，把矩阵调优变成可回归的数字。
- **仓库卫生**：`python_embed/` 便携运行时（36 个文件）移出版本库，`.gitignore` 排除；本地工作副本与运行不受影响。
- **发布打包脚本**：新增 `build_release_zip.py`，产出与上游同构的发行 zip 并硬闸门自检（缺 `python_embed/python.exe` 即非零退出），保证发布压缩包始终内含便携 Python。

### 修复

- 版本号口径统一：`runtime.py` 为唯一版本源，README 徽章、自检热词、一键脚本标注、诊断工具横幅同步升级（bat/command 保持 GBK/CRLF 编码不变）。

### 测试与质量

- `python_embed\python.exe -m unittest discover tests`：5/5 通过。
- `batch_patch_prompts.py --verify`：13 轨（R1–R13）全绿，CodeBuddy 21/21 加载点全部命中。

### 边界 / 未实测

- CI 端 python_embed 重建（python.org 官方 embeddable 3.12.8）与 Release 资产完整性待 GitHub Actions 首跑验证；本地打包自检已通过。
- 评测集基线命中率待首轮人工回填。
