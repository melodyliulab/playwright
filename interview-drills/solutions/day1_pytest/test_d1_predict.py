"""Day 1 - A. 预测输出 (面试最爱问的"这段代码会按什么顺序输出?")

做法: 每题有一段"内层 pytest 代码" (INNER), 它运行时会用 log() 记下发生的事。
      你只需要把预测的结果填进 expected (按发生顺序的字符串列表), 然后运行验证。
规则: 先想、先写, 再运行; 不对的话看提示再想, 不要直接抄答案。
运行单题: python -m pytest day1_pytest/test_d1_predict.py -k p1 -v
"""


def test_p1_fixture_order_and_teardown(run_inner, check):
    """fixture 的创建顺序、依赖、yield 之后的清理顺序。
    提示: 参数列表从左到右; 依赖先于使用者; 清理和创建的顺序相反。"""
    inner = '''
import pytest

@pytest.fixture
def a():
    log("setup a"); yield; log("teardown a")

@pytest.fixture
def b(a):
    log("setup b"); yield; log("teardown b")

@pytest.fixture
def c():
    log("setup c"); yield; log("teardown c")

def test_x(c, b):
    log("test x")
'''
    # >>> ANSWER | expected = None  # TODO: 填 log 的行, 例如 ["setup c", ...]
    expected = [
        "setup c", "setup a", "setup b",
        "test x",
        "teardown b", "teardown a", "teardown c",
    ]
    # <<< ANSWER
    check(run_inner({"test_p1": inner}).log, expected)


def test_p2_fixture_scope(run_inner, check):
    """function / module / session 三种作用域, 在 2 个文件 3 个用例里分别创建几次?
    提示: 文件按字母序执行; 高作用域先创建、后清理; module 作用域在每个文件各一份。"""
    conftest = '''
import pytest

@pytest.fixture(scope="session")
def s():
    log("setup session"); yield; log("teardown session")

@pytest.fixture(scope="module")
def m():
    log("setup module"); yield; log("teardown module")

@pytest.fixture
def f():
    log("setup function"); yield; log("teardown function")
'''
    files = {
        "test_m1": '''
def test_t1(f, m, s):
    log("t1")

def test_t2(f, m, s):
    log("t2")
''',
        "test_m2": '''
def test_t3(f, m, s):
    log("t3")
''',
    }
    # >>> ANSWER | expected = None  # TODO
    expected = [
        "setup session", "setup module", "setup function", "t1", "teardown function",
        "setup function", "t2", "teardown function",
        "teardown module",
        "setup module", "setup function", "t3", "teardown function", "teardown module",
        "teardown session",
    ]
    # <<< ANSWER
    check(run_inner(files, conftest=conftest).log, expected)


def test_p3_autouse(run_inner, check):
    """autouse 的 fixture 不用显式请求也会运行。它和显式请求的 fixture 谁先?
    提示: 先看作用域 (大的先), 同作用域里 autouse 先于显式请求的。"""
    inner = '''
import pytest

@pytest.fixture
def x():
    log("setup x"); yield; log("teardown x")

@pytest.fixture(autouse=True)
def auto_f():
    log("setup auto_f"); yield; log("teardown auto_f")

@pytest.fixture(scope="module", autouse=True)
def auto_m():
    log("setup auto_m"); yield; log("teardown auto_m")

def test_one(x):
    log("test one")
'''
    # >>> ANSWER | expected = None  # TODO
    expected = [
        "setup auto_m", "setup auto_f", "setup x",
        "test one",
        "teardown x", "teardown auto_f", "teardown auto_m",
    ]
    # <<< ANSWER
    check(run_inner({"test_p3": inner}).log, expected)


def test_p4_stacked_parametrize(run_inner, check):
    """两个 parametrize 叠在一起, 用例按什么顺序执行? (log 里记录的是 f"{x}{y}")
    提示: 离函数最近的 (最下面的) 装饰器, 变化得最慢还是最快?"""
    inner = '''
import pytest

@pytest.mark.parametrize("x", [0, 1])
@pytest.mark.parametrize("y", ["a", "b"])
def test_t(x, y):
    log(f"{x}{y}")
'''
    # >>> ANSWER | expected = None  # TODO
    expected = ["0a", "1a", "0b", "1b"]
    # <<< ANSWER
    check(run_inner({"test_p4": inner}).log, expected)


def test_p5_fixture_setup_failure(run_inner, check):
    """fixture 在 setup 阶段抛异常会怎样? 已经创建好的依赖会清理吗? 用例是失败还是错误?
    expected_log 是 log 行; expected_outcomes 是 pytest 的统计, 如 {"passed": 1, "failed": 1}。"""
    inner = '''
import pytest

@pytest.fixture
def a():
    log("setup a"); yield; log("teardown a")

@pytest.fixture
def b(a):
    log("setup b")
    raise RuntimeError("boom")
    yield
    log("teardown b")

def test_1(b):
    log("test 1")

def test_2(a):
    log("test 2")
'''
    # >>> ANSWER | expected_log = None; expected_outcomes = None  # TODO
    expected_log = ["setup a", "setup b", "teardown a", "setup a", "test 2", "teardown a"]
    expected_outcomes = {"errors": 1, "passed": 1}
    # <<< ANSWER
    inner_run = run_inner({"test_p5": inner})
    check(inner_run.log, expected_log, "log")
    check(inner_run.outcomes, expected_outcomes, "统计")


def test_p6_fixture_override(run_inner, check):
    """fixture 的覆盖: 测试文件里重新定义同名 fixture, 或者用 parametrize 同名参数, 会影响 conftest 里依赖它的其他 fixture 吗?
    提示: 依赖是"从请求它的那个用例"的视角去查找的。"""
    conftest = '''
import pytest

@pytest.fixture
def name():
    return "conftest"

@pytest.fixture
def greeting(name):
    return f"hi {name}"
'''
    files = {"test_p6": '''
import pytest

@pytest.fixture
def name():
    return "module"

def test_a(name, greeting):
    log(name); log(greeting)

@pytest.mark.parametrize("name", ["param"])
def test_b(name, greeting):
    log(name); log(greeting)
'''}
    # >>> ANSWER | expected = None  # TODO
    expected = ["module", "hi module", "param", "hi param"]
    # <<< ANSWER
    check(run_inner(files, conftest=conftest).log, expected)


def test_p7_param_fixture_grouping(run_inner, check):
    """module 作用域的参数化 fixture: pytest 会重排用例, 让同一个参数的用例连在一起 (少创建几次)。
    如果把 scope 改成 function (默认), 顺序会变成什么? 这里先预测 module 作用域的顺序。"""
    inner = '''
import pytest

@pytest.fixture(scope="module", params=["A", "B"])
def env(request):
    log(f"setup {request.param}")
    yield request.param
    log(f"teardown {request.param}")

def test_1(env):
    log(f"t1 {env}")

def test_2(env):
    log(f"t2 {env}")
'''
    # >>> ANSWER | expected = None  # TODO
    expected = [
        "setup A", "t1 A", "t2 A", "teardown A",
        "setup B", "t1 B", "t2 B", "teardown B",
    ]
    # <<< ANSWER
    check(run_inner({"test_p7": inner}).log, expected)
