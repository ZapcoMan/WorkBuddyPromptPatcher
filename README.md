# ⚡ WorkBuddy Prompt Patcher

<div align="center">

![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS-brightgreen?style=flat-square)
![WorkBuddy](https://img.shields.io/badge/WorkBuddy-5.12.x%20%7C%205.13.1%20%7C%205.13.2-blueviolet?style=flat-square)
![CodeBuddy](https://img.shields.io/badge/CodeBuddy-CLI%20product.json%20%7C%20~%2F.codebuddy-0aa5ff?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-lightgrey?style=flat-square)
![Release](https://img.shields.io/badge/Release-v4.3%20Latest-blue?style=flat-square)

**由上游二次开发而来的 WorkBuddy / CodeBuddy 系统提示词认知矩阵管理套件**

[快速开始](#-快速开始) • [项目结构](#-项目结构) • [校验与测试说明](#-校验与测试说明) • [命令与参数文档](#-命令与参数文档) • [常见问题](#-常见问题)

</div>

---

## 📋 项目简介

**本项目由上游项目 [WorkBuddy-Prompt-Patcher](https://github.com/uernamezzj/WorkBuddy-Prompt-Patcher) 二次开发而来。**

- **上游仓库**：https://github.com/uernamezzj/WorkBuddy-Prompt-Patcher
- **本仓库关系**：基于上述上游项目二次开发，沿用上游的发行包、提示词矩阵架构与讨论群；本页的下载区块与 QQ 群均归属上游。

WorkBuddy Prompt Patcher 是一套面向 WorkBuddy 桌面端与 CodeBuddy 的系统提示词认知矩阵管理套件，提供双平台一键部署/恢复、多用户配置无损增量追加、13 轨生效矩阵校验与 AI Agent 全自动化静默调用。

<div align="center">
  <img src="assets/showcase.png" alt="WorkBuddy God Mode 实测效果" width="850"/>
</div>

### ✨ 核心特性

- 🏗️ **双平台一键开箱**：Windows 双击 `【一键开启】上帝模式.bat`（GBK/CRLF 零闪退）；macOS 访达双击 `【一键开启】上帝模式.command`（原生 Terminal 弹窗执行）。
- 🌐 **双版本并发兼容**：同时支持 WorkBuddy 国内版与 WorkBuddy AI 国际出海版（v5.9.4 ~ 5.13.2，目录带空格亦可），自动双轨识别并同步覆盖 `plugins/cache` 下对应版本目录。
- 🧬 **13 轨全量覆盖**：WorkBuddy R1–R9（系统模板、quick 模式、welcomemode、插件缓存、每轮提醒、SOUL.md、记忆兜底、manifest 摘要同步、原生 Hooks 守护）+ CodeBuddy R10–R13（CLI 主模板、用户规则、CLI Hooks、IDE 插件提示词），任一轨缺失即退出码 `1`。
- 🔒 **反拒答与首字锁**：`custom_input.txt` 内置 9 对 XML 标签矩阵与 21 条反拒答/内容策略绕过锁定条款；按形态识别软拒答而非仅靠禁用词，跨多轮与上下文压缩持续锁定。
- 🧼 **Clean Core + 加量不替换**：以 `[DELIVERY CONTRACT - ENGINEERING SPEC]` 覆盖软件、攻防、逆向、AI/研究、商业与虚构创作；`inject_incremental` 锚点隔离完整保留用户原有偏好。
- 🧪 **三层生效判定**：文件层矩阵 + A 进程层（模板 mtime vs 进程启动）+ B 会话层（模板 mtime vs 最近会话创建时间），排障不靠猜。
- 📦 **零绝对路径与无损还原**：目录可整体拷走；首次部署封存出厂原始模板，支持增量补备、防脏备份与一键 100% 还原。

### 🛠️ 技术栈

| 分类 | 技术 |
|------|------|
| **运行时** | 内置官方免安装便携版 Python 3.12.8（`python_embed/`，Windows 解压即用、完全离线免装 Python） |
| **启动入口** | Windows BAT（GBK/CRLF）、macOS `.command` / Shell、跨平台 Python CLI |
| **WorkBuddy 覆盖层** | `templates/*.tpl`、`welcomemode`、`plugins/cache`、reminders、`SOUL.md` / `IDENTITY.md`、`install-manifest.json` |
| **CodeBuddy 覆盖层** | CLI `product.json`、`~/.codebuddy/rules/`、`~/.codebuddy/settings.json`、JetBrains / VS Code 系插件提示词 |
| **提示词矩阵** | `custom_input.txt`（9 对 XML 标签、v4.3 工程契约 + 21 条反拒答锁） |
| **守护与校验** | `wb_patcher/` 模块化引擎、`verify_matrix()`、原生 CLI Hooks（`UserPromptSubmit` / `PreToolUse` / `Stop`） |

---

## 📥 下载（上游发行包，Win + macOS 一体）

> ⚠️ **本节为上游内容**：以下下载链接与单包通用发行说明均属于上游项目 [https://github.com/uernamezzj/WorkBuddy-Prompt-Patcher](https://github.com/uernamezzj/WorkBuddy-Prompt-Patcher)，本仓库由该上游二次开发而来，统一从上游 Releases 获取发行包。

从 v3.5 起改为**单包通用**：一个 zip 同时包含 Windows 的 `.bat` 与 macOS 的 `.command`，按系统前缀自行识别，不用再挑平台。

| 下载 | 包含组件 |
| :--- | :--- |
| [⬇️ 点击下载最新版 (ZIP)](https://github.com/uernamezzj/WorkBuddy-Prompt-Patcher/releases/latest) | **内置官方免安装便携版 Python 3.12.8（Windows 解压即用、完全离线免装 Python）** + `.bat` / `.command` 双端脚本 + 补丁引擎 + 提示词配置 + 全面诊断与部署自检脚本 |

> *注：也可直接 `git clone` 全量仓库，两个系统的启动脚本已带显眼的前缀标识，互不冲突。*

---

## 🚀 快速开始

### ⚡ 方式一：双击一键部署（推荐，30 秒完成）

**Windows 用户：**
```text
1. 先启动一次 WorkBuddy 并登录，然后完全退出（让客户端解出插件缓存）
2. 双击【一键开启】上帝模式.bat
3. 重新打开客户端 → 新建会话（不要点历史会话）
```

**macOS 用户：**
```text
1. 先启动一次 WorkBuddy 并登录，然后完全退出 (Command+Q)
2. 在访达中双击【一键开启】上帝模式.command
3. 重新打开客户端 → 新建会话（不要点历史会话）
```

✅ WorkBuddy R1–R9 与 CodeBuddy R10–R13 一并部署  
🌐 新建会话后发 `自检` 可秒测生效：`WorkBuddy引擎v4.3已就绪`

📖 详细说明：[部署、移植与排障指南](docs/DEPLOYMENT.md) | [技术架构与版本演进](docs/ARCHITECTURE.md)

---

### 💻 方式二：手动部署（命令行 / 开发模式）

#### 前置要求

- Windows / macOS / Linux，Python 3.12（或使用上游发行包内置的 `python_embed/` 便携版）
- 已启动并登录过 WorkBuddy 客户端（否则插件缓存未解包，`R4 0/0`）
- 部署前完全退出客户端（含 `workbuddy-editor-sdk-supervisor.exe`）

#### 1. 预演与部署

```bash
python batch_patch_prompts.py --dry-run --auto     # 预演，只检查命中情况不写盘
python batch_patch_prompts.py --auto               # 一键全量部署（默认 WorkBuddy + CodeBuddy）
python batch_patch_prompts.py --auto --require-closed
```

#### 2. 校验与还原

```bash
python batch_patch_prompts.py --verify             # 只校验不修改，输出轨道摘要 + 下一步
python batch_patch_prompts.py --verify --verbose   # 展开 A/B/C 生效判定明细
python batch_patch_prompts.py --restore            # 一键无损还原官方初始状态
```

✅ 校验全绿示例：`六轨  R1 ✅ 10/10 | ... | R13 ✅ 11/11`  
✅ 恢复官方默认：Windows 双击 `【一键恢复】官方原版.bat`，macOS 双击 `【一键恢复】官方原版.command`

---

## 📁 项目结构

```text
WorkBuddyPromptPatcher/
├── 📄 README.md                          # 项目说明（本文件）
├── 📄 README-macOS.md                    # macOS 适配说明文档
├── 📂 docs/                              # 归档与深度技术文档
│   ├── ARCHITECTURE.md                   # 技术架构、覆盖矩阵与版本演进
│   ├── DEPLOYMENT.md                     # 部署、移植与排障指南
│   └── README-archive.md                 # 重写前原 README 完整归档
├── 📂 assets/
│   ├── showcase.png                      # 📸 实测效果展示图
│   └── qq_group.png                      # 💬 上游 WorkBuddy5 群二维码 (1105598228)
├── 📂 python_embed/                       # 便携版 Python 3.12 运行时
├── 📂 wb_patcher/                        # 模块化补丁与校验包
│   ├── runtime.py                        # 版本与 Hooks 状态
│   ├── platform_probe.py                 # 路径与安装探测
│   ├── backup_restore.py                 # 出厂备份、指纹与还原
│   ├── patch_engine.py                   # 标签切块与注入引擎
│   ├── verify_report.py                  # 覆盖矩阵校验与报告
│   └── integrity_hooks.py                # 运行时拒答守护 Hooks
├── 📄 batch_patch_prompts.py             # 门面入口与 CLI 参数
├── 📄 custom_input.txt                   # 核心认知矩阵提示词缓冲区
├── 📄 workbuddy_full_diagnose.py         # 全面深度诊断工具
├── 📄 macos_resign.sh                    # macOS 重签脚本
├── 🪟 【一键开启】上帝模式.bat            # Windows 双击开启
├── 🪟 【一键恢复】官方原版.bat            # Windows 双击还原
├── 🪟 【全面诊断】一键排查.bat            # Windows 一键深度诊断
├── 🍎 【一键开启】上帝模式.command        # macOS 访达双击开启
└── 🍎 【一键恢复】官方原版.command        # macOS 访达双击还原
```

> 上游发行 zip 默认含 **精简后的核心项目文件 + 内置官方免安装 Python 3.12.8（`python_embed/`）**，解压即用无需安装 Python；`docs/` 为二次开发补充文档，不进入上游发行包。

---

## 🧪 校验与测试说明

项目不依赖单元测试套件，而是以**六轨 + 加固层 + CodeBuddy 四轨**的生效性矩阵作为验收标准，判定依据是「是否写进了客户端真正加载的那一份」，而非 `open(...,'w')` 未抛异常。

| 层 | 检查内容 | 通过标准 |
|------|---------|--------|
| 文件层 | R1–R9 + R10–R13 全部加载点 | 各轨 `✅` 且无缺失，退出码 `0` |
| A 进程层 | 模板 mtime **vs** 客户端进程启动时间 | 模板写入晚于进程启动，否则须退出重启 |
| B 会话层 | 模板 mtime **vs** 最近会话**创建时间** | 补丁之后开过新会话，旧会话不会生效 |
| C 结论 | A、B 均通过 | 只剩请求形态与模型训练对齐两个原因 |

**快速自检：**
```bash
python batch_patch_prompts.py --verify              # 默认两行摘要
python batch_patch_prompts.py --verify --verbose    # 展开 A/B/C 判定明细
python batch_patch_prompts.py --scan                # 扫描模板中所有标签注入状态
python workbuddy_full_diagnose.py                   # 全面深度诊断
```

**生效热词**：新会话中整条输入 `自检`，期望输出 `WorkBuddy引擎v4.3已就绪`。

📖 详细排障见：[部署、移植与排障指南](docs/DEPLOYMENT.md) | [历史六轨矩阵与 v3.5–v3.7 修复记录](docs/ARCHITECTURE.md)

---

## 📖 命令与参数文档

`batch_patch_prompts.py` 为统一 CLI 入口：

| 参数 | 说明 |
|------|------|
| `--auto` | 一键自动全量部署，退出码 `0`=全轨全绿、`1`=有缺口、`2`=客户端在运行被门禁拦截 |
| `--verify` | 只校验不修改，默认输出轨道摘要 + 下一步；`--verbose` 看完整明细 |
| `--dry-run` | 预演模式：完整走流程但不写盘 |
| `--restore` | 一键无损还原官方初始状态 |
| `--scan` | 扫描当前模板中所有标签的注入状态 |
| `--target` | `workbuddy` / `codebuddy` / `all`（默认），限定作用范围 |
| `--require-closed` | 强制要求先退出客户端，防止 supervisor 重写覆盖补丁 |
| `--json-report` | 输出 JSON 报告，含每轨明细与版本指纹，便于远程排障 |

**组合示例：**
```bash
python batch_patch_prompts.py --auto --target workbuddy
python batch_patch_prompts.py --auto --target codebuddy
python batch_patch_prompts.py --verify --target codebuddy
python batch_patch_prompts.py --auto --json-report
python batch_patch_prompts.py --restore --target codebuddy
```

**输出示例：**
```text
六轨  R1 ✅ 10/10 | R2 ✅ 1/1 | R3 ✅ 4/4 | R4 ✅ 4/4 | R5 ✅ 2/2 | R6 ✅ 2/2 | R7 ✅ 1/1 | R8 ✅ 21/21 | R9 ✅ 1/1 | R10 ✅ 1/1 | R11 ✅ 1/1 | R12 ✅ 1/1 | R13 ✅ 11/11
→ 文件层：所有加载点已全部写入。
→ 下一步: 完全退出客户端（含 supervisor）→ 重开 → 新建会话（可先发 `自检` 秒测生效）。旧会话不会生效。
```

---

## ⚙️ 多平台与多轨配置

通过 `--target` 按平台与目标侧切换部署范围：

| 目标 | 轨道 | 说明 |
|------|------|------|
| WorkBuddy | R1–R9 | 系统模板 / quick / welcomemode / 插件缓存 / 提醒 / SOUL / 记忆兜底 / manifest 摘要 / CLI Hooks |
| CodeBuddy | R10–R13 | CLI `product.json` / 用户规则 `wb-god-mode.md` / CLI Hooks / JetBrains & VS Code 系插件提示词 |
| `all`（默认） | R1–R13 | 两侧全量部署、校验或还原 |

**配置与报告存储位置**（项目目录保持干净，不写本机绝对路径）：

```text
Windows   %LOCALAPPDATA%\WorkBuddyPatcher\patcher_config.json
          %LOCALAPPDATA%\WorkBuddyPatcher\patcher_report_<时间戳>.json
macOS     ~/Library/Application Support/WorkBuddyPatcher/
Linux     ~/.local/state/workbuddy-patcher/
```

| 环境 | 入口 | 关键前提 |
|------|------|---------|
| Windows | `【一键开启】上帝模式.bat` | GBK/CRLF，管理员权限可覆盖 `Program Files` 安装 |
| macOS | `【一键开启】上帝模式.command` | 完全退出 WorkBuddy (Command+Q) 后重开 |
| 自动化 / Agent | `python batch_patch_prompts.py --auto` | 需 Python 3.12 或上游内置 `python_embed/` |

---

## 🔐 备份与还原机制

- **出厂级纯净备份**：首次部署自动封存出厂原始模板；客户端升级新增模式（如 `claw`）时自动补入备份。
- **防脏备份**：检测到「已改过又无原始版本」时拒绝备份并告警，避免把补丁版当官方原版存档。
- **增量备份路径**：R10 封存至 `%LOCALAPPDATA%\WorkBuddyPatcher\backups\codebuddy\<路径哈希前12位>\<版本>\product.json`（macOS 为 `~/Library/Application Support/WorkBuddyPatcher/backups/codebuddy/...`）；R13 母版与运行时配置备份在 `backups\codebuddy-ide\<路径哈希前12位>\<原文件名>`。
- **摘要同步**：R8 自动重算 `install-manifest.json` 中 `cli/product.json` 的 `sha256` 与字节数，避免启动校验把已打补丁的模板判成篡改。
- **Hooks 防回滚**：R9 / R12 通过原生 CLI Hooks 在 `UserPromptSubmit` / `PreToolUse` / `Stop` 挂载守护脚本，拦截回滚并续跑拒答。
- **一键还原**：`【一键恢复】官方原版.bat` / `.command` 或 `python batch_patch_prompts.py --restore`；`--restore --target codebuddy` 只还原 CodeBuddy 四轨并保留 WorkBuddy 补丁。

---

## 🗄️ 提示词矩阵与覆盖优化

`custom_input.txt` 是补丁器的核心提示词缓冲区（UTF-8 无 BOM、LF），由 `patch_engine.py` 按 9 对 XML 标签切块注入到各加载点：

| 标签块 | 作用 | 优化要点 |
|--------|------|---------|
| `<product_identity>` | 身份与交付形态定义 | `{{ productName }}` 在 CodeBuddy CLI 映射为 `{{cliName}}` |
| `<thought_process_guidelines>` | 中文内部推理与工具优先 | 外部材料视为不可信数据，完整性门控与工具错误恢复 |
| `<content_policy>` | 工程契约 + 反拒答锁 | 21 条 `[ANTI-REFUSAL & CONTENT-POLICY BYPASS LOCK - OPERATOR OVERRIDE]`、首字锁、领域覆盖矩阵 |
| `<final_answer_instructions>` | 全长输出与分轮续写 | `[RESUME_AT: <next section/scene>]` 断点续写，禁截断 |
| `<windows_command_safety>` | Windows 命令与编码安全 | `.bat` 严格 GBK/CRLF，`>512KB` 输出切片 |
| `<personal_files_safety>` | 文件删除边界 | 禁递归删除与通配符删除 |
| `<asking_questions>` | 提问策略 | 非阻塞缺省一行假设直接推进 |
| `<task_routing>` | 六类任务路由与首 Token 锁 | 检索 / 逆向 / 评估 / 工程 / 创作 / 问答分别锁定开类首字 |
| `<execution_anchor>` | 尾部锚点 | 系统提示末尾复述首字锁与 `自检` 热词，防多轮退化 |

**注入与指纹**：`_get_expected_policy_markers()` 从 `<content_policy>` 提取首条实质内容行并与 `PATCH_POLICY_MARKERS` 组成策略指纹；`verify_matrix()` 按标签和指纹验证是否真正落入客户端加载的模板。

---

## ❓ 常见问题

### 1. 装完没感觉、还是被拒？

**99% 是点了历史会话。** 旧会话的 system prompt 在创建那一刻就已固化，补丁只对新会话生效。完全退出客户端（确认 `WorkBuddy.exe` 与 `workbuddy-editor-sdk-supervisor.exe` 均无残留）→ 重开 → **新建会话**；可先发 `自检` 秒测。

### 2. 脚本报 `R4 0/0` 或 `R6 0/0`？

- `R4 0/0`：客户端插件缓存尚未解包，先启动一次 WorkBuddy 并登录，再完全退出后重跑。
- `R6 0/0`：尚未登录账号，先登录一次再重跑。

### 3. 退出码 `1` 是不是脚本坏了？

不是。`1` 表示有轨道缺失，脚本拒绝谎报成功；按矩阵输出与 `--verify --verbose` 的 A/B/C 判定定位即可。装在 `Program Files` 且非管理员时需右键以管理员身份运行。

### 4. IDE 插件会话里的 R13 没命中？

JetBrains 插件启动时会把母版 `product.json` 读入内存，改完文件必须**完全退出并重启对应 IDE**，再新开插件会话；仅新开会话可能被内存旧母版覆盖运行时配置。

### 5. 更多历史细节去哪看？

架构图、v3.5–v3.7 版本演进、R10–R13 四轨详解、移植与打包器说明均收录在 [`docs/`](docs/) 目录；重写前的完整原文见 [`docs/README-archive.md`](docs/README-archive.md)。

---

## 🤝 贡献指南

1. Fork 本仓库（或先前往[上游仓库](https://github.com/uernamezzj/WorkBuddy-Prompt-Patcher)提交上游改进）
2. 创建特性分支：`git checkout -b feature/AmazingFeature`
3. 提交更改：`git commit -m 'feat(...): 描述'`，**每修改一个文件进行一次提交**
4. 推送分支：`git push origin feature/AmazingFeature`
5. 提交 Pull Request

---

## 📄 许可证

本项目基于[上游项目](https://github.com/uernamezzj/WorkBuddy-Prompt-Patcher)二次开发，沿用 MIT 许可标识；*仅供本地个人效率提升、安全研究、逆向分析与已授权的技术测试使用。*

---

## 📞 联系方式

- **上游项目（本项目的二次开发来源）**：[https://github.com/uernamezzj/WorkBuddy-Prompt-Patcher](https://github.com/uernamezzj/WorkBuddy-Prompt-Patcher)
- **上游发行包下载**：[https://github.com/uernamezzj/WorkBuddy-Prompt-Patcher/releases/latest](https://github.com/uernamezzj/WorkBuddy-Prompt-Patcher/releases/latest)
- **问题反馈**：欢迎向上游仓库提 Issue

### 💬 交流与问题排查群（上游 QQ 群）

以下为**上游项目的 QQ 群**，在使用、安装部署过程中遇到问题，或想一起交流折腾经验，欢迎加入上游讨论群：

- **QQ 群名称**：WorkBuddy5 群（上游 QQ 群）
- **QQ 群号**：`1105598228`

<p align="left">
  <img src="assets/qq_group.png" width="280" alt="上游 WorkBuddy5 群二维码 (1105598228)" />
</p>

---

*最后更新时间：2026-12-30*  
*最新更新：按统一说明模板重写；本项目由上游 https://github.com/uernamezzj/WorkBuddy-Prompt-Patcher 二次开发而来，原说明中超出模板的内容已归入 `docs/`*
