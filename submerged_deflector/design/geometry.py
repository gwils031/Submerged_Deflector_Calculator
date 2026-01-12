"""
Geometric calculations and feasibility checks
Handles bank reach, apex location validation, and structure geometry
"""

import math


def calc_bank_tie_in(L_s, theta_deg):
    """
    Calculate lateral distance reached toward bank.
    W_b = L_s * sin(θ)
    
    This is the perpendicular distance the structure extends from the centerline
    toward the river bank.
    
    Args:
        L_s: Structure length along axis (ft)
        theta_deg: Plan-view angle (degrees)
    
    Returns:
        Lateral bank tie-in distance W_b (ft)
    """
    theta_rad = math.radians(theta_deg)
    return L_s * math.sin(theta_rad)


def calc_diagonal_length(L_s, W_b):
    """
    Calculate actual diagonal length of structure in plan view.
    Useful for estimating construction material requirements.
    
    Args:
        L_s: Length along axis (ft)
        W_b: Lateral reach (ft)
    
    Returns:
        Diagonal distance (ft)
    """
    return math.sqrt(L_s**2 + W_b**2)


def calc_apex_location_distance(x_a, W_r, theta_deg):
    """
    Calculate downstream distance at which apex reaches maximum
    lateral penetration (considers flow direction curvature).
    
    Args:
        x_a: Apex location downstream (ft)
        W_r: River half-width (ft)
        theta_deg: Plan-view angle (degrees)
    
    Returns:
        Effective penetration distance (ft)
    """
    # Simplified: penetration increases as apex moves downstream
    theta_rad = math.radians(theta_deg)
    effective_penetration = x_a * math.tan(theta_rad)
    return effective_penetration


def calc_material_volume_estimate(L_s, h_s, W_b):
    """
    Rough estimate of deflector volume (simplified cone/wedge approximation).
    Useful for cost estimation.
    
    Assumes triangular prism geometry: V ≈ 0.5 * L_s * h_s * W_b
    
    Args:
        L_s: Structure length (ft)
        h_s: Structure height (ft)
        W_b: Bank tie-in distance (ft)
    
    Returns:
        Volume estimate (ft³)
    """
    return 0.5 * L_s * h_s * W_b


def check_bank_reach(W_b, W_r, margin=0):
    """
    Check if structure reaches the riverbank.
    
    Args:
        W_b: Calculated lateral reach (ft)
        W_r: Required river half-width (ft)
        margin: Safety margin (ft), default 0
    
    Returns:
        (reaches_bank: bool, shortfall: float or None)
        If shortfall is negative, structure exceeds bank
    """
    required = W_r + margin
    reaches = W_b >= required
    shortfall = required - W_b if not reaches else None
    return reaches, shortfall


def check_apex_location(x_a, H, valid_range=(0.5, 2.0)):
    """
    Check if apex location is reasonable.
    Typical range: 0.5*H to 2.0*H downstream of structure.
    
    Args:
        x_a: Apex location (ft)
        H: Tailwater depth (ft)
        valid_range: Tuple of (min, max) as multiples of H
    
    Returns:
        (is_valid: bool, message: str)
    """
    ratio = x_a / H if H > 0 else float('inf')
    min_val, max_val = valid_range
    
    if ratio < min_val:
        return False, f"Apex too close to structure (X/H={ratio:.2f}, recommended >{min_val})"
    elif ratio > max_val:
        return False, f"Apex too far downstream (X/H={ratio:.2f}, recommended <{max_val})"
    else:
        return True, f"Apex location reasonable (X/H={ratio:.2f})"


def check_structure_height(h_s, H, valid_range=(0.2, 0.35)):
    """
    Check if structure height is within reasonable bounds.
    
    Args:
        h_s: Structure height (ft)
        H: Tailwater depth (ft)
        valid_range: Tuple of (min, max) as h*/H ratio
    
    Returns:
        (is_valid: bool, message: str)
    """
    ratio = h_s / H if H > 0 else float('inf')
    min_val, max_val = valid_range
    
    if ratio < min_val:
        return False, f"Structure too short (h*/H={ratio:.2f}, recommended >{min_val})"
    elif ratio > max_val:
        return False, f"Structure too tall (h*/H={ratio:.2f}, recommended <{max_val})"
    else:
        return True, f"Structure height reasonable (h*/H={ratio:.2f})"


def check_angle_feasibility(theta_deg, valid_range=(12, 25)):
    """
    Check if plan-view angle is within recommended range.
    
    Args:
        theta_deg: Plan-view angle (degrees)
        valid_range: Tuple of (min, max) degrees
    
    Returns:
        (is_valid: bool, message: str)
    """
    min_angle, max_angle = valid_range
    
    if theta_deg < min_angle:
        return False, f"Angle too shallow ({theta_deg}°, recommended >{min_angle}°)"
    elif theta_deg > max_angle:
        return False, f"Angle too steep ({theta_deg}°, recommended <{max_angle}°) — risk of flow separation"
    else:
        return True, f"Angle within recommended range ({theta_deg}°)"


def check_structure_length(L_s, H, valid_range=(5, 9)):
    """
    Check if structure length is reasonable.
    
    Args:
        L_s: Structure length (ft)
        H: Tailwater depth (ft)
        valid_range: Tuple of (min, max) as L*/H ratio
    
    Returns:
        (is_valid: bool, message: str)
    """
    ratio = L_s / H if H > 0 else float('inf')
    min_val, max_val = valid_range
    
    if ratio < min_val:
        return False, f"Structure too short (L*/H={ratio:.2f}, recommended >{min_val})"
    elif ratio > max_val:
        return False, f"Structure too long (L*/H={ratio:.2f}, recommended <{max_val})"
    else:
        return True, f"Structure length reasonable (L*/H={ratio:.2f})"


def run_geometry_checks(H, x_a, h_s, L_s, theta_deg, W_r, W_b):
    """
    Run all geometric feasibility checks and collect results.
    
    Args:
        H: Tailwater depth (ft)
        x_a: Apex location (ft)
        h_s: Structure height (ft)
        L_s: Structure length (ft)
        theta_deg: Plan-view angle (degrees)
        W_r: Required river width (ft)
        W_b: Calculated lateral reach (ft)
    
    Returns:
        List of (check_name, is_valid, message) tuples
    """
    checks = []
    
    # Apex location
    valid, msg = check_apex_location(x_a, H)
    checks.append(("Apex Location", valid, msg))
    
    # Structure height
    valid, msg = check_structure_height(h_s, H)
    checks.append(("Structure Height", valid, msg))
    
    # Plan-view angle
    valid, msg = check_angle_feasibility(theta_deg)
    checks.append(("Plan-View Angle", valid, msg))
    
    # Structure length
    valid, msg = check_structure_length(L_s, H)
    checks.append(("Structure Length", valid, msg))
    
    # Bank reach
    reaches, shortfall = check_bank_reach(W_b, W_r)
    if reaches:
        checks.append(("Bank Reach", True, f"Structure reaches bank successfully (W_b={W_b:.2f} ft)"))
    else:
        checks.append(("Bank Reach", False, f"Structure falls short by {shortfall:.2f} ft"))
    
    return checks
