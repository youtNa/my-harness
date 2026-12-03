# Multica 本机试验

日期为 2026-12-01。采用 Multica `v0.13.0`，提交为 `35b54a3742bb51bdf5ffa688655367ec98044862`。本机 Apple Silicon，Docker Engine `29.2.1`，Compose `v5.0.2`。官方源码、`.env` 和原始日志放在被 Git 忽略的 `artifacts/private/multica-20261201/`。Web 与 API 分别绑定 `127.0.0.1:3000` 和 `127.0.0.1:8080`。

## 部署和检查

在仓库根目录执行：

```sh
trial="$PWD/artifacts/private/multica-20261201"
mkdir -p "$trial"
git -c credential.helper= clone --depth 1 --branch v0.13.0 \
  https://github.com/multica-ai/multica.git "$trial/upstream"
cd "$trial/upstream"
umask 077
COMPOSE_PROJECT_NAME=my-harness-multica make selfhost \
  MULTICA_IMAGE_TAG=v0.13.0 DO_NOT_TRACK=1
# macOS sed。持久化设置，后续 docker compose up 直接读取。
sed -i '' -e 's/^MULTICA_IMAGE_TAG=.*/MULTICA_IMAGE_TAG=v0.13.0/' \
  -e 's/^DO_NOT_TRACK=.*/DO_NOT_TRACK=1/' .env
docker compose -p my-harness-multica -f docker-compose.selfhost.yml up -d --wait
docker compose -p my-harness-multica -f docker-compose.selfhost.yml ps
curl -fsS http://localhost:8080/readyz
curl -fsSL -o /dev/null -w '%{http_code}\n' http://localhost:3000
```

本轮先用 `make selfhost` 生成随机 `.env`，发现从环境传入的镜像标签被 Makefile 包含的 `.env` 覆盖，首次拉取使用 `latest`。随后写入固定版本和 `DO_NOT_TRACK=1`，改用 Compose 启动。Docker socket 与 GitHub 网络在初始沙箱受限，经批准的部署命令可以访问。

## 登录和任务复现

网页使用本地试验账号 `harness-trial@example.invalid`，工作区为 `Harness Lab`。登录页提交邮箱后，本地验证码可在该实例的 backend 日志查询。此实例没有 SMTP。

```sh
docker compose -p my-harness-multica -f docker-compose.selfhost.yml logs --since 5m backend   | rg 'Verification code for harness-trial@example.invalid'
```

运行记录保存在 `artifacts/private/multica-20261201/`。`runtime-build/Dockerfile` 构建当前保留的 Linux ARM64 runner，包含 Multica CLI 0.13.0、OpenCode 1.19.6 和 Python 3.12.16。官方 Multica CLI 发行包通过随发行版发布的 SHA-256 校验。容器运行在非 root 用户下，移除了 Linux capabilities，仅挂载 E001 副本与专用状态卷以及一份只读 OpenCode 配置。

```sh
runner=my-harness-multica-runner
docker exec "$runner" multica daemon status
docker exec "$runner" multica runtime list --output json
docker exec "$runner" multica project resource list 7ba2dc9a-4c66-4c19-9c42-49b66fce24c1 --output json
docker exec "$runner" multica issue get HARN-1 --output json
docker exec "$runner" multica issue runs HARN-1 --output json
```

`local_directory` 资源由 `multica project resource add` 绑定到在线 daemon 的 `/workspace/my-harness`，选择 `--execution-mode worktree`。源任务来自 `git archive ed4f775 experiments/e001-local-agent-quality-loop/task-repo`，实验副本无 Git 远程。

HARN-1 采用本机已登录的 Codex。CLI 从 Issue 读取输入并把验收回填到网页。Codex 只在第二个 Git 副本工作，权限探针事先确认该副本可读且副本外的探针文件不可读。以下命令在试验目录执行，实际用的输入与输出文件位于私有 `evidence/` 目录。

