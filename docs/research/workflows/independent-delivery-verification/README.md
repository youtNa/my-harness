# 编码 Agent 与独立交付验证

**状态 · 评估。** E002 验证过 OpenHands 的实现能力，E003 验证过 Playwright 的浏览器与 API 检查。两者尚未在同一个任务、同一次实验中接通。候选代码可以来自单 Agent 或 Agent Team。

| 阶段 | 输入 | 交给下一阶段的产物 |
| --- | --- | --- |
| 定义验收 | Issue、原始构建和固定数据 | 验收条件、可执行测试、基线结果 |
| 实现 | Issue 和允许访问的隔离任务仓库 | 候选构建、diff、执行记录 |
| 独立验证 | 候选构建和冻结的测试集合 | UI、API 或隐藏检查结果，附运行证据与失败原因 |
| 合并判断 | 验证证据与独立 Review | 已验证范围、阻塞项、需人工判断事项 |

首个组合试验复用 [E001 的独立验证设计](../../../../experiments/e001-local-agent-quality-loop/README.md)，从同一个基础版本比较固定用例在变更前后的结果。需确认测试、数据和证据由验证侧控制，并在一个已知缺陷场景中得到预期失败。可用证据仍来自各自实验。[OpenHands 报告](../../components/openhands/report.html) · [Playwright 报告](../../components/playwright/report.html) · [质量 Harness 主报告](../../ai-delivery-quality-harness.md)
