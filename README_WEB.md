# Submerged Deflector Design Calculator - Web Application

## 🌐 Web Interface Overview

This is a professional web application for hydraulic deflector design analysis with a clean, modern user interface.

## 🚀 Quick Start - Web Version

### Option 1: Using the startup script
```bash
./start_web.sh
```

### Option 2: Direct Python command
```bash
python app.py
```

Then open your web browser and navigate to:
- **Local:** http://localhost:5000
- **Network:** http://10.0.1.222:5000 (if in dev container)

## 📋 Available Modes

### 1. Quick Design Mode
- Direct input of tailwater depth (H) and velocity (U)
- Analyze all 4 recurrence intervals (1, 5, 10, 100-year)
- Interactive form with collapsible advanced options
- Real-time calculation and results display

### 2. Hydraulic Calculation Mode
- Input discharge (Q) and channel geometry
- Manning's equation automatically solves for H and U
- Support for rectangular, trapezoidal, and parabolic channels
- Adjustable Manning's n and channel slope

### 3. Flume Scaling Mode
- Scale full-scale designs to laboratory flume models
- Froude number similarity preserved
- Common scale presets (1:4, 1:5, 1:10, 1:20)
- Detailed scaling factor breakdown

## 🎨 Features

### Modern UI
- Clean, responsive design that works on desktop and mobile
- Professional color scheme with clear visual hierarchy
- Smooth animations and transitions
- Intuitive navigation

### Interactive Forms
- Input validation with helpful error messages
- Collapsible sections for advanced parameters
- Default values pre-filled for quick testing
- Unit labels and help text

### Results Display
- Comprehensive results with clear formatting
- Color-coded warnings (error/warning/info)
- Feasibility checks with visual indicators (✓/✗)
- Multi-scenario comparison tables
- Controlling design identification
- Design recommendations

### Export Options
- **CSV Export:** Tabular data for spreadsheet analysis
- **JSON Export:** Complete structured data for further processing
- One-click download from results page

## 🏗️ Project Structure

```
/workspaces/codespaces-blank/
├── app.py                          # Flask application (main web server)
├── start_web.sh                    # Startup script
├── run.py                          # CLI version launcher
├── templates/                      # HTML templates
│   ├── base.html                   # Base template with navigation
│   ├── index.html                  # Home page with mode cards
│   ├── quick_design.html           # Quick design form
│   ├── hydraulic_calc.html         # Hydraulic calculation form
│   └── flume_scaling.html          # Flume scaling form
├── static/                         # Static assets
│   ├── css/
│   │   └── style.css               # Complete styling
│   └── js/
│       ├── main.js                 # Common utilities
│       ├── quick_design.js         # Quick design logic
│       ├── hydraulic_calc.js       # Hydraulic calc logic
│       └── flume_scaling.js        # Flume scaling logic
├── submerged_deflector/            # Core calculation modules
│   ├── config.py
│   ├── main.py
│   ├── hydraulics/
│   ├── design/
│   ├── scenarios/
│   ├── scaling/
│   ├── validation/
│   └── output/
└── README_WEB.md                   # This file
```

## 🔧 Technology Stack

- **Backend:** Flask (Python web framework)
- **Frontend:** HTML5, CSS3, JavaScript (Vanilla)
- **Styling:** Custom CSS with CSS variables
- **Architecture:** RESTful API with JSON responses
- **Calculations:** All existing Python modules (100% code reuse)

## 📡 API Endpoints

### POST /api/calculate-quick
Calculate design using direct H and U input.

**Request Body:**
```json
{
  "W_r": 100,
  "theta": 18,
  "X_star": 1.0,
  "h_star": 0.25,
  "S_star": 0.8,
  "L_star": 7.0,
  "r_star": 0.3,
  "H_1": 20, "U_1": 8,
  "H_5": 25, "U_5": 10,
  "H_10": 30, "U_10": 12,
  "H_100": 40, "U_100": 15
}
```

### POST /api/calculate-hydraulic
Calculate design using discharge with Manning's equation.

