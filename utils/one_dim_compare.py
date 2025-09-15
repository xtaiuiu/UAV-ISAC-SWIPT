import numpy as np
import time
from scipy.optimize import root_scalar
import matplotlib.pyplot as plt


# ------------------ 函数定义 ------------------
def f_k(x, a, b):
    """目标函数 f_k(x) = x * log(1 + a/(x+b))"""
    return x * np.log(1 + a / (x + b))


def f_inv_root(t, a, b):
    """用 root_scalar 求 f_k(x)=t 的反函数"""

    def func(x):
        return f_k(x, a, b) - t

    sol = root_scalar(func, bracket=[1e-9, 1e3], method='brentq')
    return sol.root


def solve_bisection_list(a, b, W, tol=1e-4):
    """外层二分法 + 内层列表生成求反函数"""
    K = len(a)
    lo, hi = 0.0, max(f_k(1, a[i], b[i]) for i in range(K))

    start = time.time()
    while hi - lo > tol:
        mid = (lo + hi) / 2
        # 列表生成求每个 f_inv
        xs = np.array([f_inv_root(mid, a[i], b[i]) for i in range(K)])
        if xs.sum() <= W:  # 可行
            lo = mid
        else:
            hi = mid
    end = time.time()
    return lo, end - start


# ------------------ 数值实验 ------------------
def experiment():
    np.random.seed(42)
    Ks = [100, 500, 3000]
    bisec_vals, bisec_times = [], []

    for K in Ks:
        a = np.random.rand(K) + 0.5
        b = np.random.rand(K) + 0.5
        W = 1.0

        val2, t2 = solve_bisection_list(a, b, W)
        bisec_vals.append(val2)
        bisec_times.append(t2)

        print(f"K={K}: Bisection val={val2:.6f}, time={t2:.4f}s")

    # 画出时间曲线
    plt.figure()
    plt.plot(Ks, bisec_times, '-o', label="Bisection time")
    plt.xlabel("K")
    plt.ylabel("Runtime (s)")
    plt.title("Bisection Runtime vs K")
    plt.grid()
    plt.legend()

    # 画出最优值曲线
    plt.figure()
    plt.plot(Ks, bisec_vals, '-o', label="Bisection optimal value")
    plt.xlabel("K")
    plt.ylabel("Optimal value")
    plt.title("Bisection Optimal Value vs K")
    plt.grid()
    plt.legend()
    plt.show()


# ------------------ 运行实验 ------------------
experiment()
