"use strict";

// Links are relative to docs/radar/index.html. Decisions apply to the stated scope.
const radarCatalog = [
  {
    id: "multica", title: "Multica", type: "component", area: "orchestration", ring: "assess",
    scope: "自托管任务看板、运行记录与交付入口。",
    evidence: "Docker Web、daemon 和隔离项目目录已接入。HARN-1 经本机 ChatGPT Codex 执行与独立测试后回填并关闭。",
    next: "完成隔离 runner 的 ChatGPT 授权，在原生 Run 中验证派发与自动回传，再验证飞书实收。",
    report: "../research/components/multica/report.html"
  },
  {
    id: "openhands", title: "OpenHands", type: "component", area: "execution", ring: "trial",
    scope: "小型编码任务的实现 Agent。",
    evidence: "slugify 和 E002 全栈任务通过独立检查。曾发生工具调用格式错误，恢复后执行完成。",
    next: "测量重复运行一致性，以及候选构建能否交给隔离验证。",
    report: "../research/components/openhands/report.html"
  },
  {
    id: "playwright", title: "Playwright", type: "component", area: "verification", ring: "adopt",
    scope: "已用于 E003 的本地 Chromium E2E、页面断言与证据采集。",
    evidence: "修正用例后两次各通过五条，新增和删除有 API 后置检查。",
    next: "验证历史缺陷的修复前后对照、跨浏览器覆盖和真实会话转换。",
    report: "../research/components/playwright/report.html"
  },
  {
    id: "qodo-pr-agent", title: "Qodo PR-Agent", type: "component", area: "verification", ring: "assess",
    scope: "独立 PR Review 候选。",
    evidence: "查询到包版本。安装与 CLI 入口未得到可采信结果，真实 Review 未执行。",
    next: "用已知缺陷和人工基准测召回与误报。",
    report: "../research/components/qodo-pr-agent/report.html"
  },
  {
    id: "swe-agent", title: "SWE-agent", type: "component", area: "execution", ring: "assess",
    scope: "处理 GitHub Issue 的单 Agent 对照候选。",
    evidence: "直接安装失败，源码未完整物化。未调用真实模型。",
    next: "固定源码版本后完成同任务对照。",
    report: "../research/comparisons/swe-agent-propr.html"
  },
  {
    id: "propr", title: "ProPR", type: "component", area: "orchestration", ring: "assess",
    scope: "Issue 到 PR 及反馈循环的候选。",
    evidence: "已阅读公开项目文档。尚未运行真实流程。",
    next: "在隔离仓库确认交接、凭证和重试边界。",
    report: "../research/comparisons/swe-agent-propr.html"
  },
  {
    id: "agentcore", title: "AWS AgentCore", type: "component", area: "execution", ring: "hold",
    scope: "企业 Agent 运行环境的研究对照。",
    evidence: "已有竞品分析，本地独立验证优先于企业运行环境试用。",
    next: "进入企业部署验证时再评估。",
    report: "../research/ai-delivery-quality-harness.md"
  },
  {
    id: "rrweb", title: "rrweb", type: "component", area: "observability", ring: "assess",
    scope: "真实用户会话采集与案例发现候选。",
    evidence: "已有资料调研。E003 使用合成数据和受控浏览器。",
    next: "用脱敏的测试会话验证采集与转换。",
    report: "../research/components/playwright/report.html#customer"
  },
  {
    id: "independent-delivery-verification", title: "编码 Agent + 独立交付验证", type: "workflow", area: "verification", ring: "assess",
    scope: "把 Agent 产出的候选构建交给独立用例和 Reviewer。",
    evidence: "OpenHands 实现与 Playwright 验证在各自实验中已运行。同一任务的组合仍待实测。",
    next: "用相同基线和已知缺陷验证交接、判定与证据归档。",
    report: "../research/workflows/independent-delivery-verification/README.md"
  },
  {
    id: "session-to-regression", title: "客户会话 + 浏览器回归", type: "workflow", area: "observability", ring: "assess",
    scope: "把客户会话沉淀为 Golden Case 或 Bad Case。",
    evidence: "浏览器执行已实测。会话采集、转换和修复前后对照仍待实测。",
    next: "重建一个失败会话的初始状态，并让同一用例在旧版失败、新版通过。",
    report: "../research/workflows/session-to-regression/README.md"
  }
];
