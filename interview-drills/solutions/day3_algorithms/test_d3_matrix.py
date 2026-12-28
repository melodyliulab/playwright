"""Day 3 - B. 矩阵乘法 (以及它的几个常见变形)

运行: python -m pytest day3_algorithms/test_d3_matrix.py -v
矩阵用"列表的列表"表示: [[1, 2], [3, 4]] 是 2x2, 第一行是 [1, 2]。
公式: C = A x B, 其中 A 是 m x n, B 是 n x p, 结果 C 是 m x p;
      C[i][j] = A[i][0]*B[0][j] + A[i][1]*B[1][j] + ... (A 的第 i 行 点乘 B 的第 j 列)
复杂度: 朴素三重循环 O(m*n*p) (方阵就是 O(n^3))。面试可以顺带提: Strassen 约 O(n^2.81); 实际工程用 numpy (底层 BLAS)。
"""
import random

import pytest


# ---------------------------------------------------------------------------
# M1  matmul(A, B)  朴素的三重循环
#   形状不匹配 (A 的列数 != B 的行数)、空矩阵、各行长度不一致 (参差不齐) 都抛 ValueError。
#   不许修改入参。
# ---------------------------------------------------------------------------
def matmul(A, B):
    # >>> ANSWER | raise NotImplementedError  # TODO
    for M in (A, B):
        if not M or not M[0] or any(len(row) != len(M[0]) for row in M):
            raise ValueError("矩阵为空或参差不齐")
    m, n, p = len(A), len(A[0]), len(B[0])
    if n != len(B):
        raise ValueError(f"形状不匹配: {m}x{n} 乘 {len(B)}x{p}")
    C = [[0] * p for _ in range(m)]
    for i in range(m):
        for j in range(p):
            for k in range(n):
                C[i][j] += A[i][k] * B[k][j]
    return C
    # <<< ANSWER


def identity(n):
    return [[1 if i == j else 0 for j in range(n)] for i in range(n)]


def rand_matrix(rnd, rows, cols, lo=-5, hi=5):
    return [[rnd.randint(lo, hi) for _ in range(cols)] for _ in range(rows)]


def test_m1_examples():
    assert matmul([[1, 2], [3, 4]], [[5, 6], [7, 8]]) == [[19, 22], [43, 50]]
    assert matmul([[1, 2, 3]], [[4], [5], [6]]) == [[32]]            # 1x3 乘 3x1 -> 1x1
    assert matmul([[1], [2]], [[3, 4]]) == [[3, 4], [6, 8]]          # 2x1 乘 1x2 -> 2x2


def test_m1_shape_of_result():
    A, B = [[1, 2, 3], [4, 5, 6]], [[1, 0], [0, 1], [1, 1]]          # 2x3 乘 3x2
    C = matmul(A, B)
    assert len(C) == 2 and all(len(row) == 2 for row in C)
    assert C == [[4, 5], [10, 11]]


@pytest.mark.parametrize("A, B", [
    ([[1, 2]], [[1, 2]]),               # 1x2 乘 1x2: 形状不匹配
    ([], [[1]]),                        # 空矩阵
    ([[1, 2], [3]], [[1], [2]]),        # 参差不齐
])
def test_m1_invalid_inputs(A, B):
    with pytest.raises(ValueError):
        matmul(A, B)


def test_m1_does_not_modify_inputs():
    A, B = [[1, 2], [3, 4]], [[5, 6], [7, 8]]
    matmul(A, B)
    assert A == [[1, 2], [3, 4]] and B == [[5, 6], [7, 8]]


def test_m1_math_properties():
    """用数学性质做"另一种对拍": 单位矩阵、结合律。(性质测试, 不依赖具体答案)"""
    rnd = random.Random(7)
    for _ in range(50):
        n = rnd.randint(1, 5)
        A, B, C = (rand_matrix(rnd, n, n) for _ in range(3))
        assert matmul(A, identity(n)) == A
        assert matmul(identity(n), A) == A
        assert matmul(matmul(A, B), C) == matmul(A, matmul(B, C))   # (AB)C == A(BC)


def test_m1_matches_numpy_if_available():
    np = pytest.importorskip("numpy")
    rnd = random.Random(8)
    for _ in range(50):
        m, n, p = (rnd.randint(1, 6) for _ in range(3))
        A, B = rand_matrix(rnd, m, n), rand_matrix(rnd, n, p)
        assert matmul(A, B) == (np.array(A) @ np.array(B)).tolist()


