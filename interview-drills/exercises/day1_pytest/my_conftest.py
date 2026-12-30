"""Day 1 - B. 实现 pytest 基础 fixture。

test_d1_implement.py 会把本文件作为内层 pytest 的 conftest.py 使用。
完成每个 fixture 后，运行对应的 B 题验证。
"""
import pytest


def log(msg):
    """供内层测试记录 fixture 和测试代码的执行情况。"""
    with open("log.txt", "a", encoding="utf-8") as f:
        f.write(str(msg) + "\n")


# B1: 提供一份股票数据，供测试函数通过参数请求。
@pytest.fixture
def stock():
    return {"name": "平安银行", "code": "000001"}
    #raise NotImplementedError  # TODO: 返回包含 name 和 code 的字典

# B2: 通过 fixture 参数声明依赖，拼出股票搜索页的 URL。
@pytest.fixture
def base_url():
    return "https://test.example.com/"
   #raise NotImplementedError  # TODO: 返回测试环境的基础 URL


@pytest.fixture
def search_url(base_url):
    return base_url + "stocks/search"
    #raise NotImplementedError  # TODO: 返回基础 URL 下的 /stocks/search


# B3: 使用 yield 管理资源，并在测试完成后记录清理。
@pytest.fixture
def managed_stock():
    log("setup managed stock")
    yield{"code": "000001"}
    log("cleanup managed stock")
    raise NotImplementedError  # TODO: yield 股票数据并记录 setup / cleanup
