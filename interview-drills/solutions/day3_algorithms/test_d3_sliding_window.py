"""Day 3 - A. 滑动窗口

运行: python -m pytest day3_algorithms/test_d3_sliding_window.py -v
套路 (背下来):
  固定窗口: 先算第一个窗口, 然后每次"加一个右边的, 减一个左边的"。      O(n)
  可变窗口: right 不断向右扩张; 窗口"不合法"时 left 向右收缩直到合法; 每一步更新答案。   O(n) (每个元素最多进出窗口一次)
  需要记录窗口内的状态: 用 dict (计数/最近下标) 或 deque (按时间顺序的事件)。
每题的测试都带"暴力解法对拍" (随机数据, 暴力 O(n^2) 或 O(n^3) 的结果必须和你的 O(n) 一致) -- 这是测开写算法题时很加分的做法。
"""
import random
from collections import Counter, deque

import pytest


# ---------------------------------------------------------------------------
# A1  固定窗口: max_sum_k(nums, k)  长度为 k 的连续子数组的最大和
#   场景: 一批用例的耗时序列, 找"连续 k 个用例总耗时最大"的那一段。
#   k <= 0 或 k > len(nums) 抛 ValueError。
# ---------------------------------------------------------------------------
def max_sum_k(nums, k):
    # >>> ANSWER | raise NotImplementedError  # TODO
    if k <= 0 or k > len(nums):
        raise ValueError("k 不合法")
    window = sum(nums[:k])
    best = window
    for i in range(k, len(nums)):
        window += nums[i] - nums[i - k]
        best = max(best, window)
    return best
    # <<< ANSWER


def brute_max_sum_k(nums, k):
    return max(sum(nums[i:i + k]) for i in range(len(nums) - k + 1))


@pytest.mark.parametrize("nums, k, expected", [
    ([2, 1, 5, 1, 3, 2], 3, 9),
    ([5], 1, 5),
    ([-1, -2, -3], 2, -3),
    ([1, 2, 3], 3, 6),
])
def test_a1_examples(nums, k, expected):
    assert max_sum_k(nums, k) == expected


@pytest.mark.parametrize("nums, k", [([1, 2], 0), ([1, 2], 3), ([], 1)])
def test_a1_invalid_k(nums, k):
    with pytest.raises(ValueError):
        max_sum_k(nums, k)


def test_a1_against_brute_force():
    rnd = random.Random(1)
    for _ in range(300):
        nums = [rnd.randint(-20, 20) for _ in range(rnd.randint(1, 15))]
        k = rnd.randint(1, len(nums))
        assert max_sum_k(nums, k) == brute_max_sum_k(nums, k), (nums, k)


# ---------------------------------------------------------------------------
# A2  可变窗口 + dict: longest_unique_substring(s)  最长的"不含重复字符"的子串 (返回子串本身)
#   有多个同样长的, 返回最靠左的那个。例: "abcabcbb" -> "abc"; "bbbbb" -> "b"; "" -> ""
#   提示: dict 记录每个字符"最近一次出现的下标"; 遇到重复就把 left 跳到 (上次下标 + 1) (注意不能往回跳)。
# ---------------------------------------------------------------------------
def longest_unique_substring(s):
    # >>> ANSWER | raise NotImplementedError  # TODO
    last_seen, left = {}, 0
    best_start, best_len = 0, 0
    for right, ch in enumerate(s):
        if ch in last_seen and last_seen[ch] >= left:
            left = last_seen[ch] + 1
        last_seen[ch] = right
        if right - left + 1 > best_len:
            best_start, best_len = left, right - left + 1
    return s[best_start:best_start + best_len]
    # <<< ANSWER


def brute_longest_unique(s):
    best = ""
    for i in range(len(s)):
        for j in range(i, len(s)):
            sub = s[i:j + 1]
            if len(set(sub)) == len(sub) and len(sub) > len(best):
                best = sub
    return best


@pytest.mark.parametrize("s, expected", [
    ("abcabcbb", "abc"),
    ("bbbbb", "b"),
    ("pwwkew", "wke"),
    ("", ""),
    ("abba", "ab"),            # 经典坑: left 不能往回跳
    ("包钢股份股份", "包钢股份"),  # 中文也一样
])
def test_a2_examples(s, expected):
    assert longest_unique_substring(s) == expected


