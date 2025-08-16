import random
import math
import numpy as np

import pickle

from scenario.Scenario import Scenario
from scenario.TerrestrialNetwork import TerrestrialNetwork
from scenario.UAV import UAV
from scenario.UserEquipment import EnergyUser, InformationUser


def create_scenario(radius, n_IUs, n_EHs, bandwidth=20, battery_capacity=1000, P_max=1.0):
    """
    Create a scenario with a terrestrial network and a UAV.
    
    Args:
        radius (float): Radius of the terrestrial network coverage area in meters
        n_IUs (int): Number of Information Users (IUs)
        n_EHs (int): Number of Energy Harvesting users (EHs)
        bandwidth (float, optional): Network bandwidth in MHz. Defaults to 20.
        battery_capacity (float, optional): Battery capacity of EH users in mAh. Defaults to 1000 mAh.
        P_max (float, optional): Maximum transmit power of the UAV in Watts. Defaults to 1.0.
        
    Returns:
        Scenario: A Scenario object containing the UAV and terrestrial network
    """
    # Create IUs (distributed in [0, radius/4])
    iu_set = []
    for _ in range(n_IUs):
        # Generate random angle and radius within [0, radius/4]
        r = random.uniform(0, radius / 4)
        theta = random.uniform(0, 2 * math.pi)
        x = r * math.cos(theta)
        y = r * math.sin(theta)

        # Create IU with random small-scale fading (Rayleigh distributed)
        g = np.random.rayleigh()
        iu = InformationUser(g=g, x=x, y=y)
        iu_set.append(iu)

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
    theta = random.uniform(0, 0.5 * math.pi)

    # Create UAV
    uav = UAV(x_prev=x_prev, y_prev=y_prev, z_prev=z_prev,
              x=x_curr, y=y_curr, z=z_curr,
              theta=theta, P_max=P_max)

    # Create and return the scenario
    return Scenario(uav=uav, tn=tn)

def save_scenario(sc, filename):
    with open(filename, 'wb') as f:
        pickle.dump(sc, f)
def load_scenario(filename):
    with open(filename, 'rb') as f:
        sc = pickle.load(f)
    return sc

if __name__ == '__main__':
    radius = 1000
    n_IU = 5
    n_EH = 50
    sc = create_scenario(radius, n_IU, n_EH)
    sc.draw_scenario()
