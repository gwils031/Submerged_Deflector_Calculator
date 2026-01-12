import math
from datetime import datetime

# -------------------------
# Constants
# -------------------------
G = 32.2  # ft/s^2
MANNING_N = 0.035  # Default Manning's roughness coefficient
RECURRENCE_INTERVALS = [1, 5, 10, 100]  # years

# -------------------------
# Hydraulic Calculations
# -------------------------

def calc_normal_depth(Q, b, S, n):
    """
    Calculate normal depth using Manning's equation.
    Q = (1.49/n) * A * R^(2/3) * S^(1/2)
    For rectangular channel: A = b*H, R = (b*H)/(b+2*H)
    Solves iteratively for H.
    """
    if Q <= 0 or b <= 0:
        return 0
    
    H_guess = Q / (b * 2)  # Initial guess
    for _ in range(50):  # Newton-Raphson iterations
        A = b * H_guess
        P = b + 2 * H_guess
        R = A / P
        Q_calc = (1.49 / n) * A * (R ** (2/3)) * (S ** 0.5)
        
        if abs(Q_calc - Q) < 0.001:
            return H_guess
        
        # Derivative approximation for Newton-Raphson
        dH = 0.001
        A_plus = b * (H_guess + dH)
        P_plus = b + 2 * (H_guess + dH)
        R_plus = A_plus / P_plus
        Q_plus = (1.49 / n) * A_plus * (R_plus ** (2/3)) * (S ** 0.5)
        
        dQ_dH = (Q_plus - Q_calc) / dH
        if abs(dQ_dH) > 0.0001:
            H_guess = H_guess - (Q_calc - Q) / dQ_dH
        else:
            break
    
    return H_guess

def calc_velocity_from_discharge(Q, b, H):
    """Calculate average velocity from discharge."""
    if b <= 0 or H <= 0:
        return 0
    return Q / (b * H)

def calc_froude(U, H):
    """Calculate Froude number."""
    if H <= 0:
        return 0
    return U / math.sqrt(G * H)

def calc_apex_location(H, X_star=1.0):
    """Apex location downstream of structure."""
    return X_star * H

def calc_structure_height(H, h_star=0.25):
    """Height of deflector structure."""
    return h_star * H

def calc_submergence(H, h_s, S_star=0.8):
    """Submergence depth below water surface."""
    return S_star * H

def calc_structure_length(H, L_star=7):
    """Total length of deflector along axis."""
    return L_star * H

def calc_apex_radius(h_s, r_star=0.3):
    """Radius of curvature at apex."""
    return r_star * h_s

def calc_bank_tie_in(L_s, theta_deg):
    """Calculate lateral distance reached toward bank."""
    theta_rad = math.radians(theta_deg)
    W_b = L_s * math.sin(theta_rad)
    return W_b

def calc_material_volume(L_s, h_s, W_b):
    """Rough estimate of deflector volume (simplified cone approximation)."""
    # Approximate as a triangular prism
    volume = 0.5 * L_s * h_s * W_b
    return volume

def calc_energy_dissipation(U, H, h_s):
    """Estimate energy dissipation as percentage of kinetic energy."""
    # Rough estimate based on structure geometry
    # Higher deflection and submergence increase dissipation
    dissipation_factor = (h_s / H) * 100
    return min(dissipation_factor, 95)  # Cap at 95%

# -------------------------
# Validation Functions
# -------------------------

def validate_angle(theta):
    """Check if angle is within typical design range."""
    if theta < 12 or theta > 25:
        return False, f"Angle {theta}° is outside typical range (12-25°). Results may be non-optimal."
    return True, ""

def validate_froude(Fr):
    """Check Froude number range."""
    if Fr > 0.9:
        return False, f"High Froude number ({Fr:.2f}) — supercritical flow. May cause instability."
    elif Fr < 0.1:
        return False, f"Low Froude number ({Fr:.2f}) — very subcritical. Consider smaller structure."
    return True, ""

