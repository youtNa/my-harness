# OpenHands 视觉优先研究报告

更新时间：2026-11-24

## 一、项目摘要

OpenHands 是面向软件开发任务的 Agent 工作台。官方架构将前端、后端、EventStream、LLM Provider 和 Runtime 连接成一条执行链。Runtime 可以选择 Docker、Local 或 Remote，并通过 Action Execution Server 执行命令、文件操作和插件动作。

本报告重新按“真实操作证据优先”的方式整理 OpenHands 研究。之前的研究结果只作为线索，当前结论重新对照官方资料、原始事件文件、容器日志、最终 diff、独立测试和 API smoke。报告保留原有的项目摘要、POC 测试项、验证计划与结果、问题与解决、综合评分、结论和证据目录结构。

## 二、证据优先级和采集结果

1. **真实操作视频**：未采集。当前执行环境没有可用显示会话，`screencapture` 返回 `could not create image from display`。没有把静态截图拼成视频。
2. **OpenHands UI 原始截图**：未采集。已有 PNG 是被测登山路线应用的真实浏览器截图，不能当作 OpenHands UI 截图。
3. **真实被测应用截图**：已保留 4 张，证明 Agent 产出的前后端结果在浏览器中可见。
4. **可执行终端/API 证据**：已保留真实 OpenHands 事件、容器日志、最终 diff、独立测试和 API smoke。
5. **概念图和文本**：用于解释架构、观察顺序和未采集项，不替代真实操作证据。

证据台账位于 [`artifacts/openhands-visual-20261124/evidence-ledger.json`](../../../../artifacts/openhands-visual-20261124/evidence-ledger.json)。终端证据位于 [`terminal-evidence.txt`](../../../../artifacts/openhands-visual-20261124/terminal-evidence.txt)。

## 三、POC 测试项

| 编号 | 要验证的功能 | 实际证据 | 结果 |
|---|---|---|---|
| P1 | 代码读取、修改和生成 diff | OpenHands 原始事件、最终 diff | 通过 |
| P2 | 命令执行和测试 | 事件、独立 pytest 输出 | 通过 |
| P3 | 多文件前后端任务 | workspace 结果、5 个契约测试、API smoke、真实任务应用截图 | 通过 |
| P4 | API 响应解析 | 旧案例原始记录 | 未完成 |
| P5 | 浏览器操作 | 被测任务应用真实截图，OpenHands UI 截图未采集 | 部分验证 |
| P6 | 失败恢复 | 首次失败与恢复后的事件/测试 | 部分通过 |

## 四、验证计划、操作和结果

### 4.1 研究流程

```text
官方资料与版本
      ↓
隔离 workspace 与基线
      ↓
OpenHands 输入任务
      ↓
Agent / Runtime / EventStream
      ↓
原始事件与容器日志
      ↓
独立测试、API smoke、浏览器观察
      ↓
证据台账与结论
```

上图是概念流程图。它不代表某一张真实操作截图。

### 4.2 代码任务和独立测试

Agent 在 `slugify` 任务中读取代码，修改实现并运行测试。原始过程文件保留在 [`openhands-fixed-events.json`](../../../../artifacts/openhands-deepseek-20261120/openhands-fixed-events.json)，最终修改在 [`final-diff.patch`](../../../../artifacts/openhands-deepseek-20261120/final-diff.patch)，独立结果在 [`final-tests.txt`](../../../../artifacts/openhands-deepseek-20261120/final-tests.txt)。独立测试结果为 `2 passed in 0.01s`。

这组证据证明任务结果和检查结果，不能证明用户在 OpenHands UI 中看到的每个状态，因为本轮没有保存 OpenHands UI 截图或视频。

### 4.3 全栈登山路线任务

Agent 完成路线 CRUD、攀登记录 CRUD、筛选、分页、前端 fetch 和表单交互。独立 API smoke 在 [`integration-smoke.txt`](../../../../artifacts/openhands-e002-mountaineering-20261123/api/integration-smoke.txt)，契约测试在 [`recovery-test-run.txt`](../../../../artifacts/openhands-e002-mountaineering-20261123/tests/recovery-test-run.txt)。

以下 4 张图片是真实浏览器对被测任务应用的截图。它们是任务结果的视觉证据，不是 OpenHands 操作过程截图。

- [初始页面截图](../../../../artifacts/openhands-visual-20261124/screenshots/e002-frontend-initial.png)
- [新增路线截图](../../../../artifacts/openhands-visual-20261124/screenshots/e002-frontend-create.png)
- [编辑路线截图](../../../../artifacts/openhands-visual-20261124/screenshots/e002-frontend-edit.png)
- [新增攀登记录截图](../../../../artifacts/openhands-visual-20261124/screenshots/e002-frontend-climb.png)

### 4.4 可执行终端证据

