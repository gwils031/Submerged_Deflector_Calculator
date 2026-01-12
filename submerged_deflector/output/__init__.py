"""
Output and visualization module
Handles report generation, ASCII diagrams, and terminal formatting
"""

from datetime import datetime
import math


def format_header(title, width=80):
    """Format a section header"""
    return "=" * width + "\n" + title.center(width) + "\n" + "=" * width


def format_subheader(title, width=80):
    """Format a subsection header"""
    return "-" * width + "\n" + title + "\n" + "-" * width


def print_design_summary(scenario, dimensionless_params):
    """
    Print summary of a single design scenario.
    
    Args:
        scenario: FlowScenario object
        dimensionless_params: DimensionlessParameters object
    """
    print(f"\n{'='*70}")
    print(f"{scenario.interval}-Year Flow Design Parameters".center(70))
    print(f"{'='*70}")
    
    print(f"\n{'Hydraulic Inputs':.<40} {'Value':>15} {'Unit':>12}")
    print(f"{'-'*70}")
    print(f"{'Tailwater Depth (H)':.<40} {scenario.H:>15.2f} {'ft':>12}")
    print(f"{'Flow Velocity (U)':.<40} {scenario.U:>15.2f} {'ft/s':>12}")
    print(f"{'Froude Number (Fr)':.<40} {scenario.Fr:>15.3f} {'-':>12}")
    
    print(f"\n{'Dimensional Design Parameters':.<40} {'Value':>15} {'Unit':>12}")
    print(f"{'-'*70}")
    print(f"{'Apex Location (X_a)':.<40} {scenario.x_a:>15.2f} {'ft':>12}")
    print(f"{'Structure Height (h_s)':.<40} {scenario.h_s:>15.2f} {'ft':>12}")
    print(f"{'Submergence (S)':.<40} {scenario.S:>15.2f} {'ft':>12}")
    print(f"{'Structure Length (L_s)':.<40} {scenario.L_s:>15.2f} {'ft':>12}")
    print(f"{'Apex Radius (r_a)':.<40} {scenario.r_a:>15.3f} {'ft':>12}")
    print(f"{'Bank Tie-in (W_b)':.<40} {scenario.W_b:>15.2f} {'ft':>12}")
    
    print(f"\n{'Dimensionless Parameters':.<40} {'Value':>15} {'Unit':>12}")
    print(f"{'-'*70}")
    if dimensionless_params:
        print(f"{'Apex Location (X*)':.<40} {dimensionless_params.X_star:>15.3f} {'-':>12}")
        print(f"{'Structure Height (h*)':.<40} {dimensionless_params.h_star:>15.3f} {'-':>12}")
        print(f"{'Submergence (S*)':.<40} {dimensionless_params.S_star:>15.3f} {'-':>12}")
        print(f"{'Structure Length (L*)':.<40} {dimensionless_params.L_star:>15.3f} {'-':>12}")
        print(f"{'Apex Radius (r*)':.<40} {dimensionless_params.r_star:>15.3f} {'-':>12}")
        print(f"{'Aspect Ratio (L_s/h_s)':.<40} {dimensionless_params.aspect_ratio:>15.2f} {'-':>12}")
    
    print(f"\n{'Performance Metrics':.<40} {'Value':>15} {'Unit':>12}")
    print(f"{'-'*70}")
    print(f"{'Estimated Volume':.<40} {scenario.volume:>15.2f} {'ft³':>12}")
    print(f"{'Energy Dissipation':.<40} {scenario.energy_dissipation:>15.1f} {'%':>12}")
    
    status = "✓ REACHES" if scenario.reaches_bank else "✗ DOES NOT REACH"
    print(f"\n{status} river bank")


def print_comparison_table(comparison):
    """
    Print side-by-side comparison of all recurrence intervals.
    
    Args:
        comparison: ScenarioComparison object
    """
    print(f"\n{'='*120}")
    print("MULTI-SCENARIO COMPARISON TABLE".center(120))
    print(f"{'='*120}")
    
    table_data = comparison.generate_comparison_table_data()
    intervals = sorted(table_data.keys())
    
    # Header
    header = "Parameter".ljust(25)
    for interval in intervals:
        header += f" {interval:>15}-Year"
    print(header)
    print("-" * 120)
    
    # Data rows
    metrics = [
        ('H (ft)', 'H'),
        ('U (ft/s)', 'U'),
        ('Froude Number', 'Fr'),
        ('h_s (ft)', 'h_s'),
        ('L_s (ft)', 'L_s'),
        ('r_a (ft)', 'r_a'),
        ('W_b (ft)', 'W_b'),
        ('Volume (ft³)', 'volume'),
        ('Energy Diss. (%)', 'energy_diss'),
        ('Reaches Bank?', 'reaches_bank')
    ]
    
    for label, key in metrics:
        row = label.ljust(25)
        for interval in intervals:
            val = table_data[interval].get(key)
            if val is None:
                row += f" {'N/A':>15}"
            elif key == 'reaches_bank':
                row += f" {'✓ Yes' if val else '✗ No':>15}"
            elif key in ['Fr', 'energy_diss']:
                row += f" {val:>15.2f}"
            else:
                row += f" {val:>15.2f}"
        print(row)


