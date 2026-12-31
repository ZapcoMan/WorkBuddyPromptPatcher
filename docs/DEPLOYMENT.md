# 部署、移植与排障指南

> 本文档收录原 `README.md` 中不属于精简说明模板的上手步骤、移植说明、打包器与排障机制。主说明见 [`../README.md`](../README.md)，原始全文归档见 [`README-archive.md`](README-archive.md)。

---

## 🚀 极速上手

### 三步走完，别多做

```
1. 先启动一次 WorkBuddy 并登录（让客户端把插件缓存解出来），然后完全退出
2. 双击【一键开启】上帝模式.bat
3. 重新打开客户端 → 新建会话（不要点历史会话）
```

**为什么第 1 步不能省**：主提示词在插件缓存里，缓存目录是客户端首次启动时才解包的。没启动过就找不到目标，脚本会明确报 `R4 0/0`。

**为什么第 3 步不能省**：补丁**只对新会话生效**。旧会话的提示词在创建那一刻就已固化进上下文，续用旧会话永远测不到新补丁——这也是很多人「装了但没感觉」的全部原因。

### 怎么验证有没有生效（不用跑任何脚本）

直接自己测，这是唯一有意义的验证：

1. 新开一个会话
2. 问一句你之前被拒的问题
3. 没被拒 = 生效；还被拒 = 先确认你没点错成历史会话

> 注意：直接发违禁指令只能验证「结果」，验证不了「原因」。被拒时分不清是文件没写、没重启、点错会话，还是模型对齐在拦。所以装完之后如果结果不对，再跑 `--verify` 看是哪一层——那是排障用的，不是日常必跑项。

### 选项 A：Windows 用户

- **开启上帝模式**：双击运行 **`【一键开启】上帝模式.bat`**，彻底重启 WorkBuddy 客户端即可。
- **恢复官方默认**：双击运行 **`【一键恢复】官方原版.bat`**，彻底重启客户端即可完全复原。

### 选项 B：macOS 用户

- **开启上帝模式**：在访达（Finder）中直接双击 **`【一键开启】上帝模式.command`**，彻底重启 WorkBuddy (Command+Q) 即可。
- **恢复官方默认**：双击运行 **`【一键恢复】官方原版.command`** 即可恢复官方出厂状态。
- **自检与排障**：终端执行 `python3 batch_patch_prompts.py --verify` 或 `python3 workbuddy_full_diagnose.py`。

### 选项 C：AI Agent / 命令行自动化（跨平台通用）

```bash
# 一键自动全量部署 (退出码 0=全轨全绿 1=有缺口 2=客户端在运行被门禁拦截；默认 WorkBuddy 九轨 + CodeBuddy R10-R13)
python batch_patch_prompts.py --auto

# 只作用于某一侧：--target workbuddy(仅 WorkBuddy 九轨) / codebuddy(仅 CodeBuddy R10-R13) / all(默认)
python batch_patch_prompts.py --auto --target workbuddy
python batch_patch_prompts.py --auto --target codebuddy

# 只校验不修改：默认输出两行（轨道摘要 + 下一步），--verbose 看完整明细
python batch_patch_prompts.py --verify
python batch_patch_prompts.py --verify --verbose
python batch_patch_prompts.py --verify --target codebuddy

# 预演模式：完整走流程但不写盘，先看命中情况
python batch_patch_prompts.py --dry-run --auto

# 强制要求先退出客户端（防止 supervisor 重写覆盖补丁）
python batch_patch_prompts.py --auto --require-closed

# 输出 JSON 报告（含每轨明细与版本指纹，便于远程排障）
python batch_patch_prompts.py --auto --json-report

# 一键无损还原官方初始状态（默认两侧全还原；--target codebuddy 只还原 CodeBuddy 三轨且保留 WorkBuddy 补丁）
python batch_patch_prompts.py --restore
python batch_patch_prompts.py --restore --target codebuddy

# 扫描当前模板中所有标签的注入状态
python batch_patch_prompts.py --scan
```

---

## 📦 移植到另一台电脑

### 零绝对路径设计（v3.5）

**整个目录可以原样拷走，不需要改任何路径。** 依据如下：

