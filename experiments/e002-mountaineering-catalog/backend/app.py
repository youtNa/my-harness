import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

ROUTES = [
    {"id": 1, "name": "四姑娘山大峰", "region": "四川", "difficulty": "中等", "elevation_m": 5025, "status": "开放"},
    {"id": 2, "name": "玉珠峰", "region": "青海", "difficulty": "中等", "elevation_m": 6178, "status": "开放"},
]
CLIMBS = []

# API endpoints:
#   GET    /api/health
#   GET    /api/routes?page=&page_size=&region=&difficulty=&q=
#   POST   /api/routes
#   GET/PUT/DELETE /api/routes/{id}
#   GET    /api/climbs?page=&page_size=&route_id=
#   POST   /api/climbs
#   GET/PUT/DELETE /api/climbs/{id}
ROUTE_FIELDS = ("name", "region", "difficulty", "elevation_m", "status")
CLIMB_FIELDS = ("route_id", "climber", "climbed_on", "result", "notes")

_next_route_id = max([r["id"] for r in ROUTES], default=0) + 1
_next_climb_id = 1


class ApiError(Exception):
    def __init__(self, status, code, message):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def parse_pagination(query):
    default_page, default_size = 1, 10
    page_raw = query.get("page", [str(default_page)])[0]
    size_raw = query.get("page_size", [str(default_size)])[0]
    try:
        page = int(page_raw)
    except (TypeError, ValueError):
        raise ApiError(400, "invalid_page", "page 必须是整数")
    try:
        page_size = int(size_raw)
    except (TypeError, ValueError):
        raise ApiError(400, "invalid_page_size", "page_size 必须是整数")
    if page < 1:
        raise ApiError(400, "invalid_page", "page 必须 >= 1")
    if page_size < 1 or page_size > 100:
        raise ApiError(400, "invalid_page_size", "page_size 必须在 1 到 100 之间")
    return page, page_size


def paginate(items, page, page_size):
    total = len(items)
    total_pages = (total + page_size - 1) // page_size if total else 0
    start = (page - 1) * page_size
    return {
        "items": items[start:start + page_size],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }


def require_fields(body, fields):
    missing = [f for f in fields if f not in body or body[f] in (None, "")]
    if missing:
        raise ApiError(400, "missing_field", "缺少必填字段: " + ", ".join(missing))


