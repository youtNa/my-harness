# Decision Log

## 2026-11-19

### Decision

Use a local-first experiment path for personal validation. Exclude Amazon Bedrock AgentCore from the first trial because it requires AWS account credentials and cloud resources.

### Evidence

- OpenHands can run locally with Docker Sandbox.
- SWE-agent supports local installation with Docker as its default backend.
- Qodo's open-source PR-Agent can run through GitHub Actions or self-hosted workflows.
- AgentCore is better suited to enterprise runtime evaluation.

### Product implication

The first product experiment should test the quality-control loop rather than the cloud runtime:

```text
Issue → implementation agent → independent review → sandbox checks → evidence report
```

### Next experiment

Run the same three tasks through OpenHands and Qodo PR-Agent, using hidden regression tests and an evidence-based scorecard.


## 2026-11-20

### Decision

纳入 OpenHands 的研究结论，但暂不把它作为质量门禁或独立验证器。

### Evidence

- 官方 Docker 镜像和服务启动已验证。
- 会话创建和 Agent Loop 启动已验证。
- 二级 runtime 构建后未进入代码执行，未产生 diff，公开测试和隐藏测试均未完成。

### Product implication

OpenHands 可以承担实现 Agent 和沙箱执行层，交付判断必须由独立测试、Review 和可追溯证据完成。

## 2026-11-23

### Decision

更新 OpenHands 研究判断为“修复后可以完成小型代码任务，但不能单独作为质量门禁”。

### Evidence

- 通过最小化 process runtime 配置，ActionExecutor 成功初始化。
- DeepSeek 官方当前配置 `deepseek-flash` 和 `https://api.deepseek.com` 直接调用成功。
- OpenHands 完成 `slugify` 修复，独立测试结果为 2 passed。
- Agent 中途遇到多次缺少 `security_risk` 的工具调用错误，但自行恢复并完成任务。

### Product implication

OpenHands 的阻塞具有可修复性，但默认 runtime 插件和错误反馈增加了调试成本。后续必须加入隐藏回归测试、独立 Review 和重复运行，验证其稳定交付能力。

### 全栈 POC 补充

- 登山路线与攀登记录案例完成路线 CRUD、攀登记录 CRUD、分页、筛选、前端 fetch 联调和独立 API smoke。
- Agent 首次工具调用格式错误，恢复后完成 backend 和 frontend 实现。
- 复杂案例证明 OpenHands 可以处理多文件前后端任务，但工具事件记录在恢复后不稳定，仍需更强的执行审计。


## 2026-11-24

### Decision

升级 Research 证据规则，OpenHands 报告改用真实操作证据优先的结构。

### Evidence

- 真实 OpenHands 事件、容器日志、最终 diff、独立测试和 API smoke 已纳入证据台账。
- 现有 4 张 PNG 是被测任务应用的真实浏览器截图，不是 OpenHands UI 截图。
- 当前执行环境没有可用显示会话，`screencapture` 无法创建 display image，因此没有生成视频，也没有把静态图拼成视频。

### Product implication

后续研究优先采集真实操作视频，其次采集 OpenHands UI 在任务输入、进度、阻塞/恢复和最终状态的原始截图。概念图和文本只用于解释和审计，不能补齐未采集的过程证据。

## 2026-11-30

在 E003 中采用 Playwright 作为浏览器验证执行器。固定用例检查页面和 API，截图、视频与 Trace 随运行归档。修正定位器和分页前置步骤后，两次运行均通过 5 条用例。真实客户会话到回归用例的转换、历史产品缺陷的修复前后对照仍待验证。[Playwright 调研与 E003 实测](./components/playwright/report.html)

研究仓库采用按能力与使用建议浏览的[技术雷达](../radar/index.html)。组件、组合各自记录证据，实验保持独立 E 编号，便于多个条目引用同一运行结果。报告、代码、索引和经复核的代表性证据纳入版本管理。原始运行按本地证据保留。[维护与 Git 规则](../radar/README.md)

## 2026-12-01

将 Multica 纳入协作与编排的「评估」。本机 Docker 服务、网页和项目隔离目录已可用。HARN-1 通过本机 ChatGPT Codex 实现、独立测试与 CLI 回填完成。隔离 runner 的 ChatGPT 授权过期，原生自动派发与回传仍待验证。[Multica 自托管与 E001 试用](./components/multica/report.html)
