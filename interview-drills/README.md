# 测开面试练习：7 天复习计划

这套练习覆盖 pytest、Python 常见机制和基础算法，结合测试开发场景练习 fixture、tracing、并发与用例分析。建议每天学习约 90 分钟；时间紧时可跳过标注为“选做”的题。

## 目录与使用方式

| 目录 | 用途 |
|---|---|
| `exercises/` | 练习版。按题目说明完成 `TODO` 或替换 `NotImplementedError`。 |
| `solutions/` | 参考实现。先独立思考；卡住或完成后再对照。 |

从仓库根目录运行以下命令：

```powershell
cd interview-drills/exercises
python -m pip install pytest

# 运行单题
python -m pytest day1_pytest/test_d1_predict.py -k "p1 or p2" -v

# 运行一天的练习
python -m pytest day2_python -v
```

算法练习中的 NumPy 对拍是可选的；常规练习只需安装 pytest。`exercises/pytest.ini` 只作用于练习目录，不会覆盖仓库根目录的 pytest 配置。

练习版包含待完成项，未实现前出现失败是预期行为。建议按“读题 → 预测或设计 → 编写 → 运行 → 看失败信息”的顺序练习；卡住约 20 分钟后再看参考实现，看完合上文件并自己重新写一遍。

## 每日学习节奏

每天约 90 分钟：

- **前 10 分钟**：回顾前一天的检查点。Day 1 用这段时间阅读下面的 fixture 速读。
- **中间 65 分钟**：完成当天练习。预测题先写下预期，再运行验证。
- **最后 15 分钟**：对照参考实现，口头回答当天的检查点。

## 7 天学习计划

### Day 1：pytest 基础与 fixture

**Fixture 速读**

- **作用域**：`function` 是默认值，每个测试函数各自创建；`module` 在同一个测试文件中的测试间复用；`session` 在一次 pytest 测试会话中复用。作用域越大，复用时间通常越长。
- **依赖注入**：测试或 fixture 通过参数名请求 fixture，例如 `def test_search(page)`。fixture 也可以通过参数依赖其他 fixture。
- **清理资源**：使用 `yield` 的 fixture 在 `yield` 前准备资源，在 `yield` 后清理资源。测试断言失败时，已进入的 fixture 仍会执行清理。
- **顺序原则**：依赖先于使用它的 fixture 建立，清理时依赖使用者先清理。不要依赖互相独立的 fixture 的参数顺序。

| 时间 | 学习内容 |
|---|---|
| 10 分钟 | 阅读本节速读，回想 fixture 的 setup 和 teardown。 |
| 35 分钟 | `day1_pytest/test_d1_predict.py`：P1–P4，练习 fixture 注入、作用域、参数化和失败后的清理。 |
| 35 分钟 | `day1_pytest/my_conftest.py`：完成 B1–B3 基础 fixture，并运行 `test_d1_implement.py` 验证。 |
| 10 分钟 | 口头复述 fixture 如何复用和清理。 |
| 10 分钟 | 回答检查点，并记录不确定的地方。 |

```powershell
python -m pytest day1_pytest/test_d1_predict.py -v
python -m pytest day1_pytest/test_d1_implement.py -v
```

**检查点**：fixture 如何注入到测试函数？`function` 和 `module` scope 有什么区别？`yield` 后的代码何时执行？如何用 `parametrize` 覆盖多组输入？

### Day 2：pytest 实战巩固

| 时间 | 学习内容 |
|---|---|
| 10 分钟 | 回顾 Day 1 检查点。 |
| 25 分钟 | 用 `@pytest.mark.parametrize` 为一个已有的纯函数或页面行为补充多组输入。 |
| 25 分钟 | 找一个测试中重复的准备步骤，提取成 fixture；确认测试仍能独立运行。 |
| 20 分钟 | 练习用 `-k` 选择测试，并从失败信息中定位断言或 fixture 问题。 |
| 10 分钟 | 对照 `solutions/day1_pytest/`，口头解释 fixture 和参数化的取舍。 |

**检查点**：什么时候适合用 fixture？什么时候适合用 `parametrize`？测试失败时如何从 pytest 输出中找到失败原因？

### Day 3：上下文管理器

| 时间 | 学习内容 |
|---|---|
| 10 分钟 | 回顾 Day 2 检查点。 |
| 45 分钟 | `day2_python/test_d2_context_managers.py`：CM1（Timer）、CM2（Suppress）、CM3（`temp_env`）。 |
| 20 分钟 | CM5（失败时保存 trace）与 CM6（多层 `with` 预测）。CM4 ExitStack 选做。 |
| 15 分钟 | 对照 `solutions/day2_python/test_d2_context_managers.py`，回答检查点。 |

**检查点**：`__exit__` 返回 `True` 会怎样？`__enter__` 抛异常时会调用 `__exit__` 吗？`@contextmanager` 为什么通常需要 `try/finally`？

### Day 4：装饰器及其常见问题

