// Dashboard Functionality
let analysisResults = {
    static: [],
    dynamic: [],
    hybrid: []
};

// Tab switching
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', function() {
        const tabName = this.getAttribute('data-tab');
        
        // Update active tab button
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        this.classList.add('active');
        
        // Update active tab content
        document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
        document.getElementById(`${tabName}-tab`).classList.add('active');
    });
});

// File upload handlers
function setupFileUpload(inputId, listId) {
    const input = document.getElementById(inputId);
    const list = document.getElementById(listId);
    
    if (input && list) {
        input.addEventListener('change', function(e) {
            list.innerHTML = '';
            Array.from(e.target.files).forEach(file => {
                const fileItem = document.createElement('div');
                fileItem.className = 'file-item';
                fileItem.innerHTML = `
                    <div class="file-item-name">
                        <span>📄</span>
                        <span>${file.name}</span>
                        <span style="color: var(--text-secondary); font-size: 12px;">(${(file.size / 1024).toFixed(2)} KB)</span>
                    </div>
                `;
                list.appendChild(fileItem);
            });
        });
    }
}

setupFileUpload('staticFileInput', 'staticFileList');
setupFileUpload('dynamicFileInput', 'dynamicFileList');
setupFileUpload('hybridFileInput', 'hybridFileList');

// API Base URL
const API_BASE_URL = 'http://localhost:5000/api';

// Helper function to read file content
function readFileContent(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = (e) => resolve(e.target.result);
        reader.onerror = (e) => reject(e);
        reader.readAsText(file);
    });
}

// Static Analysis
document.getElementById('runStaticAnalysis').addEventListener('click', async function() {
    const btn = this;
    const originalText = btn.innerHTML;
    btn.innerHTML = '<span class="loading"></span> Analyzing...';
    btn.disabled = true;
    
    try {
        const fileInput = document.getElementById('staticFileInput');
        const codeInput = document.getElementById('staticCodeInput');
        let results = [];
        
        if (fileInput.files.length > 0) {
            // Analyze uploaded files
            for (let file of fileInput.files) {
                const code = await readFileContent(file);
                const filename = file.name;
                
                const response = await fetch(`${API_BASE_URL}/analyze/static`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ code, filename })
                });
                
                const data = await response.json();
                if (data.success) {
                    results.push(...data.results);
                } else {
                    console.error('Analysis error:', data.error);
                }
            }
        } else if (codeInput.value.trim()) {
            // Analyze code from textarea
            const response = await fetch(`${API_BASE_URL}/analyze/static`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ code: codeInput.value, filename: 'input_code' })
            });
            
            const data = await response.json();
            if (data.success) {
                results = data.results;
            } else {
                alert('Analysis failed: ' + (data.error || 'Unknown error'));
            }
        } else {
            alert('Please upload source code files or enter code to analyze');
            btn.innerHTML = originalText;
            btn.disabled = false;
            return;
        }
        
        analysisResults.static = results;
        displayResults('staticResults', 'staticResultsContent', results);
    } catch (error) {
        console.error('Static analysis error:', error);
        alert('Error during static analysis: ' + error.message + '\n\nMake sure the backend server is running on http://localhost:5000');
    } finally {
        updateResultsSummary();
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
});

// Dynamic Analysis
document.getElementById('runDynamicAnalysis').addEventListener('click', async function() {
    const btn = this;
    const originalText = btn.innerHTML;
    btn.innerHTML = '<span class="loading"></span> Executing...';
    btn.disabled = true;
    
    try {
        const fileInput = document.getElementById('dynamicFileInput');
        const codeInput = document.getElementById('dynamicCodeInput');
        let results = [];
        
        if (fileInput.files.length > 0) {
            // Analyze uploaded files
            for (let file of fileInput.files) {
                const code = await readFileContent(file);
                const filename = file.name;
                
                const response = await fetch(`${API_BASE_URL}/analyze/dynamic`, {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({ code, filename })
                });
                
                const data = await response.json();
                if (data.success) {
                    results.push(...data.results);
                } else {
                    console.error('Analysis error:', data.error);
                }
            }
        } else if (codeInput.value.trim()) {
            // Analyze code from textarea
            const response = await fetch(`${API_BASE_URL}/analyze/dynamic`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ code: codeInput.value, filename: 'input_code' })
            });
            
            const data = await response.json();
            if (data.success) {
                results = data.results;
            } else {
                alert('Analysis failed: ' + (data.error || 'Unknown error'));
            }
        } else {
            alert('Please upload source code files or enter code to analyze');
            btn.innerHTML = originalText;
            btn.disabled = false;
            return;
        }
        
        analysisResults.dynamic = results;
        displayResults('dynamicResults', 'dynamicResultsContent', results);
    } catch (error) {
        console.error('Dynamic analysis error:', error);
        alert('Error during dynamic analysis: ' + error.message + '\n\nMake sure the backend server is running on http://localhost:5000');
    } finally {
        updateResultsSummary();
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
});

