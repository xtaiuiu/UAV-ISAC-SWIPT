# class for the entire scenario
import matplotlib.pyplot as plt
from .config import SimulationConfig


# The class for the scenario
class Scenario():
    def __init__(self, uav, tn,
                 T_s=None, N_s=None,
                 g_0=None, N_0=None,
                 z_min=None, z_max=None,
                 ):
        """
        Initialize a simulation scenario.
        
        Args:
            uav: UAV instance
            tn: TerrestrialNetwork instance
            T_s: Duration of a timeslot (s). Default from SimulationConfig.
            N_s: Total number of timeslots. Default from SimulationConfig.
            g_0: Channel power gain at 1m (linear scale). Default from SimulationConfig.
            N_0: Noise power density (W/Hz). Default from SimulationConfig.
        """
        self.uav = uav
        self.tn = tn

        # Simulation parameters with defaults from SimulationConfig
        self.T_s = T_s if T_s is not None else SimulationConfig.T_s
        self.N_s = N_s if N_s is not None else SimulationConfig.N_s
        self.g_0 = g_0 if g_0 is not None else SimulationConfig.g_0
        self.N_0 = N_0 if N_0 is not None else SimulationConfig.N_0
        self.z_min = z_min if z_min is not None else SimulationConfig.z_min
        self.z_max = z_max if z_max is not None else SimulationConfig.z_max

    def reset_scenario(self):
        """
        Set initial values for the decision variables for the scenario.
        Specifically, the bandwidth and the power are equally allocated for all users.
        Important: the initial values for UAV's positions maybe infeasible for the problem, so optimize UAV placement first.
        :return: None
        """
        # 1. Set the bandwidth and power for all users
        for user in self.tn.IU_set:
            user.w = self.tn.bandwidth / (len(self.tn.IU_set) // 2)
            user.p = self.uav.P_max / len(self.tn.IU_set)
        # 2. Set UAV's position parameters
        self.uav.x_prev = self.uav.x
        self.uav.y_prev = self.uav.y
        self.uav.z_prev = self.uav.z

    def draw_scenario(self):
        """
        Draw the entire scenario including the terrestrial network and UAV.
        """
        # Draw the terrestrial network first
        fig, ax = self.tn.draw()

        # Draw the UAV's previous position as a red triangle with dashed boarder
        ax.scatter(self.uav.x_prev, self.uav.y_prev, color='red', marker='^', s=400, linewidth=1, linestyle='--',
                   label='UAV_prev', edgecolors='black')

        # Draw the UAV as a red triangle
        ax.scatter(self.uav.x, self.uav.y, color='red', marker='^', s=400,
                   label='UAV', edgecolors='black')

        # Add a line showing UAV's movement from previous position
        ax.plot([self.uav.x_prev, self.uav.x],
                [self.uav.y_prev, self.uav.y],
                'r--', alpha=0.5)

        # Update the legend to include the UAV
        ax.legend()

        # Set plot title
        plt.title('UAV and Terrestrial Network Scenario')

        # Make sure the plot is displayed with equal aspect ratio
        ax.set_aspect('equal', 'box')

        # Show the plot
        plt.show()

        return fig, ax
