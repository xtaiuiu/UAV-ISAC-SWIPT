"""
Global simulation configuration parameters.

This module contains default values for various simulation parameters.
These can be overridden when creating a Scenario instance.
"""

class SimulationConfig:
    # Time-related parameters (in seconds)
    T_s = 1           # Duration of a timeslot (100ms)
    N_s = 1000          # Total number of timeslots (100s total simulation time)
    
    # Channel parameters (in linear scale)
    g_0 = 3.24e-4          # Channel power gain at 1m (0.001 ~ -30dB)
    N_0 = 4e-15      # Noise power density (4e-21 W/Hz ~ -174dBm/Hz)

    # UAV parameters
    z_min = 10.0  # Minimum altitude constraint (m)
    z_max = 200.0  # Maximum altitude constraint (m)
    
    # Add more global parameters as needed
    # Example:
    # CARRIER_FREQUENCY = 2.4e9  # 2.4 GHz
    # LIGHT_SPEED = 3e8          # m/s
