"""定位练习 - 参考答案 (先自己做 practice/test_locator_exercises.py, 再来对照)

运行: python -m pytest practice/solutions -v
每题注释里写了: 用到的原则 / 为什么不用别的写法。
"""
import re
from pathlib import Path

import pytest
from playwright.sync_api import Page, expect

LAB_URL = Path(__file__).parents[1].joinpath("locator_lab.html").as_uri()


@pytest.fixture(autouse=True)
def open_lab(page: Page):
    # 根 conftest 的 page fixture 会先打开 stock1.html, 这里再跳到练习页
    page.goto(LAB_URL)


# ---------- 一、用户可见的方式: role / label / placeholder / text ----------

def test_01_nav_link(page: Page):
    """点击主导航里的"订单"链接, 页面 hash 变成 #orders。"""
    # 页面有两个 nav (页脚那个是隐藏的), 用 name 指定"主导航", 再在里面找链接
    page.get_by_role("navigation", name="主导航").get_by_role("link", name="订单").click()
    assert page.url.endswith("#orders")


def test_02_icon_button(page: Page):
    """点击只有 emoji 的"切换主题"按钮, 页面进入深色模式, 按钮变为"已按下"状态。"""
    # 按钮上只有 🌙, 但开发写了 aria-label, 它会覆盖文字成为 accessible name -> 按 aria-label 找
    # 如果没有 aria-label, 名字就是 emoji 本身: get_by_role("button", name="🌙"); 其次 title 属性也算名字
    btn = page.get_by_role("button", name="切换主题")
    expect(btn).to_have_attribute("aria-pressed", "false")
    btn.click()
    # 断言"结果": 页面真的变深色了 + 按钮状态同步 (用 get_by_role + pressed 也行)
    expect(page.locator("body")).to_have_class("dark")
    expect(page.get_by_role("button", name="切换主题", pressed=True)).to_be_visible()

def test_03_label_input(page: Page):
    """用三种不同的 label 写法, 分别填用户名和密码。"""
    # for/id 关联的 label
    page.get_by_label("用户名").fill("melody")
    # label 包裹 input 的写法, 同样能用 get_by_label
    # exact=True: 避免 "密码" 以外含有这两个字的 label 被误匹配
    page.get_by_label("密码", exact=True).fill("123456")
    page.get_by_role("checkbox", name="记住我").check()
    page.get_by_role("button", name="登录").click()
    expect(page.get_by_role("alert")).to_have_text("欢迎，melody")


def test_04_placeholder_duplicate(page: Page):
    """"请输入用户名"这个 placeholder 有两个 input, 只填可见的那个。"""
    # 隐藏的 honeypot 也有同样的 placeholder。get_by_placeholder 会匹配两个 -> strict mode 报错
    # 解决: 不要用 placeholder 硬碰, 改用更精确的 label; 或者加 visible 过滤
    visible_user = page.get_by_placeholder("请输入用户名").locator("visible=true")
    expect(visible_user).to_have_count(1)
    visible_user.fill("abc")
    expect(page.get_by_label("用户名")).to_have_value("abc")


def test_05_exact_vs_fuzzy_text(page: Page):
    """get_by_text 默认是"包含 + 忽略大小写"。分别找出: 包含"加入购物车"的元素数量, 和文字完全等于"登录"的按钮。"""
    # 默认模糊匹配: 表格 4 个 + 卡片 3 个 = 7 个按钮
    expect(page.get_by_text("加入购物车")).to_have_count(7)
    # 登录: 页面有 <h2>登录</h2> 也有 <button>登录</button>, 用 role 区分最稳
    expect(page.get_by_role("button", name="登录", exact=True)).to_have_count(1)
    # 不加 role 只用 text 的话会匹配到 h2 和 button 两个
    expect(page.get_by_text("登录", exact=True)).to_have_count(2)


# ---------- 二、缩小范围: 链式 / filter / has ----------

def test_06_row_scope(page: Page):
    """只点击"耳机"这一行里的"加入购物车", 角标变成 1。"""
    # 先定位行, 再在行里找按钮, 不要用 nth()
    row = page.get_by_role("row").filter(has_text="耳机")
    row.get_by_role("button", name="加入购物车").click()
    expect(page.get_by_test_id("cart-count")).to_have_text("1")
    expect(page.get_by_role("status")).to_have_text("已加入：耳机")


def test_07_card_scope_same_name(page: Page):
    """"机械键盘"同时出现在表格和卡片里。只点击"卡片"里的那个加入购物车。"""
    # article 是 role=article。用 filter(has=...) 要求卡片里含有 h3 "机械键盘"
    card = page.get_by_role("article").filter(has=page.get_by_role("heading", name="机械键盘"))
    card.get_by_role("button", name="加入购物车").click()
    expect(page.get_by_test_id("cart-count")).to_have_text("1")


def test_08_disabled_button(page: Page):
    """断言"无线鼠标"那一行的按钮是 disabled。再断言: 所有可用的"加入购物车"按钮数量是 6 个 (表格 3 + 卡片 3)。"""
    mouse_row = page.get_by_role("row").filter(has_text="无线鼠标")
    expect(mouse_row.get_by_role("button", name="加入购物车")).to_be_disabled()
    expect(page.get_by_role("button", name="加入购物车").and_(page.locator(":enabled"))).to_have_count(6)


