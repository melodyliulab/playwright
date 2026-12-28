# 每天 1.5 小时版学习路径（共 7 天 + 1 天机动）

> 放到 `interview-drills/` 目录下，和 `README.md`、`NOTES.md` 并列。**以本文件为准**（`README.md` 里的 5 小时版计划不再使用）。
> 题目编号（P1、B2、CM3 ……）对应 `exercises/` 里的各个文件，`NOTES.md` 的各小节是每天的读物。

## 取舍原则

只保留面试**最可能被问到、也最容易被追问**的场景；以下"选做"的题暂时不用做，放进机动日或以后再补：

| 选做（先不做） | 为什么可以先放下 |
|---|---|
| B4 `--env` 选项 | 和 B5 的 `addoption` 是同一个知识点，B5 已经覆盖 |
| CM4 ExitStack | 不太会被问到，理解"能自动关闭多个资源"即可 |
| D4 类装饰器 + `__get__` | 偏难、考得少，会讲"类装饰器用在方法上会坏"这个现象就够 |
| L6 文件锁 | 是 with + 锁的综合题，时间够再做 |
| A4 最小覆盖子串、M4 稀疏矩阵 | 挑战题，A2/A3 和 M1/M2 掌握后再做 |

## 每天的固定节奏（90 分钟）

- **前 10 分钟**：口头复习昨天的内容（不看笔记，回答昨天"检查点"里的问题）。第 1 天没有这一步，这 10 分钟用来读笔记。
- **中间 65 分钟**：做当天的题。每题先想后写，先写后跑，红了先读报错，**20 分钟还没思路就去看 `solutions/` 对应的那一题**，看完关掉再自己默写一遍。
- **最后 15 分钟**：读当天 `NOTES.md` 对应部分，并**大声**回答"检查点"问题。

## 路径总览

| 天 | 主题 | 必做的题 | 目标 |
|---|---|---|---|
| Day 1 | fixture（上） | 读 NOTES · P1 P2 P3 P5 P7 · B1 | 说清作用域、yield 清理、依赖和 autouse 的顺序 |
| Day 2 | parametrize + hook | P4 P6 · B2 B3 · B5 B6 | 会用 `pytest.param`、indirect；会写 3 个最常用的 hook |
| Day 3 | with / 上下文管理器 | CM1 CM2 CM3 CM5 CM6 | 能手写类版和 `@contextmanager` 版；讲清 `__exit__` 返回值 |
| Day 4 | 装饰器及其坑 | D1 D2 D3 D5 D6 | 能写带参数的装饰器；说出 4 个坑 |
| Day 5 | 锁 / 全局锁 | L1 L2 L3 L4 L5 | 分清 GIL 与 Lock；讲清竞态、可重入、死锁 |
| Day 6 | 滑动窗口 | A1 A2 A3 A5 A6 | 默写两个模板；每题先说暴力解再优化 |
| Day 7 | 矩阵乘法 + 综合 | M1 M2 M3 · 综合口述 | 能写矩阵乘法并讲复杂度；能 O(log n) 算斐波那契 |
| Day 8（机动） | 补缺 / 模拟面试 | 重做错题 · 选做题 · 模拟面试 | 查漏补缺 |

---

## Day 1：fixture（上）

| 分钟 | 做什么 |
|---|---|
| 15 | 读 `NOTES.md` 的 Day 1 → fixture 部分；打开你仓库根目录 `conftest.py`，找出里面的 `page` fixture 和 `yield` 前后分别在做什么 |
| 50 | `day1_pytest/test_d1_predict.py`：P1、P2、P3、P5、P7（每题 10 分钟：读 → 预测 → 运行） |
| 25 | `day1_pytest/my_conftest.py` 的 **B1**（工厂 fixture + 清理），用 `test_d1_implement.py -k b1` 验证 |

```powershell
cd interview-drills/exercises
python -m pytest day1_pytest/test_d1_predict.py -k "p1 or p2" -v
python -m pytest day1_pytest/test_d1_implement.py -k b1 -v
```

**检查点**：fixture 的 scope 有哪几种？setup 阶段出错，已创建好的依赖会清理吗？用例是 failed 还是 error？session 级 fixture 在 xdist 下执行几次？

## Day 2：parametrize + hook

| 分钟 | 做什么 |
|---|---|
| 10 | 复习 Day 1 检查点 |
| 20 | P4（叠加 parametrize）、P6（fixture 覆盖） |
| 30 | **B2**（`pytest.param` 的 id 和 xfail）、**B3**（indirect） |
| 30 | **B5**（`--runslow` + 收集阶段排序，会顺带写 `pytest_addoption`）、**B6**（`makereport` + 终端汇总） |
| 10 | 读 NOTES 的 parametrize 和 hook 两节 |

注意：做 B5/B6 时，hook 的占位代码是无害的（`pass` / `yield`），所以可以一题一题地做，不会把其他题弄崩。

