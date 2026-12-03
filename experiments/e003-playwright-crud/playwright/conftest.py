"""E003 Playwright 测试的环境 Fixture 和证据采集配置。"""

import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "artifacts"
# 用环境变量区分不同批次，保留失败运行和修复后运行的证据。
RUN_ID = os.environ.get("E003_RUN_ID", "latest")


def free_port():
    """申请一个当前可用的本地端口，避免测试依赖固定端口。"""

    # 让操作系统分配临时端口。
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        # 读取系统分配的端口号，随后交给应用进程使用。
        return sock.getsockname()[1]


@pytest.fixture
def app_url():
    """启动一个每测例独立的 CRUD 服务，并在测试结束后清理。"""

    # 每条测试使用随机端口，避免并行或残留服务互相干扰。
    port = free_port()

    # 启动被测 Python 应用，并把标准输出接到当前进程，便于启动失败时诊断。
    process = subprocess.Popen(
        [sys.executable, str(ROOT / "app.py"), "--port", str(port)],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    # 拼出当前测试使用的应用地址。
    url = f"http://127.0.0.1:{port}"

    # 轮询 health 接口，确保服务真正可用后才开始浏览器测试。
    deadline = time.time() + 10
    while time.time() < deadline:
        try:
            # 延迟导入标准库 HTTP 客户端，仅用于启动探针。
            import urllib.request

            # 健康检查通过，说明后端已经监听端口。
            with urllib.request.urlopen(f"{url}/api/health", timeout=0.5) as response:
                if response.status == 200:
                    break
        except Exception:
            # 应用还没有启动完成时短暂等待后重试。
            time.sleep(0.1)
    else:
        # 超时后保留启动输出，方便定位应用启动问题。
        output = process.stdout.read() if process.stdout else ""
        process.kill()
        raise RuntimeError(f"app did not start: {output}")

    # 把应用地址提供给测试函数。
    yield url

    # 测试完成后优雅关闭应用，避免留下后台服务。
    process.terminate()
    try:
        process.wait(timeout=3)
    except subprocess.TimeoutExpired:
        # 如果应用没有及时退出，强制结束它。
        process.kill()


@pytest.fixture(scope="session")
def browser():
    """整个测试会话共享一个 Chromium 进程，测试之间使用独立 Context。"""

    # 创建 Playwright API 生命周期。
    with sync_playwright() as playwright:
        # 启动无头 Chromium，适合 CI 和自动化执行。
        browser = playwright.chromium.launch(headless=True)
        # 将浏览器实例提供给每个测试的 page_context fixture。
        yield browser
        # 所有测试完成后关闭浏览器进程。
        browser.close()


@pytest.fixture
def page_context(browser, app_url, request):
    """为单条测试创建隔离页面，并采集视频、截图和 Trace。"""

    # 用 pytest 测试名作为证据文件名的一部分。
    test_name = request.node.name.replace("/", "_")

    # 为本次运行创建独立证据目录。
    run_dir = ARTIFACTS / "runs" / RUN_ID
    run_dir.mkdir(parents=True, exist_ok=True)

    # 创建独立 BrowserContext。
    # Context 隔离 cookies、localStorage 和页面状态，避免测试互相污染。
    context = browser.new_context(
        base_url=app_url,
        # 记录该测试的浏览器执行视频。
        record_video_dir=str(run_dir / "video"),
        # 固定视口，减少截图和布局差异。
        viewport={"width": 1280, "height": 900},
        # 使用中文环境，匹配被测页面和断言文本。
        locale="zh-CN",
    )

    # 开始记录 DOM snapshots、截图和源代码信息。
    context.tracing.start(screenshots=True, snapshots=True, sources=True)

    # 在当前 Context 中创建测试页面。
    page = context.new_page()

    # 将 Page 和 Context 交给测试函数执行用户旅程。
    yield page, context

    # 测试结束后保存最终完整页面截图。
    page.screenshot(path=str(run_dir / f"{test_name}.png"), full_page=True)

    # 停止 Trace 并打包为可用 Playwright Trace Viewer 打开的 zip 文件。
    context.tracing.stop(path=str(run_dir / f"{test_name}.trace.zip"))

    # 关闭 Context，触发视频文件落盘并释放浏览器资源。
    context.close()


@pytest.fixture
def case_metadata(request, app_url):
    """为 Case 提供可写入 Evidence Pack 的基础元数据。"""

    return {
        # pytest 测试名称作为 Case 标识的默认值。
        "case_id": request.node.name,
        # 保存本次测试实际访问的服务地址。
        "app_url": app_url,
        # 记录被测代码版本，未设置 BUILD_SHA 时使用本地工作区标记。
        "build_sha": os.environ.get("BUILD_SHA", "workspace-uncommitted"),
    }


def pytest_sessionfinish(session, exitstatus):
    """在测试会话结束时保存版本和退出状态摘要。"""

    # 确保证据根目录存在。
    ARTIFACTS.mkdir(exist_ok=True)

    # 保存自动化运行环境的最小摘要。
    summary = {
        "exit_status": exitstatus,
        "pytest_version": pytest.__version__,
        "python": sys.version,
    }

    # 每个 Run ID 使用独立目录，避免覆盖历史成功或失败证据。
    run_dir = ARTIFACTS / "runs" / RUN_ID
    run_dir.mkdir(parents=True, exist_ok=True)
    # 将摘要写入 JSON，便于后续 Evidence Ledger 或报告工具读取。
    (run_dir / "pytest-session.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
