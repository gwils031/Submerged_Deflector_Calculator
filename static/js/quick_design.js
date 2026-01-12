// Quick Design Mode JavaScript

document.getElementById('quickDesignForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    showLoading();
    
    // Collect form data
    const formData = {
        W_r: parseFloat(document.getElementById('W_r').value),
        theta: parseFloat(document.getElementById('theta').value),
        X_star: parseFloat(document.getElementById('X_star').value),
        h_star: parseFloat(document.getElementById('h_star').value),
        S_star: parseFloat(document.getElementById('S_star').value),
        L_star: parseFloat(document.getElementById('L_star').value),
        r_star: parseFloat(document.getElementById('r_star').value),
        H_1: parseFloat(document.getElementById('H_1').value),
        U_1: parseFloat(document.getElementById('U_1').value),
        H_5: parseFloat(document.getElementById('H_5').value),
        U_5: parseFloat(document.getElementById('U_5').value),
        H_10: parseFloat(document.getElementById('H_10').value),
        U_10: parseFloat(document.getElementById('U_10').value),
        H_100: parseFloat(document.getElementById('H_100').value),
        U_100: parseFloat(document.getElementById('U_100').value)
    };
    
    try {
        const response = await fetch('/api/calculate-quick', {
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