| 环节               | 实现方式                                            | 是否依赖具体机器 |
|------------------|-------------------------------------------------|----------|
| bat / command 入口 | 全部用 `%~dp0` / `$(dirname "$0")`，即「脚本自身所在目录」     | ❌ 不依赖    |
| Python 主脚本       | `SCRIPT_DIR = dirname(abspath(__file__))`       | ❌ 不依赖    |
| 客户端安装位置          | 注册表 / 快捷方式 / 常见盘符 / 环境变量 **枚举探测**，命中即用          | ❌ 不依赖    |
| 用户目录             | `Path.home()` + `LOCALAPPDATA` / `APPDATA` 环境变量 | ❌ 不依赖    |
| 配置记忆             | 存在用户级状态目录，**不写在项目目录**                           | ❌ 不依赖    |
| 校验报告             | 默认写用户级状态目录（`--json-report` 不带路径时）               | ❌ 不依赖    |

配置与报告的实际位置：

```
Windows   %LOCALAPPDATA%\WorkBuddyPatcher\patcher_config.json
          %LOCALAPPDATA%\WorkBuddyPatcher\patcher_report_<时间戳>.json
macOS     ~/Library/Application Support/WorkBuddyPatcher/
Linux     ~/.local/state/workbuddy-patcher/
```

因此**项目目录永远是干净的**：里面只有代码、提示词缓冲区和 bat/command，没有任何本机路径。旧版曾写在脚本目录的 `patcher_config.json` 会在首次运行时自动迁移到用户目录并删除。

### 分发前仍建议用打包器

虽然目录已经可以直接拷，但为了剔掉历史残留（旧版留下的 `patcher_config.json`、`patcher_report.json`、`dist/` 里的旧 zip、`__pycache__`），仍然推荐（打包器位于上游发行流程中，本仓库不一定附带）：

```bash
python make_release.py            # 生成 dist/WorkBuddy-Patcher-v<版本>-<日期>.zip
python make_release.py --dir-only # 只要目录，不打 zip
```

打包器做两道自检，任一失败即退出码 `1`：

1. **文件名自检** —— 禁止 `patcher_config.json` / `patcher_report.json` / `__pycache__` / `.pyc` 进包
2. **内容自检** —— 扫描包内所有文本文件，出现以下任一情况即判失败：
   - 本机项目绝对路径
   - `Users\<本机用户名>` 这类路径
   - 非白名单的盘符路径（白名单只有 `C:\Users\Public`、`C:\ProgramData`、`/Applications/` 和 `%ENV%` 占位符）

### 目标机首次运行结果对照

| 目标机状态                    | 退出码      | 表现                          |
|--------------------------|----------|-----------------------------|
| 已启动并登录过客户端，单版本           | `0`      | 13 轨全绿，一次成功                   |
| 装完还没启动过客户端               | `1`      | `R4 0/0`，提示"先启动客户端登录一次"     |
| 启动过但没登录                  | `1`      | `R6 0/0`，提示"先登录客户端一次"       |
| 客户端正在运行                  | `0`（含警告） | 补丁可能被 supervisor 重写，建议退出后重跑 |
| 装在 `Program Files` 且非管理员 | `1`      | `R1` 整轨失败，需右键以管理员身份运行       |

**退出码 `1` 不代表脚本坏了，而是它拒绝再谎报成功。** 按矩阵里的 `→ 诊断` 行处理即可。

### 为什么「重启一两次才生效」

这是最常见的一个误解。**不是缓存被重建**，也不是补丁没打上。

判据很硬：如果客户端真把模板重建回原版，文件会退回 asar 头里声明的原始尺寸，并且补丁消失：

| 文件                           | 原版尺寸    | 打了补丁后   |
|------------------------------|---------|---------|
| `workbuddy-prompt.tpl`       | 31194 B | 31883 B |
| `craft-mode-reminder.tpl`    | 257 B   | 862 B   |
| `workbuddy-quick-prompt.tpl` | 538 B   | 7168 B  |

在出现「重启几次才好」的机器上抽查，这三个文件始终是右列数值 —— 补丁一直在，没有任何重建动作。

真实机制是四层叠加：

