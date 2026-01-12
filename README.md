# Submerged Deflector Design Calculator

A comprehensive hydraulic engineering tool for designing submerged deflector structures with multi-scenario recurrence interval analysis.

## Features

### 1. **Multi-Mode Operation**
- **Quick Design Mode**: Input tailwater depth (H) and velocity (U) directly for each recurrence interval
- **Hydraulic Calculation Mode**: Input discharge (Q) and river geometry; tool calculates H and U using Manning's equation
- **Flume Scaling Mode**: Scale full-scale designs for physical laboratory models using Froude similarity

### 2. **Recurrence Interval Analysis**
Automatically analyzes 1-year, 5-year, 10-year, and 100-year design floods:
- Calculates full deflector design for each scenario
- Identifies the controlling (most demanding) design
- Provides side-by-side comparison tables

### 3. **Comprehensive Design Parameters**

**Hydraulic Parameters**
- Froude number (Fr = U/√(gH))
- Shear velocity and momentum calculations

**Dimensional Parameters (feet)**
- Apex location downstream (x_a)
- Structure height (h_s)
- Submergence depth (S)
- Structure length along axis (L_s)
- Apex radius of curvature (r_a)
- Bank tie-in distance (W_b)

**Dimensionless Parameters**
- X* = x_a / H (apex location ratio)
- h* = h_s / H (height ratio)
- S* = S / H (submergence ratio)
- L* = L_s / H (length ratio)
- r* = r_a / h_s (apex radius ratio)
- θ (plan-view angle, degrees)

### 4. **Flow Momentum and Interaction Analysis**
- Lateral momentum redistribution (U_lateral = U·sin(θ))
- Surface return flow disruption estimates
- Percent reduction in vertical circulation
- Energy dissipation calculations
- Scour potential assessment

### 5. **Geometric Feasibility Checks**
- Bank reach validation (does structure reach the riverbank?)
- Apex location reasonableness
- Structure height feasibility
- Plan-view angle appropriateness
- Structure length validation
- Automatic shortfall/surplus calculations

### 6. **Advanced Features**

**Material Volume Estimation**
- Simplified cone/wedge approximation for cost estimation

**Flume/Lab Scaling**
- Froude number similarity scaling
- Automatic calculation of model-scale parameters
- Scaling recommendations based on available flume width

**Multi-Scenario Comparison**
- Side-by-side tables of all parameters across recurrence intervals
- Metric statistics (min, max, range, average)
- Controlling design identification

**Validation & Warnings**
- Input range checking
- Froude number stability assessment
- Design parameter feasibility warnings
- Automatic parameter adjustment recommendations

### 7. **Export Capabilities**
- **CSV Export**: Tabular data for spreadsheet analysis
- **JSON Export**: Structured data for programmatic use
- **Text Report**: Complete design documentation with all parameters, warnings, and recommendations

### 8. **Channel Geometry Support**
- Rectangular channels (default)
- Trapezoidal channels (with side slope specification)
- Parabolic channels (simplified)

## Project Structure

```
submerged_deflector/
├── config.py                 # Constants, defaults, and settings
├── main.py                   # Main application entry point
├── run.py                    # Launcher script
│
├── hydraulics/
│   └── __init__.py          # Manning's equation, discharge calculations
│
├── design/
│   ├── __init__.py          # Dimensionless parameter calculations
│   ├── geometry.py          # Bank reach, apex location, geometric checks
│   └── momentum.py          # Flow momentum, energy dissipation
│
├── scenarios/
│   └── __init__.py          # Multi-scenario comparison framework
│
├── scaling/
│   └── __init__.py          # Flume scaling using Froude similarity
│
├── validation/
│   └── __init__.py          # Design feasibility checks and warnings
│
└── output/
    ├── __init__.py          # Terminal output and visualization
    └── export.py            # CSV, JSON, and text report export
```

## Quick Start

### Installation
No external dependencies! Uses only Python standard library.

```bash
python run.py
```

### Example 1: Quick Design Mode

```
Select mode: 1 (Quick Design)
River half-width: 100
Plan angle: 18
Enter H and U for each recurrence interval...
```

### Example 2: Hydraulic Calculation Mode

