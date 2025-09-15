import random
import math
import numpy as np

import pickle

from scenario.Scenario import Scenario
from scenario.TerrestrialNetwork import TerrestrialNetwork
from scenario.UAV import UAV
from scenario.UserEquipment import EnergyUser, InformationUser


def create_scenario(radius, n_IUs, n_EHs, bandwidth=20, battery_capacity=1000, P_max=1.0,
                    T_s=None, N_s=None, g_0=None, N_0=None):
    """
    Create a scenario with a terrestrial network and a UAV.
    
    Args:
        radius (float): Radius of the terrestrial network coverage area in meters
        n_IUs (int): Number of Information Users (IUs)
        n_EHs (int): Number of Energy Harvesting users (EHs)
        bandwidth (float, optional): Network bandwidth in MHz. Defaults to 20.
        battery_capacity (float, optional): Battery capacity of users in mAh. Defaults to 1000 mAh.
        P_max (float, optional): Maximum transmit power of the UAV in Watts. Defaults to 1.0.
        T_s (float, optional): Duration of a timeslot in seconds. Defaults to SimulationConfig.T_s
        N_s (int, optional): Total number of timeslots. Defaults to SimulationConfig.N_s
        g_0 (float, optional): Channel power gain at 1m (linear scale). Defaults to SimulationConfig.g_0
        N_0 (float, optional): Noise power density (W/Hz). Defaults to SimulationConfig.N_0
        
    Returns:
        Scenario: A Scenario object containing the UAV and terrestrial network
    """
    # Create IUs (distributed in [0, radius/4])
    iu_set = []
    # Generate near information users (distributed in [0, radius/4])
    for _ in range(int(n_IUs / 2)):
        # Generate random angle and radius within [0, radius/4]
        r = random.uniform(0, radius / 4)
        theta = random.uniform(0, 2 * math.pi)
        x = r * math.cos(theta)
        y = r * math.sin(theta)

        # Create IU with random small-scale fading (Rayleigh distributed)
        g = np.random.rayleigh()
        energy_remaining = random.uniform(0, battery_capacity)
        iu = InformationUser(g, battery_capacity, energy_remaining, x=x, y=y)
        iu_set.append(iu)
    # Generate far information users (distributed in [radius/3, 2*radius/3])
    for _ in range(int(n_IUs / 2)):
        # Generate random angle and radius within [radius/3, 2*radius/3]
        r = random.uniform(radius / 3, 2 * radius / 3)
        theta = random.uniform(0, 2 * math.pi)
        x = r * math.cos(theta)
        y = r * math.sin(theta)

        # Create IU with random small-scale fading (Rayleigh distributed)
        g = np.random.rayleigh()
        energy_remaining = random.uniform(0, battery_capacity)
        iu = InformationUser(g, battery_capacity, energy_remaining, x=x, y=y)
        iu_set.append(iu)

    # Helper function to calculate distance between two points
    def distance(p1, p2):
        return math.sqrt((p1.x - p2.x) ** 2 + (p1.y - p2.y) ** 2)

    # Pair near and far IUs using minimum distance principle
    K = len(iu_set)
    half_K = K // 2

    # Split into near and far IUs
    near_ius = iu_set[:half_K]
    far_ius = iu_set[half_K:]

    # Create a new list for reordered far IUs
    reordered_far_ius = []
    used_indices = set()

    # For each near IU, find the closest unused far IU
    for near_iu in near_ius:
        min_dist = float('inf')
        best_idx = -1

        for i, far_iu in enumerate(far_ius):
            if i in used_indices:
                continue
            dist = math.sqrt((near_iu.x - far_iu.x) ** 2 + (near_iu.y - far_iu.y) ** 2)
            if dist < min_dist:
                min_dist = dist
                best_idx = i

        if best_idx != -1:
            reordered_far_ius.append(far_ius[best_idx])
            used_indices.add(best_idx)

    # Update the iu_set with reordered far IUs
    iu_set = near_ius + reordered_far_ius

    # Create EHs (distributed in [0, radius])
    eh_set = []
    for _ in range(n_EHs):
        # Generate random angle and radius within [0, radius]
        r = random.uniform(0, radius)
        theta = random.uniform(0, 2 * math.pi)
        x = r * math.cos(theta)
        y = r * math.sin(theta)

        # Create EH with random small-scale fading and random remaining energy
        g = np.random.rayleigh()
        energy_remaining = random.uniform(0, battery_capacity)
        eh = EnergyUser(g=g, battery_capacity=battery_capacity,
                        energy_remaining=energy_remaining, x=x, y=y)
        eh_set.append(eh)

    # Create Terrestrial Network
    tn = TerrestrialNetwork(IU_set=iu_set, EH_set=eh_set, radius=radius, bandwidth=bandwidth)

    # Create UAV with random previous and current positions within the coverage area
    # Previous position
    r_prev = random.uniform(0, radius)
    theta_prev = random.uniform(0, 2 * math.pi)
    x_prev = r_prev * math.cos(theta_prev)
    y_prev = r_prev * math.sin(theta_prev)
    z_prev = random.uniform(50, 200)  # Altitude between 50m and 200m

    # Current position
    r_curr = random.uniform(0, radius)
    theta_curr = random.uniform(0, 2 * math.pi)
    x_curr = r_curr * math.cos(theta_curr)
    y_curr = r_curr * math.sin(theta_curr)
    z_curr = random.uniform(50, 200)  # Altitude between 50m and 200m

    # Random beamwidth angle (in radians)
    theta = random.uniform(math.pi / 6, math.pi / 3)

    # Random maximum flying speed (in m/s)
    v_max = random.uniform(10, 20)

    # Create UAV
    uav = UAV(x_prev=x_prev, y_prev=y_prev, z_prev=z_prev,
              x=x_curr, y=y_curr, z=z_curr,
              theta=theta, P_max=P_max, v_max=v_max)

    # Create and return the scenario
    return Scenario(uav=uav, tn=tn,
                    T_s=T_s, N_s=N_s,
                    g_0=g_0, N_0=N_0)


def save_scenario(sc, filename):
    with open(filename, 'wb') as f:
        pickle.dump(sc, f)


def load_scenario(filename):
    with open(filename, 'rb') as f:
        sc = pickle.load(f)
    return sc


if __name__ == '__main__':
    radius = 1000
    n_IU = 10
    n_EH = 50
    sc = create_scenario(radius, n_IU, n_EH)
    sc.draw_scenario()
