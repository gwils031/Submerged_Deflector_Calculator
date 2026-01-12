// Main JavaScript utilities

function toggleSection(button) {
    const content = button.parentElement.nextElementSibling;
    if (content.style.display === 'none') {
        content.style.display = 'block';
        button.textContent = 'Hide';
    } else {
        content.style.display = 'none';
        button.textContent = 'Show';
    }
}

function resetForm() {
    const form = document.querySelector('form');
    if (form) {
        form.reset();
    }
    const resultsContainer = document.getElementById('resultsContainer');
    if (resultsContainer) {
        resultsContainer.style.display = 'none';
    }
}

function showLoading() {
    document.getElementById('loadingSpinner').style.display = 'flex';
}

function hideLoading() {
    document.getElementById('loadingSpinner').style.display = 'none';
}

function showResults() {
    document.getElementById('resultsContainer').style.display = 'block';
    document.getElementById('resultsContainer').scrollIntoView({ behavior: 'smooth' });
}

function displayError(message) {
    const resultsDiv = document.getElementById('results');
    resultsDiv.innerHTML = `
        <div class="result-card" style="border-left: 4px solid var(--error-color);">
            <h3 style="color: var(--error-color);">❌ Error</h3>
            <p>${message}</p>
        </div>
    `;
    showResults();
}

function formatNumber(value, decimals = 2) {
    if (value === null || value === undefined) return 'N/A';
    return Number(value).toFixed(decimals);
}

function createComparisonTable(data) {
    if (!data || !data.intervals) return '';
    
    const intervals = data.intervals;
    const metrics = data.metrics || [];
    
    let html = `
        <div class="result-card">
            <h3>Multi-Scenario Comparison</h3>
            <div style="overflow-x: auto;">
                <table class="results-table">
                    <thead>
                        <tr>
                            <th>Parameter</th>
    `;
    
    intervals.forEach(interval => {
        html += `<th>${interval}</th>`;
    });
    
    html += `
                        </tr>
                    </thead>
                    <tbody>
    `;
    
    const metricLabels = {
        'H': 'Depth H (ft)',
        'U': 'Velocity U (ft/s)',
        'Q': 'Discharge Q (ft³/s)',
        'Fr': 'Froude Number',
        'h_s': 'Structure Height h_s (ft)',
        'L_s': 'Structure Length L_s (ft)',
        'W_b': 'Bank Tie-in W_b (ft)',
        'volume': 'Material Volume (ft³)',
        'energy_dissipation': 'Energy Dissipation (%)',
        'scour_potential': 'Scour Potential'
    };
    
    Object.keys(metricLabels).forEach(key => {
        if (data[key]) {
            html += '<tr>';
            html += `<td><strong>${metricLabels[key]}</strong></td>`;
            intervals.forEach(interval => {
                const value = data[key][interval];
                html += `<td>${formatNumber(value, key === 'Fr' ? 3 : 2)}</td>`;
            });
            html += '</tr>';
        }
    });
    
    html += `
                    </tbody>
                </table>
            </div>
        </div>
    `;
    
    return html;
}