def validate_inputs(H, U, W_r, theta):
    """Validate all inputs."""
    warnings = []
    
    if H <= 0 or U <= 0 or W_r <= 0:
        return False, "All depth, velocity, and width values must be positive."
    
    valid, msg = validate_angle(theta)
    if not valid:
        warnings.append(msg)
    
    valid, msg = validate_froude(calc_froude(U, H))
    if not valid:
        warnings.append(msg)
    
    return True, warnings

# -------------------------
# Design Calculation
# -------------------------

def run_deflector_design(H, U, W_r, theta_deg, X_star=1.0, h_star=0.25, S_star=0.8, L_star=7, r_star=0.3):
    """Run complete deflector design for given parameters."""
    Fr = calc_froude(U, H)
    X_a = calc_apex_location(H, X_star)
    h_s = calc_structure_height(H, h_star)
    S = calc_submergence(H, h_s, S_star)
    L_s = calc_structure_length(H, L_star)
    r_a = calc_apex_radius(h_s, r_star)
    W_b = calc_bank_tie_in(L_s, theta_deg)
    volume = calc_material_volume(L_s, h_s, W_b)
    energy_diss = calc_energy_dissipation(U, H, h_s)
    
    reaches_bank = W_b >= W_r
    
    return {
        'H': H,
        'U': U,
        'Fr': Fr,
        'X_a': X_a,
        'h_s': h_s,
        'S': S,
        'L_s': L_s,
        'r_a': r_a,
        'W_b': W_b,
        'volume': volume,
        'energy_diss': energy_diss,
        'reaches_bank': reaches_bank,
        'theta': theta_deg
    }

def sensitivity_analysis(H, U, W_r, theta_deg, param_name, percent_change=10):
    """Run sensitivity analysis on a single parameter."""
    base_design = run_deflector_design(H, U, W_r, theta_deg)
    base_L_s = base_design['L_s']
    
    param_map = {
        'H': ('H', H * (1 + percent_change/100)),
        'U': ('U', U * (1 + percent_change/100)),
        'theta': ('theta_deg', theta_deg * (1 + percent_change/100))
    }
    
    if param_name not in param_map:
        return None
    
    key, new_val = param_map[param_name]
    kwargs = {'H': H, 'U': U, 'W_r': W_r, 'theta_deg': theta_deg}
    kwargs[key] = new_val
    
    perturbed_design = run_deflector_design(**kwargs)
    perturbed_L_s = perturbed_design['L_s']
    
    sensitivity = ((perturbed_L_s - base_L_s) / base_L_s) / (percent_change / 100)
    return sensitivity

# -------------------------
# Output Functions
# -------------------------

def print_design_results(design, interval_name=""):
    """Print design results for a single scenario."""
    print(f"\n{'='*70}")
    print(f"Design Parameters {interval_name}")
    print(f"{'='*70}")
    print(f"Tailwater Depth H:                 {design['H']:>10.2f} ft")
    print(f"Flow Velocity U:                   {design['U']:>10.2f} ft/s")
    print(f"Froude Number Fr:                  {design['Fr']:>10.2f}")
    print(f"Apex Location X_a:                 {design['X_a']:>10.2f} ft downstream")
    print(f"Structure Height h_s:              {design['h_s']:>10.2f} ft")
    print(f"Submergence S:                     {design['S']:>10.2f} ft below surface")
    print(f"Structure Length L_s:              {design['L_s']:>10.2f} ft")
    print(f"Apex Radius r_a:                   {design['r_a']:>10.2f} ft")
    print(f"Bank Tie-in W_b:                   {design['W_b']:>10.2f} ft")
    print(f"Estimated Volume:                  {design['volume']:>10.2f} ft³")
    print(f"Energy Dissipation:                {design['energy_diss']:>10.1f} %")
    
    if design['reaches_bank']:
        print(f"\n✓ Structure REACHES bank successfully.")
    else:
        print(f"\n✗ WARNING: Structure does NOT reach bank ({design['W_b']:.2f} ft < required)")

