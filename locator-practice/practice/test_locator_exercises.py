"""定位练习 - 题目 (先做这个, 再对照 practice/solutions/ 里的答案)

做法: 把每个 test 里的 pytest.fail(...) 删掉, 写出定位器和断言。
运行单题:  python -m pytest practice/test_locator_exercises.py -k test_06 -v
看页面:    python -m playwright codegen practice/locator_lab.html
卡住时:    在代码里加 page.pause() 打开 Inspector, 或 print(page.aria_snapshot())

注意: 这个文件在 practice/ 下, 不在 pytest.ini 的 testpaths 里, 所以不会影响 CI。
"""
from cProfile import label
from math import exp
from os import name
from pyclbr import Class
import re
from pathlib import Path

import pytest
from playwright.sync_api import Page, expect

from conftest import page

LAB_URL = Path(__file__).with_name("locator_lab.html").as_uri()

@pytest.fixture(autouse=True)
def open_lab(page: Page):
    page.goto(LAB_URL)

def test_01_nav_link(page: Page):
    """点击主导航里的"订单"链接, 页面 hash 变成 #orders。"""
    page.get_by_role("navigation", name="主导航").get_by_role("link", name="订单").click()
    expect(page).to_have_url(re.compile(r"#orders$"))

def test_02_icon_button(page: Page):
    """点击只有 emoji 的"切换主题"按钮。"""
    btn = page.get_by_role("button", name="切换主题")
    # 断言初始状态: aria-pressed=false
    expect(btn).to_have_attribute("aria-pressed", "false")
    btn.click()
    expect(page.locator("body")).to_have_class("dark")
    # 断言点击后状态: aria-pressed=true
    expect(btn).to_have_attribute("aria-pressed", "true")

def test_03_label_input(page: Page):
    """用三种不同的 label 写法, 分别填用户名和密码。"""
    test_usr = "myuser"
    test_pwd = "mypassword"
    page.get_by_label("用户名", exact=True).fill(test_usr)
    page.get_by_label("密码", exact=True).fill(test_pwd)
    page.get_by_role("checkbox", name="记住我").check()
    page.get_by_role("button", name="登录").click()
    expect(page.get_by_role("alert")).to_have_text(f"欢迎，{test_usr}")

def test_04_placeholder_duplicate(page: Page):
    """"请输入用户名"这个 placeholder 有两个 input, 只填可见的那个。"""
    # 有两个 placeholder 都是 "请输入用户名", 使用 filter(visible=True) 过滤出可见的那个
    usr_text =page.get_by_placeholder("请输入用户名").filter(visible=True)
    usr_text.fill("abc")
    expect(page.get_by_label("用户名")).to_have_value("abc")

def test_05_exact_vs_fuzzy_text(page: Page):
    """get_by_text 默认是"包含 + 忽略大小写"。分别找出: 包含"加入购物车"的元素数量, 和文字完全等于"登录"的按钮。"""
    cart_buttons = page.get_by_text("加入购物车")
    expect(cart_buttons).to_have_count(7)
    expect(page.get_by_text("登录", exact=True)).to_have_count(2)
    # 一个是叫"登录"的head, 一个是叫"登录"的按钮, 用get_by_text会定位到多个text一致的元素

def test_06_row_scope(page: Page):
    """只点击"耳机"这一行里的"加入购物车", 角标变成 1。"""
    # 表格中的某一行
    air_pod_row = page.get_by_role("row").filter(has_text="耳机")
    air_pod_row.get_by_role("button", name="加入购物车").click()
    # 有标识为data-testid的元素, 可以用get_by_test_id定位
    expect(page.get_by_role("status")).to_have_text("已加入：耳机")
    expect(page.get_by_test_id("cart-count")).to_have_text("1")
    # get_attribute 只能获取元素的属性
    
def test_07_card_scope_same_name(page: Page):
    """"机械键盘"同时出现在表格和卡片里。只点击"卡片"里的那个加入购物车。"""
    # 先定位article, 再按article中的heading进行定位是哪个article, 再定位出该article中的button
    page.get_by_role("article").filter(has=page.get_by_role("heading", name="机械键盘")).get_by_role("button", name="加入购物车").click()
    expect(page.locator("section#products").get_by_role("status")).to_have_text("已加入：机械键盘")
    expect(page.get_by_test_id("cart-count")).to_have_text("1")

