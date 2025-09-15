"""
compare_brentq_cvxpy.py

比较两种方法求解凸优化问题：
    max_x min_k x_k * ln(1 + a_k/x_k)
    s.t. sum(x) = W, x >= 0

方法：
1. 二分法 + Brentq
2. CVXPY (kl_div 写成 DCP 上境图形式)

生成 100 个 1000维随机实例并比较平均运行时间
"""

import numpy as np
import time
import matplotlib.pyplot as plt
from scipy.optimize import brentq
import cvxpy as cp

# ------------------- 参数配置 -------------------
NUM_INSTANCES = 10
DIM = 1000
W = 1.0
OUTER_TOL = 1e-6
MAX_OUTER_ITERS = 60


# ------------------- 函数定义 -------------------
def g(x, a):
    return x * np.log1p(a/x)

def find_root_brent(a, t, max_ub=1e6):
    eps = 1e-12  # 避免除0
    if t <= 0:
        return 0.0
    # 先判断函数最大值是否小于t
    xs = np.logspace(-8, 3, 200)
    gvals = xs * np.log1p(a/xs)
    if np.max(gvals) < t - 1e-12:
        return np.inf
    # 找 bracket
    x_lo = eps
    x_hi = 1e-8
    while g(x_hi, a) < t and x_hi < max_ub:
        x_hi *= 2.0
    root = brentq(lambda x: g(x, a) - t, x_lo, x_hi)
    return root


def solve_by_bisection_brent(a_vec, W, tol=OUTER_TOL, max_iters=MAX_OUTER_ITERS):
    n = len(a_vec)
    t_low = 1e-6
    t_high = max([g(W, a_vec[i]) for i in range(n)])
    x_sol = np.zeros(n)
    for _ in range(max_iters):
        t_mid = 0.5*(t_low + t_high)
        total = 0.0
        infeasible = False
        for i in range(n):
            xi = find_root_brent(a_vec[i], t_mid)
            if not np.isfinite(xi):
                infeasible = True
                break
            total += xi
            if total > W:
                break
        if infeasible or total > W:
            t_high = t_mid
        else:
            t_low = t_mid
            x_sol = np.array([find_root_brent(a_vec[i], t_mid) for i in range(n)])
        if t_high - t_low < tol:
            break
    # 分配剩余资源到梯度最大分量
    rem = W - np.sum(x_sol)
    if rem > 1e-12:
        grads = [(g(x_sol[i]+1e-8, a_vec[i]) - g(x_sol[i], a_vec[i]))/1e-8 for i in range(n)]
        x_sol[np.argmax(grads)] += rem
    return t_low, x_sol

def solve_with_cvxpy(a_vec, W):
    n = len(a_vec)
    x = cp.Variable(n, nonneg=True)
    t = cp.Variable()
    constraints = [cp.sum(x) == W]
    for i in range(n):
        # x*ln(1 + a/x) = kl_div(x+a, x)
        constraints.append(cp.kl_div(x[i], x[i]+a_vec[i]) + t - a_vec[i] <= 0)
    prob = cp.Problem(cp.Maximize(t), constraints)
    prob.solve(solver=cp.SCS, verbose=False, max_iters=5000)
    return float(t.value), x.value

# ------------------- 主实验 -------------------
def run_experiment(num_instances=NUM_INSTANCES, dim=DIM):
    times_brent = []
    times_cvxpy = []
    t_brent_list = []
    t_cvx_list = []

    rng = np.random.RandomState()
    for inst in range(num_instances):
        a_vec = rng.uniform(0.1, 10.0, size=dim)

        # ----- Brent -----
        start = time.perf_counter()
        t_b, x_b = solve_by_bisection_brent(a_vec, W)
        elapsed_b = time.perf_counter() - start
        times_brent.append(elapsed_b)
        t_brent_list.append(t_b)

        # ----- CVXPY -----
        start = time.perf_counter()
        t_c, x_c = solve_with_cvxpy(a_vec, W)
        elapsed_c = time.perf_counter() - start
        times_cvxpy.append(elapsed_c)
        t_cvx_list.append(t_c)

        if (inst+1) % 10 == 0:
            print(f"Finished {inst+1}/{num_instances}, last brent time {elapsed_b:.3f}s, cvxpy time {elapsed_c:.3f}s")

    return {
        "times_brent": np.array(times_brent),
        "times_cvxpy": np.array(times_cvxpy),
        "t_brent": np.array(t_brent_list),
        "t_cvxpy": np.array(t_cvx_list)
    }

# ------------------- 运行 -------------------
if __name__ == "__main__":
    print(f"Running experiment: {NUM_INSTANCES} instances, dim={DIM}")
    results = run_experiment(NUM_INSTANCES, DIM)

    mean_brent = np.mean(results["times_brent"])
    mean_cvx = np.mean(results["times_cvxpy"])
    print(f"\nAverage runtime over {NUM_INSTANCES} instances:")
    print(f"Brent+binary: {mean_brent:.4f}s")
    print(f"CVXPY (kl_div): {mean_cvx:.4f}s")
    
    # Plotting the results
    plt.figure(figsize=(12, 6))
    
    # Runtime comparison
    plt.subplot(1, 2, 1)
    methods = ['Brent+Binary', 'CVXPY']
    times = [mean_brent, mean_cvx]
    bars = plt.bar(methods, times, color=['skyblue', 'lightgreen'])
    plt.title('Average Runtime Comparison')
    plt.ylabel('Time (seconds)')
    plt.yscale('log')  # Log scale for better visualization of large differences
    
    # Add value labels on top of bars
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.3f}s',
                ha='center', va='bottom')
    
    # Scatter plot of individual runtimes
    plt.subplot(1, 2, 2)
    plt.scatter(range(len(results["times_brent"])), results["times_brent"], 
               label='Brent+Binary', alpha=0.6, marker='o')
    plt.scatter(range(len(results["times_cvxpy"])), results["times_cvxpy"], 
               label='CVXPY', alpha=0.6, marker='x')
    plt.xlabel('Instance #')
    plt.ylabel('Time (seconds)')
    plt.title('Runtime per Instance')
    plt.yscale('log')
    plt.legend()
    
    plt.tight_layout()
    plt.savefig('runtime_comparison.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    # Print speedup
    if mean_cvx > 0:
        speedup = mean_cvx / mean_brent
        print(f"\nBrent+Binary is {speedup:.2f}x faster than CVXPY on average.")
