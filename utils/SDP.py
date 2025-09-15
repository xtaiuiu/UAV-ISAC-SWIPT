import cvxpy as cp

# 定义变量
x = cp.Variable(nonneg=True)  # x >= 0

# 定义表达式
f = cp.log1p(cp.inv_pos(x+1))

# 构造最大化问题
prob = cp.Problem(cp.Minimize(f), [])

# 尝试求解
prob.solve(qcp=True, solver=cp.ECOS)
