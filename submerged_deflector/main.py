#!/usr/bin/env python3
"""
SUBMERGED DEFLECTOR DESIGN CALCULATOR
Comprehensive tool for hydraulic deflector design with multi-scenario analysis

Main application entry point
"""

import sys
import math
from .config import (
    GRAVITY, DEFAULT_MANNING_N, RECURRENCE_INTERVALS,
    DEFAULT_X_STAR, DEFAULT_H_STAR, DEFAULT_S_STAR, 
    DEFAULT_L_STAR, DEFAULT_R_STAR
)

# Import modules
from .hydraulics import (
    calc_normal_depth_manning, calc_velocity_from_discharge,
    calc_froude_number, calc_discharge_from_velocity_depth
)
from .design import compute_all_dimensionless
from .design.geometry import (
    calc_bank_tie_in, calc_material_volume_estimate,
    run_geometry_checks
)
from .design.momentum import (
    calc_energy_dissipation, calc_percent_circulation_reduction,
    calc_surface_return_flow_disruption
)
from .scenarios import FlowScenario, ScenarioComparison
from .validation import validate_design, classify_warnings
from .output import (
    print_design_summary, print_comparison_table,
    print_controlling_design, print_design_checks,
    print_warnings, print_recommendations
)
from .output.export import export_to_csv, export_to_json, export_full_report
from .scaling import FlumModelScaling, get_scaling_recommendations, create_scaling_summary


def calculate_design_parameters(H, U, W_r, theta_deg,
                               X_star=DEFAULT_X_STAR,
                               h_star=DEFAULT_H_STAR,
                               S_star=DEFAULT_S_STAR,
                               L_star=DEFAULT_L_STAR,
                               r_star=DEFAULT_R_STAR):
    """
    Calculate all deflector design parameters for a given flow scenario.
    
    Returns:
        FlowScenario object with all calculated values
    """
    # Create scenario
    scenario = FlowScenario(interval=None, H=H, U=U)
    
    # Froude number
    Fr = calc_froude_number(U, H)
    scenario.Fr = Fr
    
    # Calculate dimensional parameters from dimensionless
    x_a = X_star * H  # apex location
    h_s = h_star * H  # structure height
    S = S_star * H  # submergence
    L_s = L_star * H  # structure length
    r_a = r_star * h_s  # apex radius
    
    scenario.x_a = x_a
    scenario.h_s = h_s
    scenario.S = S
    scenario.L_s = L_s
    scenario.r_a = r_a
    
    # Bank tie-in
    W_b = calc_bank_tie_in(L_s, theta_deg)
    scenario.W_b = W_b
    scenario.reaches_bank = W_b >= W_r
    
    # Performance metrics
    scenario.volume = calc_material_volume_estimate(L_s, h_s, W_b)
    scenario.energy_dissipation = calc_energy_dissipation(U, H, h_s)
    
    # Dimensionless parameters
    scenario.dimensionless_params = compute_all_dimensionless(
        H, U, h_s, x_a, S, L_s, r_a, theta_deg
    )
    
    # Geometry checks
    scenario.geometry_checks = run_geometry_checks(H, x_a, h_s, L_s, theta_deg, W_r, W_b)
    
    # Validation warnings
    all_warnings = validate_design(H, U, h_s, x_a, L_s, theta_deg, W_r, W_b, Fr)
    scenario.warnings = all_warnings
    
    return scenario