def test_a2_against_brute_force():
    rnd = random.Random(2)
    for _ in range(300):
        s = "".join(rnd.choice("abcd") for _ in range(rnd.randint(0, 14)))
        assert longest_unique_substring(s) == brute_longest_unique(s), s


# ---------------------------------------------------------------------------
# A3  可变窗口 + 计数: longest_at_most_k_distinct(nums, k)  最多包含 k 种不同元素的最长连续子数组的长度
#   场景: 一串错误码, 找出"最多只出现 k 种错误"的最长一段。 k <= 0 返回 0。
#   提示: Counter 记录窗口内每种元素出现次数; 种类数 > k 时收缩左边 (计数减到 0 要从 Counter 里删掉)。
# ---------------------------------------------------------------------------
def longest_at_most_k_distinct(nums, k):
    # >>> ANSWER | raise NotImplementedError  # TODO
    if k <= 0:
        return 0
    counts, left, best = Counter(), 0, 0
    for right, x in enumerate(nums):
        counts[x] += 1
        while len(counts) > k:
            counts[nums[left]] -= 1
            if counts[nums[left]] == 0:
                del counts[nums[left]]
            left += 1
        best = max(best, right - left + 1)
    return best
    # <<< ANSWER


def brute_at_most_k_distinct(nums, k):
    best = 0
    for i in range(len(nums)):
        for j in range(i, len(nums)):
            if len(set(nums[i:j + 1])) <= k:
                best = max(best, j - i + 1)
    return best


@pytest.mark.parametrize("nums, k, expected", [
    ([1, 2, 1, 2, 3], 2, 4),
    ([1, 2, 3, 4], 1, 1),
    ([1, 1, 1], 5, 3),
    ([1, 2], 0, 0),
    ([], 2, 0),
])
def test_a3_examples(nums, k, expected):
    assert longest_at_most_k_distinct(nums, k) == expected


def test_a3_against_brute_force():
    rnd = random.Random(3)
    for _ in range(300):
        nums = [rnd.randint(1, 4) for _ in range(rnd.randint(0, 14))]
        k = rnd.randint(0, 4)
        assert longest_at_most_k_distinct(nums, k) == brute_at_most_k_distinct(nums, k), (nums, k)


# ---------------------------------------------------------------------------
# A4  (挑战) 最小覆盖子串: min_window(s, t)  s 中包含 t 所有字符 (含重复次数) 的最短子串
#   没有返回 ""; 有多个同样短的返回最靠左的。 例: s="ADOBECODEBANC", t="ABC" -> "BANC"
#   提示: need = Counter(t); missing = len(t) 记录"还缺几个字符"; right 扩张时若该字符还被需要, missing -= 1;
#         missing == 0 时尝试收缩 left (收缩不能让窗口丢掉必需字符), 更新最短答案。
# ---------------------------------------------------------------------------
def min_window(s, t):
    # >>> ANSWER | raise NotImplementedError  # TODO
    if not t or not s:
        return ""
    need = Counter(t)
    missing = len(t)
    left = 0
    best = (float("inf"), 0, 0)
    for right, ch in enumerate(s):
        if need[ch] > 0:
            missing -= 1
        need[ch] -= 1
        if missing == 0:
            while need[s[left]] < 0:  # 左边这个字符是多余的, 可以丢掉
                need[s[left]] += 1
                left += 1
            if right - left + 1 < best[0]:
                best = (right - left + 1, left, right + 1)
            need[s[left]] += 1  # 再丢掉一个必需字符, 窗口变得不合法, 继续往右扩
            missing += 1
            left += 1
    return "" if best[0] == float("inf") else s[best[1]:best[2]]
    # <<< ANSWER


def brute_min_window(s, t):
    need, best = Counter(t), ""
    for i in range(len(s)):
        for j in range(i, len(s)):
            sub = s[i:j + 1]
            if all(Counter(sub)[c] >= n for c, n in need.items()):
                if best == "" or len(sub) < len(best):
                    best = sub
                break  # 以 i 开头的最短合法子串已找到
    return best


