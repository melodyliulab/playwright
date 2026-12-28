"""Day 2 - C. 锁 (threading.Lock / RLock) 与"全局锁" GIL

先分清两个"全局锁":
  1) GIL (全局解释器锁): CPython 里同一时刻只有一个线程在执行 Python 字节码。
     -> CPU 密集型任务用多线程不会更快 (要用多进程); IO 密集型 (等网络/等浏览器) 多线程仍然有用。
     -> GIL 只保证单条字节码是原子的, 不保证 `x += 1` 这种"读-改-写"是原子的, 所以共享数据照样要加锁。
  2) 你自己加的锁 (threading.Lock): 保护一段"临界区", 同一时刻只让一个线程进入。
本文件练习第 2 种。测开场景: 多线程/多进程并行跑用例时, 共享的计数器、端口、测试账号、配置、文件。

运行: python -m pytest day2_python/test_d2_locks.py -v
"""
import os
import threading
import time
from contextlib import contextmanager

import pytest


class Boom(Exception):
    """测试专用异常 (不用 RuntimeError: NotImplementedError 是它的子类, 会让未实现的代码碰巧通过)"""


def run_threads(target, n, *args):
    """(已给出) 启动 n 个线程同时执行 target(*args), 全部结束后返回。"""
    threads = [threading.Thread(target=target, args=args) for _ in range(n)]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=10)
    assert not any(t.is_alive() for t in threads), "线程没有按时结束 (死锁了?)"


# ---------------------------------------------------------------------------
# L1  竞态条件: 线程不安全的计数器 vs 线程安全的计数器
#   UnsafeCounter (已给出): incr 是"读 -> 让出时间片 -> 写", 并发时会丢失更新。
#   实现 SafeCounter: 同样的 incr, 但用 threading.Lock 保护读-改-写。
# ---------------------------------------------------------------------------
class UnsafeCounter:
    def __init__(self):
        self.value = 0

    def incr(self):
        tmp = self.value
        time.sleep(0)  # 主动让出线程切换, 把竞态放大
        self.value = tmp + 1


class SafeCounter:
    def __init__(self):
        self.value = 0
        # >>> ANSWER | pass  # TODO: 创建一把锁
        self._lock = threading.Lock()
        # <<< ANSWER

    def incr(self):
        # >>> ANSWER | raise NotImplementedError  # TODO
        with self._lock:
            tmp = self.value
            time.sleep(0)
            self.value = tmp + 1
        # <<< ANSWER


def hammer(counter, per_thread=200):
    for _ in range(per_thread):
        counter.incr()


def test_l1_unsafe_counter_loses_updates():
    """演示: 不加锁会丢更新 (最多试 5 轮, 只要有一轮少于预期就说明竞态真实存在)。"""
    lost = False
    for _ in range(5):
        c = UnsafeCounter()
        run_threads(hammer, 8, c)
        if c.value < 8 * 200:
            lost = True
            break
    assert lost, "没有观察到丢失更新 (很少见, 重跑一次)"


def test_l1_safe_counter_is_exact():
    c = SafeCounter()
    run_threads(hammer, 8, c)
    assert c.value == 8 * 200


# ---------------------------------------------------------------------------
# L2  线程安全的资源池: PortPool(start, end)  (类似 xdist 并行时给每个 worker 分配不重复的端口)
#   allocate(): 返回一个当前没被占用的端口; 全部用完时抛 RuntimeError("no free port")
#   release(port): 归还端口
# ---------------------------------------------------------------------------
class PortPool:
    def __init__(self, start, end):
        # >>> ANSWER | raise NotImplementedError  # TODO
        self._free = list(range(start, end))
        self._lock = threading.Lock()
        # <<< ANSWER

    def allocate(self):
        # >>> ANSWER | raise NotImplementedError  # TODO
        with self._lock:
            if not self._free:
                raise RuntimeError("no free port")
            return self._free.pop(0)
        # <<< ANSWER

    def release(self, port):
        # >>> ANSWER | raise NotImplementedError  # TODO
        with self._lock:
            self._free.append(port)
        # <<< ANSWER


def test_l2_ports_are_unique_under_concurrency():
    pool = PortPool(9000, 9100)
    got, got_lock = [], threading.Lock()

    def worker():
        for _ in range(10):
            p = pool.allocate()
            with got_lock:
                got.append(p)

    run_threads(worker, 10)
    assert len(got) == 100 and len(set(got)) == 100
    with pytest.raises(RuntimeError, match="no free port"):
        pool.allocate()


def test_l2_release_makes_port_available_again():
    pool = PortPool(9000, 9001)
    p = pool.allocate()
    pool.release(p)
    assert pool.allocate() == p


# ---------------------------------------------------------------------------
# L3  线程安全的懒加载单例: get_config()  (双重检查锁)
#   第一次调用时才执行 _load() (很慢), 之后都返回同一个对象; 多线程同时第一次调用时, _load 也只能执行 1 次。
#   提示: 先在锁外检查一次 (快路径), 进锁后再检查一次。
# ---------------------------------------------------------------------------
_config = None
_config_lock = threading.Lock()
LOAD_COUNT = 0


def _load():
    global LOAD_COUNT
    time.sleep(0.05)  # 模拟读配置文件很慢
    LOAD_COUNT += 1
    return {"env": "test"}


def reset_config():
    global _config, LOAD_COUNT
    _config, LOAD_COUNT = None, 0


