"""餐厅菜品管理的 Playwright 端到端测试。

每个测试都会通过 page fixture 驱动真实浏览器，再用 Playwright 的
Web-First Assertions 检查用户可见结果。部分测试还会通过 page.request
检查 API 后置状态，把 UI 结果和后端结果串成一个验证闭环。
"""

import json

from playwright.sync_api import expect


def row(page, name):
    """返回包含指定菜品名称的表格行，供各个 Case 继续定位操作按钮。"""

    # `has_text` 让定位器按用户可见文本筛选行，避免依赖表格的行号。
    return page.locator("tr", has_text=name)


def test_create_dish(page_context, case_metadata):
    """Golden Case，验证新增菜品后 UI 和 API 都产生正确结果。"""

    # Fixture 返回当前测试的 Page 和 BrowserContext。
    page, _context = page_context

    # 打开应用根路径，使用 conftest 中配置的 base_url。
    page.goto("/")

    # 先确认页面已经渲染出菜品列表，再开始输入，避免测试掩盖初始化失败。
    expect(page.get_by_role("heading", name="菜品列表")).to_be_visible()

    # 填写新增菜品的名称。
    page.get_by_label("菜品名称").fill("麻婆豆腐")

    # 选择分类，验证 Select 控件可以被稳定地按 id 操作。
    page.locator("#dish-category").select_option(label="主菜")

    # 填写价格。表单脚本会把输入转换成数字再发送给后端。
    page.locator("#dish-price").fill("32")

    # 设置初始销售状态。
    page.locator("#dish-status").select_option(label="在售")

    # 点击提交按钮，触发真实的 POST /api/dishes 请求。
    page.get_by_role("button", name="保存菜品").click()

    # 断言用户能看到创建成功反馈。
    expect(page.get_by_role("status").filter(has_text="菜品已创建")).to_be_visible()

    # 用页面上的筛选能力找到刚刚创建的菜品。
    page.get_by_label("搜索").fill("麻婆豆腐")
    page.get_by_role("button", name="应用筛选").click()

    # 获取新菜品所在的行。
    dish_row = row(page, "麻婆豆腐")

    # 断言菜品出现在用户可见列表中。
    expect(dish_row).to_be_visible()

    # 断言价格格式和业务值正确。
    expect(dish_row).to_contain_text("¥32.00")

    # 断言销售状态正确。
    expect(dish_row).to_contain_text("在售")

    # UI 操作完成后，直接调用同一 BrowserContext 的 API，检查服务端后置状态。
    response = page.request.get("/api/dishes?search=麻婆豆腐")

    # API 必须返回 2xx 响应。
    expect(response).to_be_ok()

    # 解析 JSON，并确认第一条结果确实是刚创建的菜品。
    assert response.json()["items"][0]["name"] == "麻婆豆腐"


def test_edit_dish(page_context):
    """Golden Case，验证已有菜品可以被编辑并反映到列表。"""

    # 获取隔离的浏览器页面并打开应用。
    page, _context = page_context
    page.goto("/")

    # 通过菜品名称定位宫保鸡丁所在的表格行。
    dish_row = row(page, "宫保鸡丁")

    # 点击该行的编辑按钮，进入编辑模式。
    dish_row.get_by_role("button", name="编辑").click()

    # 编辑标题包含菜品 ID，说明页面已经加载了正确的编辑对象。
    expect(page.get_by_role("heading", name="编辑菜品 #1")).to_be_visible()

    # 修改价格。
    page.locator("#dish-price").fill("42")

    # 修改销售状态。
    page.locator("#dish-status").select_option(label="售罄")

    # 点击更新按钮，触发 PUT /api/dishes/1。
    page.get_by_role("button", name="更新菜品").click()

    # 重新定位更新后的表格行。
    updated_row = row(page, "宫保鸡丁")

    # 断言价格已经刷新。
    expect(updated_row).to_contain_text("¥42.00")

    # 断言状态已经刷新。
    expect(updated_row).to_contain_text("售罄")

    # 断言页面显示更新成功反馈。
    expect(page.get_by_role("status").filter(has_text="菜品已更新")).to_be_visible()


def test_filter_and_pagination(page_context):
    """Golden Case，验证筛选条件、结果集合和分页信息。"""

    # 打开使用固定初始数据的隔离应用。
    page, _context = page_context
    page.goto("/")

    # 初始数据有 4 条菜品，每页显示 3 条，所以应该有 2 页。
    expect(page.get_by_text("第 1 / 2 页", exact=False)).to_be_visible()

    # 只选择“主菜”分类。
    page.locator("#filter-category").select_option(label="主菜")

    # 提交筛选条件，触发带 category 参数的 GET 请求。
    page.get_by_role("button", name="应用筛选").click()

    # 两条主菜都应该保留在结果集合中。
    expect(page.get_by_text("2 条结果")).to_be_visible()
    expect(row(page, "宫保鸡丁")).to_be_visible()
    expect(row(page, "清蒸鲈鱼")).to_be_visible()

    # 主食不属于主菜，不能出现在筛选结果中。
    expect(row(page, "扬州炒饭")).not_to_be_visible()


def test_delete_dish(page_context):
    """Golden Case，验证删除确认、页面移除和 API 资源删除。"""

    # 打开应用。桂花酒酿位于第二页，所以需要先翻页。
    page, _context = page_context
    page.goto("/")

    # 点击下一页，让第二页的菜品进入 DOM。
    page.get_by_role("button", name="下一页").click()

    # 定位第二页中的目标菜品。
    dish_row = row(page, "桂花酒酿")

    # 注册一次性对话框处理器，自动点击 confirm 的“确定”。
    page.once("dialog", lambda dialog: dialog.accept())

    # 点击删除，触发确认对话框和 DELETE /api/dishes/4。
    dish_row.get_by_role("button", name="删除").click()

    # 删除完成后，目标行不应再出现在页面中。
    expect(row(page, "桂花酒酿")).not_to_be_visible()

    # 直接请求被删除资源，确认后端返回 404。
    response = page.request.get("/api/dishes/4")
    assert response.status == 404


def test_bad_case_server_error_keeps_form_data(page_context):
    """Bad Case，验证 503 时错误提示出现且用户输入不会丢失。"""

    # 获取页面和浏览器上下文。
    page, _context = page_context

    # 在浏览器网络层拦截 POST 请求，模拟后端服务不可用。
    # GET 请求继续访问真实后端，保证只模拟本 Case 关注的故障。
    page.route("**/api/dishes", lambda route: route.fulfill(
        status=503,
        content_type="application/json",
        body=json.dumps({"error": {"message": "模拟服务不可用"}}, ensure_ascii=False),
    ) if route.request.method == "POST" else route.continue_())

    # 打开页面并填写一条临时菜品。
    page.goto("/")
    page.get_by_label("菜品名称").fill("临时菜品")
    page.get_by_label("价格").fill("25")

    # 提交后，前端会收到被拦截的 503 响应。
    page.get_by_role("button", name="保存菜品").click()

    # 断言页面显示服务端错误信息。
    expect(page.get_by_role("status").filter(has_text="模拟服务不可用")).to_be_visible()

    # 断言用户原本填写的菜品名称仍然保留在表单中。
    expect(page.get_by_label("菜品名称")).to_have_value("临时菜品")

    # 断言失败请求没有错误地把菜品加入列表。
    expect(row(page, "临时菜品")).not_to_be_visible()