def find_by_id(collection, item_id):
    for item in collection:
        if item["id"] == item_id:
            return item
    return None


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send(self, status, body=None, headers=None):
        self.send_response(status)
        if body is not None:
            data = json.dumps(body, ensure_ascii=False).encode("utf-8")
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
        else:
            data = b""
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        if headers:
            for key, value in headers.items():
                self.send_header(key, value)
        self.end_headers()
        if data:
            self.wfile.write(data)

    def send_json(self, status, body):
        self._send(status, body)

    def send_error_json(self, err):
        self.send_json(err.status, {"error": {"code": err.code, "message": err.message}})

    def read_json_body(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length <= 0:
            raise ApiError(400, "invalid_json", "请求体不能为空且必须是 JSON")
        raw = self.rfile.read(length)
        try:
            body = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            raise ApiError(400, "invalid_json", "请求体不是合法 JSON")
        if not isinstance(body, dict):
            raise ApiError(400, "invalid_json", "请求体必须是 JSON 对象")
        return body

    def parse_path(self):
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        parts = [p for p in parsed.path.split("/") if p]
        return parts, query

    def handle_request(self, method):
        try:
            parts, query = self.parse_path()
            self.dispatch(method, parts, query)
        except ApiError as err:
            self.send_error_json(err)
        except Exception:
            self.send_error_json(ApiError(500, "internal_error", "服务器内部错误"))

    def dispatch(self, method, parts, query):
        if parts == ["api", "health"] and method == "GET":
            self.send_json(200, {"ok": True})
            return
        if len(parts) >= 2 and parts[0] == "api" and parts[1] == "routes":
            self.handle_routes(method, parts[2:], query)
            return
        if len(parts) >= 2 and parts[0] == "api" and parts[1] == "climbs":
            self.handle_climbs(method, parts[2:], query)
            return
        raise ApiError(404, "not_found", "接口不存在")

    # ---- routes ----
    def handle_routes(self, method, rest, query):
        global ROUTES, _next_route_id
        if not rest:
            if method == "GET":
                page, page_size = parse_pagination(query)
                region = query.get("region", [""])[0].strip()
                difficulty = query.get("difficulty", [""])[0].strip()
                q = query.get("q", [""])[0].strip().lower()
                items = list(ROUTES)
                if region:
                    items = [r for r in items if region in str(r.get("region", ""))]
                if difficulty:
                    items = [r for r in items if difficulty == str(r.get("difficulty", ""))]
                if q:
                    items = [r for r in items if q in str(r.get("name", "")).lower()]
                self.send_json(200, paginate(items, page, page_size))
                return
            if method == "POST":
                body = self.read_json_body()
                require_fields(body, ROUTE_FIELDS)
                route = {"id": _next_route_id, "name": "", "region": "", "difficulty": "", "elevation_m": 0, "status": ""}
                for field in ROUTE_FIELDS:
                    route[field] = body[field]
                ROUTES.append(route)
                _next_route_id += 1
                self.send_json(201, route)
                return
            raise ApiError(405, "method_not_allowed", "不支持的请求方法")

        try:
            route_id = int(rest[0])
        except ValueError:
            raise ApiError(404, "not_found", "路线不存在")
        route = find_by_id(ROUTES, route_id)
        if method == "GET":
            if route is None:
                raise ApiError(404, "not_found", "路线不存在")
            self.send_json(200, route)
            return
        if method == "PUT":
            if route is None:
                raise ApiError(404, "not_found", "路线不存在")
            body = self.read_json_body()
            for field in ROUTE_FIELDS:
                if field in body and body[field] not in (None, ""):
                    route[field] = body[field]
            self.send_json(200, route)
            return
        if method == "DELETE":
            if route is None:
                raise ApiError(404, "not_found", "路线不存在")
            ROUTES.remove(route)
            for climb in [c for c in CLIMBS if c.get("route_id") == route_id]:
                CLIMBS.remove(climb)
            self.send_json(200, {"ok": True, "id": route_id})
            return
        raise ApiError(405, "method_not_allowed", "不支持的请求方法")

    # ---- climbs ----
    def handle_climbs(self, method, rest, query):
        global CLIMBS, _next_climb_id
        if not rest:
            if method == "GET":
                page, page_size = parse_pagination(query)
                route_filter = query.get("route_id", [""])[0].strip()
                items = list(CLIMBS)
                if route_filter:
                    try:
                        rid = int(route_filter)
                    except ValueError:
                        raise ApiError(400, "invalid_route_id", "route_id 必须是整数")
                    items = [c for c in items if c.get("route_id") == rid]
                self.send_json(200, paginate(items, page, page_size))
                return
            if method == "POST":
                body = self.read_json_body()
                require_fields(body, CLIMB_FIELDS)
                if find_by_id(ROUTES, body["route_id"]) is None:
                    raise ApiError(400, "invalid_route_id", "关联的路线不存在")
                climb = {"id": _next_climb_id}
                for field in CLIMB_FIELDS:
                    climb[field] = body[field]
                CLIMBS.append(climb)
                _next_climb_id += 1
                self.send_json(201, climb)
                return
            raise ApiError(405, "method_not_allowed", "不支持的请求方法")

        try:
            climb_id = int(rest[0])
        except ValueError:
            raise ApiError(404, "not_found", "攀登记录不存在")
        climb = find_by_id(CLIMBS, climb_id)
        if method == "GET":
            if climb is None:
                raise ApiError(404, "not_found", "攀登记录不存在")
            self.send_json(200, climb)
            return
        if method == "PUT":
            if climb is None:
                raise ApiError(404, "not_found", "攀登记录不存在")
            body = self.read_json_body()
            if "route_id" in body and find_by_id(ROUTES, body["route_id"]) is None:
                raise ApiError(400, "invalid_route_id", "关联的路线不存在")
            for field in CLIMB_FIELDS:
                if field in body and body[field] not in (None, ""):
                    climb[field] = body[field]
            self.send_json(200, climb)
            return
        if method == "DELETE":
            if climb is None:
                raise ApiError(404, "not_found", "攀登记录不存在")
            CLIMBS.remove(climb)
            self.send_json(200, {"ok": True, "id": climb_id})
            return
        raise ApiError(405, "method_not_allowed", "不支持的请求方法")

    def do_GET(self):
        self.handle_request("GET")

    def do_POST(self):
        self.handle_request("POST")

    def do_PUT(self):
        self.handle_request("PUT")

    def do_DELETE(self):
        self.handle_request("DELETE")

    def do_OPTIONS(self):
        self._send(204)


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
