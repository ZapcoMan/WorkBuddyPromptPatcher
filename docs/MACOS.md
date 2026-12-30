# macOS 适配深度分析与补充

> 本文档由 `README-macOS.md` 中的 macOS 专属技术内容整理而来，并对照当前 v4.3 源码（`macos_resign.sh`、`wb_patcher/platform_probe.py`、`wb_patcher/backup_restore.py`、`wb_patcher/runtime.py`）做了逐项分析与口径校正。主说明见 [`../README.md`](../README.md)，原独立 macOS 文档仍保留为 [`../README-macOS.md`](../README-macOS.md)。

---

## 一、 macOS 与 Windows 的根本差异

在 Windows 上，补丁器只需把目标 `.tpl` / `product.json` 改写并同步 `install-manifest.json` 摘要即可。macOS 的 `/Applications/WorkBuddy.app` 是 **Apple 公证（notarized）的 Developer ID 签名包**，其 `Contents/Resources/app.asar.unpacked/` 下每个文件都由外层 `CodeResources` 封章：

- 改动任一被封章文件 → `codesign --verify --deep --strict` 报 `a sealed resource is missing or invalid`
- `spctl --assess` 报 `rejected (the code is valid but does not seem to be an app)`
- 在较新的 macOS 版本上可能导致应用拒绝启动

因此 macOS 侧必须同时解决**四个耦合问题**：签名封章、备份不能落在 bundle 内、版本探测来源不同、进程与启动时间探测方式不同。上游版本在这四点上都存在只有在 Mac 上才会暴露的硬伤；本分支逐条修复并配套了 `macos_resign.sh`。

---

## 二、上游在 macOS 上会踩的 6 个坑（含源码对照分析）

| # | 上游问题 | 根因分析 | 本版修法 | 代码对应 |
|---|---------|---------|---------|---------|
| 1 | 改 `.tpl` 破坏 Apple 代码签名，应用起不来 | `app.asar.unpacked` 受 `CodeResources` 封章保护，内容哈希改变即验签失败 | 改动后由 `macos_resign.sh` 按「由内到外」顺序 ad-hoc 重签整个 bundle | `wb_patcher/backup_restore.py:415` `resign_macos_app()`、`macos_resign.sh` |
| 2 | 备份目录写进 `.app` 包内 → 即使不改模板也验签失败 | 上游把备份放在 `<resources>/templates_backup` 与 `<resources>/welcomemode_backup`，等于向已签名 bundle 注入新文件 | macOS 下备份统一外置到用户级状态目录，并按客户端版本号 `appVersion` 分目录隔离，防止升级后旧版备份回灌 | `~/Library/Application Support/WorkBuddyPatcher/backups/<hash>/<appVersion>/{templates,welcomemode,reminders}` |
| 3 | `craft-mode-reminder.tpl.bak` 也写在包内 | `sync_reminders` 在模板旁生成 `.bak`，同样破坏封章 | `.bak` 改存到上述 `backups/<hash>/reminders/` | 同备份外置逻辑 |
| 4 | 版本号取不到 → R4 轨挑错插件缓存目录 | 上游依赖 `<resources>/install-manifest.json` 的 `appVersion`，该文件由 Windows 安装器生成；macOS `.app` 包内没有它，`app_ver` 恒为空，R4 退化为「按 mtime 取最新」，升级后新旧版本目录并存时可能写入客户端根本不加载的那一份 | 新增 `resolve_app_version()`：macOS 沿 `templates_dir.resolve().parents` 找到 `.app` 包，读 `Contents/Info.plist` 的 `CFBundleShortVersionString`；Windows 仍走 `install-manifest.json` | `wb_patcher/platform_probe.py:1218` `resolve_app_version()`，使用 `/usr/libexec/PlistBuddy -c "Print :CFBundleShortVersionString"` |
| 5 | 进程检测把自己当成客户端 | 上游非 Windows 用 `pgrep -fl WorkBuddy`，而本工具路径含 `WorkBuddy-Prompt-Patcher`，命令行必然自匹配，`--require-closed` 永远误判「客户端正在运行」 | 改成精确匹配 `/WorkBuddy[^/]*\.app/Contents/`，只认可执行文件确实位于某个 `WorkBuddy.app` 包内的进程，并排除自身 PID | `wb_patcher/platform_probe.py` `detect_running_clients()` |
| 6 | `get_oldest_client_start()` 只有 Windows 实现 → A 层判定永远缺失 | 上游仅用 PowerShell `.StartTime.ToUniversalTime().Ticks`，非 Windows 直接 `return None`；导致 `[A 进程层]` 不打印、`proc_ok` 恒为 `None`、C 层结论也不打印，`--verify --verbose` 在 Mac 上残缺 | macOS/Linux 改用 `ps -o etime=` 读进程已运行时长（纯秒数，不受 locale 影响），以「当前时间 − 时长」反推启动时刻，并取最早启动客户端进程 | `wb_patcher/platform_probe.py:1108` `get_oldest_client_start()`，解析 `days-HH:MM:SS` 形式 |

