# Description: This module defines a class for simulating terrestrial network characteristics.
# The terrestrial network is a circular network with a radius of ''radius'' and bandwidth.
import matplotlib.pyplot as plt
from matplotlib.patches import Circle


class TerrestrialNetwork():
    def __init__(self, IU_set, EH_set, radius, bandwidth):
        self.IU_set = IU_set  # a set of information users
        self.EH_set = EH_set  # a set of energy harvesting users
        self.coverage_area = radius  # in meters
        self.bandwidth = bandwidth  # in Mbps



    def draw(self):
        # Create figure and axis
        fig, ax = plt.subplots(figsize=(10, 8))

        # Draw network coverage area
        circle = Circle((0, 0), self.coverage_area, color='blue', fill=False, linestyle='--', label='Coverage Area')
        ax.add_patch(circle)

        # Draw IU users (Information Users)
        K = len(self.IU_set)
        half_K = K // 2
        
        # Draw near IUs (first half) with 'H' marker
        near_iu_x = [self.IU_set[i].x for i in range(half_K)]
        near_iu_y = [self.IU_set[i].y for i in range(half_K)]
        ax.scatter(near_iu_x, near_iu_y, marker='H', color='blue', s=150, label='Near IUs')
        
        # Draw far IUs (second half) with 'd' marker
        far_iu_x = [self.IU_set[i].x for i in range(half_K, K)]
        far_iu_y = [self.IU_set[i].y for i in range(half_K, K)]
        ax.scatter(far_iu_x, far_iu_y, marker='d', color='blue', s=150, label='Far IUs')
        
        # Draw dashed lines connecting corresponding near and far users
        for k in range(half_K):
            ax.plot([near_iu_x[k], far_iu_x[k]], 
                    [near_iu_y[k], far_iu_y[k]], 
                    'b--', alpha=0.5, linewidth=1)

        # Draw EH users (Energy Harvesting Users)
        if self.EH_set:
            eh_x = [eh.x for eh in self.EH_set]
            eh_y = [eh.y for eh in self.EH_set]
            battery_levels = [eh.energy_remaining / eh.battery_capacity for eh in self.EH_set]

            # Create scatter plot with color map for battery levels
            scatter = ax.scatter(eh_x, eh_y, c=battery_levels, cmap='gray_r', vmin=0, vmax=1, marker='s',
                                 s=50, label='EH Users', edgecolors='black')

            # Add colorbar for battery levels
            cbar = plt.colorbar(scatter, ax=ax)
            cbar.set_label('Battery Level (%)')

        # Set plot limits with some padding
        padding = max(1, self.coverage_area * 0.1)  # 10% padding or 1m, whichever is larger
        ax.set_xlim(-self.coverage_area - padding, self.coverage_area + padding)
        ax.set_ylim(-self.coverage_area - padding, self.coverage_area + padding)

        # Add grid, labels, and legend
        # ax.grid(True, linestyle='--', alpha=0.7)
        ax.set_xlabel('X Coordinate (m)')
        ax.set_ylabel('Y Coordinate (m)')
        ax.set_title('Terrestrial Network Coverage and User Distribution')
        ax.legend(loc='upper right')
        ax.set_aspect('equal', 'box')

        plt.tight_layout()
        return fig, ax
