"""Day 1 - A. pytest 基础题：fixture、作用域、参数化和清理。

先根据 pytest 的常见规则预测内层测试记录的日志，再运行验证。
运行单题: python -m pytest day1_pytest/test_d1_predict.py -k p1 -v
"""


from pickle import FALSE
from sre_constants import FAILURE


def test_p1_fixture_dependency_and_cleanup(run_inner, check):
    """fixture 通过参数注入；依赖先 setup，清理时依赖使用者先 teardown。"""
    inner = '''
import pytest

@pytest.fixture
def user():
    log("setup user")
    yield {"name": "Alex"}
    log("teardown user")

@pytest.fixture
def profile(user):
    log("setup profile")
    yield f"profile for {user['name']}"
    log("teardown profile")

def test_profile(profile):
    log(profile)
'''
    expected = ["setup user", "setup profile", "profile for Alex", "teardown profile", "teardown user"]  # TODO: 预测 setup、测试和 teardown 的日志
    check(run_inner({"test_p1": inner}).log, expected)


def test_p2_function_and_module_scope(run_inner, check):
    """function fixture 每个测试各创建一次；module fixture 在同一文件中复用。"""
    inner = '''
import pytest

@pytest.fixture(scope="module")
def shared_data():
    log("setup module")
    yield "shared"
    log("teardown module")

@pytest.fixture
def fresh_data():
    log("setup function")
    yield "fresh"
    log("teardown function")

def test_first(shared_data, fresh_data):
    log("test first")

def test_second(shared_data, fresh_data):
    log("test second")
'''
    expected = [
            "setup module", 
            "setup function", 
            "test first", 
            "teardown function", 
            "setup function", 
            "test second", 
            "teardown function", 
            "teardown module"]  # TODO: 预测两个测试期间 fixture 的创建和清理
    check(run_inner({"test_p2": inner}).log, expected)


def test_p3_parametrize_cases(run_inner, check):
    """parametrize 会用多组输入分别运行同一个测试函数。"""
    inner = '''
import pytest

@pytest.mark.parametrize(
    "keyword, expected_count",
    [("平安银行", 1), ("银行", 2), ("不存在", 0)],
)
def test_search_count(keyword, expected_count):
    log(f"{keyword}: {expected_count}")
'''
    expected = ["平安银行: 1", "银行: 2", "不存在: 0"]  # TODO: 写出每组参数运行时记录的内容
    check(run_inner({"test_p3": inner}).log, expected)


def test_p4_yield_cleanup_after_assertion_failure(run_inner, check):
    """测试断言失败时，已正常进入的 yield fixture 仍会执行清理。"""
    inner = '''
import pytest

@pytest.fixture
def resource():
    log("setup resource")
    yield
    log("teardown resource")

def test_failure(resource):
    log("test body")
    assert 1 == 2
'''
    expected_log = ["setup resource", "test body", "teardown resource"]  # TODO: 预测清理是否会运行
    expected_outcomes = {"failed": 1}  # TODO: 预测 pytest 的测试结果统计
    result = run_inner({"test_p4": inner})
    check(result.log, expected_log, "log")
    check(result.outcomes, expected_outcomes, "统计")
