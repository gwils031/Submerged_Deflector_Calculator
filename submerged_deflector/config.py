"""
Configuration and constants for Submerged Deflector Design Calculator
"""

# Physical Constants
GRAVITY = 32.2  # ft/s^2

# Hydraulic Defaults
DEFAULT_MANNING_N = 0.035  # Manning's roughness coefficient
MANNING_TOLERANCE = 0.001  # ft³/s, convergence tolerance for depth calculation

# Design Parameter Ranges (dimensionless)
X_STAR_RANGE = (0.5, 1.5)  # Apex location fraction range
H_STAR_RANGE = (0.2, 0.3)  # Structure height fraction range
S_STAR_RANGE = (0.7, 0.85)  # Submergence fraction range
L_STAR_RANGE = (5, 9)  # Structure length fraction range
R_STAR_RANGE = (0.2, 0.4)  # Apex radius fraction range
THETA_RANGE = (12, 25)  # Plan-view angle range (degrees)

# Default Design Parameters (dimensionless)
DEFAULT_X_STAR = 1.0
DEFAULT_H_STAR = 0.25
DEFAULT_S_STAR = 0.8
DEFAULT_L_STAR = 7.0
DEFAULT_R_STAR = 0.3

# Flow Scenarios
RECURRENCE_INTERVALS = [1, 5, 10, 100]  # years

# Froude Number Limits
FROUDE_SUBCRITICAL_MAX = 0.9
FROUDE_VERY_SUBCRITICAL = 0.1

# Channel Shapes
CHANNEL_SHAPES = ['rectangular', 'trapezoidal', 'parabolic']
DEFAULT_CHANNEL_SHAPE = 'rectangular'

# Flume Scaling
STANDARD_SCALING_FACTORS = {
    'small_flume': 0.01,      # 1:100 scale
    'medium_flume': 0.05,     # 1:20 scale
    'large_flume': 0.1        # 1:10 scale
}

# Output Settings
DEFAULT_PRECISION = 2  # decimal places for output
EXPORT_FORMATS = ['csv', 'json', 'txt']

# Warnings and Thresholds
ENERGY_DISSIPATION_CAP = 95  # percent
MIN_BANK_REACH_MARGIN = 0  # ft (0 means must reach bank)
MOMENTUM_REDUCTION_FACTOR = 0.15  # fraction of velocity lost per ft of deflector

# Newton-Raphson iterations for Manning's solver
MAX_ITERATIONS_MANNING = 50

