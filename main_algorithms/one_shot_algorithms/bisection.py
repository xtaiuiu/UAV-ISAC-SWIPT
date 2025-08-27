import time
import math
import numpy as np
import cvxpy as cp

def solve_sub_q_bisection(
    u_s,              # (K, d) numpy array
    u_e,              # (M, d) numpy array
    a,                # (K,) numpy array, >0
    xw,               # (K,) numpy array, >=0
    theta_rad,        # scalar, radians, in [0, pi/2)
    z_min, z_max,     # scalars, z_min>0
    c,                # (M,) numpy array, >0
    q_prev,           # (d,) numpy array
    z_prev,           # scalar
    v_max, T_s,       # scalars
    max_iters=40,     # bisection max iters
    tol=1e-6,         # relative tol
    solver="ECOS",    # primary solver
    verbose=True
):
    t_start = time.time()

    # ---- input -> numpy arrays & checks
    u_s = np.asarray(u_s, dtype=float)
    u_e = np.asarray(u_e, dtype=float)
    a   = np.asarray(a, dtype=float).flatten()
    xw  = np.asarray(xw, dtype=float).flatten()
    c   = np.asarray(c, dtype=float).flatten()
    q_prev = np.asarray(q_prev, dtype=float).flatten()

    K, d = u_s.shape
    M = u_e.shape[0]
    if not (0 <= theta_rad < np.pi/2):
        raise ValueError("theta must be in [0, pi/2).")
    if z_min <= 0:
        raise ValueError("z_min must be > 0.")
    if np.min(c) <= 0:
        raise ValueError("all c_m must be > 0.")
    if np.any(a <= 0):
        raise ValueError("all a_k must be > 0.")
    if np.any(xw < 0):
        raise ValueError("x_k must be nonnegative.")

    tan_theta = math.tan(theta_rad)
    sec2 = 1.0 / (math.cos(theta_rad) ** 2)
    z_bar = min(z_max, math.sqrt(np.min(c)))

    # ---- bisection bounds (the same formula as我上次给的)
    t_L = float(np.min(xw * np.log(1.0 + a / (z_bar**2 * sec2))))
    t_U = float(np.min(xw * np.log(1.0 + a / (z_min**2))))
    if np.any(xw == 0.0):
        t_U = min(t_U, 0.0)

    if verbose:
        print(f"Initial bounds: t_L = {t_L:.6e}, t_U = {t_U:.6e}")
        print(f"z_bar = {z_bar:.6e}, sec^2(theta) = {sec2:.6e}\n")

    # ---- feasibility checker (创建变量在此函数内部，避免变量复用导致 None)
    def check_feasible(t_val):
        # quick check for x_k == 0 impossible case
        for k in range(K):
            if xw[k] == 0.0 and t_val > 0.0:
                return False, None, None

        q = cp.Variable(d)
        z = cp.Variable()
        constraints = []
        constraints += [ z >= z_min, z <= z_max ]
        constraints += [ cp.norm(cp.hstack([q - q_prev, z - z_prev]), 2) <= v_max * T_s ]

        for m in range(M):
            constraints += [ cp.norm(cp.hstack([q - u_e[m], z]), 2) <= math.sqrt(max(0.0, c[m])) ]

        for k in range(K):
            constraints += [ cp.norm(q - u_s[k], 2) <= z * tan_theta ]

        for k in range(K):
            if xw[k] == 0.0:
                # t_val <= 0 case already handled above; if here and t_val<=0 then constraint vacuous.
                continue
            ratio = t_val / xw[k]
            try:
                denom = math.expm1(ratio)  # exp(ratio) - 1
            except OverflowError:
                return False, None, None
            if denom <= 0.0:
                # if t_val <= 0, constraint x ln(...) >= t_val is always true -> skip
                if t_val <= 0.0:
                    continue
                else:
                    return False, None, None
            bk = a[k] / denom
            if bk < 0.0:
                return False, None, None
            constraints += [ cp.norm(cp.hstack([q - u_s[k], z]), 2) <= math.sqrt(bk) ]

        prob = cp.Problem(cp.Minimize(0), constraints)
        try:
            prob.solve(solver=solver, verbose=False)
        except Exception:
            try:
                prob.solve(solver="SCS", verbose=False)
            except Exception:
                return False, None, None

        status = prob.status
        feas_statuses = {cp.OPTIMAL, cp.OPTIMAL_INACCURATE}
        if status not in feas_statuses:
            return False, None, None

        if q.value is None or z.value is None:
            return False, None, None

        return True, q.value, float(z.value)

    # ---- ensure lower bound is numerically feasible (理论上应可行，但做回退)
    lo = t_L
    hi = t_U
    feasible, qv, zv = check_feasible(lo)
    if not feasible:
        if verbose:
            print("Warning: t_L numerically infeasible; trying backoff to find a feasible starting t...")
        backoff = 1.0
        found = False
        for i in range(20):
            cand = lo - backoff
            feasible, qv, zv = check_feasible(cand)
            if feasible:
                lo = cand
                found = True
                if verbose:
                    print(f"Found feasible t = {cand:.6e} after {i+1} backoffs.")
                break
            backoff *= 2.0
        if not found:
            cand = min(0.0, lo)
            for i in range(40):
                feasible, qv, zv = check_feasible(cand)
                if feasible:
                    lo = cand
                    found = True
                    if verbose:
                        print(f"Found feasible t = {cand:.6e} after fallback attempts.")
                    break
                cand -= max(1.0, abs(cand) + 1.0)
            if not found:
                raise RuntimeError("Unable to find any feasible t. 请检查输入数据或约束是否矛盾。")

    best = {"t": lo, "q": qv, "z": zv}

    # ---- bisection with logging
    if verbose:
        print(f"{'Iter':>4s} | {'t_mid':>12s} | {'Feasible':>8s} | {'lo':>12s} | {'hi':>12s} | {'best_t':>12s} | {'iter_time(s)':>12s}")
        print("-"*88)
    for it in range(1, max_iters+1):
        it0 = time.time()
        mid = 0.5 * (lo + hi)
        feasible_mid, qv_mid, zv_mid = check_feasible(mid)
        if feasible_mid:
            lo = mid
            best = {"t": mid, "q": qv_mid, "z": zv_mid}
        else:
            hi = mid
        it_time = time.time() - it0
        if verbose:
            print(f"{it:4d} | {mid:12.6e} | {str(feasible_mid):>8s} | {lo:12.6e} | {hi:12.6e} | {best['t']:12.6e} | {it_time:12.6f}")
        if abs(hi - lo) <= tol * (1.0 + abs(lo)):
            break

    total_time = time.time() - t_start
    if verbose:
        print("-"*88)
        print(f"Finished bisection in {it} iterations, total runtime {total_time:.6f} s.")
    return best, (t_L, t_U), z_bar, total_time

# =========================
# 使用示例（本段可直接复制到本地 Python 中运行）：
import numpy as np
K, M, d = 3, 2, 2
u_s = np.array([[0.0,0.0],[50.0,0.0],[0.0,50.0]])
u_e = np.array([[20.0,20.0],[40.0,10.0]])
a   = np.array([5.0, 4.0, 6.0])
xw  = np.array([1.0, 0.8, 1.2])
theta = np.deg2rad(30.0)
z_min, z_max = 10.0, 100.0
c = np.array([1200.0, 1500.0])
q_prev = np.array([10.0, 10.0])
z_prev = 20.0
v_max, T_s = 15.0, 1.0

best, interval, zbar, runtime = solve_sub_q_bisection(
    u_s, u_e, a, xw, theta, z_min, z_max, c, q_prev, z_prev, v_max, T_s,
    max_iters=40, tol=1e-6, solver="ECOS", verbose=True
)
print("Result:", best, interval, zbar, runtime)
