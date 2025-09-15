import numpy as np


class SubQProblem:
    def __init__(self, w, p, alpha, beta, u_iu, u_eh, z_bounds, theta, v_T, gamma, psi):
        self.w = w  # w and p should have the same size
        self.p = p
        self.alpha = alpha
        self.beta = beta
        self.u_iu = u_iu
        self.u_eh = u_eh
        self.z_bounds = z_bounds
        self.theta = theta
        self.v_T = v_T  # v_{max}^2 T_s^2
        self.gamma = gamma
        self.psi = psi

    @classmethod
    def from_scenario(cls, sc):
        """
        Factory method to build a Sub_q problem from a scenario object
        :param sc: a scenario object
        :return: a Sub_q problem
        """
        tn, uav = sc.tn, sc.uav

        iu, eh = tn.IU_set, tn.EH_set
        K, half_K = len(iu), len(iu) // 2

        w, p = np.array([iu[k].w for k in range(K)]), np.array([iu[k].p for k in range(K)])
        u_iu, u_eh = np.array([[u.x, u.y] for u in iu]), np.array([[u.x, u.y]] for u in eh)
        z_bounds = np.array([sc.z_min, sc.z_max])
        theta = uav.theta
        v_T = uav.v_max ** 2 * sc.T_s ** 2
        gamma, psi = np.array([]), np.array([])




def scenario_to_problem(sc):
    """
    Convert a scenario to a Sub_q problem instance
    :param sc:
    :return: a SubQProblem instance
    """
    pass