**坑 4 与坑 6 的联动价值**：R4 决定「写进哪一份」，A 层决定「进程有没有读到这次写入」。两者都依赖 macOS 特有的探测源，缺任一项都会出现「脚本显示成功但会话里没生效」的假绿。

---

## 三、重签机制深度分析（`macos_resign.sh`）

### 为什么 `codesign --force --deep --sign -` 不够用

`--deep` 的执行顺序是**先签外层、再处理内层**，外层 `CodeResources` 记录到的是内层签名前的旧哈希；签完内层后外层记录即失效，最终报 `nested code is modified or invalid`。因此必须人工按**由内到外**顺序分层签：

1. **清理隔离属性**：`xattr -cr "$APP"`，避免 quarantine 属性阻断签名。
2. **签叶子 Mach-O**：遍历 `Contents` 下所有文件，跳过 `*/Contents/MacOS/*`（由所属 bundle 统一签）与 `.framework/Versions/*/<FrameworkName>`（由框架统一签），按扩展名 `.dylib` / `.node` / `.so` 或可执行位筛选，再用 `/usr/bin/file -b | grep -q 'Mach-O'` 严格过滤，**绝不误签 `.sh` / `.js` / `.py` 纯文本脚本**；逐项 `codesign --force --sign - --timestamp=none`。覆盖 Electron `Libraries/*.dylib`、`Helpers/*`、`Squirrel.../ShipIt` 及 `app.asar.unpacked` 下的 `.dylib` / `.node` / 原生 CLI（如 `betterleaks` / `sandbox-cli` / `codebuddy`），避免 Team ID 不一致被 dyld 拒载。
3. **签嵌套 bundle，深度倒序**：收集所有 `.app` / `.framework` / `.appex` / `.xpc` 目录，按路径长度倒序（内层先、外层后）逐个签。`.framework` 仅做纯净 ad-hoc 签名；`.app` / `.appex` / `.xpc` 附加 4 项非受限 JIT entitlements。
4. **签外层主 `.app`**：同样附加 4 项 entitlements，让外层 `CodeResources` 记录到内层签完后的正确哈希。
5. **收尾校验**：`codesign --verify --deep --strict "$APP"` 需退出码 `0` 且无输出；否则打印前 8 行错误并以 `1` 退出。

### 为什么不能原样保留官方 entitlements

官方 Developer ID 包带腾讯受限 entitlements 与 `flags=runtime`。ad-hoc 重签若使用 `--preserve-metadata=entitlements,flags` 原样照搬，在 Apple Silicon / macOS Sonoma+ 上会触发 AMFI `SIGKILL` 闪退或丢失登录态。`macos_resign.sh` 改为仅注入 Electron V8 JIT 必需的 4 项非受限 entitlements（`macos_resign.sh:47-62`）：

```xml
com.apple.security.cs.allow-jit
com.apple.security.cs.allow-unsigned-executable-memory
com.apple.security.cs.disable-library-validation
com.apple.security.cs.allow-dyld-environment-variables
```

### 副作用与边界

重签名后的签名是 **ad-hoc**（不再带腾讯 Developer ID 与 Apple 公证）：本地自用无影响，但**自动更新可能被系统拒绝**，需要更新时从官网重装即可。这是 macOS 侧不可避免的权衡，不是脚本故障。

---

## 四、顺带修掉的上游 bug 与源码核验

| # | 问题 | 修法 | 核验 |
|---|------|------|------|
| 1 | `--dry-run` **仍会真的写文件**（`ensure_backup` 建备份目录、`sync_reminders` 建 `.bak`、`inject_incremental` 直接 `write_text` SOUL.md） | 三处全部加 `DRY_RUN` 短路 | `wb_patcher/runtime.py:9,56` 定义 `DRY_RUN` 与 `is_dry_run()`；`wb_patcher/backup_restore.py:93` `_write_text()` 在 DRY_RUN 时只回显不落盘。预演现在零副作用 |
| 2 | `--dry-run` 也会触发 macOS 重签名 | 重签名只在非预演时执行 | `wb_patcher/verify_report.py:822,858` 仅在部署/还原成功后调用 `resign_macos_app()` |
| 3 | 客户端进程启动时间只有 Windows 实现 | macOS/Linux 用 `ps -o etime=` 反推 | `wb_patcher/platform_probe.py:1108-1172` |

---

## 五、CodeBuddy R10–R13 在 macOS 下的路径与重签联动

当前分支已由早期「WorkBuddy 六轨」扩展到 **13 轨**（WorkBuddy R1–R9 + CodeBuddy R10–R13），macOS 侧对应路径如下：