def test_08_disabled_button(page: Page):
    """断言"无线鼠标"那一行的按钮是 disabled。再断言: 所有可用的"加入购物车"按钮数量是 6 个 (表格 3 + 卡片 3)。"""
    mouse_row = page.get_by_role("row").filter(has_text="无线鼠标")
    mouse_btn = mouse_row.get_by_role("button", name="加入购物车")
    expect(mouse_btn).to_be_disabled() 
    expect(page.get_by_role("button", name="加入购物车", disabled=False)).to_have_count(6)                                                                    

def test_09_has_not(page: Page):
    """找出没有"缺货"标签的卡片, 应该有 2 张。"""
    expect(page.get_by_role("article").filter(has_not_text="缺货")).to_have_count(2)

def test_10_checkbox_in_row(page: Page):
    """勾选"显示器"那一行的复选框。"""
    check_box = page.get_by_role("row").filter(has_text="显示器").get_by_role("checkbox")
    check_box.check()
    expect(check_box).to_be_checked()

def test_11_select_radio_checkbox(page: Page):
    """选分类"数码", 选"价格降序", 勾选"仅看有货"后, 表格里"无线鼠标"不再可见。"""
    # 有label的一般按照label来查找
    expect(page.get_by_role("row").filter(has_text="无线鼠标")).to_be_visible()
    page.get_by_label("分类").select_option("数码")
    page.get_by_label("仅看有货").check()
    page.get_by_label("价格降序").check()
    expect(page.get_by_role("row").filter(has_text="无线鼠标")).to_be_hidden()

def test_12_tabs(page: Page):
    """切到"评价"标签, 对应的面板可见; "介绍"面板变成不可见。"""
    tabpanel_introduce = page.get_by_role("tabpanel").filter(has_text="104 键")
    expect(tabpanel_introduce).to_be_visible()
    page.get_by_role("tab", name="评价").click()
    expect(tabpanel_introduce).to_be_hidden()
    expect(page.get_by_role("tabpanel").filter(has_text="小王")).to_be_visible()
    #pytest.fail("TODO: 写出你的定位器和断言")

def test_13_review_list_item(page: Page):
    """在"评价"里给"小李"那一条点"有用", 文字从 (1) 变成 (2)。"""
    page.get_by_role("tab", name="评价").click()
    test_line = page.get_by_role("tabpanel", name="评价").get_by_role("listitem").filter(has_text="小李")
    test_btn = test_line.get_by_role("button", name="有用")
    test_btn.click()
    expect(test_btn).to_have_text("有用 (2)")

def test_14_auto_wait(page: Page):
    """点"加载推荐"后 1 秒才出内容。不允许用 time.sleep / wait_for_timeout。"""
    page.get_by_role("button", name="加载推荐").click()
    test_list = page.locator("ul#recommend").get_by_role("listitem")
    expect(test_list).to_have_count(3)
    expect(test_list.nth(0)).to_contain_text("机械键盘")
    expect(test_list.nth(1)).to_contain_text("手腕托")
    expect(test_list.nth(2)).to_contain_text("键帽套装")

def test_15_dialog(page: Page):
    """加两件商品, 点"结算", 对话框里显示"共 2 件商品", 点"确认", 页面出现"下单成功，共 2 件"。"""
    page.get_by_role("article").filter(has_text="机械键盘").get_by_role("button", name="加入购物车").click()
    page.get_by_role("article").filter(has_text="移动硬盘").get_by_role("button", name="加入购物车").click()
    page.get_by_role("button", name="结算").click()
    dialog = page.get_by_role("dialog", name="确认订单")
    expect(dialog).to_be_visible()
    expect(dialog).to_contain_text("共 2 件商品")
    dialog.get_by_role("button", name="确认").click()
    expect(page.locator("div#order-msg")).to_have_text("下单成功，共 2 件")

def test_16_iframe(page: Page):
    """在支付 iframe 里填卡号并点"支付", 出现"支付成功"。"""
    frame = page.frame_locator("iframe[title='支付表单']")
    frame.get_by_label("卡号").fill("6222000011112222")
    frame.get_by_role("button", name="支付").click()
    expect(frame.get_by_text("支付成功")).to_be_visible()

def test_17_shadow_dom(page: Page):
    """给 4 星并提交, 页面显示"已评 4 星"。"""
    page.get_by_role("button", name="4 星").click()
    page.get_by_role("button", name="提交评分").click()
    expect(page.locator("div#rating-msg")).to_have_text("已评 4 星")

def test_18_strict_mode_demo(page: Page):
    """故意演示 strict mode: 多个元素匹配时, 对单个元素的操作会报错, 而不是随便挑一个。"""
    with pytest.raises(Exception, match="strict mode violation"):
        page.get_by_role("button", name="加入购物车").click()
    #pytest.fail("TODO: 写出你的定位器和断言")