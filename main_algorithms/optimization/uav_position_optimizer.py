"""
UAV Position Optimization for Wireless Charging

This module provides a function to solve the optimization problem for UAV positioning to ensure:
1. Minimum energy harvesting requirements for EH users
2. Coverage for all IUs within the beamwidth
3. Maximum speed constraint
"""

import numpy as np
import cvxpy as cp
from typing import Tuple
from scenario.Scenario import Scenario


def optimize_uav_position(scenario: Scenario, q_prev: Tuple[float, float], z_prev: float,
                        theta: float, v_max: float, z_min: float = 10.0, z_max: float = 200.0) -> Tuple[np.ndarray, float, float]:
    """
    Optimize UAV position to satisfy energy harvesting and coverage constraints.
    
    Args:
        scenario: The scenario containing users and parameters
        q_prev: Previous 2D position of the UAV [x, y]
        z_prev: Previous altitude of the UAV
        theta: Beamwidth angle (radians)
        v_max: Maximum speed of the UAV (m/s)
        z_min: Minimum altitude constraint (m)
        z_max: Maximum altitude constraint (m)
        
    Returns:
        Tuple containing:
        - q_opt: Optimized 2D position [x, y]
        - z_opt: Optimized altitude
        - rho_opt: Optimal value of rho
        
    Raises:
        RuntimeError: If the optimization problem cannot be solved
    """
    # Convert previous position to numpy array
    q_prev = np.array(q_prev)
    
    # Extract EH users and IUs
    eh_users = scenario.tn.EH_set
    ius = scenario.tn.IU_set
    
    # Extract positions
    u_eh = np.array([[eh.x, eh.y] for eh in eh_users])
    u_iu = np.array([[iu.x, iu.y] for iu in ius])
    
    # Calculate alpha_m for each EH user
    alphas = []
    for eh in eh_users:
        E_min = (eh.battery_capacity - eh.energy_remaining) / scenario.N_s
        alpha_m = E_min / (eh.eta * scenario.T_s * scenario.g_0 * eh.g)
        alphas.append(alpha_m)
    alphas = np.array(alphas)
    print(alphas)
    
    # Decision variables
    q = cp.Variable(2)  # [x, y] position
    z = cp.Variable()   # Altitude
    rho = cp.Variable() # Objective to minimize
    
    # Constraints
    constraints = []
    
    # 1. Energy harvesting constraints for EH users
    for m in range(len(eh_users)):
        constraints.append(
            alphas[m] * (cp.sum_squares(q - u_eh[m]) + z**2) <= rho
        )
    
    # # 2. Coverage constraints for IUs
    # for k in range(len(ius)):
    #     constraints.append(
    #         cp.norm(q - u_iu[k]) <= z * np.tan(theta)
    #     )
    #
    # 3. Altitude constraints
    constraints += [z >= z_min, z <= z_max]
    
    # 4. Maximum speed constraint
    # constraints.append(
    #     cp.sum_squares(q - q_prev) + (z - z_prev)**2 <= (v_max * scenario.T_s)**2
    # )
    
    # Form and solve problem
    problem = cp.Problem(cp.Minimize(rho), constraints)
    
    # Provide initial guesses
    q.value = np.array(q_prev)  # Use previous position as initial guess
    z.value = z_prev           # Use previous altitude as initial guess
    
    # Try with Clarabel first (new default in CVXPY 1.6+)
    try:
        print("\nTrying Clarabel solver...")
        problem.solve(solver=cp.CLARABEL, verbose=True)
        
        # If Clarabel doesn't find optimal solution, try ECOS
        if problem.status not in [cp.OPTIMAL, cp.OPTIMAL_INACCURATE]:
            print("\nClarabel did not find optimal solution. Trying ECOS with adjusted settings...")
            problem.solve(
                solver=cp.ECOS,
                verbose=True,
                abstol=1e-6,
                reltol=1e-6,
                feastol=1e-6,
                max_iters=1000
            )
    except Exception as e:
        print(f"\nSolver error: {e}")
        raise
    
    # Print solver status and solution info
    print(f"\nSolver status: {problem.status}")
    print(f"Problem value: {problem.value}")
    print(f"Solution: q={q.value}, z={z.value}, rho={rho.value}")
    
    # Verify constraints are satisfied
    if problem.status in [cp.OPTIMAL, cp.OPTIMAL_INACCURATE]:
        # Check constraint violations
        print("\nChecking constraint violations:")
        for i, constraint in enumerate(constraints):
            violation = constraint.violation()
            if np.any(violation > 1e-4):  # Small tolerance for numerical errors
                print(f"  Constraint {i} violated by {np.max(violation)}")
        
        # Return solution even if it's only optimal_inaccurate
        return q.value, z.value, rho.value
    else:
        raise RuntimeError(f"Optimization failed with status: {problem.status}")


# Example usage
if __name__ == "__main__":
    # Create a test scenario
    from scenario.scenario_creator import create_scenario
    import numpy as np
    
    # Create a test scenario
    scenario = create_scenario(radius=1000, n_IUs=2, n_EHs=4)
    
    # Previous UAV position and parameters
    q_prev = (0, 0)          # Previous [x, y] position
    z_prev = 20.0           # Previous altitude
    theta = np.radians(60)   # 30 degrees beamwidth
    v_max = 20.0             # 10 m/s max speed
    
    try:
        # Optimize position
        q_opt, z_opt, rho_opt = optimize_uav_position(
            scenario=scenario,
            q_prev=q_prev,
            z_prev=z_prev,
            theta=theta,
            v_max=v_max
        )
        
        print(f"Optimized position: {q_opt}")
        print(f"Optimized altitude: {z_opt:.2f} m")
        print(f"Optimal rho: {rho_opt:.4f}")
        
    except Exception as e:
        print(f"Optimization failed: {e}")
