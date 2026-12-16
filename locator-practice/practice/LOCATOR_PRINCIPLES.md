# Playwright 定位元素的原则

核心思想只有一句：**像用户（和读屏软件）一样找元素，而不是像程序员翻 DOM 一样找元素。**
用户不知道 `div > div:nth-child(3) > span.css-1x9k2`，但他知道"那个叫 登录 的按钮"。

## 一、选择优先级（从上往下，能用上面的就不用下面的）

| 优先级 | 写法 | 适用 | 例子 |
|---|---|---|---|
| 1 | `get_by_role(role, name=...)` | 按钮、链接、标题、复选框、表格行、对话框…… | `get_by_role("button", name="登录")` |
| 2 | `get_by_label(...)` | 表单控件 | `get_by_label("用户名")` |
| 3 | `get_by_placeholder(...)` | 没有 label 的输入框 | `get_by_placeholder("股票名称")` |
| 4 | `get_by_text(...)` | 非交互的文字（提示、标签） | `get_by_text("找不到对应的股票信息")` |
| 5 | `get_by_alt_text` / `get_by_title` | 图片、带 title 的元素 | `get_by_alt_text("logo")` |
| 6 | `get_by_test_id(...)` | 页面没有稳定的可见特征，和开发约定 `data-testid` | `get_by_test_id("cart-count")` |
| 7 | CSS / XPath | 最后的手段（或者就是在测 DOM 结构本身） | `locator("#kw")` |

**为什么这个顺序？**
- 1 到 5 描述的是"用户看到什么"，页面重构（换标签、换 class）时一般不会坏。
- `role` 排第一，还顺带检查了可访问性：按钮没有被正确标成按钮，你的测试就找不到它，这本身就是个 bug。
- test id 排在后面，是因为它不代表用户看到的东西；但它比 CSS 稳定，因为它是开发和测试之间的约定。
- CSS/XPath 和实现细节绑死，最脆弱。你的 `stock1.html` 用的 `#kw`、`.search-result .result-item` 就属于这一类，在那个页面上可以，但要知道它的代价。

## 二、缩小范围，而不是挑第 N 个

页面上经常有很多"长得一样"的元素（每行都有"加入购物车"）。

- ✅ **链式**：`row.get_by_role("button", name="加入购物车")`，先找容器，再在容器里找。
- ✅ **filter**：`get_by_role("row").filter(has_text="耳机")`；`filter(has=子定位器)`；`filter(has_not_text=...)`。
- ✅ **and_ / or_**：组合条件，比如 `.and_(page.locator(":enabled"))`。
- ⚠️ `.first` / `.last` / `.nth(i)`：只有当"顺序本身就是被测内容"（例如第一条应该是销量最高的）时才用，否则一旦数据变化就会点错东西，而且点错了通常不报错。

> 判断标准：如果你写 `.nth(2)`，问自己——"第三个"是业务含义，还是我懒得找区分特征？

## 三、Strict mode：多个匹配时 Playwright 会报错，而不是乱选

`locator.click()`、`fill()` 这类**针对单个元素的操作**，如果定位器匹配到多个元素，会抛 `strict mode violation`。
这是好事：它在提醒你定位器不够精确。**不要看到报错就加 `.first` 压下去**，先搞清楚你到底要哪一个。
（`count()`、`all()`、`expect(...).to_have_count()` 这类面向多个元素的操作不受影响。）

## 四、Locator 是"懒"的，每次使用都会重新查找

- `page.get_by_role(...)` 只是一个"查找说明书"，不会立刻去找元素；真正执行 `click()` / `expect()` 时才查。
- 所以可以放心地把 locator 存进变量，DOM 变了之后它依然有效（这一点和 Selenium 的 `WebElement` 不同，不会 stale）。
- 但因此：**按钮的文字变了，之前用文字定位的 locator 就找不到了**（见 test_13：点"有用 (1)"之后变成"有用 (2)"），要用正则匹配稳定的那部分。

## 五、自动等待 + 网页优先断言（web-first assertion）

- 操作前，Playwright 会自动等元素：存在、可见、稳定、可点击、没被遮挡。
- 断言要用 `expect(locator).to_...`，它会重试直到成功或超时。
- ❌ `assert locator.inner_text() == "x"`：只读一次，读到旧值就失败，还容易引入 `sleep`。
- ✅ `expect(locator).to_have_text("x")`。
- 几乎不需要 `time.sleep` / `wait_for_timeout`。如果你觉得需要，通常是定位器或断言选错了。

## 六、特殊结构

- **iframe**：普通 locator 看不到 iframe 里面。先 `page.frame_locator("iframe[title='支付表单']")`，再在它上面继续定位。
- **Shadow DOM**：*open* 的 shadow root，`get_by_role` / `get_by_text` / CSS 默认可以穿透，不需要特殊写法。*closed* 的则不行。
- **可见性**：`get_by_text`、`get_by_placeholder` 会匹配隐藏元素，需要时加 `.locator("visible=true")` 或用 `expect(...).to_be_visible()` 断言。`get_by_role` 默认会忽略被隐藏（`display:none`、`aria-hidden`）的元素。

## 七、找不到元素时怎么排查

1. `python -m playwright codegen practice/locator_lab.html`：点页面，它会生成定位器代码（它推荐的通常就是上面的优先级）。
2. `print(page.aria_snapshot())`：打印无障碍树。你看到的 `button "登录"`、`textbox "用户名"`，就是 `get_by_role` 的名字来源。
3. `page.pause()`：打开 Inspector，可以在里面试定位器、高亮匹配到的元素。
4. 失败时看 trace：`python -m playwright show-trace test-results/<用例名>.zip`（你的 conftest 已经会保存）。

## 八、速查：什么时候用哪个

- 点按钮 / 链接 → `role` + `name`
- 填输入框 → `label`，其次 `placeholder`
- 验证页面提示 / 错误信息 → `role="alert"` / `role="status"`，其次 `text`
- 表格某一行 → `get_by_role("row").filter(has_text=...)`
- 列表里的某一项 → `get_by_role("listitem").filter(...)`
- 同名按钮在不同区域 → 先定位区域（`dialog`、`article`、`navigation`），再找按钮
- 没有任何可见特征 → 让开发加 `data-testid`，其次才是 CSS
