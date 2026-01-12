"""
Dimensionless parameters module
Calculates and manages all dimensionless design parameters
"""

import math
from ..config import GRAVITY


class DimensionlessParameters:
    """Container for all dimensionless design parameters"""
    
    def __init__(self):
        # Dimensionless ratios
        self.X_star = None      # Apex location / H
        self.h_star = None      # Structure height / H
        self.S_star = None      # Submergence / H
        self.L_star = None      # Structure length / H
        self.r_star = None      # Apex radius / structure height
        self.theta = None       # Plan-view angle (degrees)
        self.Fr = None          # Froude number
        
        # Derived dimensionless parameters
        self.aspect_ratio = None  # L_s / h_s
        self.relative_submergence = None  # (H - h_s) / H


def calc_dimensionless_apex_location(x_a, H):
    """
    Calculate dimensionless apex location.
    X* = x_a / H
    
    Args:
        x_a: Apex location downstream (ft)
        H: Tailwater depth (ft)
    
    Returns:
        X* (dimensionless)
    """
    if H <= 0:
        return 0
    return x_a / H


def calc_dimensionless_structure_height(h_s, H):
    """
    Calculate dimensionless structure height.
    h* = h_s / H
    
    Args:
        h_s: Structure height (ft)
        H: Tailwater depth (ft)
    
    Returns:
        h* (dimensionless, typically 0.2-0.3)
    """
    if H <= 0:
        return 0
    return h_s / H


def calc_dimensionless_submergence(S, H):
    """
    Calculate dimensionless submergence.
    S* = S / H = (H - h_s) / H
    
    Args:
        S: Submergence depth (ft)
        H: Tailwater depth (ft)
    
    Returns:
        S* (dimensionless, typically 0.7-0.85)
    """
    if H <= 0:
        return 0
    return S / H


def calc_dimensionless_structure_length(L_s, H):
    """
    Calculate dimensionless structure length.
    L* = L_s / H
    
    Args:
        L_s: Structure length along axis (ft)
        H: Tailwater depth (ft)
    
    Returns:
        L* (dimensionless, typically 5-9)
    """
    if H <= 0:
        return 0
    return L_s / H


def calc_dimensionless_apex_radius(r_a, h_s):
    """
    Calculate dimensionless apex radius.
    r* = r_a / h_s
    
    Args:
        r_a: Apex radius of curvature (ft)
        h_s: Structure height (ft)
    
    Returns:
        r* (dimensionless, typically 0.2-0.4)
    """
    if h_s <= 0:
        return 0
    return r_a / h_s


def calc_aspect_ratio(L_s, h_s):
    """
    Calculate aspect ratio of structure.
    AR = L_s / h_s
    
    Args:
        L_s: Structure length (ft)
        h_s: Structure height (ft)
    
    Returns:
        Aspect ratio (dimensionless)
    """
    if h_s <= 0:
        return 0
    return L_s / h_s


def calc_relative_submergence(H, h_s):
    """
    Calculate relative submergence.
    RS = (H - h_s) / H = S* (same as dimensionless submergence)
    
    Args:
        H: Tailwater depth (ft)
        h_s: Structure height (ft)
    
    Returns:
        Relative submergence (0 to 1, where 1 means fully submerged)
    """
    if H <= 0:
        return 0
    return (H - h_s) / H


def compute_all_dimensionless(H, U, h_s, x_a, S, L_s, r_a, theta):
    """
    Compute all dimensionless parameters at once.
    
    Args:
        H: Tailwater depth (ft)
        U: Flow velocity (ft/s)
        h_s: Structure height (ft)
        x_a: Apex location downstream (ft)
        S: Submergence depth (ft)
        L_s: Structure length (ft)
        r_a: Apex radius (ft)
        theta: Plan-view angle (degrees)
    
    Returns:
        DimensionlessParameters object with all values
    """
    params = DimensionlessParameters()
    params.X_star = calc_dimensionless_apex_location(x_a, H)
    params.h_star = calc_dimensionless_structure_height(h_s, H)
    params.S_star = calc_dimensionless_submergence(S, H)
    params.L_star = calc_dimensionless_structure_length(L_s, H)
    params.r_star = calc_dimensionless_apex_radius(r_a, h_s)
    params.theta = theta
    params.Fr = U / math.sqrt(GRAVITY * H) if H > 0 else 0
    params.aspect_ratio = calc_aspect_ratio(L_s, h_s)
    params.relative_submergence = calc_relative_submergence(H, h_s)
    
    return params


def compute_dimensional_from_dimensionless(H, X_star, h_star, S_star, L_star, r_star, theta):
    """
    Convert dimensionless parameters back to dimensional for different H values.
    Useful for scaling designs across flow scenarios.
    
    Args:
        H: Tailwater depth (ft)
        X_star, h_star, S_star, L_star, r_star: Dimensionless parameters
        theta: Plan-view angle (degrees, same for all scales)
    
    Returns:
        Dictionary with dimensional values (x_a, h_s, S, L_s, r_a)
    """
    return {
        'x_a': X_star * H,
        'h_s': h_star * H,
        'S': S_star * H,
        'L_s': L_star * H,
        'r_a': r_star * (h_star * H),  # r* is normalized by h_s
        'theta': theta
    }
