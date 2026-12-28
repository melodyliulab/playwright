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
@pytest.fixture
def stock_factory():
    raise NotImplementedError  # TODO


# ---------------------------------------------------------------------------
# B2  parametrize 数据表
#   build_search_params() 返回 3 个 pytest.param, 每个的值是 (关键字, 期望条数):
#     ("包钢股份", 1)  id="精确"
#     ("股份", 198)    id="模糊"
#     ("万科a", 1)     id="大小写", 并且标记 xfail (reason 随便写, 比如"页面区分大小写")
# ---------------------------------------------------------------------------
def build_search_params():
    raise NotImplementedError  # TODO


# ---------------------------------------------------------------------------
# B3  间接参数化 (indirect)
#   fixture stock(request): request.param 是股票名称, 返回 (名称, 代码) 元组。
#   代码表: 包钢股份 -> 600010, 同济堂 -> 600090。
#   fixture 清理时 log(f"release {名称}")。
# ---------------------------------------------------------------------------
CODES = {"包钢股份": "600010", "同济堂": "600090"}


@pytest.fixture
def stock(request):
    raise NotImplementedError  # TODO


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
def pytest_addoption(parser):
    pass  # TODO


@pytest.fixture
def base_url(request):
    raise NotImplementedError  # TODO


def pytest_configure(config):
    pass  # TODO


def pytest_collection_modifyitems(config, items):
    pass  # TODO


# ---------------------------------------------------------------------------
# B6  makereport 钩子 + 失败记录 + 汇总行
#   pytest_runtest_makereport (hookwrapper): 把每个阶段的报告挂到 item 上, 即 item.rep_setup / rep_call / rep_teardown
#       (和你仓库根目录 conftest.py 里的写法一样)
#   fixture failure_logger (autouse): 用例结束后, 如果 call 阶段失败了, log(f"FAILED {用例名}")
#   pytest_terminal_summary: 在终端末尾输出一行 "总计: {通过数} 通过, {失败数} 失败"
#       提示: terminalreporter.stats.get("passed", []) / "failed"; 输出用 terminalreporter.write_line
# ---------------------------------------------------------------------------
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    yield  # TODO: 先 outcome = yield, 再取 report


@pytest.fixture(autouse=True)
def failure_logger(request):
    yield  # TODO


def pytest_terminal_summary(terminalreporter):
    pass  # TODO
