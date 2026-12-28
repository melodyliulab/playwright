"""Day 2 - B. 装饰器 (以及它的各种坑)

运行: python -m pytest day2_python/test_d2_decorators.py -v
核心: @deco 就是 f = deco(f)。多层装饰器从下往上"包装", 调用时从上往下"进入"。
      带参数的装饰器 = 三层函数: 工厂(参数) -> 装饰器(函数) -> 包装函数(*args, **kwargs)。
"""
import functools
import time
import types

import pytest


class Boom(Exception):
    """测试专用异常 (不用 RuntimeError: NotImplementedError 是它的子类, 会让未实现的代码碰巧通过)"""


# ---------------------------------------------------------------------------
# D1  timer: 最基础的装饰器
#   被装饰函数每次调用后, 把耗时 (秒) 存到 wrapper.last_elapsed。参数和返回值原样透传。
#   必须用 functools.wraps 保留原函数的 __name__ 和 __doc__ (并且有 __wrapped__)。
# ---------------------------------------------------------------------------
def timer(func):
    # >>> ANSWER | raise NotImplementedError  # TODO
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            wrapper.last_elapsed = time.perf_counter() - start

    wrapper.last_elapsed = None
    return wrapper
    # <<< ANSWER


def test_d1_passes_args_and_result():
    @timer
    def add(a, b=0):
        return a + b

    assert add(1, b=2) == 3
    assert add.last_elapsed is not None


def test_d1_keeps_metadata():
    @timer
    def search():
        """查询股票"""

    assert search.__name__ == "search"
    assert search.__doc__ == "查询股票"
    assert hasattr(search, "__wrapped__")


def test_d1_records_time_even_if_raises():
    @timer
    def boom():
        raise Boom

    with pytest.raises(Boom):
        boom()
    assert boom.last_elapsed is not None


# ---------------------------------------------------------------------------
# D2  retry(times, exceptions, delay): 带参数的装饰器 (flaky 用例的经典兜底)
#   times = 总共最多尝试几次 (含第一次)。只有抛出 exceptions 里的异常才重试, 其他异常立刻抛出。
#   次数用完仍失败: 抛出"最后一次"的异常。成功就返回结果。失败后等待 delay 秒再试。
# ---------------------------------------------------------------------------
def retry(times=3, exceptions=(Exception,), delay=0):
    # >>> ANSWER | raise NotImplementedError  # TODO
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last = None
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last = e
                    if attempt < times - 1 and delay:
                        time.sleep(delay)
            raise last

        return wrapper

    return decorator
    # <<< ANSWER


def test_d2_succeeds_after_failures():
    calls = []

    @retry(times=3)
    def flaky():
        calls.append(1)
        if len(calls) < 3:
            raise ValueError(f"fail {len(calls)}")
        return "ok"

    assert flaky() == "ok"
    assert len(calls) == 3


def test_d2_raises_last_exception_after_exhausted():
    calls = []

    @retry(times=3)
    def always_fail():
        calls.append(1)
        raise ValueError(f"fail {len(calls)}")

    with pytest.raises(ValueError, match="fail 3"):
        always_fail()
    assert len(calls) == 3


def test_d2_only_retries_listed_exceptions():
    calls = []

    @retry(times=5, exceptions=(TimeoutError,))
    def wrong_kind():
        calls.append(1)
        raise KeyError("not retried")

    with pytest.raises(KeyError):
        wrong_kind()
    assert len(calls) == 1


def test_d2_keeps_metadata_and_args():
    @retry(times=2)
    def greet(name, punct="!"):
        """打招呼"""
        return f"hi {name}{punct}"

    assert greet("bob", punct="?") == "hi bob?"
    assert greet.__name__ == "greet" and greet.__doc__ == "打招呼"


# ---------------------------------------------------------------------------
# D3  预测: 多层装饰器的"装饰时"和"调用时"顺序。填 expected_decorate / expected_call。
# ---------------------------------------------------------------------------
def run_stacked():
    log = []

    def deco(tag):
        def decorator(fn):
            log.append(f"decorate {tag}")

            @functools.wraps(fn)
            def wrapper(*args, **kwargs):
                log.append(f"before {tag}")
                result = fn(*args, **kwargs)
                log.append(f"after {tag}")
                return result

            return wrapper

        return decorator

    @deco("A")
    @deco("B")
    def f():
        log.append("run f")

    decorated_log = list(log)  # 定义函数时 (还没调用) 已经发生的事
    f()
    return decorated_log, log[len(decorated_log):]


# >>> ANSWER | expected_decorate = expected_call = None  # TODO
expected_decorate = ["decorate B", "decorate A"]
expected_call = ["before A", "before B", "run f", "after B", "after A"]
# <<< ANSWER


def test_d3_predict_stacked_decorators():
    assert expected_decorate is not None and expected_call is not None, "先填写预测"
    assert run_stacked() == (expected_decorate, expected_call)