```sh
trial="$PWD"
cd "$trial/host-bridge"
codex -a never -c 'default_permissions="multica_trial"'   -c 'permissions.multica_trial.extends=":workspace"'   -c 'permissions.multica_trial.filesystem={":root"="deny",":minimal"="read",":tmpdir"="deny",":slash_tmp"="deny"}'   -c 'permissions.multica_trial.network.enabled=false'   -c 'shell_environment_policy.inherit="none"' -c 'web_search="disabled"'   exec --ignore-user-config --ephemeral -m gpt-6.2-sol   --output-last-message "$trial/evidence/host-agent-result.txt" -   < "$trial/evidence/host-task-input.txt"
git diff --check
python3 "$trial/evidence/independent-check.py" .
(cd experiments/e001-local-agent-quality-loop/task-repo && python3 -m pytest -q)
```

独立验收通过后，用 `multica issue comment add HARN-1 --content-stdin` 保存补丁和结果，以 `multica issue status HARN-1 done --no-start` 关闭。隔离 runner 的设备登录请求在 15 分钟内未完成。其 Docker 原生 Codex 运行记录为空，独立的官方 Linux Codex 发行包下载已停止，部分下载和临时浏览器登录态已清理。

## 飞书消息渠道

为本机实例在私有 `.env` 中配置 `MULTICA_LARK_SECRET_KEY`，并用 `docker compose -p my-harness-multica -f docker-compose.selfhost.yml up -d --no-deps backend` 重新创建 API 容器。`/readyz` 确认数据库与迁移正常。该密钥用于解密已绑定的飞书 Bot 凭据，需要随部署保存。

在 Harness Lab 创建私有智能体 `my-harness 飞书`，使用现有隔离 Docker runner 的 OpenCode 和本机 Ollama `deepseek-r1:8b`。通过智能体的消息渠道生成二维码，飞书用户扫码授权后安装状态变为 `active`。首条私聊消息已进入 Multica 并创建会话。服务通过飞书长连接接收消息，本次部署继续使用本机回环地址。

首次问候的运行持续 456 秒后取消。网页时间线显示 OpenCode 反复压缩并总结上下文。该版本的飞书出站处理等待聊天完成事件，模型的中间步骤没有成为手机端回复。当时 Ollama 实际上下文为 4096 tokens，OpenCode 配置为 32768 tokens。

使用同一份模型权重创建 Ollama 别名 `my-harness-feishu:8b`，将实际上下文和 OpenCode 模型配置统一为 8192 tokens。只在该智能体的 OpenCode 配置停用自动上下文压缩，并设置简短问候提示与 1024 tokens 的单次输出上限。独立 runner 用 `hi` 复测耗时 23 秒，运行一步并返回 `Hi there!`。Ollama 运行时实测上下文为 8192。应用配置后，同一智能体在新的 Multica 网页会话返回了完整问候，页面显示用时 39 秒。飞书绑定仍为 `active`，修复后手机端往返尚未重测。复现输入为私有目录下的 `Feishu.Modelfile` 与 `feishu-agent-env-v2.json`，两者都不含凭据。

[飞书 Bot 官方文档](https://multica.ai/docs/zh/lark-bot-integration)

## 隔离与回退

runner 容器的宿主机代码挂载只包含 E001 Git 副本。Multica Web、API 和数据库由 `my-harness-multica` Compose 项目管理。服务端数据保存在该项目命名卷。保留安装以供本机检查，停用时从上游检出目录运行：

```sh
docker stop my-harness-multica-runner
docker compose -p my-harness-multica -f docker-compose.selfhost.yml down
```

重新启动时先启动 Compose，再运行 `docker start my-harness-multica-runner`。彻底移除时，可在备份试验产物后删除该 runner 和专用卷，并用 Compose 的 `down -v` 删除此项目的数据库和上传卷。原始记录位于私有试验目录。

[证据台账](../../artifacts/multica-e001-20261201/README.md) · [研究报告](../research/components/multica/report.html)
