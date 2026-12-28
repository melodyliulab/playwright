# 测开高频考点：三天复习计划与练习

覆盖同事总结的考点：**pytest（fixture / parametrize / hook）→ Python（with 上下文管理器、装饰器及其坑、锁）→ 算法（滑动窗口、矩阵乘法）**。
练习都围绕你仓库的场景来设计（股票查询、flaky 用例、tracing、xdist 并行、用例耗时），所以每个知识点都能顺势讲成"我在项目里是这么用的"。

## 怎么用

| 目录 / 文件 | 说明 |
|---|---|
| `exercises/` | **练习版**：你在这里做题。每个文件里的 `TODO` / `NotImplementedError` 就是要填的地方 |
| `solutions/` | **参考答案**：做完或实在卡住再看，每题都带注释 |
| `NOTES.md` | 面试口述要点和常见追问，每天做完练习后读 |

```powershell
cd interview-drills/exercises
python -m pip install pytest          # 只需要 pytest (算法里的 numpy 对拍是可选的)
python -m pytest day1_pytest/test_d1_predict.py -k p1 -v     # 跑单题
python -m pytest day2_python -v                              # 跑一整个文件夹
```

- 练习版刚解压时 112 个用例失败、1 个通过（L1 的"演示丢更新"，本来就该通过），**目标是全部变绿**。
- 这个目录自带 `pytest.ini`，和你仓库根目录的 `pytest.ini`、CI 互不影响。
- 每题的方法：**先读题 → 先想/先写 → 运行 → 红了就读失败信息，别急着看答案 → 最后对照 `solutions/` 比较写法**。
- Day 1 的"预测题"故意不打印实际结果（防止你抄）：不对时再想一遍执行顺序，实在想不通，把内层代码单独存成文件跑一遍就能看到。

## 三天计划

> 默认每天 **约 5 小时**。时间紧的话只做带 ★ 的部分（每天约 2.5 小时），其余当作补充。

### Day 1：pytest（fixture / parametrize / hook）

| 时间 | 内容 | 检查点 |
|---|---|---|
| 40 min | 读 `NOTES.md` 的 Day 1 部分；回头看你仓库根目录 `conftest.py` 里的 `page` fixture 和 `makereport` hook | 能口述：fixture 作用域有哪几种？yield 前后各是什么阶段？ |
| 90 min ★ | **A. 预测输出 P1–P7**（`test_d1_predict.py`） | 7 道全绿；P2、P5、P7 能讲清为什么 |
| 120 min ★ | **B. 动手实现 B1–B6**（`my_conftest.py` ↔ `test_d1_implement.py`）：fixture 工厂、parametrize 数据表、indirect、`--env` 选项、`--runslow`、makereport + 汇总 | 全绿；B6 能说出 hook wrapper 在做什么 |
| 50 min | **落地到仓库**（见下） | 根 `conftest.py` 改完，原有用例仍全绿 |

**落地到你的仓库：**
1. `conftest.py` 里把 `sync_playwright()` 和 `launch()` 提取成 `scope="session"` 的 fixture，`page` 只负责新建 context（顺便把 56 秒缩下来）。
2. 用 `pytest_addoption` 加 `--headed` 选项，决定 `headless` 的值。
3. 给用例分层：smoke 用 `-m smoke` 跑，CI 里先跑 smoke 再跑全量。

### Day 2：Python 三件套（with / 装饰器 / 锁）

| 时间 | 内容 | 检查点 |
|---|---|---|
| 30 min | 读 `NOTES.md` 的 Day 2 部分 | 能讲 `__exit__` 返回值的含义；能讲 `@deco` 等价于什么 |
| 80 min ★ | **A. 上下文管理器 CM1–CM6** | 全绿；能手写 `@contextmanager`，并解释为什么必须 `try/finally` |
| 100 min ★ | **B. 装饰器 D1–D6**（D4 `__get__` 是进阶，卡住就先跳过） | 全绿；D3、D6 能讲清楚；能背出 4 个常见的坑 |
| 80 min ★ | **C. 锁 L1–L6** | 全绿；能讲 GIL 和 `Lock` 的区别、`Lock` vs `RLock`、死锁怎么避免 |
| 30 min | **落地到仓库**（见下） | |

