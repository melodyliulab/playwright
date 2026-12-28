"""Day 2 - A. 上下文管理器 (with)

做法: 在每题的函数/类里实现, 下面的 test_ 开头的函数是评分用例 (不用改)。
运行: python -m pytest day2_python/test_d2_context_managers.py -v
核心: with 做了两件事 -> 进入时调用 __enter__ (返回值绑定给 as 后的变量); 离开时 *一定* 调用 __exit__。
      __exit__(exc_type, exc, tb) 返回真值 = 把异常"吞掉"; 返回假值/None = 异常继续往外抛。
"""
import os
import time
from contextlib import ExitStack, contextmanager

import pytest


class Boom(Exception):
    """测试专用异常 (不用 RuntimeError: NotImplementedError 是它的子类, 会让未实现的代码碰巧通过)"""


# ---------------------------------------------------------------------------
# CM1  类实现: Timer
#   with Timer() as t: ...   退出 with 后, t.elapsed 是耗时 (秒, float); 进入之前是 None。
#   即使 with 里面抛了异常, elapsed 也要被设置, 并且异常不能被吞掉。
# ---------------------------------------------------------------------------
class Timer:
    def __init__(self):
        self.elapsed = None

    def __enter__(self):
        # >>> ANSWER | raise NotImplementedError  # TODO
        self._start = time.perf_counter()
        return self
        # <<< ANSWER

    def __exit__(self, exc_type, exc, tb):
        # >>> ANSWER | raise NotImplementedError  # TODO
        self.elapsed = time.perf_counter() - self._start
        return False
        # <<< ANSWER


def test_cm1_timer_measures():
    with Timer() as t:
        assert t.elapsed is None
        time.sleep(0.05)
    assert 0.04 <= t.elapsed < 0.5


def test_cm1_timer_sets_elapsed_and_propagates_exception():
    t = Timer()
    with pytest.raises(ValueError):
        with t:
            raise ValueError("x")
    assert t.elapsed is not None


# ---------------------------------------------------------------------------
# CM2  类实现: Suppress(*exc_types)  (自己实现一个 contextlib.suppress 的增强版)
#   匹配指定异常类型 (包括子类) 时吞掉异常, 并把异常对象存进 .exception; 其他异常继续抛出。
#   没有异常时 .exception 是 None。
# ---------------------------------------------------------------------------
class Suppress:
    def __init__(self, *exc_types):
        self.exc_types = exc_types
        self.exception = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        # >>> ANSWER | raise NotImplementedError  # TODO
        if exc_type is not None and issubclass(exc_type, self.exc_types):
            self.exception = exc
            return True
        return False
        # <<< ANSWER


def test_cm2_suppresses_matching_exception():
    with Suppress(ValueError) as s:
        raise ValueError("bad")
    assert isinstance(s.exception, ValueError)


def test_cm2_matches_subclasses():
    with Suppress(LookupError) as s:  # KeyError 是 LookupError 的子类
        {}["missing"]
    assert isinstance(s.exception, KeyError)


def test_cm2_does_not_suppress_others():
    with pytest.raises(KeyError):
        with Suppress(ValueError):
            raise KeyError("k")


def test_cm2_no_exception():
    with Suppress(ValueError) as s:
        pass
    assert s.exception is None


# ---------------------------------------------------------------------------
# CM3  生成器实现: temp_env(**kv)  (用 @contextmanager)
#   进入时设置环境变量 (值转成 str), 退出时恢复: 原来有的恢复成原值, 原来没有的删除。
#   即使 with 里面抛异常也要恢复 (提示: try/finally), 并且异常继续抛出。
# ---------------------------------------------------------------------------
@contextmanager
def temp_env(**kv):
    # >>> ANSWER | raise NotImplementedError  # TODO
    saved = {k: os.environ.get(k) for k in kv}
    os.environ.update({k: str(v) for k, v in kv.items()})
    try:
        yield
    finally:
        for k, old in saved.items():
            if old is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = old
    # <<< ANSWER


def test_cm3_sets_and_restores(monkeypatch):
    monkeypatch.setenv("DRILL_OLD", "old")
    monkeypatch.delenv("DRILL_NEW", raising=False)
    with temp_env(DRILL_OLD="changed", DRILL_NEW=123):
        assert os.environ["DRILL_OLD"] == "changed"
        assert os.environ["DRILL_NEW"] == "123"
    assert os.environ["DRILL_OLD"] == "old"
    assert "DRILL_NEW" not in os.environ


def test_cm3_restores_on_exception(monkeypatch):
    monkeypatch.delenv("DRILL_NEW", raising=False)
    with pytest.raises(Boom):
        with temp_env(DRILL_NEW="x"):
            raise Boom("boom")
    assert "DRILL_NEW" not in os.environ


