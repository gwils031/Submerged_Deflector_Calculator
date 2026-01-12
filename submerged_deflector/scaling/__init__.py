"""
Flume and lab testing scaling module
Provides Froude-number similarity scaling for physical models
"""

import math
from ..config import GRAVITY


class FlumModelScaling:
    """Manages scaling between field and flume models"""
    
    def __init__(self, scaling_factor):
        """
        Initialize scaling relationship.
        
        Args:
            scaling_factor: Ratio of model to prototype (e.g., 0.01 for 1:100 scale)
        """
        self.scaling_factor = scaling_factor
    
    def scale_length(self, L_prototype):
        """Scale length from prototype to model"""
        return L_prototype * self.scaling_factor
    
    def scale_velocity_froude(self, U_prototype):
        """
        Scale velocity using Froude similarity.
        U_model / U_prototype = sqrt(L_model / L_prototype) = sqrt(scaling_factor)
        """
        return U_prototype * math.sqrt(self.scaling_factor)
    
    def scale_discharge_froude(self, Q_prototype):
        """
        Scale discharge using Froude similarity.
        Q_model / Q_prototype = (L_model / L_prototype)^(5/2)
        """
        return Q_prototype * (self.scaling_factor ** 2.5)
    
    def scale_depth(self, H_prototype):
        """Scale depth from prototype to model"""
        return H_prototype * self.scaling_factor
    
    def scale_time(self, t_prototype):
        """
        Scale time using Froude similarity.
        t_model / t_prototype = sqrt(L_model / L_prototype) = sqrt(scaling_factor)
        """
        return t_prototype * math.sqrt(self.scaling_factor)
    
    def get_all_scaled_parameters(self, H_proto, U_proto, Q_proto=None):
        """
        Get all scaled parameters for flume model.
        
        Returns:
            Dictionary with model-scale parameters
        """
        H_model = self.scale_depth(H_proto)
        U_model = self.scale_velocity_froude(U_proto)
        Q_model = self.scale_discharge_froude(Q_proto) if Q_proto else None
        
        return {
            'H_model': H_model,
            'U_model': U_model,
            'Q_model': Q_model,
            'scaling_factor': self.scaling_factor
        }


def get_scaling_recommendations(channel_width_available):
    """
    Recommend scaling factors based on available flume dimensions.
    
    Args:
        channel_width_available: Width of available flume (ft)
    
    Returns:
        List of (scale_name, scaling_factor, required_width) tuples
    """
    # Common prototype deflectors ~100-300 ft wide
    prototype_width_low = 100
    prototype_width_mid = 200
    prototype_width_high = 300
    
    recommendations = []
    
    for name, sf in [('1:100 (small)', 0.01), ('1:50', 0.02), ('1:20 (medium)', 0.05), ('1:10 (large)', 0.1)]:
        required_width_low = prototype_width_low * sf
        required_width_mid = prototype_width_mid * sf
        required_width_high = prototype_width_high * sf
        
        if required_width_mid <= channel_width_available:
            recommendations.append((name, sf, required_width_mid))
    
    return recommendations


def verify_froude_similarity(Fr_prototype, Fr_model, tolerance=0.01):
    """
    Verify that model and prototype have similar Froude numbers (should be equal).
    
    Args:
        Fr_prototype: Froude number at prototype scale
        Fr_model: Froude number at model scale
        tolerance: Acceptable difference
    
    Returns:
        (is_similar: bool, message: str)
    """
    diff = abs(Fr_prototype - Fr_model)
    
    if diff < tolerance:
        return True, f"✓ Froude similarity maintained (Fr_p={Fr_prototype:.3f}, Fr_m={Fr_model:.3f})"
    else:
        return False, f"✗ Froude similarity violated (Fr_p={Fr_prototype:.3f}, Fr_m={Fr_model:.3f}, diff={diff:.4f})"


def create_scaling_summary(H_proto, U_proto, Q_proto, scaling_factor):
    """
    Create a comprehensive summary of scaling relationships.
    
    Returns:
        Dictionary with all scaled parameters and ratios
    """
    scaling = FlumModelScaling(scaling_factor)
    
    H_model = scaling.scale_depth(H_proto)
    U_model = scaling.scale_velocity_froude(U_proto)
    Q_model = scaling.scale_discharge_froude(Q_proto) if Q_proto else None
    
    Fr_proto = U_proto / math.sqrt(GRAVITY * H_proto)
    Fr_model = U_model / math.sqrt(GRAVITY * H_model)
    
    summary = {
        'scale_ratio': f"1:{1/scaling_factor:.0f}",
        'scaling_factor': scaling_factor,
        'H_prototype': H_proto,
        'H_model': H_model,
        'H_ratio': H_proto / H_model if H_model > 0 else 0,
        'U_prototype': U_proto,
        'U_model': U_model,
        'U_ratio': U_proto / U_model if U_model > 0 else 0,
        'Q_prototype': Q_proto,
        'Q_model': Q_model,
        'Q_ratio': (Q_proto / Q_model) if Q_model and Q_model > 0 else 0,
        'Fr_prototype': Fr_proto,
        'Fr_model': Fr_model,
        'Fr_match': abs(Fr_proto - Fr_model) < 0.01
    }
    
    return summary