@pytest.mark.parametrize("s, t, expected", [
    ("ADOBECODEBANC", "ABC", "BANC"),
    ("a", "a", "a"),
    ("a", "aa", ""),
    ("aa", "aa", "aa"),
    ("abc", "d", ""),
    ("", "a", ""),
])
def test_a4_examples(s, t, expected):
    assert min_window(s, t) == expected


def test_a4_against_brute_force():
    rnd = random.Random(4)
    for _ in range(300):
        s = "".join(rnd.choice("abc") for _ in range(rnd.randint(0, 12)))
        t = "".join(rnd.choice("abc") for _ in range(rnd.randint(1, 4)))
        assert min_window(s, t) == brute_min_window(s, t), (s, t)


# ---------------------------------------------------------------------------
# A5  测开场景 (1): max_events_in_window(timestamps, window)
#   timestamps 是升序的失败发生时间 (秒)。返回"任意一个长度为 window 秒的时间窗口内"最多有多少次失败。
#   这里"在同一个窗口内"指 t[j] - t[i] < window。  空列表返回 0。 (flaky 检测: 短时间内集中失败)
#   提示: 双指针 + 收缩左边 while t[right] - t[left] >= window。
# ---------------------------------------------------------------------------
def max_events_in_window(timestamps, window):
    # >>> ANSWER | raise NotImplementedError  # TODO
    left, best = 0, 0
    for right, t in enumerate(timestamps):
        while t - timestamps[left] >= window:
            left += 1
        best = max(best, right - left + 1)
    return best
    # <<< ANSWER


def brute_max_events(timestamps, window):
    best = 0
    for i in range(len(timestamps)):
        best = max(best, sum(1 for t in timestamps[i:] if t - timestamps[i] < window))
    return best


@pytest.mark.parametrize("ts, window, expected", [
    ([1, 2, 3, 10, 11], 3, 3),   # 3-1=2 < 3, 所以 1,2,3 在同一个窗口
    ([], 5, 0),
    ([7], 1, 1),
    ([1, 5, 9], 4, 1),
    ([1, 1, 1, 1], 1, 4),        # 同一秒的 4 次
])
def test_a5_examples(ts, window, expected):
    assert max_events_in_window(ts, window) == expected


def test_a5_against_brute_force():
    rnd = random.Random(5)
    for _ in range(300):
        ts = sorted(rnd.randint(0, 30) for _ in range(rnd.randint(0, 15)))
        w = rnd.randint(1, 8)
        assert max_events_in_window(ts, w) == brute_max_events(ts, w), (ts, w)


# ---------------------------------------------------------------------------
# A6  测开场景 (2): first_burst(timestamps, n, window)  用 deque 做"滑动时间窗口告警"
#   timestamps 升序。返回第一次出现"n 次失败发生在 window 秒内 (t_last - t_first < window)"时, 第 n 次失败的时间戳; 没有则返回 None。
#   写成"一条一条处理事件"的流式写法 (真实监控是流式的): 来一个事件, 把窗口外的旧事件从 deque 左边弹掉。
# ---------------------------------------------------------------------------
def first_burst(timestamps, n, window):
    # >>> ANSWER | raise NotImplementedError  # TODO
    recent = deque()
    for t in timestamps:
        recent.append(t)
        while t - recent[0] >= window:
            recent.popleft()
        if len(recent) >= n:
            return t
    return None
    # <<< ANSWER


def brute_first_burst(timestamps, n, window):
    for j in range(len(timestamps)):
        if j - n + 1 >= 0 and timestamps[j] - timestamps[j - n + 1] < window:
            return timestamps[j]
    return None


@pytest.mark.parametrize("ts, n, window, expected", [
    ([1, 2, 3, 20], 3, 5, 3),
    ([1, 10, 20], 2, 5, None),
    ([1, 2, 30, 31, 32], 3, 5, 32),
    ([], 1, 1, None),
    ([4], 1, 1, 4),
])
def test_a6_examples(ts, n, window, expected):
    assert first_burst(ts, n, window) == expected


def test_a6_against_brute_force():
    rnd = random.Random(6)
    for _ in range(300):
        ts = sorted(rnd.randint(0, 40) for _ in range(rnd.randint(0, 15)))
        n, w = rnd.randint(1, 5), rnd.randint(1, 8)
        assert first_burst(ts, n, w) == brute_first_burst(ts, n, w), (ts, n, w)
