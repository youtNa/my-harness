# OpenHands DeepSeek 真实试验

- 案例：修复 `slugify("Hello World")` 的空格处理
- 基线：1 个失败测试，1 个通过测试
- 配置：DeepSeek 官方 `https://api.deepseek.com`，模型 `deepseek-flash`
- 运行时：修复后的本地 process runtime，移除非必要 VS Code 和浏览器初始化
- 结果：Agent 通过 OpenHands 会话读取代码、修改实现、运行测试，最终 2 个测试通过
- 恢复过程：出现多次缺少 `security_risk` 参数的工具调用错误，Agent 继续运行并完成任务
- 证据：`openhands-fixed-events.json`、`final-diff.patch`、`final-tests.txt`
- 清理：删除 disposable 容器和临时模型配置

## 多核心功能案例（2026-11-23）

- 代码修改、命令执行、测试：通过，`case-code` 独立 pytest 2 passed。
- 文件读取、创建文件、命令检查：通过，生成 `case-files-release_notes.md`。
- API 响应解析：未完成。Agent 多次在编辑器参数和工具调用路径中停滞，后续 bash 恢复也未产生目标文件修改。

## 全栈登山路线案例（2026-11-23）

- 任务目录：`experiments/e002-mountaineering-catalog/`
- 案例包含路线 CRUD、攀登记录 CRUD、筛选、分页、JSON 错误、前端 fetch 联调和前端表单状态。
- Agent 首次遇到 `execute_bash` 缺少 `security_risk`，第二次恢复提示后完成 backend 和 frontend 实现。
- 独立 unittest：5 passed。
- 独立 API smoke：health、路线分页、路线新增、攀登记录新增、路线更新、攀登记录筛选、删除联动均通过。
- Agent 事件接口在第二次恢复后未返回可用事件记录，因此以工作区 diff、测试和独立 API smoke 作为主要证据。