```
Select mode: 2 (Hydraulic Calculation)
Channel width: 150
Bed slope: 0.005
Manning's n: [press Enter for default]
River half-width: 100
Plan angle: 20
Enter discharge for each recurrence interval...
```

### Example 3: Flume Scaling Mode

```
Select mode: 3 (Flume Scaling)
Prototype depth: 25
Prototype velocity: 10
Prototype discharge: 5000
Flume width: 3
[Tool recommends scaling factors...]
```

## Key Calculations

### Manning's Equation for Normal Depth
For rectangular channels: Q = (1.49/n) × A × R^(2/3) × S^(1/2)
Where A = b×H, R = (b×H)/(b+2H)

### Froude Similarity Scaling
- U_model = U_prototype × √(scaling_factor)
- Q_model = Q_prototype × (scaling_factor)^2.5
- Fr_model = Fr_prototype (preserved for dynamic similarity)

### Bank Tie-In Calculation
W_b = L_s × sin(θ)
Where W_b must exceed river half-width W_r

### Dimensionless Parameters
All structural parameters are normalized by tailwater depth H for universal applicability

## Design Recommendations

The tool automatically:
1. **Identifies the controlling design** (typically 100-year flood)
2. **Calculates exact shortfalls** if structure doesn't reach bank
3. **Suggests parameter adjustments**:
   - Increase L_star (structure length ratio) if bank reach insufficient
   - Increase θ (plan angle) for better lateral penetration
   - Adjust h_star if height is outside optimal range
4. **Warns on edge cases**:
   - High Froude numbers (supercritical, unstable)
   - Angle too steep (risk of flow separation)
   - Structure dimensions outside best-practice ranges

## Output Examples

### Comparison Table
Shows all parameters for 1, 5, 10, 100-year events side-by-side with metric statistics

### Controlling Design Summary
Displays the single design that safely handles all flow scenarios with recommended final dimensions

### Design Checks
Validates feasibility of:
- Apex location (should be 0.5-2.0 × H downstream)
- Structure height (should be 0.2-0.35 × H)
- Structure length (should be 5-9 × H)
- Bank reach (W_b must exceed W_r)
- Plan angle (should be 12-25°)

## Default Parameters

| Parameter | Default | Range | Notes |
|-----------|---------|-------|-------|
| X_star | 1.0 | 0.5-1.5 | Apex location |
| h_star | 0.25 | 0.2-0.3 | Structure height |
| S_star | 0.8 | 0.7-0.85 | Submergence |
| L_star | 7.0 | 5.0-9.0 | Structure length |
| r_star | 0.3 | 0.2-0.4 | Apex radius |
| θ | 18° | 12-25° | Plan-view angle |
| Manning's n | 0.035 | - | Default roughness |

## Advanced Features

### Sensitivity Analysis
Understand which parameters have the largest impact on structure length (L_s)

### Momentum Redistribution
Estimate how much lateral momentum is imparted by the deflection angle

### Circulation Reduction
Quantify the percentage reduction in vertical roller circulation

### Scour Potential
Rough estimate of erosion risk at structure base

## Troubleshooting

**"Structure does not reach bank"**
- Increase L_star (try 8-9 instead of default 7)
- Or increase θ (try 20-25° instead of 18°)
- Or use longer structure for 100-year event

**"High Froude number warning"**
- Indicates supercritical flow (unstable)
- Reduce design velocity or increase depth
- May require different spillway design

**"Angle too steep warning"**
- Risk of flow separation and turbulence
- Keep θ in 18-22° range for optimal deflection

## Future Enhancements

- Parametric sensitivity sweeps
- Optimization algorithms to find minimum cost design
- 3D visualization of deflector geometry
- Integration with HEC-RAS or other hydraulic models
- Temperature and viscosity corrections
- Sediment transport and bedload estimation
- Cost estimation based on material volume

## References

Design methodology based on standard hydraulic engineering practices for:
- Submerged deflector structures in spillway design
- Roller dissipation and flow control
- Froude similarity in physical modeling
- Manning's equation for open-channel flow

## License

This tool is provided for educational and professional hydraulic engineering use.

## Author Notes

Built as a comprehensive educational tool for understanding deflector design principles, dimensionless scaling, and multi-scenario hydraulic analysis.
