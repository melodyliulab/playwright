"""Day 1 - B. 你要实现的 fixture / parametrize / hook 都写在这个文件里。

test_d1_implement.py 会把这个文件当作一个 conftest.py, 放进"内层 pytest"里运行一批给定的用例, 再检查结果。
所以这里写的就是真正的 conftest 代码。每一题上面的注释说明要求。
"""
import pytest


def log(msg):
    """(已给出) 内层用例用来记录发生了什么。"""
    with open("log.txt", "a", encoding="utf-8") as f:
        f.write(str(msg) + "\n")


# ---------------------------------------------------------------------------
# B1  fixture 工厂 + 清理
#   stock_factory 返回一个函数 make(name, code) -> {"name": ..., "code": ...}。
#   用例结束时, 对每个创建过的股票, 按"创建的相反顺序"执行 log(f"cleanup {name}")。
# ---------------------------------------------------------------------------
# >>> ANSWER | @pytest.fixture\ndef stock_factory():\n    raise NotImplementedError  # TODO
@pytest.fixture
def stock_factory():
    created = []

    def make(name, code):
        stock = {"name": name, "code": code}
        created.append(stock)
        return stock

    yield make
    for stock in reversed(created):
        log(f"cleanup {stock['name']}")
# <<< ANSWER


# ---------------------------------------------------------------------------
# B2  parametrize 数据表
#   build_search_params() 返回 3 个 pytest.param, 每个的值是 (关键字, 期望条数):
#     ("包钢股份", 1)  id="精确"
#     ("股份", 198)    id="模糊"
#     ("万科a", 1)     id="大小写", 并且标记 xfail (reason 随便写, 比如"页面区分大小写")
# ---------------------------------------------------------------------------
# >>> ANSWER | def build_search_params():\n    raise NotImplementedError  # TODO
def build_search_params():
    return [
        pytest.param("包钢股份", 1, id="精确"),
        pytest.param("股份", 198, id="模糊"),
        pytest.param("万科a", 1, id="大小写", marks=pytest.mark.xfail(reason="页面区分大小写")),
    ]
# <<< ANSWER


# ---------------------------------------------------------------------------
# B3  间接参数化 (indirect)
#   fixture stock(request): request.param 是股票名称, 返回 (名称, 代码) 元组。
#   代码表: 包钢股份 -> 600010, 同济堂 -> 600090。
#   fixture 清理时 log(f"release {名称}")。
# ---------------------------------------------------------------------------
CODES = {"包钢股份": "600010", "同济堂": "600090"}


# >>> ANSWER | @pytest.fixture\ndef stock(request):\n    raise NotImplementedError  # TODO
@pytest.fixture
def stock(request):
    name = request.param
    yield name, CODES[name]
    log(f"release {name}")
# <<< ANSWER


# ---------------------------------------------------------------------------
# B4 + B5  命令行选项 / 标记 / 收集阶段
#   pytest_addoption: 添加
#       --env       取值只能是 test 或 staging, 默认 test
#       --runslow   开关 (store_true)
#   fixture base_url: 根据 --env 返回 {"test": "http://test.local", "staging": "http://staging.local"} 中对应的地址
#   pytest_configure: 注册 slow 标记 (这样 --strict-markers 下 @pytest.mark.slow 不会报错)
#   pytest_collection_modifyitems:
#       1) 没有 --runslow 时, 给带 slow 标记的用例加 skip (reason 写 "需要 --runslow")
#       2) 带 smoke 标记的用例排在最前面, 其余保持原来的相对顺序
# ---------------------------------------------------------------------------
# >>> ANSWER | def pytest_addoption(parser):\n    pass  # TODO
def pytest_addoption(parser):
    parser.addoption("--env", action="store", default="test", choices=["test", "staging"])
    parser.addoption("--runslow", action="store_true", default=False)
# <<< ANSWER


# >>> ANSWER | @pytest.fixture\ndef base_url(request):\n    raise NotImplementedError  # TODO
@pytest.fixture
def base_url(request):
    urls = {"test": "http://test.local", "staging": "http://staging.local"}
    return urls[request.config.getoption("--env")]
# <<< ANSWER


# >>> ANSWER | def pytest_configure(config):\n    pass  # TODO
def pytest_configure(config):
    config.addinivalue_line("markers", "slow: 慢用例")
# <<< ANSWER


# >>> ANSWER | def pytest_collection_modifyitems(config, items):\n    pass  # TODO
def pytest_collection_modifyitems(config, items):
    if not config.getoption("--runslow"):
        skip_slow = pytest.mark.skip(reason="需要 --runslow")
        for item in items:
            if item.get_closest_marker("slow"):
                item.add_marker(skip_slow)
    items.sort(key=lambda item: 0 if item.get_closest_marker("smoke") else 1)  # sort 是稳定排序
# <<< ANSWER


# ---------------------------------------------------------------------------
# B6  makereport 钩子 + 失败记录 + 汇总行
#   pytest_runtest_makereport (hookwrapper): 把每个阶段的报告挂到 item 上, 即 item.rep_setup / rep_call / rep_teardown
#       (和你仓库根目录 conftest.py 里的写法一样)
#   fixture failure_logger (autouse): 用例结束后, 如果 call 阶段失败了, log(f"FAILED {用例名}")
#   pytest_terminal_summary: 在终端末尾输出一行 "总计: {通过数} 通过, {失败数} 失败"
#       提示: terminalreporter.stats.get("passed", []) / "failed"; 输出用 terminalreporter.write_line
# ---------------------------------------------------------------------------
# >>> ANSWER | @pytest.hookimpl(hookwrapper=True)\ndef pytest_runtest_makereport(item, call):\n    yield  # TODO: 先 outcome = yield, 再取 report
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)
# <<< ANSWER


# >>> ANSWER | @pytest.fixture(autouse=True)\ndef failure_logger(request):\n    yield  # TODO
@pytest.fixture(autouse=True)
def failure_logger(request):
    yield
    if request.node.rep_call.failed:
        log(f"FAILED {request.node.name}")
# <<< ANSWER


# >>> ANSWER | def pytest_terminal_summary(terminalreporter):\n    pass  # TODO
def pytest_terminal_summary(terminalreporter):
    passed = len(terminalreporter.stats.get("passed", []))
    failed = len(terminalreporter.stats.get("failed", []))
    terminalreporter.write_line(f"总计: {passed} 通过, {failed} 失败")
# <<< ANSWER
