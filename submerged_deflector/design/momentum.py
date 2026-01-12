"""
Flow momentum and interaction calculations
Estimates momentum redistribution and energy dissipation effects
"""

import math
from ..config import GRAVITY, MOMENTUM_REDUCTION_FACTOR


def calc_energy_dissipation(U, H, h_s, energy_cap=95):
    """
    Estimate energy dissipation as percentage of kinetic energy.
    
    Energy dissipation is proportional to structure height and submergence.
    Dissipation % ≈ (h_s / H) * 100
    
    Args:
        U: Flow velocity (ft/s)
        H: Tailwater depth (ft)
        h_s: Structure height (ft)
        energy_cap: Maximum dissipation % (default 95%)
    
    Returns:
        Energy dissipation (%)
    """
    if H <= 0:
        return 0
    
    dissipation_factor = (h_s / H) * 100
    return min(dissipation_factor, energy_cap)


def calc_lateral_momentum_component(U, theta_deg):
    """
    Calculate lateral momentum component imparted by deflector.
    
    Lateral momentum component: U_lat = U * sin(θ)
    
    Args:
        U: Flow velocity (ft/s)
        theta_deg: Plan-view angle (degrees)
    
    Returns:
        Lateral velocity component (ft/s)
    """
    theta_rad = math.radians(theta_deg)
    return U * math.sin(theta_rad)


def calc_longitudinal_momentum_component(U, theta_deg):
    """
    Calculate longitudinal (downstream) momentum component after deflection.
    
    Longitudinal component: U_long = U * cos(θ)
    
    Args:
        U: Flow velocity (ft/s)
        theta_deg: Plan-view angle (degrees)
    
    Returns:
        Longitudinal velocity component (ft/s)
    """
    theta_rad = math.radians(theta_deg)
    return U * math.cos(theta_rad)


def calc_momentum_reduction(U, L_s, factor=MOMENTUM_REDUCTION_FACTOR):
    """
    Estimate velocity reduction due to momentum loss at structure.
    
    Simplified model: velocity is reduced as water interacts with deflector.
    Reduction proportional to structure length and friction.
    
    ΔU / U ≈ factor * (L_s / (L_s + reference_length))
    
    Args:
        U: Original flow velocity (ft/s)
        L_s: Structure length (ft)
        factor: Momentum loss factor (default 0.15)
    
    Returns:
        Velocity reduction (ft/s)
    """
    # Reference length proportional to typical deflector
    ref_length = 100  # ft (tunable)
    reduction_ratio = factor * (L_s / (L_s + ref_length))
    return U * reduction_ratio


def calc_surface_return_flow_disruption(U, h_s, H, theta_deg):
    """
    Estimate disruption of surface return flow (roller disruption).
    
    Surface return flow: u_r = U * (h_s / H) (rough estimate)
    Disruption factor: disruption = u_r * (1 - h_s/H) * sin(θ)
    
    Lower values = better deflector performance (less circulation).
    
    Args:
        U: Flow velocity (ft/s)
        h_s: Structure height (ft)
        H: Tailwater depth (ft)
        theta_deg: Plan-view angle (degrees)
    
    Returns:
        Estimated return flow velocity after disruption (ft/s)
    """
    if H <= 0:
        return 0
    
    theta_rad = math.radians(theta_deg)
    h_ratio = h_s / H
    
    # Estimate original return flow
    u_r = U * h_ratio
    
    # Disruption reduces return flow
    disruption = u_r * (1 - h_ratio) * math.sin(theta_rad)
    
    # Remaining return flow
    u_r_remaining = max(0, u_r - disruption)
    
    return u_r_remaining


def calc_percent_circulation_reduction(U, h_s, H, theta_deg):
    """
    Calculate percent reduction in vertical circulation at structure.
    
    This helps validate the design's effectiveness at breaking up the roller.
    
    Reduction % = 100 * (1 - u_r_disrupted / u_r_original)
    
    Args:
        U: Flow velocity (ft/s)
        h_s: Structure height (ft)
        H: Tailwater depth (ft)
        theta_deg: Plan-view angle (degrees)
    
    Returns:
        Percent reduction in circulation (0-100%)
    """
    if H <= 0:
        return 0
    
    h_ratio = h_s / H
    u_r_original = U * h_ratio
    
    if u_r_original == 0:
        return 0
    
    u_r_disrupted = calc_surface_return_flow_disruption(U, h_s, H, theta_deg)
    
    reduction = (1 - (u_r_disrupted / u_r_original)) * 100
    return max(0, min(reduction, 100))


def calc_specific_energy(U, H):
    """
    Calculate specific energy (energy per unit weight).
    E = (U²/2g) + H
    
    Args:
        U: Flow velocity (ft/s)
        H: Water depth (ft)
    
    Returns:
        Specific energy (ft)
    """
    return (U**2 / (2 * GRAVITY)) + H


def calc_energy_loss_across_structure(U_upstream, H_upstream, U_downstream, H_downstream):
    """
    Calculate energy loss across the deflector structure.
    
    ΔE = E_upstream - E_downstream
    
    Args:
        U_upstream: Velocity before structure (ft/s)
        H_upstream: Depth before structure (ft)
        U_downstream: Velocity after structure (ft/s)
        H_downstream: Depth after structure (ft)
    
    Returns:
        Energy loss (ft)
    """
    E_upstream = calc_specific_energy(U_upstream, H_upstream)
    E_downstream = calc_specific_energy(U_downstream, H_downstream)
    return E_upstream - E_downstream


def calc_froude_jump_expectation(Fr_upstream):
    """
    Check if hydraulic jump expected based on upstream Froude number.
    
    Jump occurs if Fr > 1 (supercritical).
    
    Args:
        Fr_upstream: Upstream Froude number
    
    Returns:
        (jump_expected: bool, description: str)
    """
    if Fr_upstream > 1:
        return True, f"Hydraulic jump expected (Fr={Fr_upstream:.2f} > 1.0)"
    elif Fr_upstream > 0.9:
        return True, f"Possible hydraulic jump (Fr={Fr_upstream:.2f} near 1.0)"
    else:
        return False, f"No hydraulic jump expected (Fr={Fr_upstream:.2f} < 1.0)"


def estimate_scour_potential(U, h_s, H, d_50=None):
    """
    Rough estimate of scour potential at deflector base.
    
    High velocity and submerged height increase scour risk.
    
    Args:
        U: Flow velocity (ft/s)
        h_s: Structure height (ft)
        H: Tailwater depth (ft)
        d_50: Median bed material size (ft), if known
    
    Returns:
        Scour risk index (0-100, where 100 = severe risk)
    """
    # Simplified: scour risk proportional to velocity and structure submergence
    vel_factor = min((U / 10), 1.0)  # Normalized by typical erosive velocity ~10 ft/s
    submergence_factor = (h_s / H) if H > 0 else 0
    
    risk = (vel_factor + submergence_factor) / 2 * 100
    return min(risk, 100)
