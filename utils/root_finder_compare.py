import numpy as np
from scipy.optimize import root_scalar, fsolve
import time
import matplotlib.pyplot as plt

# ------------------ 定义函数 ------------------
def f(x, a, b):
    return x * np.log(1 + a/(x+b))

def f_prime(x, a, b):
    return np.log(1 + a/(x+b)) - a*x/((x+b)*(x+a+x+b))

# ------------------ 求解方法 ------------------
def solve_bisect(a, b, c):
    lo, hi = 1e-9, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if f(mid, a, b) < c:
            lo = mid
        else:
            hi = mid
        if hi - lo < 1e-10:
            break
    return (lo + hi) / 2

def solve_brentq(a, b, c):
    return root_scalar(lambda x: f(x,a,b)-c, bracket=[1e-9, 1.0], method='brentq').root

def solve_newton(a, b, c):
    return root_scalar(lambda x: f(x,a,b)-c,
                       fprime=lambda x: f_prime(x,a,b),
                       x0=0.5, x1=0.6, method='newton').root

def solve_root_scalar(a, b, c):
    return root_scalar(lambda x: f(x,a,b)-c, bracket=[1e-9, 1.0], method='brentq').root

def solve_fsolve(a, b, c):
    return fsolve(lambda x: f(x,a,b)-c, x0=0.5)[0]

methods = {
    'bisect': solve_bisect,
    'brentq': solve_brentq,
    'newton': solve_newton,
    'root_scalar': solve_root_scalar,
    'fsolve': solve_fsolve
}

# ------------------ 生成随机问题 ------------------
np.random.seed(42)
N = 1000
a_vals = np.random.uniform(0.5, 2.0, N)
b_vals = np.random.uniform(0.5, 2.0, N)
x_true = np.random.uniform(1e-3, 1.0, N)
c_vals = f(x_true, a_vals, b_vals)

# ------------------ 统计单次求解时间和零点误差 ------------------
times_all = {name: [] for name in methods}
errors_all = {name: [] for name in methods}

for i in range(N):
    a, b, c, x0 = a_vals[i], b_vals[i], c_vals[i], x_true[i]
    for name, func in methods.items():
        t0 = time.time()
        x_root = func(a, b, c)
        t1 = time.time()
        times_all[name].append(t1-t0)
        errors_all[name].append(np.abs(x_root - x0))

# ------------------ 画图 ------------------
plt.figure(figsize=(10,5))
plt.boxplot([times_all[name] for name in methods], labels=methods.keys())
plt.yscale('log')
plt.ylabel("Time per instance (s, log scale)")
plt.title("Distribution of solve times")
plt.grid(True, linestyle='--', alpha=0.5)
plt.show()

plt.figure(figsize=(10,5))
plt.boxplot([errors_all[name] for name in methods], labels=methods.keys())
plt.yscale('log')
plt.ylabel("Absolute error |x_root - x_true| (log scale)")
plt.title("Distribution of root errors")
plt.grid(True, linestyle='--', alpha=0.5)
plt.show()
