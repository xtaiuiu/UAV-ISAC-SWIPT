# the base class for all UEs
class User():
    def __init__(self, x=0, y=0):
        self.x = x
        self.y = y


# Information users
class InformationUser(User):
    def __init__(self, g, ps_ratio=0.5, x=0, y=0):
        """
        :param g: Small-scale Rician fading
        :param ps_ratio: the power splitting ratio in SWIPT
        :param x: x coordinate
        :param y: y coordinate
        """
        super().__init__(x, y)
        self.g = g
        self.ps_ratio = ps_ratio


# EH users.
class EnergyUser(User):
    def __init__(self, g, battery_capacity, energy_remaining, eta=0.4, x=0, y=0):
        """
        :param g:
        :param battery_capacity: Capacity of its battery
        :param energy_remaining: the remaining energy
        :param eta: the energy conversion efficiency
        :param x: x coordinate
        :param y: y coordinate
        """
        super().__init__(x, y)
        self.eta = eta
        self.g = g
        if energy_remaining > battery_capacity:
            raise ValueError("The remaining energy cannot exceed the battery capacity.")
        self.battery_capacity = battery_capacity
        self.energy_remaining = energy_remaining