**检查点**：叠加两个 `parametrize` 的执行顺序是什么？`indirect=True` 是什么意思？`makereport` 为什么要 `yield`？你的 `conftest.py` 为什么要把 `rep_call` 挂到 item 上？

## Day 3：with / 上下文管理器

| 分钟 | 做什么 |
|---|---|
| 10 | 复习 Day 2 检查点 |
| 45 | `day2_python/test_d2_context_managers.py`：CM1（Timer）、CM2（Suppress）、CM3（`temp_env`，`@contextmanager`） |
| 20 | CM5（`trace_on_failure`，对应你 `conftest.py` 里的逻辑）、CM6（多层 with 预测） |
| 15 | 读 NOTES 的 with 一节 |

```powershell
python -m pytest day2_python/test_d2_context_managers.py -k "cm1 or cm2" -v
```

**检查点**：`__exit__` 返回 True 会怎样？`__enter__` 抛异常，`__exit__` 会执行吗？`@contextmanager` 为什么必须 `try/finally`？

## Day 4：装饰器及其坑

| 分钟 | 做什么 |
|---|---|
| 10 | 复习 Day 3 检查点 |
| 50 | `day2_python/test_d2_decorators.py`：D1（timer + `wraps`）、D2（retry，三层结构）、D3（叠加顺序预测）、D5a/b/c（晚绑定、可变默认参数、同时支持 `@repeat` 和 `@repeat(times=3)`） |
| 15 | D6（`wraps` 与 pytest 注入 fixture 的关系，预测题） |
| 15 | 读 NOTES 的装饰器一节，背 4 个坑 |

**检查点**：`@deco` 等价于什么？带参数的装饰器为什么是三层？不加 `functools.wraps` 会出什么问题（对 pytest 呢）？

## Day 5：锁 / 全局锁

| 分钟 | 做什么 |
|---|---|
| 10 | 复习 Day 4 检查点 |
| 20 | 先读 NOTES 的锁一节（GIL 与 `Lock` 的区别是重点）；做 **L1**（竞态与 SafeCounter） |
| 45 | **L2**（线程安全端口池）、**L3**（双重检查锁单例）、**L4**（RLock）、**L5**（死锁与固定加锁顺序） |
| 15 | 口述：为什么 xdist 并行下 `threading.Lock` 不起作用？ |

**检查点**：GIL 让 `x += 1` 线程安全吗？`Lock` 和 `RLock` 的区别？怎么避免死锁？Python 3.13 的 free-threaded 是什么？

## Day 6：滑动窗口

| 分钟 | 做什么 |
|---|---|
| 10 | 复习 Day 5 检查点 |
| 10 | 读 NOTES 的滑动窗口，**默写两个模板**（固定窗口、可变窗口） |
| 55 | `day3_algorithms/test_d3_sliding_window.py`：A1（固定窗口）、A2（无重复子串，留意 `abba`）、A3（至多 K 种）、A5（窗口内最多失败次数）、A6（`deque` 流式告警） |
| 15 | 把 A2 当成面试题，**口述**：暴力解法 → 瓶颈 → 窗口 → 复杂度 |

每题的做法：先自己说出暴力解和复杂度，再写 O(n) 解，最后靠测试里的"暴力对拍"验证。

**检查点**：为什么滑动窗口是 O(n) 而不是 O(n²)？`left` 能往回跳吗？什么时候该用 `deque`？

## Day 7：矩阵乘法 + 综合

| 分钟 | 做什么 |
|---|---|
| 10 | 复习 Day 6 检查点 |
| 25 | `day3_algorithms/test_d3_matrix.py`：**M1**（矩阵乘法，含形状检查） |
| 30 | **M2**（快速幂）、**M3**（用矩阵算斐波那契） |
| 25 | **综合口述**：打开 NOTES 末尾的"3 分钟自测"，三天的内容各口述一遍（不看笔记），记下卡住的地方 |

**检查点**：A 是 m×n、B 是 n×p，结果是什么形状？复杂度是多少？快速幂为什么只要 O(log p) 次乘法？

## Day 8（机动）：补缺与模拟面试

按需选择（共 90 分钟）：

1. **重做错题（30 分钟）**：把 Day 7 口述时卡住的地方，对应的题重新做一遍。
2. **选做题（30 分钟）**：从上面"选做"表里挑 1 到 2 题。
3. **模拟面试（30 分钟）**：对我说"来模拟面试"，我会按 pytest / Python / 算法三个方向出口头题和手写题，你回答，我追问和点评。

## 进度落后时怎么砍

1. 先砍 Day 8；
2. 再砍每天最后 15 分钟里的"读 NOTES"（只在做题遇到不懂时再查）；
3. 再砍 Day 2 的 B5/B6 和 Day 5 的 L5（hook 和死锁只要能口述概念）；
4. **不要砍**：Day 1（fixture）、Day 4（装饰器）、Day 6（滑动窗口），这三块最常被问到。

> 如果知道面试的具体日期，告诉我，我会按剩余天数重新压缩这个计划。
