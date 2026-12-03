# Mountain Routes Catalog

这是一个用于 OpenHands 全栈 POC 的登山路线目录。

## 任务范围

- 路线 CRUD
- 攀登记录 CRUD
- 关键词、地区、难度和路线 ID 筛选
- 分页返回 `items`、`total`、`page`、`page_size`、`total_pages`
- Python 标准库后端
- 无构建工具的静态前端
- 前端通过 `fetch` 调用后端

完整任务说明见 [task.md](./task.md)。

## 本地验证

```bash
python3 -m unittest discover -s tests -v
python3 backend/app.py
python3 -m http.server 4173 --directory frontend
```

打开 `http://127.0.0.1:4173/?api=http://127.0.0.1:8000`，可操作路线和攀登记录界面。

## 研究结果

该案例已由 OpenHands 完成，并通过独立测试和 API smoke。长期证据见 [全栈 POC 证据目录](../../artifacts/openhands-e002-mountaineering-20261123/README.md)。
