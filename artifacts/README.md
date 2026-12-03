# 研究产物

这里索引可复核的实验产物。Git 收录证据摘要、台账与经复核的选样，完整的原始运行留在本机或受控存储。[Git 收录规则](../docs/radar/README.md#git-收录规则)

## 当前产物

- [Multica E001 本机任务证据](./multica-e001-20261201/README.md)
- [OpenHands 全栈登山路线 POC](./openhands-e002-mountaineering-20261123/README.md)
- [OpenHands DeepSeek 小型任务与恢复证据](./openhands-deepseek-20261120/README.md)
- [Playwright E003 归档选样](./playwright-e003-20261130/README.md)包含原始截图、短视频及校验值。[E003 证据台账](../experiments/e003-playwright-crud/artifacts/evidence-index.json)按用例和批次查找本地完整运行。

目录约定如下。

- 每个试验使用独立目录和日期标识。
- `README.md` 说明任务、环境、结果、证据和清理方式。
- 截图、事件、测试、diff、API smoke 分目录保存。
- 原始证据不替代最终 HTML 报告，HTML 报告链接到这里的可复核文件。
- OpenHands 原包中的事件流、容器日志、配置探针和汇总终端输出保留在原路径，已通过 Git 忽略规则排除。
