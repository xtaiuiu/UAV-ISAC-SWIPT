import cvxpy as cp
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

from scenario.scenario_creator import create_scenario


def solve_uav_placement(scenario, k_index=0):
    """
    Solve the UAV placement subproblem (29) using cvxpy

    Args:
        scenario: Scenario object containing UAV and terrestrial network information
        k_index: Index of the sensing target to optimize for (default is 0)

    Returns:
        q_opt: Optimal horizontal position (x,y) of UAV
        z_opt: Optimal altitude of UAV
        problem_status: Status of the optimization problem
    """
    # Extract parameters from scenario
    uav, tn = scenario.uav, scenario.tn

    # Get the k-th sensing target position (u_s,k)
    if len(tn.IU_set) <= k_index:
        raise ValueError(f"Not enough information users (need at least {k_index + 1})")
    u_s_k = np.array([tn.IU_set[k_index].x, tn.IU_set[k_index].y])

    # Get previous UAV position (q', z')
    q_prev = np.array([uav.x_prev, uav.y_prev])
    z_prev = uav.z_prev

    # Get UAV beamwidth angle theta (from UAV class)
    theta = uav.theta

    print(f"theta: radians: {theta}, degrees: {theta/np.pi*180}")

    # Get maximum speed constraint (assuming v_max is 20 m/s)
    v_max = 200  # m/s
    T_s = 1  # assuming time slot duration is 1 second

    # Get minimum and maximum altitude constraints (from paper)
    z_min = 50  # meters
    z_max = 200  # meters

    c_m = 100000 * np.ones(len(tn.EH_set))  # conservative estimate

    # Define optimization variables
    q = cp.Variable(2)  # horizontal position (x,y)
    z = cp.Variable()  # altitude

    # Objective function: minimize ||q - u_s_k||^2 + z^2
    objective = cp.Minimize(cp.sum_squares(q - u_s_k) + z ** 2)

    # Constraints
    # constraints = []
    constraints = [
        # Constraint (30): ||q - u_e_m||^2 + z^2 <= c_m for all EH users
        cp.sum_squares(q - np.array([eh.x, eh.y])) + z ** 2 <= c_m[idx] for idx, eh in enumerate(tn.EH_set)
    ]

    # Constraint (31): ||q - u_s_k|| <= z*tan(theta), forall k in K
    for k in range(len(tn.IU_set)):
        constraints.append(cp.norm(q - np.array([tn.IU_set[k].x, tn.IU_set[k].y])) <= z * np.tan(theta))

    # Constraint (32): z_min <= z <= z_max
    constraints.append(z >= z_min)
    constraints.append(z <= z_max)

    # Constraint (33): ||q - q_prev||^2 + |z - z_prev|^2 <= (v_max*T_s)^2
    constraints.append(cp.sum_squares(q - q_prev) + (z - z_prev) ** 2 <= (v_max * T_s) ** 2)

    # Solve the problem
    problem = cp.Problem(objective, constraints)
    problem.solve(solver=cp.CLARABEL, verbose=True)

    # Return results
    if problem.status in [cp.OPTIMAL, cp.OPTIMAL_INACCURATE]:
        return q.value, z.value, problem.status
    elif problem.status in [cp.INFEASIBLE]:
        print(problem.solver_stats.extra_stats)
        raise RuntimeError(f"Problem infeasible")
    else:
        raise RuntimeError(f"Unknown problem status: {problem.status}")


def visualize_solution(scenario, q_opt, z_opt):
    """Visualize the solution by plotting the scenario with optimal UAV position"""
    fig, ax = scenario.tn.draw()

    # Plot original UAV position
    ax.scatter(scenario.uav.x, scenario.uav.y, marker='^', color='red', s=200, label='Original UAV')

    # Plot optimal UAV position
    ax.scatter(q_opt[0], q_opt[1], marker='^', color='green', s=200, label='Optimal UAV')

    # Highlight the target IU
    target_iu = scenario.tn.IU_set[0]
    ax.scatter(target_iu.x, target_iu.y, marker='H', color='yellow', s=200, edgecolors='black', label='Target IU')

    # Add the circle that represents the coverage area of the UAV
    circle = Circle((q_opt[0], q_opt[1]), np.tan(scenario.uav.theta) * z_opt, color='red', fill=False, linestyle='--', label='UAV\'s Coverage')
    ax.add_patch(circle)

    # Add altitude information
    ax.text(q_opt[0], q_opt[1], f'z={z_opt:.1f}m', ha='center', va='bottom')

    ax.legend(loc='upper right')
    plt.title("UAV Placement Optimization Solution")
    plt.show()


if __name__ == "__main__":
    np.random.seed(0)
    # Create a test scenario
    scenario = create_scenario(radius=100, n_IUs=20, n_EHs=200)

    try:
        # Solve the UAV placement problem for the first IU (k=0)
        q_opt, z_opt, status = solve_uav_placement(scenario, k_index=0)
        print(f"Optimal UAV position: x={q_opt[0]:.2f}m, y={q_opt[1]:.2f}m, z={z_opt:.2f}m")
        print(f"Optimization status: {status}")

        # Visualize the solution
        visualize_solution(scenario, q_opt, z_opt)

    except Exception as e:
        print(f"Error solving optimization problem: {e}")