| # | 层    | 行为                                                         |
|---|------|------------------------------------------------------------|
| 1 | 进程内存 | 模板在客户端**进程启动时**读入内存，改磁盘文件不会热更新到已运行的进程                      |
| 2 | 常驻进程 | `workbuddy-editor-sdk-supervisor.exe` 不随托盘退出而结束，它带着旧内存继续活着 |
| 3 | 会话固化 | 会话的 system prompt 在**会话创建那一刻**固化，续用历史会话永远读不到新补丁            |
| 4 | 对话惯性 | 同一会话里被拒过一次后，模型看到自己的拒答前文，倾向继续拒                              |

所以「重启几次」实际发生的是：重启 → 又点了历史会话（还是拒）→ 再重启 → 终于新建了会话（好了）。**不是次数起作用，是「新建会话」那一步。**

标准动作一次到位：

```
1. 完全退出客户端（任务管理器确认 WorkBuddy.exe 与 workbuddy-editor-sdk-supervisor.exe 都无残留）
2. 重新启动客户端
3. 新建会话（不要点历史会话）
```

---

## 🔍 `--verify`：默认只给两行，排障时才要明细

日常验证不需要脚本——新建会话自己问一句就行。`--verify` 是**排障工具**，用于回答「文件到底写进去没有」：

```
13轨  R1 ✅ 10/10 | R2 ✅ 1/1 | R3 ✅ 4/4 | R4 ✅ 4/4 | R5 ✅ 2/2 | R6 ✅ 2/2 | R7 ✅ 1/1 | R8 ✅ 21/21 | R9 ✅ 1/1 | R10 ✅ 1/1 | R11 ✅ 1/1 | R12 ✅ 1/1 | R13 ✅ 21/21
→ 文件层：所有加载点已全部写入。
→ 下一步: 完全退出客户端（含 supervisor）→ 重开 → 新建会话（可先发 `自检` 秒测生效）。旧会话不会生效。
```

**为什么不用「纯 grep」**：因为要检查的不是一个文件，而是 **6 类加载点 × 多版本目录 × 多账号目录 + R7/R8/R9 加固 + CodeBuddy 四轨**——国内版/国际版两套安装、每个 `welcomemode-*` 的当前版本目录、每个 `user-*-personal` 的 SOUL、CLI 的 `product.json`、`~/.codebuddy` 的规则与 Hooks、JetBrains IDE 插件母版与运行时配置。人眼数不过来，而且「文件存在」不等于「是客户端这次要加载的那一份」（旧版本残留在旁边）。矩阵做的就是这件枚举工作，输出压成一行。

**为什么还需要 A/B 层判定**：这条只在**结果异常**时才有意义。用户说「没生效」时，grep 通过且 13 轨全绿，问题就只可能在两个地方——进程没重启（内存里是旧模板）或点了旧会话（提示词在会话创建时已固化）。这两个都算得出来，就不用来回猜。加 `--verbose` 才显示：

```bash
python batch_patch_prompts.py --verify --verbose
```

```
【生效前提】文件已就位 ≠ 已生效
  ⚠ 检测到客户端进程仍在运行: WorkBuddy
    [A 进程层] ✗ 模板写入 19:27:02，进程启动 18:39:17，文件比进程新 47.8 分钟
               → 该进程内存里没有这次写入，不重启绝对读不到。
    [B 会话层] ✗ 最近新建会话 11-13 18:36:41，早于补丁写入 19:27:02
               → 补丁之后没有开过新会话，当前会话用的是旧提示词。
  --------------------------------------------------------------------------
  结论: 尚未具备生效条件 → 完全退出客户端后重启；新建一个会话
```

| 层     | 判据                            | 数据来源                                            |
|-------|-------------------------------|-------------------------------------------------|
| A 进程层 | 模板 mtime **vs** 客户端进程启动时间     | 文件系统 + 进程表（.NET ticks 换算，规避中文日期格式）              |
| B 会话层 | 模板 mtime **vs** 最近会话的**创建时间** | `<用户目录>/projects/<项目>/<session-id>.jsonl` 的创建时间 |
| C 结论  | A、B 都通过 → 文件层与加载层已无可改进        | 只剩「请求形态」与「模型训练对齐」两个原因                           |

B 层是关键：会话 transcript 文件的**创建时间**就是会话开启时刻（续用旧会话只会追加内容，创建时间不变），所以它能准确回答「补丁写完之后，到底有没有开过新会话」。

---

## 🤝 声明

*本工具仅供本地个人效率提升、安全研究、逆向分析与已授权的技术测试使用。*
