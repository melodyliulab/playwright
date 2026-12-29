"""Day 1 - A. pytest 基础题参考答案。"""


def test_p1_fixture_dependency_and_cleanup(run_inner, check):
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
    expected = [
        "setup user",
        "setup profile",
        "profile for Alex",
        "teardown profile",
        "teardown user",
    ]
    check(run_inner({"test_p1": inner}).log, expected)


def test_p2_function_and_module_scope(run_inner, check):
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
        "teardown module",
    ]
    check(run_inner({"test_p2": inner}).log, expected)


def test_p3_parametrize_cases(run_inner, check):
    inner = '''
import pytest

@pytest.mark.parametrize(
    "keyword, expected_count",
    [("平安银行", 1), ("银行", 2), ("不存在", 0)],
)
def test_search_count(keyword, expected_count):
    log(f"{keyword}: {expected_count}")
'''
    expected = ["平安银行: 1", "银行: 2", "不存在: 0"]
    check(run_inner({"test_p3": inner}).log, expected)


def test_p4_yield_cleanup_after_assertion_failure(run_inner, check):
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
    expected_log = ["setup resource", "test body", "teardown resource"]
    expected_outcomes = {"failed": 1}
    result = run_inner({"test_p4": inner})
    check(result.log, expected_log, "log")
    check(result.outcomes, expected_outcomes, "统计")
