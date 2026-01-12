"""
Hydraulic calculations module
Handles flow calculations, Manning's equation, and discharge-to-depth conversions
"""

import math
from ..config import GRAVITY, MANNING_TOLERANCE, MAX_ITERATIONS_MANNING


def calc_normal_depth_manning(Q, b, S, n, channel_shape='rectangular', side_slope=None):
    """
    Calculate normal depth using Manning's equation for various channel shapes.
    
    For rectangular: A = b*H, P = b + 2*H
    For trapezoidal: A = (b + z*H)*H, P = b + 2*H*sqrt(1+z²) where z is side slope
    For parabolic: More complex, use simplified version
    
    Args:
        Q: Discharge (ft³/s)
        b: Bottom width (ft)
        S: Bed slope (decimal)
        n: Manning's roughness coefficient
        channel_shape: 'rectangular', 'trapezoidal', or 'parabolic'
        side_slope: For trapezoidal, the ratio z in 1V:zH (horizontal:vertical)
    
    Returns:
        Normal depth H (ft)
    """
    if Q <= 0 or b <= 0 or S <= 0:
        return 0
    
    if channel_shape not in ['rectangular', 'trapezoidal', 'parabolic']:
        channel_shape = 'rectangular'
    
    if side_slope is None:
        side_slope = 1.0  # 1:1 default
    
    # Initial guess
    H_guess = Q / (b * 2)
    
    for iteration in range(MAX_ITERATIONS_MANNING):
        # Calculate area and perimeter based on channel shape
        if channel_shape == 'rectangular':
            A = b * H_guess
            P = b + 2 * H_guess
        elif channel_shape == 'trapezoidal':
            A = (b + side_slope * H_guess) * H_guess
            P = b + 2 * H_guess * math.sqrt(1 + side_slope**2)
        else:  # parabolic (simplified)
            A = (2/3) * b * H_guess
            P = b + (2 * H_guess / 3)
        
        if A <= 0 or P <= 0:
            H_guess *= 1.1
            continue
        
        R = A / P
        Q_calc = (1.49 / n) * A * (R ** (2/3)) * math.sqrt(S)
        
        # Check convergence
        if abs(Q_calc - Q) < MANNING_TOLERANCE:
            return H_guess
        
        # Newton-Raphson step
        dH = 0.001
        if channel_shape == 'rectangular':
            A_plus = b * (H_guess + dH)
            P_plus = b + 2 * (H_guess + dH)
        elif channel_shape == 'trapezoidal':
            A_plus = (b + side_slope * (H_guess + dH)) * (H_guess + dH)
            P_plus = b + 2 * (H_guess + dH) * math.sqrt(1 + side_slope**2)
        else:
            A_plus = (2/3) * b * (H_guess + dH)
            P_plus = b + (2 * (H_guess + dH) / 3)
        
        R_plus = A_plus / P_plus
        Q_plus = (1.49 / n) * A_plus * (R_plus ** (2/3)) * math.sqrt(S)
        
        dQ_dH = (Q_plus - Q_calc) / dH
        if abs(dQ_dH) > 0.0001:
            H_new = H_guess - (Q_calc - Q) / dQ_dH
            if H_new > 0:
                H_guess = H_new
        else:
            break
    
    return H_guess


def calc_velocity_from_discharge(Q, b, H, channel_shape='rectangular', side_slope=None):
    """
    Calculate average velocity from discharge and depth.
    
    Args:
        Q: Discharge (ft³/s)
        b: Bottom width (ft)
        H: Water depth (ft)
        channel_shape: 'rectangular', 'trapezoidal', or 'parabolic'
        side_slope: For trapezoidal
    
    Returns:
        Average velocity U (ft/s)
    """
    if b <= 0 or H <= 0:
        return 0
    
    if side_slope is None:
        side_slope = 1.0
    
    if channel_shape == 'rectangular':
        A = b * H
    elif channel_shape == 'trapezoidal':
        A = (b + side_slope * H) * H
    else:  # parabolic
        A = (2/3) * b * H
    
    if A <= 0:
        return 0
    
    return Q / A


def calc_discharge_from_velocity_depth(U, H, b, channel_shape='rectangular', side_slope=None):
    """
    Calculate discharge from velocity and depth.
    
    Args:
        U: Average velocity (ft/s)
        H: Water depth (ft)
        b: Bottom width (ft)
        channel_shape: Channel geometry
        side_slope: For trapezoidal
    
    Returns:
        Discharge Q (ft³/s)
    """
    if side_slope is None:
        side_slope = 1.0
    
    if channel_shape == 'rectangular':
        A = b * H
    elif channel_shape == 'trapezoidal':
        A = (b + side_slope * H) * H
    else:  # parabolic
        A = (2/3) * b * H
    
    return U * A


def calc_froude_number(U, H):
    """
    Calculate Froude number.
    
    Fr = U / sqrt(g*H)
    
    Args:
        U: Average velocity (ft/s)
        H: Water depth (ft)
    
    Returns:
        Froude number (dimensionless)
    """
    if H <= 0:
        return 0
    return U / math.sqrt(GRAVITY * H)


def calc_shear_velocity(S, H):
    """
    Calculate shear velocity for friction calculations.
    
    u_star = sqrt(g * S * H)
    
    Args:
        S: Bed slope (decimal)
        H: Water depth (ft)
    
    Returns:
        Shear velocity (ft/s)
    """
    if S <= 0 or H <= 0:
        return 0
    return math.sqrt(GRAVITY * S * H)
