// Flume Scaling Mode JavaScript

function setScale(scale) {
    document.getElementById('scaling_factor').value = scale;
}

document.getElementById('flumeScalingForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    showLoading();
    
    // Collect form data
    const formData = {
        H_prototype: parseFloat(document.getElementById('H_prototype').value),
        U_prototype: parseFloat(document.getElementById('U_prototype').value),
        scaling_factor: parseFloat(document.getElementById('scaling_factor').value)
    };
    
    // Optional Q and b
    const Q_input = document.getElementById('Q_prototype').value;
    const b_input = document.getElementById('b_prototype').value;
    
    if (Q_input) {
        formData.Q_prototype = parseFloat(Q_input);
    } else if (b_input) {
        formData.b_prototype = parseFloat(b_input);
    }
    
    try {
        const response = await fetch('/api/calculate-flume', {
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
    let html = '';
    
    // Froude similarity verification
    const matchClass = data.froude_match ? 'success-color' : 'warning-color';
    const matchIcon = data.froude_match ? '✓' : '⚠️';
    
    html += `
        <div class="result-card" style="border-left: 4px solid var(--${matchClass});">
            <h3>${matchIcon} Froude Similarity Verification</h3>
            <p>Froude numbers ${data.froude_match ? 'match' : 'do not match perfectly'} between prototype and model.</p>
            <p style="margin-top: 0.5rem;">Scaling Factor: <strong>1:${(1/data.scaling_factor).toFixed(1)}</strong> (${data.scaling_factor})</p>
        </div>
    `;
    
    // Comparison card
    html += `
        <div class="result-card">
            <h3>Prototype vs Model Comparison</h3>
            <div style="overflow-x: auto;">
                <table class="results-table">
                    <thead>
                        <tr>
                            <th>Parameter</th>
                            <th>Prototype (Full Scale)</th>
                            <th>Model (Flume)</th>
                            <th>Scale Factor</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td><strong>Depth (H)</strong></td>
                            <td>${formatNumber(data.prototype.H)} ft</td>
                            <td>${formatNumber(data.model.H, 4)} ft</td>
                            <td>1:${(1/data.scaling_factor).toFixed(1)}</td>
                        </tr>
                        <tr>
                            <td><strong>Velocity (U)</strong></td>
                            <td>${formatNumber(data.prototype.U)} ft/s</td>
                            <td>${formatNumber(data.model.U, 4)} ft/s</td>
                            <td>1:${Math.sqrt(1/data.scaling_factor).toFixed(2)}</td>
                        </tr>
                        <tr>
                            <td><strong>Discharge (Q)</strong></td>
                            <td>${formatNumber(data.prototype.Q)} ft³/s</td>
                            <td>${formatNumber(data.model.Q, 4)} ft³/s</td>
                            <td>1:${Math.pow(1/data.scaling_factor, 2.5).toFixed(1)}</td>
                        </tr>
                        <tr>
                            <td><strong>Froude Number</strong></td>
                            <td>${formatNumber(data.prototype.Fr, 3)}</td>
                            <td>${formatNumber(data.model.Fr, 3)}</td>
                            <td>1:1 (preserved)</td>
                        </tr>
                        <tr>
                            <td><strong>Time Scale</strong></td>
                            <td>-</td>
                            <td>-</td>
                            <td>1:${Math.sqrt(1/data.scaling_factor).toFixed(2)}</td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>
    `;
    
    // Scaling principles
    html += `
        <div class="result-card">
            <h3>📐 Scaling Principles</h3>
            <p>Froude similarity scaling is used to maintain dynamic similarity between prototype and model:</p>
            <ul style="margin-left: 1.5rem; margin-top: 1rem;">
                <li style="margin-bottom: 0.5rem;"><strong>Length:</strong> L_model = L_prototype × ${data.scaling_factor}</li>
                <li style="margin-bottom: 0.5rem;"><strong>Velocity:</strong> U_model = U_prototype × √${data.scaling_factor} = U_prototype × ${Math.sqrt(data.scaling_factor).toFixed(4)}</li>
                <li style="margin-bottom: 0.5rem;"><strong>Discharge:</strong> Q_model = Q_prototype × ${data.scaling_factor}^2.5 = Q_prototype × ${Math.pow(data.scaling_factor, 2.5).toFixed(6)}</li>
                <li style="margin-bottom: 0.5rem;"><strong>Time:</strong> t_model = t_prototype × √${data.scaling_factor} = t_prototype × ${Math.sqrt(data.scaling_factor).toFixed(4)}</li>
                <li style="margin-bottom: 0.5rem;"><strong>Froude Number:</strong> Fr_model = Fr_prototype (preserved)</li>
            </ul>
        </div>
    `;
    
    // Recommendations
    html += `
        <div class="result-card" style="border-left: 4px solid var(--info-color);">
            <h3>💡 Model Construction Recommendations</h3>
            <p>${data.recommendations}</p>
            <ul style="margin-left: 1.5rem; margin-top: 1rem;">
                <li style="margin-bottom: 0.5rem;">Ensure flume width accommodates model depth of ${formatNumber(data.model.H, 3)} ft</li>
                <li style="margin-bottom: 0.5rem;">Flow rate required: ${formatNumber(data.model.Q, 3)} ft³/s</li>
                <li style="margin-bottom: 0.5rem;">Target velocity: ${formatNumber(data.model.U, 3)} ft/s</li>
                <li style="margin-bottom: 0.5rem;">All deflector dimensions should be scaled by factor ${data.scaling_factor}</li>
                <li style="margin-bottom: 0.5rem;">Time-dependent phenomena occur ${Math.sqrt(1/data.scaling_factor).toFixed(2)}× faster in model</li>
            </ul>
        </div>
    `;
    
    document.getElementById('results').innerHTML = html;
    showResults();
}