def run_quick_mode():
    """
    Quick design mode: user inputs H and U for each recurrence interval
    """
    print("\n" + "="*70)
    print("QUICK DESIGN MODE (Direct H & U Input)".center(70))
    print("="*70 + "\n")
    
    # Base parameters
    W_r = float(input("Enter river half-width W_r (ft): "))
    theta_deg = float(input("Enter plan-view angle θ (degrees, 12-25): "))
    
    print("\nEnter tailwater depth (H) and velocity (U) for each recurrence interval:\n")
    
    # Create comparison
    comparison = ScenarioComparison()
    comparison.W_r = W_r
    comparison.theta = theta_deg
    
    scenarios = []
    for interval in RECURRENCE_INTERVALS:
        print(f"--- {interval}-Year Event ---")
        H = float(input(f"  Tailwater depth H (ft): "))
        U = float(input(f"  Flow velocity U (ft/s): "))
        
        # Calculate design
        scenario = calculate_design_parameters(H, U, W_r, theta_deg)
        scenario.interval = interval
        
        comparison.add_scenario(scenario)
        scenarios.append(scenario)
        print()
    
    # Identify controlling design
    comparison.identify_controlling_design()
    
    # Display results
    for scenario in scenarios:
        print_design_summary(scenario, scenario.dimensionless_params)
        print_design_checks(scenario)
        if scenario.warnings:
            print_warnings(scenario.warnings)
    
    print_comparison_table(comparison)
    print_controlling_design(comparison, W_r)
    comparison.recommend_parameter_adjustments(W_r)
    
    # Export option
    export_choice = input("\nExport results? (csv/json/both/none): ").strip().lower()
    if export_choice in ['csv', 'both']:
        csv_file = export_to_csv(comparison, W_r)
        print(f"✓ Exported to {csv_file}")
    if export_choice in ['json', 'both']:
        json_file = export_to_json(comparison, W_r)
        print(f"✓ Exported to {json_file}")


def run_hydraulic_mode():
    """
    Hydraulic calculation mode: user inputs Q, tool calculates H and U
    """
    print("\n" + "="*70)
    print("HYDRAULIC CALCULATION MODE (Discharge-Based)".center(70))
    print("="*70 + "\n")
    
    # River geometry
    print("--- River Geometry ---")
    b = float(input("Enter channel width b (ft): "))
    S = float(input("Enter bed slope S (decimal, e.g., 0.005): "))
    n_input = input("Enter Manning's roughness n (or press Enter for default 0.035): ").strip()
    n = float(n_input) if n_input else DEFAULT_MANNING_N
    
    # Design parameters
    print("\n--- Design Parameters ---")
    W_r = float(input("Enter river half-width W_r (ft): "))
    theta_deg = float(input("Enter plan-view angle θ (degrees, 12-25): "))
    
    # Discharge inputs
    print("\n--- Discharge Inputs ---")
    discharges = {}
    for interval in RECURRENCE_INTERVALS:
        Q = float(input(f"{interval}-Year Event Q (ft³/s): "))
        discharges[interval] = Q
    
    # Calculate H and U for each interval
    print("\nCalculating hydraulic parameters using Manning's equation...")
    
    comparison = ScenarioComparison()
    comparison.W_r = W_r
    comparison.theta = theta_deg
    
    scenarios = []
    for interval in RECURRENCE_INTERVALS:
        Q = discharges[interval]
        H = calc_normal_depth_manning(Q, b, S, n)
        U = calc_velocity_from_discharge(Q, b, H)
        
        # Calculate design
        scenario = calculate_design_parameters(H, U, W_r, theta_deg)
        scenario.interval = interval
        scenario.Q = Q
        scenario.channel_width = b
        
        comparison.add_scenario(scenario)
        scenarios.append(scenario)
    
    # Identify controlling design
    comparison.identify_controlling_design()
    
    # Display results
    for scenario in scenarios:
        print_design_summary(scenario, scenario.dimensionless_params)
        print_design_checks(scenario)
        if scenario.warnings:
            print_warnings(scenario.warnings)
    
    print_comparison_table(comparison)
    print_controlling_design(comparison, W_r)
    
    # Export option
    export_choice = input("\nExport results? (csv/json/both/none): ").strip().lower()
    if export_choice in ['csv', 'both']:
        csv_file = export_to_csv(comparison, W_r)
        print(f"✓ Exported to {csv_file}")
    if export_choice in ['json', 'both']:
        json_file = export_to_json(comparison, W_r)
        print(f"✓ Exported to {json_file}")