**Request Body:**
```json
{
  "channel_width": 150,
  "slope": 0.005,
  "manning_n": 0.035,
  "channel_shape": "rectangular",
  "W_r": 100,
  "theta": 20,
  "Q_1": 1000,
  "Q_5": 2000,
  "Q_10": 3500,
  "Q_100": 5000
}
```

### POST /api/calculate-flume
Calculate Froude similarity scaling.

**Request Body:**
```json
{
  "H_prototype": 30,
  "U_prototype": 12,
  "scaling_factor": 0.1
}
```

### POST /api/export-csv
Export results as CSV file.

### POST /api/export-json
Export results as JSON file.

## 🎯 Usage Examples

### Example 1: Quick River Design
1. Navigate to **Quick Design** mode
2. Enter river bank reach requirement (e.g., 100 ft)
3. Set deflector angle (e.g., 18°)
4. Input flow conditions for each recurrence interval:
   - 1-year: H=20 ft, U=8 ft/s
   - 5-year: H=25 ft, U=10 ft/s
   - 10-year: H=30 ft, U=12 ft/s
   - 100-year: H=40 ft, U=15 ft/s
5. Click **Calculate Design**
6. Review results, warnings, and recommendations
7. Export to CSV if needed

### Example 2: Channel with Known Discharge
1. Navigate to **Hydraulic Calculation** mode
2. Enter channel geometry:
   - Width: 150 ft
   - Slope: 0.005 ft/ft
   - Manning's n: 0.035
   - Shape: Rectangular
3. Enter deflector parameters
4. Input discharge for each interval
5. System automatically solves Manning's equation
6. Review calculated depths, velocities, and design parameters

### Example 3: Lab Flume Model
1. Navigate to **Flume Scaling** mode
2. Enter full-scale (prototype) conditions:
   - Depth: 30 ft
   - Velocity: 12 ft/s
3. Select or enter scaling factor (e.g., 0.1 for 1:10 scale)
4. Click **Calculate Scaling**
5. Review model dimensions and Froude number verification
6. Note construction recommendations

## 🔍 Key Features Detail

### Real-Time Validation
- Form inputs validated before submission
- Clear error messages for invalid data
- Range checking on dimensionless parameters
- Unit consistency enforcement

### Professional Results Display
- **Scenario Cards:** Individual cards for each recurrence interval
- **Comparison Table:** Side-by-side parameter comparison
- **Controlling Design:** Automatically identified and highlighted
- **Feasibility Checks:** Visual pass/fail indicators
- **Warnings System:** Three-level severity (error/warning/info)
- **Recommendations:** Actionable suggestions for design improvement

### Responsive Design
- Works on desktop, tablet, and mobile devices
- Adaptive grid layouts
- Touch-friendly buttons and inputs
- Smooth scrolling to results

## 🛠️ Development

### Running in Development Mode
The application runs in debug mode by default, which provides:
- Automatic reloading on code changes
- Detailed error messages
- Interactive debugger

### Port Configuration
Default port is 5000. To change:
```python
# In app.py, modify the last line:
app.run(debug=True, host='0.0.0.0', port=8080)  # Use port 8080
```

## 📝 Notes

- All calculations use the same validated Python modules as the CLI version
- No external dependencies beyond Flask
- Results are never stored server-side (stateless)
- Export files generated on-demand
- Works in dev containers and local installations

## 🔗 Related Files

- **CLI Version:** Use `python run.py` for command-line interface
- **Documentation:** See `README.md` for calculation details
- **Project Summary:** See `PROJECT_COMPLETION_SUMMARY.md` for implementation details

## 📊 Browser Compatibility

Tested and working on:
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

## 🎓 For Educational Use

This web application demonstrates:
- Flask web framework fundamentals
- RESTful API design
- Modern CSS with variables and grid
- Vanilla JavaScript (no frameworks)
- Responsive web design
- Form validation and error handling
- File download/export functionality
- Professional UI/UX principles

---

**Status:** Production Ready ✓  
**Version:** 1.0.0  
**Last Updated:** January 2026
