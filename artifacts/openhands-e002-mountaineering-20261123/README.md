# OpenHands 全栈登山路线 POC 证据

## 试验对象

- 源码：`experiments/e002-mountaineering-catalog/`
- 组件：OpenHands
- 模型：DeepSeek `deepseek-flash`
- API 地址：`https://api.deepseek.com`
- 任务：登山路线与攀登记录的前后端联调

## 证据结构

- `events/`：OpenHands 两次运行的原始事件记录，本地保留
- `tests/`：Agent 运行和恢复后的契约测试输出
- `api/`：独立后端 API smoke 结果
- `frontend/`：真实浏览器打开前端后的新增、编辑和攀登记录截图

## 结果

- 路线 CRUD、攀登记录 CRUD、分页、筛选和删除联动通过独立 API smoke。
- 前端 fetch、表单、编辑、删除和分页界面通过浏览器实操。
- 公开与隐藏契约测试通过。
- 第一次 Agent 工具调用缺少 `security_risk`。第二次恢复后完成后端和前端实现。
- 第二次恢复后的事件接口没有返回可用事件集合，因此事件证据和最终工作区、测试、API smoke 分开保存。

## 清理

运行时容器、临时 Key 文件和本地服务已清理。截图和文本证据可长期保留。