# ---------------------------------------------------------------------------
# CM4  ExitStack: open_all(paths)
#   同时打开多个文件, yield 出文件对象列表; 退出时全部关闭。
#   如果打开第 3 个文件失败 (比如不存在), 前面已经打开的也必须被关闭 (提示: ExitStack.enter_context)。
# ---------------------------------------------------------------------------
@contextmanager
def open_all(paths):
    # >>> ANSWER | raise NotImplementedError  # TODO
    with ExitStack() as stack:
        yield [stack.enter_context(open(p, encoding="utf-8")) for p in paths]
    # <<< ANSWER


def test_cm4_opens_and_closes_all(tmp_path):
    paths = []
    for i in range(3):
        p = tmp_path / f"f{i}.txt"
        p.write_text(str(i))
        paths.append(p)
    with open_all(paths) as files:
        assert [f.read() for f in files] == ["0", "1", "2"]
    assert all(f.closed for f in files)


def test_cm4_closes_already_opened_when_one_fails(tmp_path, monkeypatch):
    import builtins

    real_open, opened = builtins.open, []

    def spy_open(*args, **kwargs):
        f = real_open(*args, **kwargs)  # 找不到文件时这里会抛异常, 不会记录
        opened.append(f)
        return f

    monkeypatch.setattr(builtins, "open", spy_open)
    ok1, ok2 = tmp_path / "a.txt", tmp_path / "b.txt"
    ok1.write_text("a"), ok2.write_text("b")
    with pytest.raises(FileNotFoundError):
        with open_all([ok1, ok2, tmp_path / "missing.txt"]):
            pass
    assert len(opened) == 2 and all(f.closed for f in opened)


# ---------------------------------------------------------------------------
# CM5  结合你仓库 conftest.py 的写法: trace_on_failure(recorder, name)
#   recorder 有 start() 和 stop(save_as=None) 两个方法 (像 Playwright 的 context.tracing)。
#   进入时 recorder.start();
#   正常退出: recorder.stop(save_as=None)  (不保存);
#   with 里抛了异常: recorder.stop(save_as=name) (保存下来) 然后把异常继续抛出。
#   无论如何 stop 只能调用一次。
# ---------------------------------------------------------------------------
@contextmanager
def trace_on_failure(recorder, name):
    # >>> ANSWER | raise NotImplementedError  # TODO
    recorder.start()
    try:
        yield recorder
    except BaseException:
        recorder.stop(save_as=name)
        raise
    else:
        recorder.stop(save_as=None)
    # <<< ANSWER


class FakeRecorder:
    def __init__(self):
        self.calls = []

    def start(self):
        self.calls.append("start")

    def stop(self, save_as=None):
        self.calls.append(("stop", save_as))


def test_cm5_success_does_not_save():
    r = FakeRecorder()
    with trace_on_failure(r, "case1"):
        pass
    assert r.calls == ["start", ("stop", None)]


def test_cm5_failure_saves_and_reraises():
    r = FakeRecorder()
    with pytest.raises(AssertionError):
        with trace_on_failure(r, "case1"):
            assert False
    assert r.calls == ["start", ("stop", "case1")]


# ---------------------------------------------------------------------------
# CM6  预测: 多层 with 和"吞异常"。把预测写进 expected_1/2/3 (按顺序的字符串列表)。
#   CM(name, swallow) 进入时记 "enter 名字", 退出时记 "exit 名字 异常类名或None", 返回 swallow。
# ---------------------------------------------------------------------------
class CM:
    def __init__(self, name, log, swallow=False):
        self.name, self.log, self.swallow = name, log, swallow

    def __enter__(self):
        self.log.append(f"enter {self.name}")
        return self

    def __exit__(self, exc_type, exc, tb):
        self.log.append(f"exit {self.name} {exc_type.__name__ if exc_type else None}")
        return self.swallow


def scenario_1():
    log = []
    with CM("A", log):
        with CM("B", log, swallow=True):
            raise ValueError
        log.append("after B")
    log.append("done")
    return log


def scenario_2():
    log = []
    with CM("A", log, swallow=True):
        with CM("B", log):
            raise ValueError
        log.append("after B")
    log.append("done")
    return log


def scenario_3():
    log = []
    with CM("A", log), CM("B", log):  # 一个 with 写两个管理器
        log.append("body")
    return log


# >>> ANSWER | expected_1 = expected_2 = expected_3 = None  # TODO: 先预测再运行
expected_1 = ["enter A", "enter B", "exit B ValueError", "after B", "exit A None", "done"]
expected_2 = ["enter A", "enter B", "exit B ValueError", "exit A ValueError", "done"]
expected_3 = ["enter A", "enter B", "body", "exit B None", "exit A None"]
# <<< ANSWER


def test_cm6_predict_scenario_1():
    assert expected_1 is not None, "先填写预测 expected_1"
    assert scenario_1() == expected_1


def test_cm6_predict_scenario_2():
    assert expected_2 is not None, "先填写预测 expected_2"
    assert scenario_2() == expected_2


def test_cm6_predict_scenario_3():
    assert expected_3 is not None, "先填写预测 expected_3"
    assert scenario_3() == expected_3