function createScenarioCard(scenario) {
    return `
        <div class="result-card">
            <h3>${scenario.interval}-Year Flow Scenario</h3>
            <div class="result-grid">
                <div class="result-item">
                    <label>Tailwater Depth</label>
                    <div class="value">${formatNumber(scenario.H)} ft</div>
                </div>
                <div class="result-item">
                    <label>Velocity</label>
                    <div class="value">${formatNumber(scenario.U)} ft/s</div>
                </div>
                ${scenario.Q ? `
                <div class="result-item">
                    <label>Discharge</label>
                    <div class="value">${formatNumber(scenario.Q)} ft³/s</div>
                </div>
                ` : ''}
                <div class="result-item">
                    <label>Froude Number</label>
                    <div class="value">${formatNumber(scenario.Fr, 3)}</div>
                </div>
            </div>
            
            <h4 style="margin-top: 1.5rem; margin-bottom: 0.75rem;">Design Parameters</h4>
            <div class="result-grid">
                <div class="result-item">
                    <label>Structure Height (h_s)</label>
                    <div class="value">${formatNumber(scenario.h_s)} ft</div>
                </div>
                <div class="result-item">
                    <label>Apex Location (x_a)</label>
                    <div class="value">${formatNumber(scenario.x_a)} ft</div>
                </div>
                <div class="result-item">
                    <label>Submergence (S)</label>
                    <div class="value">${formatNumber(scenario.S)} ft</div>
                </div>
                <div class="result-item">
                    <label>Structure Length (L_s)</label>
                    <div class="value">${formatNumber(scenario.L_s)} ft</div>
                </div>
                <div class="result-item">
                    <label>Apex Radius (r_a)</label>
                    <div class="value">${formatNumber(scenario.r_a)} ft</div>
                </div>
                <div class="result-item">
                    <label>Bank Tie-in (W_b)</label>
                    <div class="value">${formatNumber(scenario.W_b)} ft</div>
                </div>
            </div>
            
            <h4 style="margin-top: 1.5rem; margin-bottom: 0.75rem;">Performance Metrics</h4>
            <div class="result-grid">
                <div class="result-item">
                    <label>Material Volume</label>
                    <div class="value">${formatNumber(scenario.volume)} ft³</div>
                </div>
                <div class="result-item">
                    <label>Energy Dissipation</label>
                    <div class="value">${formatNumber(scenario.energy_dissipation, 1)}%</div>
                </div>
                <div class="result-item">
                    <label>Lateral Momentum</label>
                    <div class="value">${formatNumber(scenario.lateral_momentum)} ft/s</div>
                </div>
                <div class="result-item">
                    <label>Circulation Reduction</label>
                    <div class="value">${formatNumber(scenario.circulation_reduction, 1)}%</div>
                </div>
                <div class="result-item">
                    <label>Scour Potential</label>
                    <div class="value">${formatNumber(scenario.scour_potential, 0)}</div>
                </div>
            </div>
            
            ${createChecksSection(scenario.checks)}
            ${createWarningsSection(scenario.warnings)}
        </div>
    `;
}

function createChecksSection(checks) {
    if (!checks || checks.length === 0) return '';
    
    let html = `
        <h4 style="margin-top: 1.5rem; margin-bottom: 0.75rem;">Feasibility Checks</h4>
        <div>
    `;
    
    checks.forEach(check => {
        const icon = check[1] ? '✓' : '✗';
        const className = check[1] ? 'check-pass' : 'check-fail';
        html += `
            <div class="check-item">
                <span class="${className}" style="font-weight: bold; font-size: 1.2rem;">${icon}</span>
                <span><strong>${check[0]}:</strong> ${check[2]}</span>
            </div>
        `;
    });
    
    html += '</div>';
    return html;
}

function createWarningsSection(warnings) {
    if (!warnings || warnings.length === 0) return '';
    
    let html = `
        <h4 style="margin-top: 1.5rem; margin-bottom: 0.75rem;">Warnings & Suggestions</h4>
        <div>
    `;
    
    warnings.forEach(warning => {
        const warningClass = `warning-${warning.level}`;
        const icon = warning.level === 'error' ? '❌' : warning.level === 'warning' ? '⚠️' : 'ℹ️';
        html += `
            <div class="warning ${warningClass}">
                <span style="font-size: 1.2rem;">${icon}</span>
                <div>
                    <div><strong>${warning.category}:</strong> ${warning.message}</div>
                    ${warning.suggestion ? `<div style="margin-top: 0.25rem; font-size: 0.9rem;">💡 ${warning.suggestion}</div>` : ''}
                </div>
            </div>
        `;
    });
    
    html += '</div>';
    return html;
}

function createControllingDesign(controlling) {
    if (!controlling) return '';
    
    return `
        <div class="result-card" style="border-left: 4px solid var(--primary-color);">
            <h3>🎯 Controlling Design</h3>
            <p style="margin-bottom: 1rem;">The <strong>${controlling}-year</strong> flow event controls the design and should be used for construction.</p>
        </div>
    `;
}

function createRecommendations(recommendations) {
    if (!recommendations || recommendations.length === 0) return '';
    
    let html = `
        <div class="result-card" style="border-left: 4px solid var(--info-color);">
            <h3>💡 Design Recommendations</h3>
            <ul style="margin-left: 1.5rem; margin-top: 1rem;">
    `;
    
    recommendations.forEach(rec => {
        html += `<li style="margin-bottom: 0.5rem;">${rec}</li>`;
    });
    
    html += `
            </ul>
        </div>
    `;
    
    return html;
}

// Global variable to store latest results for export
let latestResults = null;
