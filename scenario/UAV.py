# The class for UAV
class UAV():
    def __init__(self, x_prev, y_prev, z_prev, x, y, z, theta, P_max, v_max):
        self.x_prev = x_prev
        self.y_prev = y_prev
        self.z_prev = z_prev
        self.x = x
        self.y = y
        self.z = z
        self.theta = theta
        self.P_max = P_max
        self.v_max = v_max

