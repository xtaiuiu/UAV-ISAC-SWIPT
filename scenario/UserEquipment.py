# the base class for all UEs
from scenario.config import SimulationConfig


class User():
    def __init__(self, g, battery_capacity, energy_remaining, eta=0.4, x=0, y=0):
        """
        :param g: Small-scale Rician fading
        :param battery_capacity: Capacity of its battery
        :param energy_remaining: the remaining energy
        :param eta: the energy conversion efficiency
        :param x: x coordinate
        :param y: y coordinate
        """
        if energy_remaining > battery_capacity:
            raise ValueError("The remaining energy cannot exceed the battery capacity.")
        self.g = g
        self.battery_capacity = battery_capacity
        self.energy_remaining = energy_remaining
        self.eta = eta
        self.x = x
        self.y = y


# Information users
class InformationUser(User):
    def __init__(self, g, battery_capacity, energy_remaining, eta=0.4, x=0, y=0, ps_ratio=0.5, w=0.01, p=0.01):
        """
        :param ps_ratio: the power splitting ratio in SWIPT
        :param w: the bandwidth allocated to the user, default value is 0.01 MHz
        :param p: the power allocated to the user, default value is 0.01 Watt
        """
        super().__init__(g, battery_capacity, energy_remaining, eta, x, y)
        self.ps_ratio = ps_ratio
        self.w = w
        self.p = p
        self.E_min = (battery_capacity - energy_remaining) / SimulationConfig.N_s


# EH users.
class EnergyUser(User):
    def __init__(self, g, battery_capacity, energy_remaining, eta=0.4, x=0, y=0):
        super().__init__(g, battery_capacity, energy_remaining, eta, x, y)
        self.E_min = (battery_capacity - energy_remaining) / SimulationConfig.N_s