| 时间 | 学习内容 |
|---|---|
| 10 分钟 | 回顾 Day 3 检查点。 |
| 50 分钟 | `day2_python/test_d2_decorators.py`：D1（计时与 `wraps`）、D2（retry）、D3（装饰器叠加顺序）、D5（常见问题）。 |
| 15 分钟 | D6（`wraps` 与 pytest fixture 注入）。D4 类装饰器和 `__get__` 选做。 |
| 15 分钟 | 对照 `solutions/day2_python/test_d2_decorators.py`，复述装饰器的行为与常见问题。 |

**检查点**：`@deco` 等价于什么？带参数的装饰器为什么通常有三层？不使用 `functools.wraps` 会造成什么影响，尤其对 pytest 有什么影响？

### Day 5：锁与并发

| 时间 | 学习内容 |
|---|---|
| 10 分钟 | 回顾 Day 4 检查点。 |
| 20 分钟 | 阅读 L1 的题目说明并完成竞态与 `SafeCounter`。 |
| 45 分钟 | L2（线程安全资源池）、L3（双重检查锁）、L4（`RLock`）、L5（死锁与固定加锁顺序）。L6 文件锁选做。 |
| 15 分钟 | 对照 `solutions/day2_python/test_d2_locks.py`，回答检查点。 |

**检查点**：GIL 能保证 `x += 1` 线程安全吗？`Lock` 和 `RLock` 有什么区别？如何避免死锁？为什么 xdist 下 `threading.Lock` 不能协调不同 worker？

### Day 6：滑动窗口

| 时间 | 学习内容 |
|---|---|
| 10 分钟 | 回顾 Day 5 检查点。 |
| 10 分钟 | 对照 `solutions/day3_algorithms/test_d3_sliding_window.py` 中 A1、A2 的思路，默写固定窗口和可变窗口模板。 |
| 55 分钟 | 完成 A1、A2、A3、A5、A6；A4 最小覆盖子串选做。留意 A2 中 `abba` 的情况。 |
| 15 分钟 | 把 A2 当成面试题，口述暴力解法、优化思路和复杂度。 |

**检查点**：滑动窗口为什么可以做到 O(n)？`left` 能向左移动吗？什么场景适合用 `deque`？

### Day 7：矩阵乘法与综合复习

| 时间 | 学习内容 |
|---|---|
| 10 分钟 | 回顾 Day 6 检查点。 |
| 25 分钟 | M1 矩阵乘法与形状检查。 |
| 30 分钟 | M2 矩阵快速幂、M3 用矩阵计算斐波那契数。M4 稀疏矩阵选做。 |
| 25 分钟 | 不看笔记，按 Day 1–7 的检查点进行综合口述，记下薄弱项。 |

**检查点**：A 是 m×n、B 是 n×p 时，结果矩阵是什么形状？朴素乘法的复杂度是多少？快速幂为什么只需要 O(log p) 次乘法？

### Day 8（机动）：补缺与模拟面试

按需安排约 90 分钟：

1. **重做错题（30 分钟）**：重做综合复习中卡住的题。
2. **选做题（30 分钟）**：从 CM4、D4、L6、A4、M4 中选择一至两题。
3. **模拟面试（30 分钟）**：围绕 pytest、Python 和算法进行口头题与手写题练习。

## 练习题索引

| 文件 | 覆盖内容 |
|---|---|
| `day1_pytest/test_d1_predict.py` | P1 fixture 注入与依赖 · P2 function/module 作用域 · P3 参数化测试 · P4 断言失败后的资源清理 |
| `day1_pytest/my_conftest.py` 与 `test_d1_implement.py` | B1 基础数据 fixture · B2 fixture 依赖 · B3 `yield` fixture 清理 |
| `day2_python/test_d2_context_managers.py` | CM1 Timer · CM2 Suppress · CM3 `temp_env` · CM4 ExitStack · CM5 `trace_on_failure` · CM6 多层 `with` 预测 |
| `day2_python/test_d2_decorators.py` | D1 timer · D2 retry · D3 叠加顺序 · D4 类装饰器与 `__get__` · D5 常见问题 · D6 `wraps` 与 pytest |
| `day2_python/test_d2_locks.py` | L1 竞态与加锁 · L2 线程安全资源池 · L3 双重检查锁 · L4 `RLock` · L5 死锁 · L6 文件锁 |
| `day3_algorithms/test_d3_sliding_window.py` | A1 固定窗口 · A2 无重复子串 · A3 至多 K 种 · A4 最小覆盖子串 · A5 窗口内失败计数 · A6 流式告警 |
| `day3_algorithms/test_d3_matrix.py` | M1 矩阵乘法 · M2 快速幂 · M3 斐波那契 · M4 稀疏矩阵乘法 |

## 面试前复习

- 重做做错的练习，并能解释关键实现和复杂度。
- 重点口述：fixture scope 与清理、带参数装饰器的结构、GIL 与锁、滑动窗口模板、矩阵快速幂。
- 准备两个项目例子，说明如何用 fixture 管理 tracing 或截图，以及如何处理异步和 flaky 测试。

完成任意一天后，可以继续做对应的模拟面试：按 pytest、Python、算法三个方向练习口头题和手写题。