[`terminal-evidence.txt`](../../../../artifacts/openhands-visual-20261124/terminal-evidence.txt) 由真实原始文件读取生成，包含 Agent 状态、原始证据 SHA-256、独立测试和 API smoke。读者可以重新运行台账中的 `sha256sum` 和 `json.tool` 命令复核来源。

## 五、遇到的问题和解决过程

| 问题 | 恢复动作 | 结果 | 用户可见反馈 |
|---|---|---|---|
| 旧 DeepSeek 模型名不可用 | 改用官方当前 endpoint 和模型并做直接 provider check | 可继续运行 | 旧配置的错误反馈不够明确 |
| process runtime 健康检查失败 | 关闭非必要浏览器和 VS Code 初始化，保留 shell 与文件操作 | `ActionExecutor initialized` | 初次 UI 长时间停在 `Starting runtime...` |
| 工具调用缺少 `security_risk` | Agent 继续运行并改用明确 bash 路径 | 代码和全栈任务完成 | 错误参数需要额外恢复 |
| API 案例重复停在编辑工具错误 | 保留失败记录并运行后续独立检查 | P4 未完成 | 失败原因可从原始事件追溯 |
| 本轮屏幕无显示会话 | 尝试 `screencapture`，记录系统返回 | 视频和 OpenHands UI 截图未采集 | 报告明确标注未采集 |

## 六、综合评分

| 维度 | 分数 | 依据 |
|---|---:|---|
| 核心任务完成 | 4/5 | 代码、测试、文件和全栈任务完成，API 案例未完成 |
| 阻塞可解决性 | 4/5 | runtime 和 provider 配置可以通过最小改动恢复 |
| 工具稳定性 | 3/5 | 结构化工具参数错误增加恢复成本 |
| 证据可追溯性 | 4/5 | 原始事件、日志、diff、测试和台账齐全，缺 OpenHands UI 原始图像 |
| 视觉表达完整度 | 2/5 | 有真实任务结果截图，没有真实 OpenHands UI 截图和视频 |
| 质量保证能力 | 2/5 | 仍需要独立 Review、隐藏回归和重复运行 |

综合评分：**3.2 / 5**。这是本轮试用判断，不是官方 benchmark 分数。

## 七、结论

OpenHands 已经证明可以作为小型代码任务和多文件全栈任务的实现 Agent。它可以读取代码、修改文件、执行命令、运行测试，并在 runtime 配置修复后从工具错误中恢复。

它没有证明自己能够单独承担质量门禁。API 案例未完成，浏览器能力只通过被测任务应用结果部分观察，OpenHands UI 的真实过程截图和视频在本轮没有采集。后续报告必须把这些缺口显示为未验证，不能用重建证据图补齐。

适合定位：实现 Agent、workspace 执行层和可追溯事件来源。

进入交付质量闭环前仍需：独立 Review、隐藏回归测试、重复运行、真实 OpenHands UI 截图和一段从输入到结果的操作录像。

## 八、证据目录和复现

- [视觉证据台账](../../../../artifacts/openhands-visual-20261124/evidence-ledger.json)
- [终端证据](../../../../artifacts/openhands-visual-20261124/terminal-evidence.txt)
- [视觉证据包说明](../../../../artifacts/openhands-visual-20261124/README.md)
- [OpenHands 原始事件](../../../../artifacts/openhands-deepseek-20261120/openhands-fixed-events.json)
- [OpenHands 容器日志](../../../../artifacts/openhands-deepseek-20261120/openhands-container.log)
- [最终 diff](../../../../artifacts/openhands-deepseek-20261120/final-diff.patch)
- [独立测试](../../../../artifacts/openhands-deepseek-20261120/final-tests.txt)
- [全栈 API smoke](../../../../artifacts/openhands-e002-mountaineering-20261123/api/integration-smoke.txt)

复核命令：

```bash
python3 -m json.tool artifacts/openhands-visual-20261124/evidence-ledger.json
sha256sum artifacts/openhands-deepseek-20261120/openhands-fixed-events.json \
  artifacts/openhands-deepseek-20261120/openhands-container.log \
  artifacts/openhands-deepseek-20261120/final-diff.patch \
  artifacts/openhands-deepseek-20261120/final-tests.txt
```

清理沿用原试验记录，删除临时容器、临时 provider 配置和 disposable workspace。报告没有新增凭证或主机目录挂载。

## 官方来源

- [OpenHands 官方仓库与 Agent Canvas 架构](https://github.com/OpenHands/OpenHands)
- [OpenHands 后端架构](https://github.com/OpenHands/docs/blob/main/openhands/usage/architecture/backend.mdx)
- [OpenHands Runtime 架构](https://github.com/OpenHands/docs/blob/main/openhands/usage/architecture/runtime.mdx)
