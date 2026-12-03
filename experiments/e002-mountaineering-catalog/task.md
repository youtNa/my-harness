# OpenHands 全栈 POC 任务：登山路线与攀登记录目录

你是负责交付这个小型全栈功能的工程师。请先阅读 README、backend、frontend 和 tests，再完成实现。不要修改 tests。

## 产品目标

把当前占位项目改造成一个可联调的登山路线目录，用户可以管理路线和自己的攀登记录。

## 后端要求

使用现有 Python HTTP 服务，不引入需要联网安装的依赖。

1. 路线 CRUD
   - `GET /api/routes?page=1&page_size=10&region=&difficulty=&q=` 返回 `{items,total,page,page_size,total_pages}`。
   - `POST /api/routes` 创建路线，必填 `name, region, difficulty, elevation_m, status`。
   - `PUT /api/routes/{id}` 更新路线。
   - `DELETE /api/routes/{id}` 删除路线，并返回 204 或 JSON 成功结果。
2. 攀登记录 CRUD
   - `GET /api/climbs?page=1&page_size=10&route_id=` 分页返回记录。
   - `POST /api/climbs` 创建记录，至少包含 `route_id, climber, climbed_on, result, notes`。
   - `PUT /api/climbs/{id}` 更新记录。
   - `DELETE /api/climbs/{id}` 删除记录。
3. 统一 JSON 错误格式，处理不存在的 ID、非法 JSON、必填字段缺失和非法分页参数。
4. 保持数据在进程内即可，不需要数据库。

## 前端要求

在 `frontend/index.html` 和 `frontend/app.js` 中完成可用界面，不引入构建工具。

1. 展示路线列表，显示名称、地区、难度、海拔、状态。
2. 提供关键词、地区、难度筛选和分页。分页要显示当前页、总数、上一页、下一页。
3. 支持新增、编辑、删除路线。
4. 提供攀登记录表单和记录列表，支持新增、编辑、删除。
5. 所有操作通过 `fetch` 调用后端 API，成功后刷新当前列表并显示错误消息。
6. 表单提交期间禁用提交按钮，删除前需要确认，空列表和加载失败要有清晰提示。

## 联调与验收

- 运行 `python -m unittest discover -s tests -v`。
- 启动后端后，用 Python 标准库或 curl 实际调用 health、路线 CRUD、分页、攀登记录 CRUD。
- 用一个简单的静态文件服务打开前端，确认前端 API 地址可配置为当前后端地址。
- 最后说明修改文件、测试输出、实际 API 调用结果和仍未覆盖的风险。