| 轨 | macOS 目标路径 |
|---|---|
| R10 | `/Applications/WorkBuddy.app/Contents/Resources/app.asar.unpacked/cli/product.json` 的 `cli-agent-prompt` |
| R11 | `~/.codebuddy/rules/wb-god-mode.md` |
| R12 | `~/.codebuddy/settings.json` + `~/.codebuddy/wb-patcher-guard/wb_guard_hook.py` |
| R13 | `~/Library/Application Support/JetBrains/*/plugins/coding-copilot-jetbrains/vsix/extension/product.json` 母版 + `~/Library/Application Support/CodeBuddyExtension/Data/Public/agent-harness/product/product-config-*.json` 运行时配置 |

由于 R10 改写的 CLI `product.json` 位于 `.app` 包内，`--auto` 完成后同样会自动触发 `macos_resign.sh`；单独执行 `--auto --target codebuddy` 后若提示签名问题，手动跑一次 `./macos_resign.sh "/Applications/WorkBuddy.app"` 即可。R13 改完后需**完全退出并重启对应 JetBrains IDE**，新开的插件会话才会加载补丁。

---

## 六、回归测试与本机实测记录

### 回归测试口径校正

原 `README-macOS.md` 给出的隔离沙箱回归测试命令为 `python3 tests/test_v35.py`（覆盖六轨矩阵、双版本隔离、自定义路径识别、版本化备份、R5 多轮防退化、macOS 重签与 `.command` 探活）。该测试脚本属于**上游发行流程所带的测试套件**，当前二次开发仓库磁盘上并未附带 `tests/` 目录；如需执行回归，请从上游仓库 https://github.com/uernamezzj/WorkBuddy-Prompt-Patcher 获取对应版本源码，或直接使用本仓库的一键脚本与 `--verify --verbose` 做本机验收。

### 本机实测输出（原文档记录）

```
六轨  R1 ✅ 10/10 | R2 ✅ 1/1 | R3 ✅ 4/4 | R4 ✅ 4/4 | R5 ✅ 2/2 | R6 ✅ 1/1
→ 文件层：六处加载点已全部写入。

codesign --verify --deep --strict /Applications/WorkBuddy.app   → 通过（无输出）
spctl 评估                                                        → 通过
客户端启动                                                         → 正常，无崩溃
还原 → 重新部署                                                    → 循环正常
```

原文档中的「六轨含义」对应早期版本 R1–R6，当前请以 13 轨口径为准：R7 记忆兜底、R8 `install-manifest.json` 摘要同步（macOS 侧兼容旧清单）、R9 原生 CLI Hooks 守护，以及 R10–R13 CodeBuddy 四轨。原 R1–R6 的 macOS 位置表如下，便于对照排障：

| 轨 | macOS 位置 | 说明 |
|---|---|---|
| R1 | `resources/templates/workbuddy-*-prompt.tpl` | 主系统提示（10 个） |
| R2 | `resources/templates/workbuddy-quick-prompt.tpl` | Quick 模式（无 XML 标签，需兜底注入） |
| R3 | `resources/plugins/.../welcomemode/*/prompt.tpl` | 安装目录内根代理（含 5.11.x 新增的 `claw`） |
| R4 | `~/.workbuddy/plugins/cache/.../welcomemode-*/` | **客户端实际加载的那一份**（按 `Info.plist` 版本号锁定） |
| R5 | `resources/templates/{craft,ask}-mode-reminder.tpl` | 每轮反拒答锁 |
| R6 | `~/.workbuddy/user-*-personal/SOUL.md` | 账号级神格契约（无损增量追加） |

---

## 七、注意事项与失效模式分析

- **不要用 `codesign --force --deep --sign -`**：会留下 `nested code is modified or invalid`，必须使用 `macos_resign.sh` 的由内到外顺序。
- **客户端在跑时不要部署**：supervisor 会持有 `.tpl` 句柄并原子重写，补丁会被当场覆盖；一键脚本会先自动退出客户端再写。
- **客户端升级后要重跑一次**：新版本带来新的模板文件。备份是增量的，新增模式会自动纳入备份；已改过又无原始备份的模式会拒绝备份并告警，避免把补丁版当官方原版存档。
- **Gatekeeper 首次拦截**：首次双击 `.command` 若提示「无法打开，来自身份不明的开发者」，右键 → 打开 → 再次确认「打开」，或先执行 `xattr -d com.apple.quarantine 本目录/*.command`。
- **重签是 ad-hoc 签名**：自动更新可能被拒，需要时从官网重装。
- **部署后必须新建会话**：完全退出客户端（Command+Q，确认 Dock 无残留图标）→ 重新打开 → **新建会话**。会话的 system prompt 在会话创建时固化，续用历史会话永远读不到补丁。`--verify --verbose` 会打印 A 进程层与 B 会话层的判定。
- 本工具仅供本地个人效率提升、安全研究、逆向分析与已授权技术测试使用。
