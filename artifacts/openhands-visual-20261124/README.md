# OpenHands 视觉证据补充包

日期：2026-11-24

这份补充包为 OpenHands 试验报告提供证据台账和可执行终端证据。它没有把重建 SVG 当作截图，也没有把被测任务应用的浏览器截图当作 OpenHands UI 截图。

## 证据分层

- `terminal-evidence.txt` 是从真实事件文件、容器日志、最终 diff、独立测试和 API smoke 文件读取后的终端输出，本地保留。
- `video/README.md` 记录本轮真实视频未采集的原因。
- `evidence-ledger.json` 记录每个文件的来源、运行编号、证据类型和 SHA-256。
- `../openhands-e002-mountaineering-20261123/frontend/*.png` 是真实浏览器对被测登山路线应用的截图。它们只能证明任务结果在前端可见，不能证明 OpenHands 的操作过程。
- `../openhands-deepseek-20261120/openhands-fixed-events.json` 和 `openhands-container.log` 是 OpenHands 运行产生的原始过程证据。

## 视频状态

当前环境没有可用显示会话，屏幕采集返回 `could not create image from display`。因此没有生成视频，也没有把静态截图拼成视频。报告将视频和 OpenHands UI 原始截图列为未采集，不把它们写成已验证能力。

## 复核

```bash
python3 -m json.tool artifacts/openhands-visual-20261124/evidence-ledger.json
sha256sum artifacts/openhands-deepseek-20261120/openhands-fixed-events.json \
  artifacts/openhands-deepseek-20261120/openhands-container.log \
  artifacts/openhands-deepseek-20261120/final-diff.patch \
  artifacts/openhands-deepseek-20261120/final-tests.txt
```
