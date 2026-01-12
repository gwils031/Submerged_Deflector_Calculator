"""
Validation, warnings, and design feasibility checks
Provides user guidance and alerts for design issues
"""


class DesignWarning:
    """Container for a design warning"""
    
    def __init__(self, level, category, message, suggestion=None):
        self.level = level  # 'info', 'warning', 'error'
        self.category = category  # e.g., 'angle', 'bank_reach', 'froude'
        self.message = message
        self.suggestion = suggestion
    
    def __str__(self):
        symbol = {'info': 'ℹ', 'warning': '⚠', 'error': '✗'}[self.level]
        result = f"{symbol} {self.message}"
        if self.suggestion:
            result += f"\n  → {self.suggestion}"
        return result


def validate_input_range(value, min_val, max_val, name):
    """
    Validate that value is within acceptable range.
    
    Returns:
        (is_valid: bool, warning: DesignWarning or None)
    """
    if value < min_val:
        return False, DesignWarning(
            'error', 'input',
            f"{name} is below minimum ({value} < {min_val})",
            f"Please enter a value >= {min_val}"
        )
    elif value > max_val:
        return False, DesignWarning(
            'error', 'input',
            f"{name} is above maximum ({value} > {max_val})",
            f"Please enter a value <= {max_val}"
        )
    return True, None


def validate_froude_number(Fr):
    """
    Check Froude number and return appropriate warnings.
    
    Returns:
        List of DesignWarning objects
    """
    warnings = []
    
    if Fr > 0.9:
        warnings.append(DesignWarning(
            'warning', 'froude',
            f"High Froude number (Fr={Fr:.2f}, approaching supercritical)",
            "May cause flow instability. Consider reducing velocity or increasing depth."
        ))
    elif Fr < 0.1:
        warnings.append(DesignWarning(
            'warning', 'froude',
            f"Very low Froude number (Fr={Fr:.2f})",
            "Very slow, shallow flow. Consider larger structure for better performance."
        ))
    
    return warnings


def validate_angle(theta_deg, valid_range=(12, 25)):
    """
    Check plan-view angle against design standards.
    
    Returns:
        List of DesignWarning objects
    """
    warnings = []
    min_angle, max_angle = valid_range
    
    if theta_deg < min_angle:
        warnings.append(DesignWarning(
            'warning', 'angle',
            f"Plan angle is shallow ({theta_deg}°, recommended >{min_angle}°)",
            "May not effectively deflect flow. Increase angle to 15-20°."
        ))
    elif theta_deg > max_angle:
        warnings.append(DesignWarning(
            'warning', 'angle',
            f"Plan angle is steep ({theta_deg}°, recommended <{max_angle}°)",
            "Risk of flow separation and turbulence. Reduce to 18-22°."
        ))
    
    return warnings


def validate_structure_height(h_s, H, valid_range=(0.2, 0.35)):
    """
    Check structure height relative to depth.
    
    Returns:
        List of DesignWarning objects
    """
    warnings = []
    ratio = h_s / H if H > 0 else 0
    min_ratio, max_ratio = valid_range
    
    if ratio < min_ratio:
        warnings.append(DesignWarning(
            'warning', 'height',
            f"Structure too short (h*={ratio:.3f}, recommended >{min_ratio})",
            "May not effectively disrupt roller. Increase h_star to 0.25-0.30."
        ))
    elif ratio > max_ratio:
        warnings.append(DesignWarning(
            'warning', 'height',
            f"Structure too tall (h*={ratio:.3f}, recommended <{max_ratio})",
            "Creates excessive blocking. Reduce h_star to 0.20-0.25."
        ))
    
    return warnings


def validate_structure_length(L_s, H, valid_range=(5, 9)):
    """
    Check structure length relative to depth.
    
    Returns:
        List of DesignWarning objects
    """
    warnings = []
    ratio = L_s / H if H > 0 else 0
    min_ratio, max_ratio = valid_range
    
    if ratio < min_ratio:
        warnings.append(DesignWarning(
            'warning', 'length',
            f"Structure too short (L*={ratio:.2f}, recommended >{min_ratio})",
            "May not reach bank. Increase L_star to 6-8."
        ))
    elif ratio > max_ratio:
        warnings.append(DesignWarning(
            'warning', 'length',
            f"Structure too long (L*={ratio:.2f}, recommended <{max_ratio})",
            "Unnecessarily expensive. Reduce L_star to 6-7."
        ))
    
    return warnings


def validate_apex_location(x_a, H, valid_range=(0.5, 2.0)):
    """
    Check apex location relative to depth.
    
    Returns:
        List of DesignWarning objects
    """
    warnings = []
    ratio = x_a / H if H > 0 else 0
    min_ratio, max_ratio = valid_range
    
    if ratio < min_ratio:
        warnings.append(DesignWarning(
            'warning', 'apex',
            f"Apex location too close (X*={ratio:.2f}, recommended >{min_ratio})",
            "Apex may be within dead zone. Increase X_star to 0.8-1.2."
        ))
    elif ratio > max_ratio:
        warnings.append(DesignWarning(
            'warning', 'apex',
            f"Apex location too far (X*={ratio:.2f}, recommended <{max_ratio})",
            "Apex far from structure. Reduce X_star to 0.8-1.0."
        ))
    
    return warnings


def validate_bank_reach(W_b, W_r):
    """
    Check if structure reaches required bank distance.
    
    Returns:
        List of DesignWarning objects
    """
    warnings = []
    
    if W_b < W_r:
        shortfall = W_r - W_b
        warnings.append(DesignWarning(
            'error', 'bank_reach',
            f"Structure does NOT reach bank (W_b={W_b:.2f} ft, need {W_r:.2f} ft)",
            f"Increase structure length or angle to gain {shortfall:.2f} ft."
        ))
    elif W_b >= W_r * 1.1:
        surplus = W_b - W_r
        warnings.append(DesignWarning(
            'info', 'bank_reach',
            f"Structure overshoots bank by {surplus:.2f} ft (reasonable margin)",
            None
        ))
    else:
        warnings.append(DesignWarning(
            'info', 'bank_reach',
            f"Structure reaches bank (W_b={W_b:.2f} ft)",
            None
        ))
    
    return warnings


def validate_design(H, U, h_s, x_a, L_s, theta_deg, W_r, W_b, Fr):
    """
    Run comprehensive validation on entire design.
    
    Returns:
        List of DesignWarning objects
    """
    all_warnings = []
    
    # Input validation
    if H <= 0 or U <= 0 or W_r <= 0:
        all_warnings.append(DesignWarning(
            'error', 'input',
            "Invalid input: H, U, and W_r must be positive",
            None
        ))
        return all_warnings
    
    # Froude
    all_warnings.extend(validate_froude_number(Fr))
    
    # Angle
    all_warnings.extend(validate_angle(theta_deg))
    
    # Structure geometry
    all_warnings.extend(validate_structure_height(h_s, H))
    all_warnings.extend(validate_structure_length(L_s, H))
    all_warnings.extend(validate_apex_location(x_a, H))
    
    # Bank reach (most critical)
    all_warnings.extend(validate_bank_reach(W_b, W_r))
    
    return all_warnings


def classify_warnings(warnings):
    """
    Organize warnings by severity level.
    
    Args:
        warnings: List of DesignWarning objects
    
    Returns:
        Dictionary with 'errors', 'warnings', 'info' keys
    """
    classified = {'error': [], 'warning': [], 'info': []}
    
    for w in warnings:
        classified[w.level].append(w)
    
    return classified


def has_critical_issues(warnings):
    """Check if any critical errors present"""
    return any(w.level == 'error' for w in warnings)