def get_config():
    global _config
    # >>> ANSWER | raise NotImplementedError  # TODO
    if _config is None:
        with _config_lock:
            if _config is None:
                _config = _load()
    return _config
    # <<< ANSWER


def test_l3_loads_once_and_shares_object():
    reset_config()
    results, results_lock = [], threading.Lock()

    def worker():
        c = get_config()
        with results_lock:
            results.append(c)

    run_threads(worker, 20)
    assert LOAD_COUNT == 1
    assert len(results) == 20 and all(r is results[0] for r in results)


# ---------------------------------------------------------------------------
# L4  可重入锁: Inventory
#   add(name, n): 加库存 (需要加锁);
#   add_many(pairs): 在持有锁的情况下, 批量调用 add (要求整批操作是一个整体)。
#   如果用普通 Lock, add_many 里再调用 add 会"自己等自己" -> 死锁。选对锁的类型。
# ---------------------------------------------------------------------------
class Inventory:
    def __init__(self):
        self.items = {}
        # >>> ANSWER | self._lock = None  # TODO: 选 Lock 还是 RLock?
        self._lock = threading.RLock()
        # <<< ANSWER

    def add(self, name, n):
        # >>> ANSWER | raise NotImplementedError  # TODO
        with self._lock:
            self.items[name] = self.items.get(name, 0) + n
        # <<< ANSWER

    def add_many(self, pairs):
        # >>> ANSWER | raise NotImplementedError  # TODO
        with self._lock:
            for name, n in pairs:
                self.add(name, n)
        # <<< ANSWER


def test_l4_reentrant_lock():
    inv = Inventory()
    t = threading.Thread(target=inv.add_many, args=([("键盘", 2), ("鼠标", 3), ("键盘", 1)],), daemon=True)
    t.start()
    t.join(timeout=2)
    assert not t.is_alive(), "死锁了: add_many 持有锁时再调用 add 在等同一把锁"
    assert inv.items == {"键盘": 3, "鼠标": 3}


# ---------------------------------------------------------------------------
# L5  死锁与加锁顺序: transfer(a, b, amount)
#   两个账户各有一把锁。线程 1 做 A->B, 线程 2 同时做 B->A: 如果各自"先锁自己的转出账户, 再锁对方",
#   就会互相等待 (死锁)。解决: 所有线程都按"固定的全局顺序"加锁, 比如按 id(account) 排序。
# ---------------------------------------------------------------------------
class Account:
    def __init__(self, balance):
        self.balance = balance
        self.lock = threading.Lock()


def transfer(src, dst, amount):
    # >>> ANSWER | raise NotImplementedError  # TODO: 按固定顺序加两把锁, 再转账
    first, second = sorted((src, dst), key=id)
    with first.lock, second.lock:
        src.balance -= amount
        dst.balance += amount
    # <<< ANSWER


def test_l5_no_deadlock_and_money_conserved():
    a, b = Account(1000), Account(1000)
    finished = []

    def a_to_b():
        for _ in range(300):
            transfer(a, b, 1)
        finished.append("a_to_b")

    def b_to_a():
        for _ in range(300):
            transfer(b, a, 1)
        finished.append("b_to_a")

    t1 = threading.Thread(target=a_to_b, daemon=True)
    t2 = threading.Thread(target=b_to_a, daemon=True)
    t1.start(), t2.start()
    t1.join(timeout=5), t2.join(timeout=5)
    assert not t1.is_alive() and not t2.is_alive(), "死锁了"
    assert sorted(finished) == ["a_to_b", "b_to_a"], "两个线程都应该完整执行完"
    assert a.balance + b.balance == 2000


# ---------------------------------------------------------------------------
# L6  上下文管理器 + 锁: file_lock(path, timeout, poll)  (跨进程的简易互斥, xdist 并行 setup 时常用)
#   进入时用 os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY) 抢锁文件:
#     这个调用是原子的, 文件已存在就抛 FileExistsError -> 表示别人持有锁, 等 poll 秒后重试。
#   超过 timeout 秒仍没抢到: 抛 TimeoutError。退出 (无论是否异常) 时删除锁文件。
# ---------------------------------------------------------------------------
@contextmanager
def file_lock(path, timeout=2.0, poll=0.01):
    # >>> ANSWER | raise NotImplementedError  # TODO
    deadline = time.monotonic() + timeout
    while True:
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.close(fd)
            break
        except FileExistsError:
            if time.monotonic() >= deadline:
                raise TimeoutError(f"抢不到锁: {path}")
            time.sleep(poll)
    try:
        yield
    finally:
        os.remove(path)
    # <<< ANSWER


def test_l6_file_lock_protects_critical_section(tmp_path):
    lock_path = str(tmp_path / "setup.lock")
    shared = {"n": 0}

    def worker():
        for _ in range(20):
            with file_lock(lock_path):
                tmp = shared["n"]
                time.sleep(0)
                shared["n"] = tmp + 1

    run_threads(worker, 6)
    assert shared["n"] == 120
    assert not os.path.exists(lock_path)  # 锁文件被清理了


def test_l6_file_lock_times_out_when_held(tmp_path):
    lock_path = str(tmp_path / "held.lock")
    with file_lock(lock_path):
        with pytest.raises(TimeoutError):
            with file_lock(lock_path, timeout=0.1):
                pass
    assert not os.path.exists(lock_path)


def test_l6_file_lock_released_on_exception(tmp_path):
    lock_path = str(tmp_path / "exc.lock")
    with pytest.raises(Boom):
        with file_lock(lock_path):
            raise Boom
    assert not os.path.exists(lock_path)
