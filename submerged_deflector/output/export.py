"""
Export module for CSV and JSON output
Handles saving design results to files
"""

import csv
import json
from datetime import datetime


def export_to_csv(comparison, W_r, filename=None):
    """
    Export scenario comparison to CSV file.
    
    Args:
        comparison: ScenarioComparison object
        W_r: River width
        filename: Output filename (auto-generated if None)
    
    Returns:
        Filename of created file
    """
    if filename is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"deflector_design_{timestamp}.csv"
    
    table_data = comparison.generate_comparison_table_data()
    intervals = sorted(table_data.keys())
    
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        
        # Header
        header = ['Parameter'] + [f"{iv}-Year" for iv in intervals]
        writer.writerow(header)
        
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
            ('Energy Dissipation (%)', 'energy_diss'),
            ('Reaches Bank', 'reaches_bank')
        ]
        
        for label, key in metrics:
            row = [label]
            for interval in intervals:
                val = table_data[interval].get(key)
                if val is None:
                    row.append("N/A")
                elif key == 'reaches_bank':
                    row.append("Yes" if val else "No")
                else:
                    row.append(f"{val:.2f}")
            writer.writerow(row)
    
    return filename


def export_to_json(comparison, W_r, filename=None):
    """
    Export scenario comparison to JSON file.
    
    Args:
        comparison: ScenarioComparison object
        W_r: River width
        filename: Output filename (auto-generated if None)
    
    Returns:
        Filename of created file
    """
    if filename is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"deflector_design_{timestamp}.json"
    
    data = {
        'timestamp': datetime.now().isoformat(),
        'river_width': W_r,
        'plan_angle': comparison.theta,
        'scenarios': {}
    }
    
    for interval, scenario in comparison.scenarios.items():
        data['scenarios'][f'{interval}-year'] = {
            'hydraulics': {
                'H': scenario.H,
                'U': scenario.U,
                'Q': scenario.Q,
                'Fr': scenario.Fr
            },
            'design': {
                'x_a': scenario.x_a,
                'h_s': scenario.h_s,
                'S': scenario.S,
                'L_s': scenario.L_s,
                'r_a': scenario.r_a,
                'W_b': scenario.W_b
            },
            'performance': {
                'volume': scenario.volume,
                'energy_dissipation': scenario.energy_dissipation,
                'reaches_bank': scenario.reaches_bank
            }
        }
    
    # Add controlling design
    if comparison.controlling_design:
        cd = comparison.controlling_design
        data['controlling_design'] = {
            'recurrence_interval': f'{cd.interval}-year',
            'parameters': {
                'x_a': cd.x_a,
                'h_s': cd.h_s,
                'L_s': cd.L_s,
                'r_a': cd.r_a,
                'theta': comparison.theta,
                'W_b': cd.W_b
            }
        }
    
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)
    
    return filename


def export_full_report(comparison, W_r, warnings, recommendations, filename=None):
    """
    Export comprehensive text report.
    
    Args:
        comparison: ScenarioComparison object
        W_r: River width
        warnings: List of DesignWarning objects
        recommendations: List of recommendation strings
        filename: Output filename (auto-generated if None)
    
    Returns:
        Filename of created file
    """
    if filename is None:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"deflector_report_{timestamp}.txt"
    
    with open(filename, 'w') as f:
        # Header
        f.write("="*80 + "\n")
        f.write("SUBMERGED DEFLECTOR DESIGN REPORT\n")
        f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("="*80 + "\n\n")
        
        # Input summary
        f.write("INPUT PARAMETERS:\n")
        f.write("-"*80 + "\n")
        f.write(f"River Width (W_r): {W_r:.2f} ft\n")
        f.write(f"Plan-View Angle (θ): {comparison.theta:.1f}°\n")
        f.write("\n")
        
        # Comparison table
        f.write("SCENARIO COMPARISON:\n")
        f.write("-"*80 + "\n")
        table_data = comparison.generate_comparison_table_data()
        intervals = sorted(table_data.keys())
        
        header = "Parameter".ljust(25)
        for interval in intervals:
            header += f" {interval:>15}-Year"
        f.write(header + "\n")
        f.write("-"*80 + "\n")
        
        metrics = [
            ('H (ft)', 'H'),
            ('U (ft/s)', 'U'),
            ('Froude Number', 'Fr'),
            ('h_s (ft)', 'h_s'),
            ('L_s (ft)', 'L_s'),
            ('W_b (ft)', 'W_b'),
            ('Volume (ft³)', 'volume'),
            ('Energy Diss. (%)', 'energy_diss'),
            ('Reaches Bank?', 'reaches_bank')
        ]
        
        for label, key in metrics:
            row = label.ljust(25)
            for interval in intervals:
                val = table_data[interval][key]
                if key == 'reaches_bank':
                    row += f" {'Yes' if val else 'No':>15}"
                elif key in ['Fr', 'energy_diss']:
                    row += f" {val:>15.2f}"
                else:
                    row += f" {val:>15.2f}"
            f.write(row + "\n")
        
        f.write("\n")
        
        # Controlling design
        if comparison.controlling_design:
            cd = comparison.controlling_design
            f.write("="*80 + "\n")
            f.write(f"CONTROLLING DESIGN ({cd.interval}-Year):\n")
            f.write("="*80 + "\n")
            f.write(f"Apex Location (x_a): {cd.x_a:.2f} ft\n")
            f.write(f"Structure Height (h_s): {cd.h_s:.2f} ft\n")
            f.write(f"Structure Length (L_s): {cd.L_s:.2f} ft\n")
            f.write(f"Apex Radius (r_a): {cd.r_a:.3f} ft\n")
            f.write(f"Plan Angle (θ): {comparison.theta:.1f}°\n")
            f.write(f"Bank Tie-in (W_b): {cd.W_b:.2f} ft\n")
            f.write("\n")
        
        # Warnings
        if warnings:
            f.write("="*80 + "\n")
            f.write("WARNINGS AND RECOMMENDATIONS:\n")
            f.write("="*80 + "\n")
            for warning in warnings:
                f.write(str(warning) + "\n")
            f.write("\n")
        
        # Recommendations
        if recommendations:
            f.write("="*80 + "\n")
            f.write("DESIGN RECOMMENDATIONS:\n")
            f.write("="*80 + "\n")
            for i, rec in enumerate(recommendations, 1):
                f.write(f"{i}. {rec}\n")
    
    return filename
