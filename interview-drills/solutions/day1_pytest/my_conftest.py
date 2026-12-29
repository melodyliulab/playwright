"""Day 1 - B. pytest 基础 fixture 参考实现。"""
import pytest


def log(msg):
    """供内层测试记录 fixture 和测试代码的执行情况。"""
    with open("log.txt", "a", encoding="utf-8") as f:
        f.write(str(msg) + "\n")


@pytest.fixture
def stock():
    return {"name": "平安银行", "code": "000001"}


@pytest.fixture
def base_url():
    return "https://test.example.com"


@pytest.fixture
def search_url(base_url):
    return f"{base_url}/stocks/search"


@pytest.fixture
def managed_stock():
    log("setup managed stock")
    yield {"name": "平安银行", "code": "000001"}
    log("cleanup managed stock")
