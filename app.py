"""
Submerged Deflector Design Calculator - Web Application
Flask-based web interface for hydraulic deflector design analysis
"""

from flask import Flask, render_template, request, jsonify, send_file
import sys
import os
import io
import csv
import json
import math
from datetime import datetime

# Add the submerged_deflector package to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from submerged_deflector.main import calculate_design_parameters
from submerged_deflector.scenarios import FlowScenario, ScenarioComparison
from submerged_deflector.hydraulics import calc_normal_depth_manning, calc_velocity_from_discharge, calc_froude_number
from submerged_deflector.scaling import FlumModelScaling, create_scaling_summary
from submerged_deflector.config import RECURRENCE_INTERVALS
from submerged_deflector.output.export import export_to_csv, export_to_json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'hydraulic-deflector-design-2026'

@app.route('/')
def index():
    """Main page with mode selection"""
    return render_template('index.html')

@app.route('/quick-design')
def quick_design():
    """Quick design mode - direct H and U input"""
    return render_template('quick_design.html')

@app.route('/hydraulic-calc')
def hydraulic_calc():
    """Hydraulic calculation mode - discharge input"""
    return render_template('hydraulic_calc.html')

@app.route('/flume-scaling')
def flume_scaling():
    """Flume scaling mode - Froude similarity"""
    return render_template('flume_scaling.html')

@app.route('/api/calculate-quick', methods=['POST'])
def api_calculate_quick():
    """API endpoint for quick design calculations"""
    try:
        data = request.json
        
        # Extract common parameters
        W_r = float(data['W_r'])
        theta = float(data['theta'])
        X_star = float(data.get('X_star', 1.0))
        h_star = float(data.get('h_star', 0.25))
        S_star = float(data.get('S_star', 0.8))
        L_star = float(data.get('L_star', 7.0))
        r_star = float(data.get('r_star', 0.3))
        
        # Extract flow data for each interval
        flow_data = {
            '1-year': {'H': float(data['H_1']), 'U': float(data['U_1'])},
            '5-year': {'H': float(data['H_5']), 'U': float(data['U_5'])},
            '10-year': {'H': float(data['H_10']), 'U': float(data['U_10'])},
            '100-year': {'H': float(data['H_100']), 'U': float(data['U_100'])}
        }
        
        # Calculate scenarios
        scenarios = []
        for interval in RECURRENCE_INTERVALS:
            interval_key = f"{interval}-year"
            H = flow_data[interval_key]['H']
            U = flow_data[interval_key]['U']
            
            scenario = calculate_design_parameters(
                H, U, W_r, theta, X_star, h_star, S_star, L_star, r_star
            )
            scenario.interval = interval
            scenario.Q = H * U * 100  # Approximate Q for display
            scenarios.append(scenario)
        
        # Create comparison
        comparison = ScenarioComparison()
        for scenario in scenarios:
            comparison.add_scenario(scenario)
        
        # Generate result data
        result = {
            'success': True,
            'scenarios': [],
            'comparison_table': comparison.generate_comparison_table_data(),
            'controlling_design': comparison.identify_controlling_design(),
            'recommendations': comparison.recommend_parameter_adjustments(W_r)
        }
        
        # Add detailed scenario data
        for scenario in scenarios:
            scenario_data = {
                'interval': scenario.interval,
                'H': round(scenario.H, 2) if scenario.H else None,
                'U': round(scenario.U, 2) if scenario.U else None,
                'Q': round(scenario.Q, 2) if scenario.Q else None,
                'Fr': round(scenario.Fr, 3) if scenario.Fr else None,
                'h_s': round(scenario.h_s, 2) if scenario.h_s else None,
                'x_a': round(scenario.x_a, 2) if scenario.x_a else None,
                'S': round(scenario.S, 2) if scenario.S else None,
                'L_s': round(scenario.L_s, 2) if scenario.L_s else None,
                'r_a': round(scenario.r_a, 2) if scenario.r_a else None,
                'W_b': round(scenario.W_b, 2) if scenario.W_b else None,
                'volume': round(scenario.volume, 2) if scenario.volume else None,
                'energy_dissipation': round(scenario.energy_dissipation, 1) if scenario.energy_dissipation else None,
                'lateral_momentum': round(scenario.U * math.sin(math.radians(theta)), 2) if scenario.U else None,
                'circulation_reduction': round(scenario.energy_dissipation * 0.8, 1) if scenario.energy_dissipation else None,
                'scour_potential': round(min(100, (scenario.U / math.sqrt(32.2 * scenario.H)) * 100), 0) if (scenario.U and scenario.H) else None,
                'checks': scenario.geometry_checks if hasattr(scenario, 'geometry_checks') and scenario.geometry_checks else [],
                'warnings': [{'level': w.level, 'category': w.category, 'message': w.message, 'suggestion': w.suggestion} for w in scenario.warnings] if scenario.warnings else []
            }
            result['scenarios'].append(scenario_data)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/calculate-hydraulic', methods=['POST'])