# ---------------------------------------------------------------------------
# M2  mat_pow(M, p)  矩阵快速幂: 方阵的 p 次方, 要求 O(log p) 次矩阵乘法 (不是 p 次!)
#   p == 0 返回单位矩阵; p < 0 或 M 不是方阵抛 ValueError。复用你的 matmul。
#   思路 (和整数快速幂一样): 看 p 的二进制, 当前位是 1 就把结果乘上"当前的平方次幂", 然后底数平方, p >>= 1。
# ---------------------------------------------------------------------------
def mat_pow(M, p):
    # >>> ANSWER | raise NotImplementedError  # TODO
    if p < 0 or not M or len(M) != len(M[0]):
        raise ValueError("需要非负指数和方阵")
    result = identity(len(M))
    base = [row[:] for row in M]
    while p:
        if p & 1:
            result = matmul(result, base)
        base = matmul(base, base)
        p >>= 1
    return result
    # <<< ANSWER


def test_m2_small_powers():
    M = [[1, 1], [1, 0]]
    assert mat_pow(M, 0) == identity(2)
    assert mat_pow(M, 1) == M
    assert mat_pow(M, 2) == [[2, 1], [1, 1]]
    assert mat_pow(M, 5) == [[8, 5], [5, 3]]


def test_m2_against_repeated_multiplication():
    rnd = random.Random(9)
    for _ in range(50):
        n, p = rnd.randint(1, 4), rnd.randint(0, 8)
        M = rand_matrix(rnd, n, n, -2, 2)
        expected = identity(n)
        for _ in range(p):
            expected = matmul(expected, M)
        assert mat_pow(M, p) == expected


@pytest.mark.parametrize("M, p", [([[1, 2, 3], [4, 5, 6]], 2), ([[1]], -1)])
def test_m2_invalid(M, p):
    with pytest.raises(ValueError):
        mat_pow(M, p)


def test_m2_uses_logarithmic_number_of_multiplications(monkeypatch):
    """p = 1000 时, 乘法次数应该在 20 次以内 (log2(1000) ≈ 10, 每位最多 2 次)。"""
    calls = []
    real = matmul
    monkeypatch.setitem(globals(), "matmul", lambda a, b: (calls.append(1), real(a, b))[1])
    mat_pow([[1, 1], [1, 0]], 1000)
    assert len(calls) <= 20


# ---------------------------------------------------------------------------
# M3  fib(n)  用矩阵快速幂算斐波那契: [[1,1],[1,0]]^n 的 [0][1] 就是 F(n)。 F(0)=0, F(1)=1。
#   n 很大 (比如 1000) 也能很快算出来。 n < 0 抛 ValueError。
# ---------------------------------------------------------------------------
def fib(n):
    # >>> ANSWER | raise NotImplementedError  # TODO
    if n < 0:
        raise ValueError("n 不能为负")
    return mat_pow([[1, 1], [1, 0]], n)[0][1]
    # <<< ANSWER


def test_m3_matches_iterative():
    a, b = 0, 1
    for n in range(0, 60):
        assert fib(n) == a, n
        a, b = b, a + b


def test_m3_big_n():
    assert fib(90) == 2880067194370816120
    assert len(str(fib(1000))) == 209   # F(1000) 有 209 位


def test_m3_negative():
    with pytest.raises(ValueError):
        fib(-1)


# ---------------------------------------------------------------------------
# M4  (进阶) sparse_matmul(A, B)  稀疏矩阵乘法: 矩阵里大部分是 0 时, 跳过 0 的乘法 (LeetCode 311)
#   结果必须和 matmul 完全一致。要点: 遍历 A 的非 0 元素 A[i][k], 只和 B 的第 k 行里非 0 的元素相乘。
# ---------------------------------------------------------------------------
def sparse_matmul(A, B):
    # >>> ANSWER | raise NotImplementedError  # TODO
    m, n, p = len(A), len(A[0]), len(B[0])
    if n != len(B):
        raise ValueError("形状不匹配")
    # 预处理: 每一行只保留非 0 元素 (列号 -> 值)
    B_rows = [{j: v for j, v in enumerate(row) if v != 0} for row in B]
    C = [[0] * p for _ in range(m)]
    for i in range(m):
        for k in range(n):
            a = A[i][k]
            if a == 0:
                continue
            for j, b in B_rows[k].items():
                C[i][j] += a * b
    return C
    # <<< ANSWER


def test_m4_examples():
    A = [[1, 0, 0], [-1, 0, 3]]
    B = [[7, 0, 0], [0, 0, 0], [0, 0, 1]]
    assert sparse_matmul(A, B) == [[7, 0, 0], [-7, 0, 3]]


def test_m4_against_dense_matmul():
    rnd = random.Random(10)
    for _ in range(100):
        m, n, p = (rnd.randint(1, 6) for _ in range(3))

        def sparse(rows, cols):  # 约 70% 是 0
            return [[rnd.choice([0, 0, 0, 0, 0, 0, 0, 1, -2, 3]) for _ in range(cols)] for _ in range(rows)]

        A, B = sparse(m, n), sparse(n, p)
        assert sparse_matmul(A, B) == matmul(A, B)