**落地到你的仓库：**
1. 用 CM5 的 `trace_on_failure` 思路重构 `conftest.py` 里"成功就 stop、失败就保存 trace"那段 try/except。
2. 给 `StockPage.search` 之类的动作加 `timer` 装饰器，打印耗时。
3. 对比 `retry` 装饰器和 `pytest-rerunfailures`：各自适合什么场景，为什么重试只能是临时止血。

### Day 3：算法（滑动窗口 / 矩阵乘法）+ 综合演练

| 时间 | 内容 | 检查点 |
|---|---|---|
| 20 min | 读 `NOTES.md` 的 Day 3 部分，背两个模板（固定窗口、可变窗口） | 能默写可变窗口的骨架 |
| 100 min ★ | **A. 滑动窗口 A1–A3**（先不做 A4）；每题先自己说出暴力解法和复杂度，再优化 | 对拍全绿；`abba` 那个坑能讲明白 |
| 40 min | **A5、A6**（测开场景：失败集中检测、滑动时间窗口告警） | 能解释为什么用 deque |
| 70 min ★ | **B. 矩阵 M1–M3**（M4 稀疏、A4 最小覆盖子串是挑战题，有时间再做） | 全绿；能讲 O(n³) 和快速幂 O(log p) |
| 70 min | **综合演练**：不看笔记，口述 `NOTES.md` 里每天的"3 分钟版本"；让我当面试官出题（见下） | 每个考点都能 2 分钟讲清楚 |

### 面试前一晚

- 重做一遍你做错过的题（直接把 `exercises/` 对应用例重跑）。
- 口述一遍：**fixture 的 scope**、**装饰器带参数的三层结构**、**GIL vs Lock**、**滑动窗口的模板**。
- 准备 2 个"项目里怎么用的"小故事：用 fixture 做的 trace/截图保存；用 `route` / `clock` 解决异步和 flaky。

## 题目一览

| 文件 | 题目 |
|---|---|
| `day1_pytest/test_d1_predict.py` | P1 fixture 顺序与清理 · P2 作用域 · P3 autouse · P4 叠加 parametrize · P5 setup 失败 · P6 fixture 覆盖 · P7 参数化 fixture 的分组 |
| `day1_pytest/my_conftest.py` + `test_d1_implement.py` | B1 工厂 fixture · B2 `pytest.param`（ids/xfail）· B3 indirect · B4 `--env` · B5 `--runslow` 与排序 · B6 makereport/汇总 |
| `day2_python/test_d2_context_managers.py` | CM1 Timer · CM2 Suppress · CM3 `temp_env` · CM4 ExitStack · CM5 `trace_on_failure` · CM6 多层 with 预测 |
| `day2_python/test_d2_decorators.py` | D1 timer · D2 retry · D3 叠加顺序预测 · D4 类装饰器 + `__get__` · D5 三个坑 · D6 `wraps` 与 pytest |
| `day2_python/test_d2_locks.py` | L1 竞态与加锁 · L2 端口池 · L3 双重检查单例 · L4 RLock · L5 死锁与加锁顺序 · L6 文件锁 |
| `day3_algorithms/test_d3_sliding_window.py` | A1 固定窗口 · A2 无重复子串 · A3 至多 K 种 · A4 最小覆盖子串（挑战）· A5 窗口内最多失败 · A6 流式告警 |
| `day3_algorithms/test_d3_matrix.py` | M1 矩阵乘法 · M2 快速幂 · M3 斐波那契 · M4 稀疏乘法（挑战） |

## 想要模拟面试？

每天做完后，可以对我说"来模拟 Day N 的面试"：我会按这个考点出口头题和手写题，你回答，我点评并追问。