def run_flume_mode():
    """
    Flume scaling mode: scale full-scale design to lab/flume scale
    """
    print("\n" + "="*70)
    print("FLUME SCALING MODE (Physical Model Design)".center(70))
    print("="*70 + "\n")
    
    # Prototype parameters
    print("--- Prototype (Full-Scale) Parameters ---")
    H_proto = float(input("Enter prototype tailwater depth H (ft): "))
    U_proto = float(input("Enter prototype flow velocity U (ft/s): "))
    Q_proto = float(input("Enter prototype discharge Q (ft³/s): "))
    
    # Flume capacity
    print("\n--- Flume Capacity ---")
    b_flume = float(input("Enter flume width (ft): "))
    
    # Get scaling recommendations
    recommendations = get_scaling_recommendations(b_flume)
    
    if not recommendations:
        print(f"\n✗ Flume is too small for this prototype (max width {b_flume} ft)")
        print("Available recommendations would require:")
        for name, sf, req_width in [(n, s, (Q_proto/3**2.5)*s) for n, s in [('1:100', 0.01), ('1:50', 0.02), ('1:20', 0.05), ('1:10', 0.1)]]:
            print(f"  {name}: {req_width:.1f} ft")
        return
    
    print(f"\n✓ Scaling recommendations for {b_flume} ft flume:")
    for i, (name, sf, req_width) in enumerate(recommendations, 1):
        print(f"{i}. {name}: requires {req_width:.2f} ft model width")
    
    # User selects scaling
    choice = int(input("\nSelect scaling (1-" + str(len(recommendations)) + "): ")) - 1
    if choice < 0 or choice >= len(recommendations):
        print("Invalid choice")
        return
    
    scale_name, scaling_factor, _ = recommendations[choice]
    
    # Calculate scaled parameters
    scaling = FlumModelScaling(scaling_factor)
    summary = create_scaling_summary(H_proto, U_proto, Q_proto, scaling_factor)
    
    print(f"\n{'='*70}")
    print(f"FLUME SCALING SUMMARY ({scale_name})".center(70))
    print(f"{'='*70}\n")
    
    print(f"Scale Ratio: {summary['scale_ratio']}")
    print(f"\n{'Prototype':.<40} {'Model':>20} {'Ratio':>15}")
    print(f"{'-'*75}")
    print(f"{'Depth (H)':.<40} {summary['H_prototype']:>10.2f} ft {summary['H_model']:>10.2f} ft {summary['H_ratio']:>15.0f}x")
    print(f"{'Velocity (U)':.<40} {summary['U_prototype']:>10.2f} ft/s {summary['U_model']:>10.2f} ft/s {summary['U_ratio']:>15.2f}x")
    print(f"{'Discharge (Q)':.<40} {summary['Q_prototype']:>10.2f} ft³/s {summary['Q_model']:>10.2f} ft³/s {summary['Q_ratio']:>15.0f}x")
    print(f"{'Froude Number (Fr)':.<40} {summary['Fr_prototype']:>10.3f} {summary['Fr_model']:>10.3f} {('✓ Match' if summary['Fr_match'] else '✗ Mismatch'):>15}")


def main_menu():
    """Display main menu"""
    while True:
        print("\n" + "="*70)
        print("SUBMERGED DEFLECTOR DESIGN CALCULATOR".center(70))
        print("Multi-Scenario Hydraulic Analysis".center(70))
        print("="*70)
        print("\nSelect Mode:")
        print("1. Quick Design (input H and U for each flow)")
        print("2. Hydraulic Calculation (input Q, calculate H and U)")
        print("3. Flume Scaling (scale design for physical modeling)")
        print("4. Exit")
        
        choice = input("\nEnter choice (1-4): ").strip()
        
        if choice == '1':
            try:
                run_quick_mode()
            except KeyboardInterrupt:
                print("\n\nCancelled.")
            except Exception as e:
                print(f"\n✗ Error: {e}")
        
        elif choice == '2':
            try:
                run_hydraulic_mode()
            except KeyboardInterrupt:
                print("\n\nCancelled.")
            except Exception as e:
                print(f"\n✗ Error: {e}")
        
        elif choice == '3':
            try:
                run_flume_mode()
            except KeyboardInterrupt:
                print("\n\nCancelled.")
            except Exception as e:
                print(f"\n✗ Error: {e}")
        
        elif choice == '4':
            print("\nGoodbye!\n")
            sys.exit(0)
        
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main_menu()