// Hybrid Analysis
document.getElementById('runHybridAnalysis').addEventListener('click', async function() {
    const btn = this;
    const originalText = btn.innerHTML;
    btn.innerHTML = '<span class="loading"></span> Running Hybrid Analysis...';
    btn.disabled = true;
    
    try {
        const fileInput = document.getElementById('hybridFileInput');
        let code = '';
        let filename = 'unknown';
        
        if (fileInput.files.length > 0) {
            // Analyze first file for hybrid analysis
            const file = fileInput.files[0];
            code = await readFileContent(file);
            filename = file.name;
        } else {
            alert('Please upload source code files to analyze');
            btn.innerHTML = originalText;
            btn.disabled = false;
            return;
        }
        
        const response = await fetch(`${API_BASE_URL}/analyze/hybrid`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ code, filename })
        });
        
        const data = await response.json();
        if (data.success) {
            analysisResults.hybrid = data.results;
            displayResults('hybridResults', 'hybridResultsContent', data.results);
        } else {
            alert('Analysis failed: ' + (data.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('Hybrid analysis error:', error);
        alert('Error during hybrid analysis: ' + error.message);
    } finally {
        updateResultsSummary();
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
});

// These functions are now handled by the backend API
// Keeping for backward compatibility if needed

// Display results
function displayResults(containerId, contentId, results) {
    const container = document.getElementById(containerId);
    const content = document.getElementById(contentId);
    
    container.style.display = 'block';
    content.innerHTML = '';
    
    if (results.length === 0) {
        content.innerHTML = '<p style="color: var(--text-secondary);">No issues found. Code looks good!</p>';
        return;
    }
    
    results.forEach(result => {
        const resultItem = document.createElement('div');
        resultItem.className = `result-item ${result.severity || result.type}`;
        
        let details = result.description;
        if (result.executionTime) {
            details += `<br><strong>Execution Time:</strong> ${result.executionTime}`;
        }
        if (result.memoryUsage) {
            details += `<br><strong>Memory Usage:</strong> ${result.memoryUsage}`;
        }
        if (result.verified) {
            details += `<br><strong>✓ Verified by Hybrid Analysis</strong>`;
        }
        
        resultItem.innerHTML = `
            <div class="result-item-header">
                <div class="result-item-title">${result.title}</div>
                <div class="result-item-type ${result.severity || result.type}">${(result.severity || result.type).toUpperCase()}</div>
            </div>
            <div class="result-item-details">${details}</div>
            <div class="result-item-location">📍 ${result.location}</div>
        `;
        
        content.appendChild(resultItem);
    });
}

// Update results summary
function updateResultsSummary() {
    const allResults = [
        ...analysisResults.static,
        ...analysisResults.dynamic,
        ...analysisResults.hybrid
    ];
    
    const critical = allResults.filter(r => (r.severity || r.type) === 'critical').length;
    const warning = allResults.filter(r => (r.severity || r.type) === 'warning').length;
    const info = allResults.filter(r => (r.severity || r.type) === 'info').length;
    
    document.getElementById('criticalCount').textContent = critical;
    document.getElementById('warningCount').textContent = warning;
    document.getElementById('infoCount').textContent = info;
    
    // Update all results display
    displayAllResults();
}

// Display all results in results tab
function displayAllResults() {
    const allResults = [
        ...analysisResults.static.map(r => ({...r, source: 'Static Analysis'})),
        ...analysisResults.dynamic.map(r => ({...r, source: 'Dynamic Analysis'})),
        ...analysisResults.hybrid.map(r => ({...r, source: 'Hybrid Analysis'}))
    ];
    
    const content = document.getElementById('allResultsContent');
    content.innerHTML = '';
    
    if (allResults.length === 0) {
        content.innerHTML = '<p style="color: var(--text-secondary); text-align: center; padding: 40px;">No analysis results yet. Run an analysis to see results here.</p>';
        return;
    }
    
    // Group by source
    const grouped = {};
    allResults.forEach(result => {
        if (!grouped[result.source]) {
            grouped[result.source] = [];
        }
        grouped[result.source].push(result);
    });
    
    Object.keys(grouped).forEach(source => {
        const sourceHeader = document.createElement('h4');
        sourceHeader.style.marginTop = '24px';
        sourceHeader.style.marginBottom = '12px';
        sourceHeader.style.color = 'var(--text-primary)';
        sourceHeader.textContent = source;
        content.appendChild(sourceHeader);
        
        grouped[source].forEach(result => {
            const resultItem = document.createElement('div');
            resultItem.className = `result-item ${result.severity || result.type}`;
            
            let details = result.description;
            if (result.executionTime) {
                details += `<br><strong>Execution Time:</strong> ${result.executionTime}`;
            }
            if (result.memoryUsage) {
                details += `<br><strong>Memory Usage:</strong> ${result.memoryUsage}`;
            }
            if (result.verified) {
                details += `<br><strong>✓ Verified by Hybrid Analysis</strong>`;
            }
            
            resultItem.innerHTML = `
                <div class="result-item-header">
                    <div class="result-item-title">${result.title}</div>
                    <div class="result-item-type ${result.severity || result.type}">${(result.severity || result.type).toUpperCase()}</div>
                </div>
                <div class="result-item-details">${details}</div>
                <div class="result-item-location">📍 ${result.location}</div>
            `;
            
            content.appendChild(resultItem);
        });
    });
    
    document.getElementById('filesAnalyzed').textContent = allResults.length;
}

// Export functions
document.getElementById('exportReport').addEventListener('click', function() {
    alert('PDF export feature would generate a comprehensive report with all findings, charts, and recommendations.');
});

document.getElementById('exportJSON').addEventListener('click', function() {
    const allResults = {
        static: analysisResults.static,
        dynamic: analysisResults.dynamic,
        hybrid: analysisResults.hybrid,
        exportDate: new Date().toISOString()
    };
    
    const blob = new Blob([JSON.stringify(allResults, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `bug-detection-report-${Date.now()}.json`;
    a.click();
    URL.revokeObjectURL(url);
});

// Initialize
updateResultsSummary();

