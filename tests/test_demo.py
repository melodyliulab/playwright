import pytest
from playwright.sync_api import Page, expect

# helper辅助函数， 供其他case调用
def _search_stock(page: Page, name: str):
    page.locator("#kw").fill(name)
    page.get_by_role("button", name="查询").click()

def _expect_search_result(page: Page, name: str, code: str):
    result_items = page.locator(".search-result .result-item")
    expect(result_items).to_have_count(1)
    expect(result_items.first.locator("p")).to_have_text([
        name,
        f"代码：{code}",
    ])

# 尝试写第一个case
# 验证navigation中的文本是否为所期望的文本 - 白月黑羽 股票查询
@pytest.mark.smoke
def test_navigation_title(page: Page):
    nav = page.get_by_role("navigation")
    expect(nav).to_have_text("白月黑羽 股票查询")

# 尝试写第二个case, 测试nav下方的搜索框部分
@pytest.mark.smoke
def test_search_box(page: Page):
    search_box_text = page.locator(".search-header strong")
    expect(search_box_text).to_have_text("请输入")
    
    # 验证搜索框是可见的， 且里面的placeholder是所期望的文本
    search_box_placeholder = page.locator("#kw")
    expect(search_box_placeholder).to_be_visible()
    expect(search_box_placeholder).to_have_attribute("placeholder", "股票名称")

    # 验证搜索框后面的button是可见的， 是一个button类型，且里面的文本时所期待的文本
    search_button = page.get_by_role("button", name="查询")
    expect(search_button).to_be_visible()

    # 验证后面的搜索框是可见的， 并且placeholder是所期望的文本
    search_box_suggestion = page.locator("#suggestion")
    expect(search_box_suggestion).to_be_visible()
    expect(search_box_suggestion).to_have_attribute("placeholder", "一句话建议")

    # 验证后面的button是可见的，且里面的文本时期望的文本内容
    search_button_suggestion = page.get_by_role("button", name="提交")
    expect(search_button_suggestion).to_be_visible()

# 尝试写第三个case, 测试搜索结果部分
@pytest.mark.skip(reason="暂时跳过, 需要修复代码中中文半角冒号问题")
def test_search_result(page: Page):
    # 验证搜索部分， 输入关键字后可以搜索到对应的结果
    _search_stock(page, "东方航空")
    _expect_search_result(page, "东方航空", "600115")

# 尝试写第四个case, 测试提交建议按钮
def test_submit_button(page: Page):
    suggestion_text = page.locator("#suggestion")
    submit_button = page.get_by_role("button", name="提交")
    suggestion_text.fill("Hello, World!")

    dialog_details = []

    def handle_dialog(dialog):
        dialog_details.append((dialog.type, dialog.message))
        dialog.accept()

    page.once("dialog", handle_dialog)
    submit_button.click()
    assert dialog_details == [("alert", "感谢您的支持")]

# 尝试写第五个测试, 搜索不到结果的查询
def test_search_no_result(page: Page):
    _search_stock(page, "输入不存在的股票名称")
    expect(page.locator(".search-result p")).to_have_text("找不到对应的股票信息")
    # 明天继续
    
# 尝试写第六个case, 搜索一支有效股票
def test_search_existing_stock(page: Page):
    _search_stock(page, "包钢股份")
    _expect_search_result(page, "包钢股份", "600010")
 
# 第七个case, 输入内容前后带空格
def test_search_with_space(page: Page):
    _search_stock(page, "  包钢股份  ")
    _expect_search_result(page, "包钢股份", "600010")

# 尝试写第八个case, 空输入查询
def test_blank_input_search(page: Page):
    _search_stock(page, "包钢股份")
    _expect_search_result(page, "包钢股份", "600010")
    result_items = page.locator(".search-result .result-item")
    before_texts = result_items.locator("p").all_text_contents()

    page.locator("#kw").fill("")
    page.get_by_role("button", name="查询").click()

    expect(result_items).to_have_count(1)
    expect(result_items.locator("p")).to_have_text(before_texts)

# 第九个case, 连续搜索
def test_continuous_search(page: Page):
    # 搜索一支存在的股票
    _search_stock(page, "包钢股份")
    _expect_search_result(page, "包钢股份", "600010")
    
    _search_stock(page, "保利地产")
    _expect_search_result(page, "保利地产", "600048")

    # 补充按Enter搜索场景
    search_box = page.locator("#kw")
    search_box.fill("凤凰光学")
    search_box.press("Enter")
    _expect_search_result(page, "凤凰光学", "600071")

# fuzzy search模糊搜索
def test_fuzzy_search(page: Page):
    keyword = "股份"
    _search_stock(page, keyword)
    result_items = page.locator(".search-result .result-item")
    
    # 等待这一步很重要: 页面搜索有延迟, 立即获取结果可能会导致断言失败, 因为结果还没有渲染出来
    expect(result_items.first).to_be_visible()
    names = result_items.locator(".name").all_text_contents()
    non_matching = [name for name in names if keyword not in name]

    # 验证不存在不包含关键字的股票名称
    assert not non_matching, f"以下股票名称不包含关键字 '{keyword}': {non_matching}"
    # 验证搜索结果中至少有一项包含"包钢股份"
    expect(result_items.locator(".name").filter(has_text="包钢股份")).to_be_visible()



