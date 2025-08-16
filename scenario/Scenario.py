# class for the entire scenario
import matplotlib.pyplot as plt

class Scenario:
    def __init__(self, uav, tn):
        """
        init function
        :param uav: the UAV
        :param tn: the terrestrial network
        """
        self.uav = uav
        self.tn = tn
        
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