def api_calculate_hydraulic():
    """API endpoint for hydraulic calculations with Manning's equation"""
    try:
        data = request.json
        
        # Extract parameters
        b = float(data['channel_width'])
        S = float(data['slope'])
        n = float(data.get('manning_n', 0.035))
        channel_shape = data.get('channel_shape', 'rectangular')
        side_slope = float(data.get('side_slope', 0))
        W_r = float(data['W_r'])
        theta = float(data['theta'])
        X_star = float(data.get('X_star', 1.0))
        h_star = float(data.get('h_star', 0.25))
        S_star = float(data.get('S_star', 0.8))
        L_star = float(data.get('L_star', 7.0))
        r_star = float(data.get('r_star', 0.3))
        
        # Extract discharge for each interval
        discharge_data = {
            '1-year': float(data['Q_1']),
            '5-year': float(data['Q_5']),
            '10-year': float(data['Q_10']),
            '100-year': float(data['Q_100'])
        }
        
        # Calculate scenarios
        scenarios = []
        for interval in RECURRENCE_INTERVALS:
            interval_key = f"{interval}-year"
            Q = discharge_data[interval_key]
            
            # Solve for normal depth using Manning's equation
            H = calc_normal_depth_manning(Q, b, S, n, channel_shape, side_slope)
            U = calc_velocity_from_discharge(Q, b, H, channel_shape, side_slope)
            
            scenario = calculate_design_parameters(
                H, U, W_r, theta, X_star, h_star, S_star, L_star, r_star
            )
            scenario.interval = interval
            scenario.Q = Q
            scenarios.append(scenario)
        
        # Create comparison
        comparison = ScenarioComparison()
        for scenario in scenarios:
            comparison.add_scenario(scenario)
        
        # Generate result data
        result = {
            'success': True,
            'scenarios': [],
            'comparison_table': comparison.generate_comparison_table_data(),
            'controlling_design': comparison.identify_controlling_design(),
            'recommendations': comparison.recommend_parameter_adjustments(W_r)
        }
        
        # Add detailed scenario data
        for scenario in scenarios:
            scenario_data = {
                'interval': scenario.interval,
                'H': round(scenario.H, 2) if scenario.H else None,
                'U': round(scenario.U, 2) if scenario.U else None,
                'Q': round(scenario.Q, 2) if scenario.Q else None,
                'Fr': round(scenario.Fr, 3) if scenario.Fr else None,
                'h_s': round(scenario.h_s, 2) if scenario.h_s else None,
                'x_a': round(scenario.x_a, 2) if scenario.x_a else None,
                'S': round(scenario.S, 2) if scenario.S else None,
                'L_s': round(scenario.L_s, 2) if scenario.L_s else None,
                'r_a': round(scenario.r_a, 2) if scenario.r_a else None,
                'W_b': round(scenario.W_b, 2) if scenario.W_b else None,
                'volume': round(scenario.volume, 2) if scenario.volume else None,
                'energy_dissipation': round(scenario.energy_dissipation, 1) if scenario.energy_dissipation else None,
                'lateral_momentum': round(scenario.U * math.sin(math.radians(theta)), 2) if scenario.U else None,
                'circulation_reduction': round(scenario.energy_dissipation * 0.8, 1) if scenario.energy_dissipation else None,
                'scour_potential': round(min(100, (scenario.U / math.sqrt(32.2 * scenario.H)) * 100), 0) if (scenario.U and scenario.H) else None,
                'checks': scenario.geometry_checks if hasattr(scenario, 'geometry_checks') and scenario.geometry_checks else [],
                'warnings': [{'level': w.level, 'category': w.category, 'message': w.message, 'suggestion': w.suggestion} for w in scenario.warnings] if scenario.warnings else []
            }
            result['scenarios'].append(scenario_data)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/calculate-flume', methods=['POST'])
