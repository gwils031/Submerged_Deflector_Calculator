// Hydraulic Calculation Mode JavaScript

// Show/hide side slope based on channel shape
document.getElementById('channel_shape').addEventListener('change', function() {
    const sideSlope = document.getElementById('sideSlopeGroup');
    if (this.value === 'trapezoidal') {
        sideSlope.style.display = 'block';
    } else {
        sideSlope.style.display = 'none';
    }
});

document.getElementById('hydraulicCalcForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    showLoading();
    
    // Collect form data
    const formData = {
        channel_width: parseFloat(document.getElementById('channel_width').value),
        slope: parseFloat(document.getElementById('slope').value),
        manning_n: parseFloat(document.getElementById('manning_n').value),
        channel_shape: document.getElementById('channel_shape').value,
        side_slope: parseFloat(document.getElementById('side_slope').value) || 0,
        W_r: parseFloat(document.getElementById('W_r').value),
        theta: parseFloat(document.getElementById('theta').value),
        X_star: parseFloat(document.getElementById('X_star').value),
        h_star: parseFloat(document.getElementById('h_star').value),
        S_star: parseFloat(document.getElementById('S_star').value),
        L_star: parseFloat(document.getElementById('L_star').value),
        r_star: parseFloat(document.getElementById('r_star').value),
        Q_1: parseFloat(document.getElementById('Q_1').value),
        Q_5: parseFloat(document.getElementById('Q_5').value),
        Q_10: parseFloat(document.getElementById('Q_10').value),
        Q_100: parseFloat(document.getElementById('Q_100').value)
    };
    
    try {
        const response = await fetch('/api/calculate-hydraulic', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayResults(result);
        } else {
            displayError(result.error || 'Calculation failed');
        }
    } catch (error) {
        displayError('Network error: ' + error.message);
    } finally {
        hideLoading();
    }
});

function displayResults(data) {
    latestResults = data;
    
    let html = '';
    
    // Manning's equation results note
    html += `
        <div class="result-card" style="border-left: 4px solid var(--success-color);">
            <h3>✓ Manning's Equation Solver</h3>
            <p>Successfully calculated normal depth (H) and velocity (U) for all flow scenarios using Manning's equation.</p>
        </div>
    `;
    
    // Controlling design
    html += createControllingDesign(data.controlling_design);
    
    // Comparison table
    html += createComparisonTable(data.comparison_table);
    
    // Individual scenarios
    data.scenarios.forEach(scenario => {
        html += createScenarioCard(scenario);
    });
    
    // Recommendations
    html += createRecommendations(data.recommendations);
    
    document.getElementById('results').innerHTML = html;
    showResults();
}

function exportCSV() {
    if (!latestResults) {
        alert('No results to export');
        return;
    }
    
    const exportData = {
        scenarios: latestResults.scenarios,
        W_r: parseFloat(document.getElementById('W_r').value)
    };
    
    fetch('/api/export-csv', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(exportData)
    })
    .then(response => response.blob())
    .then(blob => {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `deflector_design_${new Date().toISOString().slice(0,10)}.csv`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
    })
    .catch(error => {
        alert('Export failed: ' + error.message);
    });
}

function exportJSON() {
    if (!latestResults) {
        alert('No results to export');
        return;
    }
    
    fetch('/api/export-json', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(latestResults)
    })
    .then(response => response.blob())
    .then(blob => {
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `deflector_design_${new Date().toISOString().slice(0,10)}.json`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
    })
    .catch(error => {
        alert('Export failed: ' + error.message);
    });
}
