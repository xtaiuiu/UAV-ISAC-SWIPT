# class for the entire scenario
import matplotlib.pyplot as plt
from .config import SimulationConfig

# The class for the scenario
class Scenario():
    def __init__(self, uav, tn, 
                 T_s=None, N_s=None, 
                 g_0=None, N_0=None):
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
