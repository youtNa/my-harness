# OpenHands 组件研究与本地 Docker 试用报告

更新时间：2026-11-20

## 官方资料研究

- 官方仓库 README：https://github.com/All-Hands-AI/OpenHands
- 官方文档入口：https://docs.all-hands.dev/
- 许可证：https://github.com/All-Hands-AI/OpenHands/blob/main/LICENSE
- 依赖与 Python 版本：https://github.com/All-Hands-AI/OpenHands/blob/main/pyproject.toml

官方资料将 OpenHands 定位为软件开发 Agent 平台，支持修改代码、运行命令、浏览网页和调用 API，并提供本地 Docker、脚本化无头模式、CLI 与 GitHub Action。官方 README 说明本地实例面向单用户，不提供多租户所需的认证、隔离和可扩展性。本次只验证本地 Docker 和 Agent Loop 启动链路，未把文档能力描述当作实测结果。

## 结论

OpenHands 官方容器可以在个人 Mac 上成功拉取和启动。容器内服务成功监听 3000 端口，启动日志显示 SQLite 迁移、MCP session manager 和 Uvicorn 均已完成初始化。

本次没有调用模型，也没有执行真实代码修改任务。原因是当前环境没有可用的模型 API Key，且本轮目标先验证本地运行、隔离挂载和清理链路。因而本报告不能证明 OpenHands 的代码生成质量，只能证明其本地运行基础设施可行。

## 环境

- 主机：macOS
- Docker：29.2.1
- OpenHands 镜像：`ghcr.io/all-hands-ai/openhands:main`
- 镜像 ID：`sha256:0dcd216f296cace3321e911dfb143d3b13d680aead5b542881dc4c419cc1a676`
- 镜像大小：约 394 MB
- 挂载目录：`experiments/e001-local-agent-quality-loop`
- 使用的权限：仅挂载实验目录，没有挂载 SSH、云凭证或其他主机目录

## 实际执行

### 拉取镜像

```bash
docker pull ghcr.io/all-hands-ai/openhands:main
```

结果：成功。

### 入口探测

```bash
docker run --rm ghcr.io/all-hands-ai/openhands:main --help
```

结果：容器启动脚本把 `--help` 当成了应用命令，返回：

```text
/app/entrypoint.sh: line 41: --help: command not found
```

这说明该镜像不是通过容器参数直接暴露 CLI 帮助，使用时应按官方容器启动方式配置环境变量和端口。

### 启动隔离容器

```bash
docker run -d \
  --name my-harness-openhands \
  -p 3000:3000 \
  -v "$PWD/experiments/e001-local-agent-quality-loop:/workspace" \
  ghcr.io/all-hands-ai/openhands:main
```

容器日志包含：

```text
Application startup complete.
Uvicorn running on http://0.0.0.0:3000
Running OpenHands as root
```

SQLite 数据库迁移和 MCP streamable HTTP session manager 也成功启动。

## 观察结果

### 已验证

- 官方镜像可下载
- 容器可启动
- 应用服务可在容器内监听 3000 端口
- 实验目录可以作为独立工作区挂载
- 启动过程会自动执行数据库迁移
- 没有要求 AWS 账户

### 尚未验证

- 模型调用
- Issue 到代码修改
- 测试执行和失败恢复
- GitHub 集成
- Reviewer 上下文隔离
- 成本和长任务稳定性

## 失败和边界

1. 直接传入 `--help` 不能获得应用帮助，因为镜像入口脚本不把参数转发给 CLI。
2. 宿主机对 Docker socket 的访问需要 Docker Desktop 正在运行，并且在受限执行环境中可能需要额外权限。
3. 没有模型 API Key 时不能验证真实 Agent 行为。
4. 本地 HTTP 端口从受限命令环境访问时不稳定，但容器内部日志证明服务已经监听成功。

## 清理

```bash
docker rm -f my-harness-openhands
```

本次没有创建持久化 Docker volume，也没有写入主机凭证目录。镜像是否保留由后续实验决定。如需完全清理：

```bash
docker image rm ghcr.io/all-hands-ai/openhands:main
```

## 下一步

使用个人模型 API Key 或 OpenHands 个人方案，继续在同一个 disposable workspace 执行一个无敏感数据的最小任务。任务必须有一个公开测试和一个独立隐藏测试，并记录完整 diff、测试输出和 Agent 自评之间的差异。

## 2026-11-19 主流程复跑记录

### 任务

在 `experiments/e001-local-agent-quality-loop/task-repo` 中修复 `slugify`。基线为 1 个失败测试、1 个通过测试，目标是将连续空白转换为一个连字符并移除首尾连字符。

### 已执行

- 已配置临时 Anthropic 模型环境变量，未读取或写入密钥。
- 已通过 OpenHands API 创建会话并启动 Agent Loop。
- 默认 Docker Runtime 在创建二级运行时容器时失败，因为主容器没有 Docker Socket。
- 尝试切换到 `RUNTIME=local`，发现镜像缺少 `tmux` 和 Playwright 浏览器依赖。
- 已创建 `infra/openhands-local-runtime.Dockerfile`，补充 `tmux` 和 Playwright 依赖。

