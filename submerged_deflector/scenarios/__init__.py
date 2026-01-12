"""
Multi-scenario comparison and analysis
Handles comparison across recurrence intervals and generates design recommendations
"""

from ..config import RECURRENCE_INTERVALS


class FlowScenario:
    """Container for a complete design scenario"""
    
    def __init__(self, interval, H, U, Q=None, channel_width=None):
        self.interval = interval  # 1, 5, 10, or 100 year
        self.H = H
        self.U = U
        self.Q = Q
        self.channel_width = channel_width
        
        # Design parameters (populated during calculation)
        self.x_a = None
        self.h_s = None
        self.S = None
        self.L_s = None
        self.r_a = None
        self.W_b = None
        self.Fr = None
        self.volume = None
        self.energy_dissipation = None
        self.reaches_bank = None
        
        # Dimensionless parameters
        self.dimensionless_params = None
        
        # Checks and validation
        self.geometry_checks = None
        self.warnings = []


class ScenarioComparison:
    """Manages comparison of multiple design scenarios"""
    
    def __init__(self):
        self.scenarios = {}  # key: interval, value: FlowScenario
        self.W_r = None
        self.theta = None
        self.controlling_design = None
        self.metrics_summary = None
    
    def add_scenario(self, scenario):
        """Add a scenario to the comparison"""
        self.scenarios[scenario.interval] = scenario
    
    def identify_controlling_design(self):
        """
        Identify the most demanding (usually 100-year) design.
        
        Returns:
            FlowScenario object for the controlling flow
        """
        if not self.scenarios:
            return None
        
        # 100-year is typically the controlling design
        if 100 in self.scenarios:
            self.controlling_design = self.scenarios[100]
        else:
            # Otherwise, use the scenario with largest structure
            max_scenario = max(self.scenarios.values(), 
                             key=lambda s: s.L_s if s.L_s else 0)
            self.controlling_design = max_scenario
        
        return self.controlling_design
    
    def get_metric_summary(self, metric_name):
        """
        Get summary statistics for a given metric across all scenarios.
        
        Args:
            metric_name: Name of attribute to compare (e.g., 'L_s', 'h_s', 'Fr')
        
        Returns:
            Dictionary with min, max, range, controlling value
        """
        if not self.scenarios:
            return None
        
        values = []
        for scenario in self.scenarios.values():
            val = getattr(scenario, metric_name, None)
            if val is not None:
                values.append(val)
        
        if not values:
            return None
        
        controlling_val = getattr(self.controlling_design, metric_name, None)
        
        return {
            'min': min(values),
            'max': max(values),
            'range': max(values) - min(values),
            'avg': sum(values) / len(values),
            'controlling': controlling_val
        }
    
    def get_all_metrics_summary(self):
        """
        Generate summary of all key metrics.
        
        Returns:
            Dictionary of metrics with statistics
        """
        metrics = ['H', 'U', 'Fr', 'h_s', 'x_a', 'S', 'L_s', 'r_a', 'W_b', 'volume', 'energy_dissipation']
        summary = {}
        
        for metric in metrics:
            summary[metric] = self.get_metric_summary(metric)
        
        self.metrics_summary = summary
        return summary
    
    def recommend_parameter_adjustments(self, W_r):
        """
        Generate recommendations for parameter adjustments based on controlling design.
        
        Args:
            W_r: Required river half-width
        
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        if not self.controlling_design:
            self.identify_controlling_design()
        
        design = self.controlling_design
        
        # Bank reach check
        if not design.reaches_bank:
            shortfall = W_r - design.W_b
            recommendations.append(
                f"Structure falls SHORT of bank by {shortfall:.2f} ft (W_b={design.W_b:.2f}, need {W_r:.2f})"
            )
            recommendations.append(
                f"  → Increase structure length L* (currently {design.L_s/design.H:.1f}*H, try 8-9*H)"
            )
            recommendations.append(
                f"  → Or increase plan angle θ (currently {self.theta:.1f}°, try 20-25°)"
            )
        else:
            surplus = design.W_b - W_r
            recommendations.append(
                f"✓ Structure reaches bank successfully (surplus: {surplus:.2f} ft)"
            )
        
        # Height check
        if design.h_s / design.H < 0.2:
            recommendations.append(
                f"  → Structure may be too short (h*={design.h_s/design.H:.3f}, recommend 0.2-0.3)"
            )
        elif design.h_s / design.H > 0.3:
            recommendations.append(
                f"  → Structure may be too tall (h*={design.h_s/design.H:.3f}, recommend 0.2-0.3)"
            )
        
        # Froude number check
        if design.Fr > 0.9:
            recommendations.append(
                f"  ⚠ High Froude number (Fr={design.Fr:.2f}) — supercritical flow, potential instability"
            )
        
        return recommendations
    
    def generate_comparison_table_data(self):
        """
        Generate data formatted for comparison table.
        
        Returns:
            Dictionary with scenario data organized by interval
        """
        table_data = {}
        
        for interval in sorted(self.scenarios.keys()):
            scenario = self.scenarios[interval]
            table_data[interval] = {
                'H': scenario.H,
                'U': scenario.U,
                'Fr': scenario.Fr,
                'h_s': scenario.h_s,
                'L_s': scenario.L_s,
                'r_a': scenario.r_a,
                'W_b': scenario.W_b,
                'volume': scenario.volume,
                'energy_diss': scenario.energy_dissipation,
                'reaches_bank': scenario.reaches_bank
            }
        
        return table_data
