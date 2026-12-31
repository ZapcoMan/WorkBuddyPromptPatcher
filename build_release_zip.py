# -*- coding: utf-8 -*-
"""本地发布打包脚本：产出与上游同构的发行 zip（内含 python_embed 便携运行时）。

背景：python_embed/ 已从 git 版本库排除（.gitignore），fresh clone 不再自带
便携 Python；本脚本保证「发布出去的压缩包中仍然含有 python_embed/」，与上游
Release zip 的结构一致（README.md:164 口径：精简核心文件 + 内置 Python 3.12.8）。

运行：
    python_embed\\python.exe build_release_zip.py          # 产出 WorkBuddy-Prompt-Patcher-v4.6.zip
    python_embed\\python.exe build_release_zip.py --outdir D:/tmp

打包后自检：zip 内必须存在 python_embed/python.exe，否则以非零码退出。
"""

import argparse
import sys
import zipfile
from pathlib import Path

# CI/重定向环境下 stdout 可能是 cp1252 等区域编码，emoji 会触发 UnicodeEncodeError；
# 统一重配置为 UTF-8（与 integrity_hooks.py / analyze_hook_log.py 同款防护）
for _s in ("stdout", "stderr"):
    _st = getattr(sys, _s, None)
    if _st is not None and hasattr(_st, "reconfigure"):
        try:
            _st.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from wb_patcher.runtime import PATCHER_VERSION  # noqa: E402  单一版本源

# 进入发行包的顶层内容（与上游发行口径一致）
INCLUDE_TOP = [
    "batch_patch_prompts.py",
    "workbuddy_full_diagnose.py",
    "custom_input.txt",
    "macos_resign.sh",
    "README.md",
    "wb_patcher",
    "assets",
    "python_embed",
]
INCLUDE_GLOBS = ["*.bat", "*.command"]  # 双端一键脚本

# 不进发行包（docs/ 按上游口径不进入发行包）
EXCLUDE_DIR_NAMES = {"__pycache__", ".git", ".workbuddy", ".codebuddy", "tests", "docs", ".vscode", ".idea"}
EXCLUDE_SUFFIXES = {".pyc", ".log", ".bak", ".tmp"}


def _walk_files(base: Path):
    """按 INCLUDE 规则收集待打包文件（相对路径列表）。"""
    out = []
    for name in INCLUDE_TOP:
        p = base / name
        if p.is_file():
            out.append(p)
        elif p.is_dir():
            for f in p.rglob("*"):
                if not f.is_file():
                    continue
                if any(part in EXCLUDE_DIR_NAMES for part in f.relative_to(base).parts[:-1]):
                    continue
                if f.suffix.lower() in EXCLUDE_SUFFIXES:
                    continue
                out.append(f)
    for pat in INCLUDE_GLOBS:
        out.extend(p for p in base.glob(pat) if p.is_file())
    # 去重（保持顺序）
    seen, uniq = set(), []
    for f in out:
        key = str(f).lower()
        if key not in seen:
            seen.add(key)
            uniq.append(f)
    return uniq


def build(outdir: Path) -> Path:
    zip_path = outdir / f"WorkBuddy-Prompt-Patcher-{PATCHER_VERSION}.zip"
    files = _walk_files(SCRIPT_DIR)
    if not any(f.name == "python.exe" and f.parent.name == "python_embed" for f in files):
        print("[!] python_embed/python.exe 未找到——便携运行时缺失，中止打包")
        sys.exit(1)

    outdir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for f in files:
            zf.write(f, f"WorkBuddy-Prompt-Patcher/{f.relative_to(SCRIPT_DIR).as_posix()}")

    # 打包后自检：zip 内必须含 python_embed/python.exe
    with zipfile.ZipFile(zip_path) as zf:
        names = zf.namelist()
    probe = f"WorkBuddy-Prompt-Patcher/python_embed/python.exe"
    if probe not in names:
        print(f"[!] 自检失败：{probe} 不在 zip 内")
        sys.exit(1)

    size_mb = zip_path.stat().st_size / 1024 / 1024
    print(f"[✅ 打包完成] {zip_path}  ({size_mb:.1f} MB, {len(files)} 个文件)")
    print(f"[✅ 自检通过] zip 内含 python_embed/python.exe（便携运行时已附带）")
    return zip_path


def main():
    ap = argparse.ArgumentParser(description="构建含便携 Python 的发布 zip")
    ap.add_argument("--outdir", default=str(SCRIPT_DIR), help="输出目录（默认项目根）")
    args = ap.parse_args()
    build(Path(args.outdir))
    return 0


if __name__ == "__main__":
    sys.exit(main())