def test_09_has_not(page: Page):
    """找出没有"缺货"标签的卡片, 应该有 2 张。"""
    cards = page.get_by_role("article")
    in_stock = cards.filter(has_not_text="缺货")
    expect(in_stock).to_have_count(2)


def test_10_checkbox_in_row(page: Page):
    """勾选"显示器"那一行的复选框。"""
    # 这个 checkbox 没有可见文字, 靠 aria-label "选择 显示器" 命名
    page.get_by_role("checkbox", name="选择 显示器").check()
    expect(page.get_by_role("checkbox", name="选择 显示器")).to_be_checked()
    # 等价写法 (按行定位), 在名字不好写时有用:
    row = page.get_by_role("row").filter(has_text="显示器")
    expect(row.get_by_role("checkbox")).to_be_checked()


# ---------- 三、表单控件 ----------

def test_11_select_radio_checkbox(page: Page):
    """选分类"数码", 选"价格降序", 勾选"仅看有货"后, 表格里"无线鼠标"不再可见。"""
    page.get_by_label("分类").select_option("digital")
    page.get_by_role("radio", name="价格降序").check()
    page.get_by_label("仅看有货").check()
    expect(page.get_by_role("row").filter(has_text="无线鼠标")).to_be_hidden()
    expect(page.get_by_role("row").filter(has_text="耳机")).to_be_visible()


# ---------- 四、Tabs / 列表 / 同名按钮 ----------

def test_12_tabs(page: Page):
    """切到"评价"标签, 对应的面板可见; "介绍"面板变成不可见。"""
    page.get_by_role("tab", name="评价").click()
    expect(page.get_by_role("tab", name="评价")).to_have_attribute("aria-selected", "true")
    # tabpanel 通过 aria-labelledby 获得名字, 所以能按 name 找
    expect(page.get_by_role("tabpanel", name="评价")).to_be_visible()
    expect(page.get_by_role("tabpanel", name="介绍")).to_be_hidden()


def test_13_review_list_item(page: Page):
    """在"评价"里给"小李"那一条点"有用", 文字从 (1) 变成 (2)。"""
    page.get_by_role("tab", name="评价").click()
    item = page.get_by_role("listitem").filter(has_text="小李")
    # 按钮文字会变, 所以用正则只匹配前缀, 否则点完以后 locator 就找不到了
    item.get_by_role("button", name=re.compile("^有用")).click()
    expect(item.get_by_role("button")).to_have_text("有用 (2)")


# ---------- 五、动态内容 / 对话框 ----------

def test_14_auto_wait(page: Page):
    """点"加载推荐"后 1 秒才出内容。不允许用 time.sleep / wait_for_timeout。"""
    page.get_by_role("button", name="加载推荐").click()
    # expect 会自动重试直到超时(默认 5 秒), 这就是 auto-wait + web-first assertion
    items = page.locator("#recommend").get_by_role("listitem")
    expect(items).to_have_count(3)
    expect(items.first).to_contain_text("机械键盘")


def test_15_dialog(page: Page):
    """加两件商品, 点"结算", 对话框里显示"共 2 件商品", 点"确认", 页面出现"下单成功，共 2 件"。"""
    page.get_by_role("row").filter(has_text="耳机").get_by_role("button", name="加入购物车").click()
    page.get_by_role("row").filter(has_text="显示器").get_by_role("button", name="加入购物车").click()
    page.get_by_role("button", name="结算").click()

    dialog = page.get_by_role("dialog", name="确认订单")
    expect(dialog).to_be_visible()
    expect(dialog).to_contain_text("共 2 件商品")
    # 对话框里的"确认"按钮, 在 dialog 内部找, 避免和页面其他"确认"冲突
    dialog.get_by_role("button", name="确认").click()
    expect(page.locator("#order-msg")).to_have_text("下单成功，共 2 件")


# ---------- 六、iframe / Shadow DOM ----------

def test_16_iframe(page: Page):
    """在支付 iframe 里填卡号并点"支付", 出现"支付成功"。"""
    # 直接 page.get_by_label("卡号") 找不到, 因为它在 iframe 里
    frame = page.frame_locator("iframe[title='支付表单']")
    frame.get_by_label("卡号").fill("6222000011112222")
    frame.get_by_role("button", name="支付").click()
    expect(frame.get_by_text("支付成功")).to_be_visible()


def test_17_shadow_dom(page: Page):
    """给 4 星并提交, 页面显示"已评 4 星"。"""
    # Playwright 的 role/label/text/css 定位器默认能穿透 *open* shadow DOM, 不需要特殊写法
    page.get_by_role("button", name="4 星").click()
    page.get_by_role("button", name="提交评分").click()
    expect(page.locator("#rating-msg")).to_have_text("已评 4 星")


# ---------- 七、对比: 脆弱写法 vs 稳健写法 ----------

def test_18_strict_mode_demo(page: Page):
    """故意演示 strict mode: 多个元素匹配时, 对单个元素的操作会报错, 而不是随便挑一个。"""
    with pytest.raises(Exception, match="strict mode violation"):
        page.get_by_role("button", name="加入购物车").click()
    # 正确的做法不是加 .first, 而是弄清楚你到底要哪一个 (见 06/07)
    # .first / .nth() 只在"确实不关心是哪一个"或"列表顺序本身就是被测内容"时使用
