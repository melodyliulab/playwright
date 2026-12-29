"""Day 1 - B. 验证 my_conftest.py 中实现的基础 fixture。

完成 my_conftest.py 的 B1-B3 后运行：
python -m pytest day1_pytest/test_d1_implement.py -v
"""
from pathlib import Path

import pytest

MY_CONFTEST = Path(__file__).with_name("my_conftest.py")


@pytest.fixture
def my_conftest_source() -> str:
    return MY_CONFTEST.read_text(encoding="utf-8")


def test_b1_stock_fixture(run_inner, my_conftest_source):
    inner = '''
def test_stock(stock):
    assert stock == {"name": "平安银行", "code": "000001"}
    log(f"{stock['name']}:{stock['code']}")
'''
    result = run_inner({"test_b1": inner}, conftest=my_conftest_source)
    assert result.outcomes.get("passed") == 1
    assert result.log == ["平安银行:000001"]


def test_b2_fixture_dependency(run_inner, my_conftest_source):
    inner = '''
def test_search_url(search_url):
    assert search_url == "https://test.example.com/stocks/search"
    log(search_url)
'''
    result = run_inner({"test_b2": inner}, conftest=my_conftest_source)
    assert result.outcomes.get("passed") == 1
    assert result.log == ["https://test.example.com/stocks/search"]


def test_b3_yield_fixture_cleanup(run_inner, my_conftest_source):
    inner = '''
def test_managed_stock(managed_stock):
    assert managed_stock["code"] == "000001"
    log("test body")
'''
    result = run_inner({"test_b3": inner}, conftest=my_conftest_source)
    assert result.outcomes.get("passed") == 1
    assert result.log == [
        "setup managed stock",
        "test body",
        "cleanup managed stock",
    ]
