# AI 开发技术雷达

从[技术雷达](./docs/radar/index.html)查看组件和组合的评估状态。要追溯判断，打开对应的研究页、可执行实验和证据。仓库关注 AI 生成的变更能否通过独立、可复现的验证。

| 位置 | 存放什么 | 如何查找 |
| --- | --- | --- |
| `docs/radar/` | 技术雷达与当前评估目录 | [雷达图](./docs/radar/index.html)、[维护规则](./docs/radar/README.md) |
| `docs/research/` | 研究结论与决策 | [研究索引](./docs/research/README.md)。`components/<组件>/` 放单组件报告，`workflows/<组合>/` 放组合方案，`comparisons/` 放横向比较 |
| `docs/ops/` | 本地运行环境、启动与清理记录 | [操作记录](./docs/ops/2026-11-19-local-operations.md) |
| `experiments/` | 复现用的任务、应用、测试和配置 | [实验索引](./experiments/README.md)。目录使用 `eNNN-主题`，一个实验可被多个组件和组合引用 |
| `artifacts/` | 可随仓库保存的复核证据与索引 | [证据索引](./artifacts/README.md)。档案按任务和运行日期查找 |
| `infra/` 与 `skills/` | 共用的试验环境和评估方法 | [项目规则](./AGENTS.md) |

[Git 收录规则](./docs/radar/README.md#git-收录规则)说明什么随仓库提交，什么留在本地。