def print_comparison_table(designs, W_r):
    """Print side-by-side comparison of all designs."""
    print(f"\n{'='*100}")
    print(f"COMPARISON TABLE - All Recurrence Intervals")
    print(f"{'='*100}")
    print(f"{'Parameter':<25} {'1-Year':<15} {'5-Year':<15} {'10-Year':<15} {'100-Year':<15}")
    print(f"{'-'*100}")
    
    params = [
        ('H (ft)', 'H'),
        ('U (ft/s)', 'U'),
        ('Froude Number', 'Fr'),
        ('Structure Height (ft)', 'h_s'),
        ('Structure Length (ft)', 'L_s'),
        ('Bank Tie-in (ft)', 'W_b'),
        ('Volume (ft³)', 'volume'),
        ('Energy Diss. (%)', 'energy_diss'),
        ('Reaches Bank?', 'reaches_bank')
    ]
    
    for label, key in params:
        values = []
        for design in designs:
            val = design[key]
            if key == 'reaches_bank':
                values.append("✓ Yes" if val else "✗ No")
            elif key == 'Fr' or key == 'energy_diss':
                values.append(f"{val:.2f}")
            else:
                values.append(f"{val:.2f}")
        print(f"{label:<25} {values[0]:<15} {values[1]:<15} {values[2]:<15} {values[3]:<15}")

def print_conservative_design(designs, W_r):
    """Identify and print the controlling (100-year) design."""
    design_100yr = designs[-1]  # 100-year is last
    
    print(f"\n{'='*70}")
    print(f"CONTROLLING DESIGN (100-Year Recurrence)")
    print(f"{'='*70}")
    print(f"This single design safely accommodates all recurrence intervals.\n")
    print(f"Apex Location X_a:                 {design_100yr['X_a']:.2f} ft")
    print(f"Structure Height h_s:              {design_100yr['h_s']:.2f} ft")
    print(f"Structure Length L_s:              {design_100yr['L_s']:.2f} ft")
    print(f"Apex Radius r_a:                   {design_100yr['r_a']:.2f} ft")
    print(f"Plan-View Angle θ:                 {design_100yr['theta']:.1f}°")
    print(f"Bank Tie-in W_b:                   {design_100yr['W_b']:.2f} ft")
    
    if design_100yr['reaches_bank']:
        print(f"\n✓ Design REACHES required bank distance ({W_r:.2f} ft)")
    else:
        shortfall = W_r - design_100yr['W_b']
        print(f"\n✗ Design falls SHORT by {shortfall:.2f} ft")
        print(f"   Recommendation: Increase structure length (L_star) or angle (θ)")

def print_sensitivity_analysis(H, U, W_r, theta_deg):
    """Print sensitivity analysis results."""
    print(f"\n{'='*70}")
    print(f"SENSITIVITY ANALYSIS (Structure Length)")
    print(f"{'='*70}")
    print(f"Shows % change in L_s per 1% change in input parameter\n")
    
    params = ['H', 'U', 'theta']
    labels = ['Tailwater Depth (H)', 'Flow Velocity (U)', 'Plan Angle (θ)']
    
    for param, label in zip(params, labels):
        sensitivity = sensitivity_analysis(H, U, W_r, theta_deg, param)
        if sensitivity:
            print(f"{label:<25}: {sensitivity:>8.2f} %/1%")

def print_ascii_diagram(design):
    """Print simple ASCII diagram of deflector plan view."""
    print(f"\n{'='*70}")
    print(f"DEFLECTOR PLAN VIEW (Schematic)")
    print(f"{'='*70}\n")
    
    # Simplified diagram
    angle_rad = math.radians(design['theta'])
    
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
    print(f"    Apex Location: {design['X_a']:.1f} ft downstream")
    print(f"    Height: {design['h_s']:.1f} ft | Length: {design['L_s']:.1f} ft | Angle: {design['theta']:.1f}°")
    print(f"    Bank Reach: {design['W_b']:.1f} ft")