def print_controlling_design(comparison, W_r):
    """
    Print the controlling (most demanding) design parameters.
    
    Args:
        comparison: ScenarioComparison object
        W_r: Required river width
    """
    design = comparison.controlling_design
    if not design:
        return
    
    print(f"\n{'='*70}")
    print(f"CONTROLLING DESIGN ({design.interval}-Year Recurrence)".center(70))
    print(f"{'='*70}")
    print(f"\nThis single design safely accommodates all recurrence intervals.\n")
    
    print(f"{'Apex Location':.<40} {design.x_a:.2f} ft")
    print(f"{'Structure Height':.<40} {design.h_s:.2f} ft")
    print(f"{'Structure Length':.<40} {design.L_s:.2f} ft")
    print(f"{'Apex Radius':.<40} {design.r_a:.3f} ft")
    print(f"{'Plan-View Angle θ':.<40} {comparison.theta:.1f}°")
    print(f"{'Bank Tie-in W_b':.<40} {design.W_b:.2f} ft")
    
    if design.reaches_bank:
        surplus = design.W_b - W_r
        print(f"\n✓ Design REACHES required bank distance")
        print(f"   Required: {W_r:.2f} ft | Achieved: {design.W_b:.2f} ft | Surplus: {surplus:.2f} ft")
    else:
        shortfall = W_r - design.W_b
        print(f"\n✗ Design falls SHORT of required bank distance")
        print(f"   Required: {W_r:.2f} ft | Achieved: {design.W_b:.2f} ft | Shortfall: {shortfall:.2f} ft")
        print(f"\n   Recommendations:")
        print(f"   • Increase structure length (L_star, current L*={design.L_s/design.H:.1f})")
        print(f"   • Or increase plan angle (θ, current {comparison.theta:.1f}°)")


def print_ascii_diagram(design):
    """
    Print ASCII schematic of deflector plan view.
    
    Args:
        design: FlowScenario object
    """
    print(f"\n{'='*70}")
    print("DEFLECTOR PLAN VIEW (Schematic)".center(70))
    print(f"{'='*70}\n")
    
    print("          Upstream                              Downstream")
    print("             ↑                                     ↓")
    print()
    print("       Flow direction  →")
    print()
    print("    Bank  ·  ·  ·  · ·/·/·/·/")
    print("         ·  ·  ·  ·/·/  apex")
    print("    ───  · deflector ·/  ·")
    print("         ·  ·  ·  ·\\·\\ ·  ·")
    print("    Bank  ·  ·  ·  · ·\\·\\·\\·\\")
    print()
    print(f"    Apex Location: {design.x_a:.1f} ft downstream")
    print(f"    Height: {design.h_s:.1f} ft | Length: {design.L_s:.1f} ft | Angle: {design.Fr:.1f}°")
    print(f"    Bank Reach: {design.W_b:.1f} ft")


def print_design_checks(scenario):
    """
    Print results of all geometric feasibility checks.
    
    Args:
        scenario: FlowScenario object
    """
    if not scenario.geometry_checks:
        return
    
    print(f"\n{'='*70}")
    print("DESIGN FEASIBILITY CHECKS".center(70))
    print(f"{'='*70}\n")
    
    for check_name, is_valid, message in scenario.geometry_checks:
        symbol = "✓" if is_valid else "✗"
        print(f"{symbol} {check_name:.<40} {message}")


def print_warnings(warnings):
    """
    Print design warnings and recommendations.
    
    Args:
        warnings: List of DesignWarning objects
    """
    if not warnings:
        return
    
    print(f"\n{'='*70}")
    print("WARNINGS AND RECOMMENDATIONS".center(70))
    print(f"{'='*70}\n")
    
    for warning in warnings:
        print(str(warning))
        print()


def print_recommendations(comparison, W_r):
    """
    Print design recommendations.
    
    Args:
        comparison: ScenarioComparison object
        W_r: Required river width
    """
    recommendations = comparison.recommend_parameter_adjustments(W_r)
    
    if not recommendations:
        return
    
    print(f"\n{'='*70}")
    print("DESIGN RECOMMENDATIONS".center(70))
    print(f"{'='*70}\n")
    
    for i, rec in enumerate(recommendations, 1):
        print(f"{i}. {rec}")
