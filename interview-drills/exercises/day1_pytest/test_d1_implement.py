"""Day 1 - B. 动手实现 (评分用例: 不用改这个文件, 去 my_conftest.py 里实现)

流程: 读 my_conftest.py 里 B1 的说明 -> 实现 -> 运行对应的这里的用例 -> 通过再做下一题。
运行单题: python -m pytest day1_pytest/test_d1_implement.py -k b1 -v
"""
import importlib.util
from pathlib import Path

import pytest

MY_CONFTEST = Path(__file__).with_name("my_conftest.py")


@pytest.fixture
def my_conftest_source() -> str:
    return MY_CONFTEST.read_text(encoding="utf-8")


def load_my_module():
    spec = importlib.util.spec_from_file_location("my_conftest_module", MY_CONFTEST)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module from {MY_CONFTEST}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_b1_fixture_factory_and_cleanup(run_inner, my_conftest_source):
    inner = '''
def test_make(stock_factory):
    a = stock_factory("包钢股份", "600010")
    b = stock_factory("同济堂", "600090")
    assert a == {"name": "包钢股份", "code": "600010"}
    assert b["code"] == "600090"
    log("test body done")
'''
    run = run_inner({"test_b1": inner}, conftest=my_conftest_source)
    assert run.outcomes.get("passed") == 1
    assert run.log == ["test body done", "cleanup 同济堂", "cleanup 包钢股份"]  # 清理顺序和创建顺序相反


def test_b2_parametrize_table():
    params = load_my_module().build_search_params()
    assert [p.id for p in params] == ["精确", "模糊", "大小写"]
    assert [p.values for p in params] == [("包钢股份", 1), ("股份", 198), ("万科a", 1)]
    assert [bool(p.marks) for p in params] == [False, False, True]
    assert params[2].marks[0].name == "xfail"


def test_b3_indirect_parametrize(run_inner, my_conftest_source):
    inner = '''
import pytest

@pytest.mark.parametrize("stock", ["包钢股份", "同济堂"], indirect=True)
def test_s(stock):
    log(f"{stock[0]}={stock[1]}")
'''
    run = run_inner({"test_b3": inner}, conftest=my_conftest_source)
    assert run.outcomes.get("passed") == 2
    assert run.log == ["包钢股份=600010", "release 包钢股份", "同济堂=600090", "release 同济堂"]


@pytest.mark.parametrize(
    "args, expected_url",
    [([], "http://test.local"), (["--env", "staging"], "http://staging.local")],
    ids=["默认环境", "指定staging"],
)
def test_b4_env_option_and_base_url(run_inner, my_conftest_source, args, expected_url):
    inner = '''
def test_url(base_url):
    log(base_url)
'''
    run = run_inner({"test_b4": inner}, *args, conftest=my_conftest_source)
    assert run.log == [expected_url]


def test_b4_env_option_rejects_unknown_value(run_inner, my_conftest_source):
    inner = "def test_nothing():\n    pass\n"
    run = run_inner({"test_b4x": inner}, "--env", "prod", conftest=my_conftest_source)
    assert run.result.ret != 0  # choices 限制了取值, 命令行参数错误
    assert any("invalid choice" in line for line in run.result.stderr.lines)


_COLLECT_INNER = '''
import pytest

def test_a():
    log("a")

@pytest.mark.smoke
def test_b():
    log("b")

@pytest.mark.slow
def test_c():
    log("c")

@pytest.mark.smoke
def test_d():
    log("d")
'''


def test_b5_slow_skipped_and_smoke_first(run_inner, my_conftest_source):
    run = run_inner({"test_b5": _COLLECT_INNER}, "--strict-markers", conftest=my_conftest_source)
    assert run.log == ["b", "d", "a"]  # smoke 在前, slow 被跳过
    assert run.outcomes.get("skipped") == 1


def test_b5_runslow_includes_slow(run_inner, my_conftest_source):
    run = run_inner({"test_b5": _COLLECT_INNER}, "--strict-markers", "--runslow", conftest=my_conftest_source)
    assert run.log == ["b", "d", "a", "c"]
    assert "skipped" not in run.outcomes


def test_b6_failure_logger_and_summary(run_inner, my_conftest_source):
    inner = '''
def test_good():
    assert True

def test_bad():
    assert False

def test_good_too():
    assert 1 + 1 == 2
'''
    run = run_inner({"test_b6": inner}, conftest=my_conftest_source)
    assert run.outcomes == {"passed": 2, "failed": 1}
    assert run.log == ["FAILED test_bad"]
    run.result.stdout.fnmatch_lines(["*总计: 2 通过, 1 失败*"])