def export_to_file(filename, designs, W_r, input_data):
    """Export results to a text file."""
    with open(filename, 'w') as f:
        f.write("="*80 + "\n")
        f.write(f"SUBMERGED DEFLECTOR DESIGN REPORT\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("="*80 + "\n\n")
        
        f.write("INPUT PARAMETERS:\n")
        f.write("-"*80 + "\n")
        for key, val in input_data.items():
            f.write(f"{key:<40}: {val}\n")
        f.write("\n")
        
        f.write("COMPARISON TABLE:\n")
        f.write("-"*80 + "\n")
        f.write(f"{'Parameter':<25} {'1-Year':<15} {'5-Year':<15} {'10-Year':<15} {'100-Year':<15}\n")
        f.write("-"*80 + "\n")
        
        params = [
            ('H (ft)', 'H'),
            ('U (ft/s)', 'U'),
            ('Froude Number', 'Fr'),
            ('Structure Height (ft)', 'h_s'),
            ('Structure Length (ft)', 'L_s'),
            ('Bank Tie-in (ft)', 'W_b'),
            ('Volume (ft³)', 'volume'),
        ]
        
        for label, key in params:
            values = [f"{design[key]:.2f}" for design in designs]
            f.write(f"{label:<25} {values[0]:<15} {values[1]:<15} {values[2]:<15} {values[3]:<15}\n")
        
        f.write("\n" + "="*80 + "\n")
        f.write("CONTROLLING DESIGN (100-Year):\n")
        f.write("="*80 + "\n")
        design_100 = designs[-1]
        f.write(f"Apex Location: {design_100['X_a']:.2f} ft\n")
        f.write(f"Structure Height: {design_100['h_s']:.2f} ft\n")
        f.write(f"Structure Length: {design_100['L_s']:.2f} ft\n")
        f.write(f"Apex Radius: {design_100['r_a']:.2f} ft\n")
        f.write(f"Plan Angle: {design_100['theta']:.1f}°\n")
        f.write(f"Bank Tie-in: {design_100['W_b']:.2f} ft\n")
    
    print(f"\n✓ Results exported to {filename}")

# -------------------------
# Main Program
# -------------------------

def main():
    print("="*70)
    print("SUBMERGED DEFLECTOR DESIGN CALCULATOR")
    print("Multi-Scenario Analysis with Recurrence Intervals")
    print("="*70 + "\n")

    while True:
        print("\nMODE SELECTION:")
        print("1. Quick Design (input H and U directly for each flow)")
        print("2. Hydraulic Calculation (input Q, calculate H and U from channel data)")
        print("3. Load Previous Results")
        print("4. Exit")
        
        mode = input("\nSelect mode (1-4): ").strip()
        
        if mode == '4':
            print("\nGoodbye!")
            break
        
        if mode == '1':
            run_quick_design_mode()
        elif mode == '2':
            run_hydraulic_calc_mode()
        elif mode == '3':
            run_load_mode()
        else:
            print("Invalid selection. Please try again.")

def run_quick_design_mode():
    """Mode 1: User inputs H and U for each recurrence interval."""
    print("\n" + "="*70)
    print("QUICK DESIGN MODE (Direct H & U Input)")
    print("="*70 + "\n")
    
    # Get base parameters
    W_r = float(input("Enter river half-width W_r (ft): "))
    theta_deg = float(input("Enter plan-view angle θ (degrees, 12-25): "))
    
    # Validate angle
    valid, msg = validate_angle(theta_deg)
    if not valid:
        print(f"⚠ {msg}")
    
    print("\nNow enter tailwater depth (H) and velocity (U) for each recurrence interval:\n")
    
    designs = []
    all_inputs = {}
    
    for interval in RECURRENCE_INTERVALS:
        print(f"--- {interval}-Year Event ---")
        H = float(input(f"  Tailwater depth H (ft): "))
        U = float(input(f"  Flow velocity U (ft/s): "))
        
        valid, warnings = validate_inputs(H, U, W_r, theta_deg)
        if not valid:
            print(f"✗ Invalid input")
            return
        if warnings:
            for warning in warnings:
                print(f"⚠ {warning}")
        
        design = run_deflector_design(H, U, W_r, theta_deg)
        designs.append(design)
        all_inputs[f'{interval}-year'] = f"H={H:.2f} ft, U={U:.2f} ft/s"
        print()
    
    # Display results
    print_comparison_table(designs, W_r)
    print_conservative_design(designs, W_r)
    print_ascii_diagram(designs[-1])
    print_sensitivity_analysis(designs[-1]['H'], designs[-1]['U'], W_r, theta_deg)
    
    # Export option
    export_choice = input("\n\nExport results to file? (y/n): ").strip().lower()
    if export_choice == 'y':
        filename = f"deflector_design_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        input_summary = {'River Width': f"{W_r:.2f} ft", 'Plan Angle': f"{theta_deg:.1f}°"}
        input_summary.update(all_inputs)
        export_to_file(filename, designs, W_r, input_summary)

def run_hydraulic_calc_mode():
    """Mode 2: User inputs discharge, tool calculates H and U."""
    print("\n" + "="*70)
    print("HYDRAULIC CALCULATION MODE (Discharge-Based)")
    print("="*70 + "\n")
    
    # Get river geometry
    print("--- River Geometry ---")
    b = float(input("Enter channel width b (ft): "))
    S = float(input("Enter bed slope S (decimal, e.g., 0.005): "))
    
    n_input = input("Enter Manning's roughness n (or press Enter for default 0.035): ").strip()
    n = float(n_input) if n_input else MANNING_N
    
    # Get design parameters
    print("\n--- Design Parameters ---")
    W_r = float(input("Enter river half-width W_r (ft): "))
    theta_deg = float(input("Enter plan-view angle θ (degrees, 12-25): "))
    
    # Get discharges for each interval
    print("\n--- Discharge Inputs ---")
    print("Enter discharge (Q) for each recurrence interval:\n")
    
    discharges = {}
    all_inputs = {'Channel Width': f"{b:.2f} ft", 'Bed Slope': f"{S:.4f}", 
                  "Manning's n": f"{n:.3f}", 'River Width': f"{W_r:.2f} ft", 
                  'Plan Angle': f"{theta_deg:.1f}°"}
    
    for interval in RECURRENCE_INTERVALS:
        Q = float(input(f"{interval}-Year Event Q (ft³/s): "))
        discharges[interval] = Q
        all_inputs[f'{interval}-year Q'] = f"{Q:.2f} ft³/s"
    
    # Calculate H and U for each interval
    print("\nCalculating hydraulic parameters...")
    designs = []
    
    for interval in RECURRENCE_INTERVALS:
        Q = discharges[interval]
        H = calc_normal_depth(Q, b, S, n)
        U = calc_velocity_from_discharge(Q, b, H)
        
        valid, warnings = validate_inputs(H, U, W_r, theta_deg)
        if not valid:
            print(f"✗ Invalid conditions for {interval}-year flow")
            return
        if warnings:
            print(f"⚠ {interval}-year: {warnings[0]}")
        
        design = run_deflector_design(H, U, W_r, theta_deg)
        designs.append(design)
    
    # Display results
    print_comparison_table(designs, W_r)
    print_conservative_design(designs, W_r)
    print_ascii_diagram(designs[-1])
    print_sensitivity_analysis(designs[-1]['H'], designs[-1]['U'], W_r, theta_deg)
    
    # Export option
    export_choice = input("\n\nExport results to file? (y/n): ").strip().lower()
    if export_choice == 'y':
        filename = f"deflector_design_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        export_to_file(filename, designs, W_r, all_inputs)

def run_load_mode():
    """Mode 3: Load and review previous results."""
    print("\n" + "="*70)
    print("LOAD PREVIOUS RESULTS")
    print("="*70 + "\n")
    print("(Feature for future implementation)")

if __name__ == "__main__":
    main()
