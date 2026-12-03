# Multica E001 证据

日期为 2026-12-01。任务来自 `my-harness` 的 E001，种子代码固定在 `ed4f775`。本机忽略目录 `artifacts/private/multica-20261201/` 保存安装日志、固定版本源码、独立任务副本和原始运行记录。

- [公开测试基线](./baseline.txt)由独立执行的 `python3 -m pytest -q` 产生，结果为 1 失败、1 通过。
- [独立边界检查](./independent-check.py)由验收方保存，运行参数为工作树根目录。检查重复空白、制表符、换行、不换行空格、已有连字符和空输入。
- [研究报告](../../docs/research/components/multica/report.html)记录结果、来源和待验证项。

- [服务与镜像摘要](./service.txt)记录 Docker 服务、HTTP 就绪检查和固定镜像。
- [任务输入](./02-issue-input.png)、[本机执行进度](./04-local-run-progress.png)、[完成页面](./05-issue-done.png)和[手机视口验收](./06-mobile-result.png)均来自真实的 Multica Web 界面。
- [Codex 补丁](./host-agent.patch)、[修复后公开测试](./host-public-tests.txt)和[修复后独立边界测试](./host-independent.txt)对应 HARN-1 的同一个交付。
- [证据台账](./ledger.json)记录选样的 SHA-256、截图时间与来源。手机视口由 Playwright 模拟。