### 复跑结果

- 已完成 OpenHands 服务启动。
- 已完成 模型配置、会话创建和 Agent Loop 启动。
- 已完成 Docker Socket 临时挂载和运行时镜像构建阶段启动。
- 未完成 二级 runtime 镜像构建后没有进入代码执行事件，未产生可审查 diff。
- 未完成 最终测试和隐藏回归测试。

### 当前结论

本次证明了 OpenHands 的服务、模型配置、会话和 Agent Loop 可以启动，但没有证明代码修改效果。主流程仍被二级 runtime 镜像构建阶段阻塞，不能把这次运行计为任务成功。

### 需要的下一步

优先使用 OpenHands 官方推荐的运行方式补齐二级沙箱，或确认允许挂载 Docker Socket。Docker Socket 会赋予容器较高的 Docker 守护进程控制权限，当前自动审批拒绝了该操作，因此没有绕过这一安全边界。

本轮已获得临时挂载授权并完成清理。阻塞点从“权限不足”变为“二级 runtime 镜像构建未完成”。

## 决策影响

OpenHands 可以作为个人可运行的实现 Agent 和沙箱执行层。它不能单独作为交付质量保证，因此后续必须与独立 Review、隐藏测试和证据报告结合。


## 2026-11-20 DeepSeek 真实案例

### 案例

修复 `slugify("Hello World")`。独立基线为 1 个失败测试和 1 个通过测试。成功条件是完成空格转连字符、去除首尾连字符，并通过公开和独立检查。

### 实际操作

通过 Computer Use 打开本地 OpenHands Web UI，选择 `deepseek` 提供商和 `deepseek-chat`，输入本地 API Key 并保存，然后创建新会话。界面成功显示会话页面和工作区入口，但一直显示 `Starting runtime...`，没有出现任务输入框。

容器日志确认模型配置已解析为 `deepseek/deepseek-chat`，本地 action execution server 进程被启动，但 runtime 健康端口连接被拒绝。任务文本没有发送给模型，没有产生 diff，也没有执行测试。

这是一条真实的功能阻塞证据。它说明当前本地 process runtime 的启动反馈和恢复路径不足，不能把会话创建或模型配置成功当作代码任务成功。

证据目录：`artifacts/openhands-e002-mountaineering-20261123/`。


## DeepSeek 配置复核（2026-11-23）

根据 DeepSeek 官方文档，当前 OpenAI 兼容配置使用 `https://api.deepseek.com`，当前模型使用 `deepseek-flash` 或 `deepseek-v4-pro`。此前试验使用的 `deepseek-chat` 已属于退役旧名称。

使用本地 `api-key.md` 中的 Key 直接调用 `https://api.deepseek.com/chat/completions`，模型设为 `deepseek-flash`，返回 `OK`。这证明 Key、官方 base URL 和当前模型可用。后续 OpenHands 重跑不再使用 `deepseek-chat`。


## 阻塞可解决性评估

阻塞本身作为工具评价维度记录。

| 问题 | 自主处理 | 判断 |
|---|---|---|
| `deepseek-chat` 已退役 | 查阅 DeepSeek 官方更新日志，切换到 `deepseek-flash` 并直接 API 验证 | 可解决，成本低 |
| 本地 runtime 健康端口拒绝 | 检查 action execution server、tmux、Playwright、插件和回环地址，尝试 process/local runtime | 已定位方向，但本次未修复 |
| Docker Socket 安全边界 | 没有为了完成任务绕过高权限边界，改走本地 runtime | 可判断，不能牺牲隔离 |
| 页面长期显示 `Starting runtime...` | 通过外部容器日志补充诊断 | 产品反馈弱，恢复路径不闭环 |

研究结论不能只写“阻塞”。本次结果是：模型配置问题容易解决，runtime 问题可诊断但恢复成本高，OpenHands 对失败原因和恢复动作的用户反馈不足。


## 修复后端到端重跑（2026-11-23）

移除非必要 VS Code 和浏览器初始化后，本地 process runtime 成功完成 `ActionExecutor initialized`。使用 DeepSeek 官方当前配置 `deepseek/deepseek-flash` 和 `https://api.deepseek.com`，通过 OpenHands 会话发送同一 `slugify` 修复任务。

Agent 读取代码和测试，运行基线，修改 `slugify.py`，中途多次出现缺少 `security_risk` 参数的工具调用错误，但没有停死，继续运行并恢复。最终 diff 修复了错误的正则表达式，并增加首尾连字符清理。独立运行结果为 `2 passed in 0.01s`。

这次重跑把结论从“任务执行阻塞”更新为“修复后案例通过”。阻塞可解决性判断为：模型配置问题容易解决，runtime 插件问题可通过最小化 process runtime 配置解决，工具参数错误可由 Agent 自行恢复，但 OpenHands 仍需要独立 Review 和隐藏测试才能进入质量闭环。
