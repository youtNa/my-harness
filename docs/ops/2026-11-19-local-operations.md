# 本机操作记录

日期：2026-11-19

## Git

- 初始化仓库：`git init -b main`
- 添加远端：`git@github.com:youtNa/my-harness.git`
- 初始推送：commit `719c1e9`
- OpenHands 试用报告：commit `ed4caab`

## Docker

- 启动 Docker Desktop
- 拉取镜像：`ghcr.io/all-hands-ai/openhands:main`
- 镜像摘要：`sha256:0dcd216f296cace3321e911dfb143d3b13d680aead5b542881dc4c419cc1a676`
- 创建临时容器：`my-harness-openhands`
- 仅挂载：`experiments/e001-local-agent-quality-loop`
- 已清理临时容器：`docker rm -f my-harness-openhands`
- 未创建持久化 Volume，未挂载 SSH、云凭证或其他主机目录

## 可回退

- 删除未提交文件：使用 Git 状态确认后逐项移除
- 回退项目内容：`git reset --hard 719c1e9`
- 删除 Docker 镜像：`docker image rm ghcr.io/all-hands-ai/openhands:main`
- 删除本地仓库元数据：删除项目下 `.git` 目录前需确认远端已有推送

## 2026-11-20 DeepSeek 真实试验

- 使用本地 `api-key.md` 作为 DeepSeek 配置来源，密钥只写入 `/tmp/openhands-deepseek.env`，未写入报告或 Git。
- 运行时镜像：`my-harness-openhands-local:trial`。
- 通过 OpenHands Web UI 配置 `deepseek` / `deepseek-chat` 并创建会话。
- 本地 process runtime 启动 action execution server，但健康端口连接被拒绝，任务输入框未出现。
- 证据目录：`artifacts/openhands-deepseek-20261120/`。
- 已清理实验容器 `openhands-research-20261120` 和 `/tmp/openhands-*` 临时文件。

## 2026-11-23 修复后重跑

- DeepSeek 当前配置：`https://api.deepseek.com`、`deepseek-flash`。
- 构建实验镜像：`my-harness-openhands-process:trial`。
- 为 process runtime 关闭浏览器初始化并移除 VS Code 插件，保留 shell、文件编辑和测试能力。
- OpenHands runtime 完成 `ActionExecutor initialized`。
- Agent 完成 `slugify.py` 修复，独立测试结果：`2 passed in 0.01s`。
- Agent 中途出现缺少 `security_risk` 参数的工具调用错误，但自行恢复。
- 已清理容器 `openhands-research-fixed` 和临时 Key 配置。


## 2026-11-24 视觉证据复核

- 新增证据包：`artifacts/openhands-visual-20261124/`。
- 台账记录原始事件、容器日志、最终 diff、独立测试、API smoke 和 4 张被测任务应用浏览器截图的 SHA-256。
- 尝试使用 `screencapture -x` 采集屏幕，系统返回 `could not create image from display`。
- 没有生成视频，也没有把静态截图序列拼接成视频。
- OpenHands UI 过程截图和视频在本轮保持未采集，报告按未验证处理。

## 2026-11-30 Playwright E003

- 在 `experiments/e003-playwright-crud/` 中运行 `E003_RUN_ID=run-20261130-01 python3 -m pytest -q playwright/test_crud.py`，补注释后使用 `run-20261130-commented` 重跑。
- 使用 Python 3.10.10、Playwright 1.60.0、pytest 9.0.3 和 Chromium 148.0.7778.96。原试验在本机执行。
- Fixture 在测试结束时关闭浏览器上下文，并终止本地应用进程。手动演示进程用 `Ctrl+C` 停止。
- 浏览器运行证据保存在本地忽略的 `artifacts/runs/` 下。复跑使用新 Run ID。原始证据可经 [E003 证据台账](../../experiments/e003-playwright-crud/artifacts/evidence-index.json) 查找。