def api_calculate_flume():
    """API endpoint for flume scaling calculations"""
    try:
        data = request.json
        
        # Prototype parameters
        H_proto = float(data['H_prototype'])
        U_proto = float(data['U_prototype'])
        Q_proto = float(data.get('Q_prototype', H_proto * U_proto * float(data.get('b_prototype', 100))))
        scaling_factor = float(data['scaling_factor'])
        
        # Create scaling object
        scaler = FlumModelScaling(scaling_factor)
        
        # Get all scaled parameters
        scaled = scaler.get_all_scaled_parameters(H_proto, U_proto, Q_proto)
        
        # Calculate Froude numbers
        Fr_proto = calc_froude_number(U_proto, H_proto)
        Fr_model = calc_froude_number(scaled['velocity'], scaled['depth'])
        
        result = {
            'success': True,
            'prototype': {
                'H': round(H_proto, 2),
                'U': round(U_proto, 2),
                'Q': round(Q_proto, 2),
                'Fr': round(Fr_proto, 3)
            },
            'model': {
                'H': round(scaled['depth'], 4),
                'U': round(scaled['velocity'], 4),
                'Q': round(scaled['discharge'], 4),
                'Fr': round(Fr_model, 3)
            },
            'scaling_factor': scaling_factor,
            'froude_match': abs(Fr_proto - Fr_model) < 0.01,
            'time_scale': round(scaled['time'], 4),
            'recommendations': f"Model depth: {scaled['depth']:.3f} ft, Model velocity: {scaled['velocity']:.3f} ft/s"
        }
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/export-csv', methods=['POST'])
def api_export_csv():
    """Export results to CSV"""
    try:
        data = request.json
        scenarios_data = data['scenarios']
        W_r = data['W_r']
        
        # Reconstruct scenarios (simplified for export)
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(['Interval', 'H (ft)', 'U (ft/s)', 'Q (ft³/s)', 'Fr', 'h_s (ft)', 
                        'L_s (ft)', 'W_b (ft)', 'Volume (ft³)', 'Energy Diss (%)', 'Scour Potential'])
        
        # Write data rows
        for scenario in scenarios_data:
            writer.writerow([
                scenario['interval'],
                scenario['H'],
                scenario['U'],
                scenario.get('Q', 'N/A'),
                scenario['Fr'],
                scenario['h_s'],
                scenario['L_s'],
                scenario['W_b'],
                scenario['volume'],
                scenario['energy_dissipation'],
                scenario['scour_potential']
            ])
        
        # Create response
        output.seek(0)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'deflector_design_{timestamp}.csv'
        
        return send_file(
            io.BytesIO(output.getvalue().encode()),
            mimetype='text/csv',
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/api/export-json', methods=['POST'])
def api_export_json():
    """Export results to JSON"""
    try:
        data = request.json
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'deflector_design_{timestamp}.json'
        
        return send_file(
            io.BytesIO(json.dumps(data, indent=2).encode()),
            mimetype='application/json',
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
