import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse


ROOT = Path(__file__).parent
FRONTEND = ROOT / "frontend"

DISHES = [
    {"id": 1, "name": "宫保鸡丁", "category": "主菜", "price": 38.0, "status": "在售"},
    {"id": 2, "name": "清蒸鲈鱼", "category": "主菜", "price": 68.0, "status": "在售"},
    {"id": 3, "name": "扬州炒饭", "category": "主食", "price": 28.0, "status": "在售"},
    {"id": 4, "name": "桂花酒酿", "category": "甜品", "price": 18.0, "status": "售罄"},
]
NEXT_ID = 5


class ApiError(Exception):
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def json_bytes(value):
    return json.dumps(value, ensure_ascii=False).encode("utf-8")


def parse_json_body(handler):
    length = int(handler.headers.get("Content-Length") or 0)
    if length <= 0:
        raise ApiError(400, "invalid_json", "请求体不能为空")
    try:
        value = json.loads(handler.rfile.read(length).decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as exc:
        raise ApiError(400, "invalid_json", "请求体不是合法 JSON") from exc
    if not isinstance(value, dict):
        raise ApiError(400, "invalid_json", "请求体必须是 JSON 对象")
    return value


def find_dish(dish_id):
    return next((dish for dish in DISHES if dish["id"] == dish_id), None)


def validate_dish(payload):
    missing = [field for field in ("name", "category", "price", "status") if payload.get(field) in (None, "")]
    if missing:
        raise ApiError(400, "missing_field", "缺少必填字段: " + ", ".join(missing))
    try:
        price = float(payload["price"])
    except (TypeError, ValueError) as exc:
        raise ApiError(400, "invalid_price", "价格必须是数字") from exc
    if price <= 0:
        raise ApiError(400, "invalid_price", "价格必须大于 0")
    return {
        "name": str(payload["name"]).strip(),
        "category": str(payload["category"]).strip(),
        "price": price,
        "status": str(payload["status"]).strip(),
    }


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        return

    def send_json(self, status, value):
        body = json_bytes(value)
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def send_error_json(self, error):
        self.send_json(error.status, {"error": {"code": error.code, "message": error.message}})

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        try:
            parsed = urlparse(self.path)
            if parsed.path == "/api/health":
                self.send_json(200, {"ok": True})
                return
            if parsed.path == "/api/dishes":
                self.handle_list(parse_qs(parsed.query))
                return
            if parsed.path.startswith("/api/dishes/"):
                self.handle_get(parsed.path)
                return
            self.serve_static(parsed.path)
        except ApiError as error:
            self.send_error_json(error)

    def do_POST(self):
        try:
            if urlparse(self.path).path != "/api/dishes":
                raise ApiError(404, "not_found", "接口不存在")
            self.handle_create(parse_json_body(self))
        except ApiError as error:
            self.send_error_json(error)

    def do_PUT(self):
        try:
            path = urlparse(self.path).path
            if not path.startswith("/api/dishes/"):
                raise ApiError(404, "not_found", "接口不存在")
            self.handle_update(path, parse_json_body(self))
        except ApiError as error:
            self.send_error_json(error)

    def do_DELETE(self):
        try:
            path = urlparse(self.path).path
            if not path.startswith("/api/dishes/"):
                raise ApiError(404, "not_found", "接口不存在")
            self.handle_delete(path)
        except ApiError as error:
            self.send_error_json(error)

    def handle_list(self, query):
        search = query.get("search", [""])[0].strip().lower()
        category = query.get("category", [""])[0].strip()
        status = query.get("status", [""])[0].strip()
        try:
            page = max(1, int(query.get("page", ["1"])[0]))
            page_size = min(20, max(1, int(query.get("page_size", ["3"])[0])))
        except ValueError as exc:
            raise ApiError(400, "invalid_pagination", "分页参数必须是整数") from exc

        items = list(DISHES)
        if search:
            items = [dish for dish in items if search in dish["name"].lower()]
        if category:
            items = [dish for dish in items if dish["category"] == category]
        if status:
            items = [dish for dish in items if dish["status"] == status]
        total = len(items)
        total_pages = (total + page_size - 1) // page_size if total else 0
        start = (page - 1) * page_size
        self.send_json(200, {
            "items": items[start:start + page_size],
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages,
        })

    def handle_get(self, path):
        dish = find_dish(self.parse_id(path))
        if dish is None:
            raise ApiError(404, "not_found", "菜品不存在")
        self.send_json(200, dish)

    def handle_create(self, payload):
        global NEXT_ID
        dish = validate_dish(payload)
        dish["id"] = NEXT_ID
        NEXT_ID += 1
        DISHES.append(dish)
        self.send_json(201, dish)

    def handle_update(self, path, payload):
        dish = find_dish(self.parse_id(path))
        if dish is None:
            raise ApiError(404, "not_found", "菜品不存在")
        updated = validate_dish({**dish, **payload})
        dish.update(updated)
        self.send_json(200, dish)

    def handle_delete(self, path):
        dish = find_dish(self.parse_id(path))
        if dish is None:
            raise ApiError(404, "not_found", "菜品不存在")
        DISHES.remove(dish)
        self.send_json(200, {"ok": True, "id": dish["id"]})

    @staticmethod
    def parse_id(path):
        try:
            return int(unquote(path.rsplit("/", 1)[-1]))
        except ValueError as exc:
            raise ApiError(404, "not_found", "菜品不存在") from exc

    def serve_static(self, path):
        relative = "index.html" if path in ("", "/") else path.lstrip("/")
        file_path = (FRONTEND / relative).resolve()
        if FRONTEND not in file_path.parents or not file_path.is_file():
            raise ApiError(404, "not_found", "页面不存在")
        content_type = "text/html; charset=utf-8"
        if file_path.suffix == ".js":
            content_type = "text/javascript; charset=utf-8"
        elif file_path.suffix == ".css":
            content_type = "text/css; charset=utf-8"
        body = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=4183)
    args = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"crud-app listening on http://127.0.0.1:{args.port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
