# the base class for all UEs
class User():
    def __init__(self, x=0, y=0):
        self.x = x
        self.y = y


# Information users
class InformationUser(User):
    def __init__(self, g, x=0, y=0):
        """
        :param x: x coordinate
        :param y: y coordinate
        :param g: Small-scale Rician fading
        """
        super().__init__(x, y)
        self.g = g


# EH users.
class EnergyUser(User):
    def __init__(self, g, battery_capacity, energy_remaining, x=0, y=0):
        """
        :param g:
        :param battery_capacity: Capacity of its battery
        :param energy_remaining: the remaining energy
        :param x: x coordinate
        :param y: y coordinate
        """
        super().__init__(x, y)
        self.g = g
        if energy_remaining > battery_capacity:
            raise ValueError("The remaining energy cannot exceed the battery capacity.")
        self.battery_capacity = battery_capacity
        self.energy_remaining = energy_remaining


