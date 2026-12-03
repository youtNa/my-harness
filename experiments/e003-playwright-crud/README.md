# E003 Playwright CRUD 前端 E2E

这是一个独立的餐厅菜品管理小应用，用于验证 Playwright 在受控浏览器中重跑用户旅程、执行断言和采集证据。五条 Python 用例按实验场景编写。

- [完整 HTML 调研报告](../../docs/research/components/playwright/report.html)
- [用例源码](./playwright/test_crud.py)与 [Fixtures](./playwright/conftest.py)
- [按运行批次和用例检索的证据台账](./artifacts/evidence-index.json)

## 范围

- 菜品新增、编辑、删除
- 名称、分类和状态筛选
- 分页结果展示
- 后端 API 后置验证
- 服务不可用时保留表单输入
- Playwright Trace、截图、视频和 JSON 测试结果

## 版本和环境

- Python 3.10+
- Playwright Python 1.60.0
- Chromium 1223
- pytest 9.0.3
- 后端使用 Python 标准库，无外部服务和凭据

## 运行

```bash
cd experiments/e003-playwright-crud
python3 app.py --port 4183
```

浏览器打开 `http://127.0.0.1:4183/`。

## 执行 E2E Case

每条测试会在临时端口启动独立的应用进程，结束后清理。

```bash
cd experiments/e003-playwright-crud
E003_RUN_ID="run-local-$(date +%Y%m%d-%H%M%S)" python3 -m pytest -q playwright/test_crud.py
```

运行产物位于本地忽略的 `artifacts/runs/<run-id>/`，包括 Trace、截图和视频。每次使用新的 `E003_RUN_ID` 可保留此前证据。打开已经保存的 Trace：

```bash
python3 -m playwright show-trace artifacts/runs/run-20261130-01/test_create_dish.trace.zip
```

## Case 分析

Case 定义见 [cases/cases.yaml](./cases/cases.yaml)。

| Case | 类型 | 验证重点 |
| --- | --- | --- |
| `test_create_dish` | Golden | 用户输入、UI 成功状态、列表结果和 API 后置状态 |
| `test_edit_dish` | Golden | 编辑模式、更新结果、状态变化和成功反馈 |
| `test_filter_and_pagination` | Golden | 筛选条件、结果集合和分页信息 |
| `test_delete_dish` | Golden | 删除确认、页面移除和后端 404 |
| `test_bad_case_server_error_keeps_form_data` | Bad Case | 503 故障、错误提示、输入保留和无错误新增 |

Golden Case 用来确认核心用户旅程持续可用。Bad Case 用来确认错误恢复和失败保护行为，后续可以把它改造成历史缺陷回归测试。

## 证据边界

Playwright 负责浏览器操作、页面断言、API 后置检查和 Trace 采集。数据库、队列、第三方服务和更高层业务不变量需要额外的 oracle。当前应用使用内存数据，因此 API 结果可以作为后置状态证据。

原始 Trace 是一次执行的证据和调试资产。可执行回放输入是 `playwright/test_crud.py` 中的规范化测试，而不是 Trace 文件本身。