# ---------------------------------------------------------------------------
# D4  类实现的装饰器: CallCounter (进阶, 面试常考"类装饰器用在方法上为什么会坏")
#   @CallCounter 装饰函数后, 每次调用 .count 加 1, 并正常返回结果。
#   难点: 用在"类的方法"上时, self 必须被正确传入 -> 需要实现描述符协议 __get__。
#   提示: __get__(self, instance, owner): 通过实例访问时返回 types.MethodType(self, instance)。
#         还要 functools.update_wrapper(self, func) 保留元数据。
# ---------------------------------------------------------------------------
class CallCounter:
    def __init__(self, func):
        # >>> ANSWER | raise NotImplementedError  # TODO
        functools.update_wrapper(self, func)
        self.func = func
        self.count = 0
        # <<< ANSWER

    def __call__(self, *args, **kwargs):
        # >>> ANSWER | raise NotImplementedError  # TODO
        self.count += 1
        return self.func(*args, **kwargs)
        # <<< ANSWER

    def __get__(self, instance, owner=None):
        # >>> ANSWER | raise NotImplementedError  # TODO
        if instance is None:
            return self
        return types.MethodType(self, instance)
        # <<< ANSWER


def test_d4_on_plain_function():
    @CallCounter
    def add(a, b):
        return a + b

    assert add(1, 2) == 3 and add(3, 4) == 7
    assert add.count == 2
    assert add.__name__ == "add"


def test_d4_on_method():
    class Page:
        def __init__(self, title):
            self.title = title

        @CallCounter
        def describe(self, suffix=""):
            return f"{self.title}{suffix}"

    p = Page("首页")
    assert p.describe("!") == "首页!"  # 没有 __get__ 时, self 不会被传入, 这里会 TypeError
    assert p.describe() == "首页"
    assert Page.describe.count == 2


# ---------------------------------------------------------------------------
# D5  三个经典的坑, 各写一个正确版本
# ---------------------------------------------------------------------------
# D5a 闭包"晚绑定": 下面这样写会让三个函数都返回 i 最终的值 (2):
#       return [lambda x: x * i for i in range(3)]
#     实现 make_multipliers(), 返回 3 个函数, 第 i 个把参数乘以 i。
def make_multipliers():
    # >>> ANSWER | raise NotImplementedError  # TODO
    return [lambda x, i=i: x * i for i in range(3)]  # 用默认参数在定义时"固定"住 i
    # <<< ANSWER


def test_d5a_late_binding():
    assert [f(10) for f in make_multipliers()] == [0, 10, 20]


# D5b 可变默认参数: def add_item(item, bucket=[]) 会让所有调用共享同一个列表。
#     实现 add_item(item, bucket=None): 每次不传 bucket 都得到一个新列表, 返回追加后的列表。
def add_item(item, bucket=None):
    # >>> ANSWER | raise NotImplementedError  # TODO
    if bucket is None:
        bucket = []
    bucket.append(item)
    return bucket
    # <<< ANSWER


def test_d5b_mutable_default():
    assert add_item(1) == [1]
    assert add_item(2) == [2]
    shared = []
    add_item(1, shared), add_item(2, shared)
    assert shared == [1, 2]


# D5c 同时支持 @repeat 和 @repeat(times=3) 两种写法。
#     被装饰函数调用时, 执行 times 次 (默认 2 次), 返回所有结果的列表。
def repeat(func=None, *, times=2):
    # >>> ANSWER | raise NotImplementedError  # TODO
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            return [fn(*args, **kwargs) for _ in range(times)]

        return wrapper

    if func is not None:  # 没有括号的写法: @repeat
        return decorator(func)
    return decorator  # 带括号的写法: @repeat(times=3)
    # <<< ANSWER


def test_d5c_both_forms():
    counter = []

    @repeat
    def a():
        counter.append("a")
        return len(counter)

    @repeat(times=3)
    def b():
        counter.append("b")
        return len(counter)

    assert a() == [1, 2]
    assert b() == [3, 4, 5]
    assert a.__name__ == "a"


# ---------------------------------------------------------------------------
# D6  预测: 装饰器 + pytest。一个测试函数没有用 functools.wraps 的装饰器包装后, pytest 还能注入 fixture 吗?
#   填 expected_outcomes (pytest 的统计字典, 如 {"passed": 1, "failed": 1})。
# ---------------------------------------------------------------------------
def test_d6_predict_pytest_and_wraps(run_inner, check):
    inner = '''
import functools
import pytest

def bad_deco(fn):
    def wrapper(*args, **kwargs):
        return fn(*args, **kwargs)
    return wrapper

def good_deco(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        return fn(*args, **kwargs)
    return wrapper

@pytest.fixture
def val():
    return 1

@bad_deco
def test_bad(val):
    assert val == 1

@good_deco
def test_good(val):
    assert val == 1
'''
    # >>> ANSWER | expected_outcomes = None  # TODO
    expected_outcomes = {"passed": 1, "failed": 1}
    # <<< ANSWER
    check(run_inner({"test_d6": inner}).outcomes, expected_outcomes, "统计")
