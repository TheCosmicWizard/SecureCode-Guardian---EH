// Dashboard JavaScript with Fixed Chart Integration
class SecureCodeDashboard {
    constructor() {
        this.charts = {};
        this.init();
    }

    async init() {
        await this.loadDashboardStats();
        await this.loadRecentActivity();
        this.initCharts();
    }

    async loadDashboardStats() {
        try {
            const data = await CommonUtils.apiCall('/api/dashboard/stats');
            
            if (data.success) {
                this.updateDashboardStats(data.data);
                // Initialize charts with data
                this.updateCharts(data.data);
            } else {
                console.error('Failed to load dashboard stats:', data.error);
                this.handleEmptyData();
            }
        } catch (error) {
            console.error('Error loading dashboard stats:', error);
            this.handleEmptyData();
        }
    }

    handleEmptyData() {
        // Set fallback data for empty dashboard
        const fallbackData = {
            total_projects: 0,
            total_issues: 0,
            severity_stats: { Critical: 0, High: 0, Medium: 0, Low: 0 },
            recent_scans: [],
            severity_chart_data: { labels: ['No Data'], values: [1] },
            version_chart_data: { labels: ['No Data'], values: [0] }
        };
        
        this.updateDashboardStats(fallbackData);
        this.updateCharts(fallbackData);
    }

    updateDashboardStats(stats) {
        // Safely update stats with null checks and NaN prevention
        const totalProjects = stats.total_projects || 0;
        const totalIssues = stats.total_issues || 0;
        
        // Animate numbers instead of direct assignment
        this.animateNumber(document.getElementById('total-projects'), 0, totalProjects, 800);
        this.animateNumber(document.getElementById('total-issues'), 0, totalIssues, 1000);
        
        // Calculate security score with proper null checks
        let securityScore = 100; // Default to perfect score
        if (totalProjects > 0 && totalIssues >= 0) {
            // More sophisticated scoring algorithm
            const criticalCount = (stats.severity_stats && stats.severity_stats.Critical) || 0;
            const highCount = (stats.severity_stats && stats.severity_stats.High) || 0;
            const mediumCount = (stats.severity_stats && stats.severity_stats.Medium) || 0;
            const lowCount = (stats.severity_stats && stats.severity_stats.Low) || 0;
            
            // Weight different severities differently
            const weightedScore = (criticalCount * 25) + (highCount * 15) + (mediumCount * 8) + (lowCount * 3);
            securityScore = Math.max(0, Math.min(100, 100 - Math.round(weightedScore / Math.max(1, totalProjects))));
        }
        
        this.animateNumber(document.getElementById('avg-score'), 0, securityScore, 1200);
        
        // Last scan with proper date handling
        const lastScanElement = document.getElementById('last-scan');
        if (stats.recent_scans && stats.recent_scans.length > 0) {
            try {
                const lastScan = new Date(stats.recent_scans[0].created_at);
                if (!isNaN(lastScan.getTime())) {
                    lastScanElement.textContent = CommonUtils.formatDate(lastScan);
                } else {
                    lastScanElement.textContent = 'Invalid date';
                }
            } catch (e) {
                lastScanElement.textContent = 'Unknown';
            }
        } else {
            lastScanElement.textContent = 'Never';
        }
    }

    updateCharts(data) {
        // Update severity chart
        if (data.severity_chart_data) {
            this.updateSeverityChart(data.severity_chart_data);
        }
        
        // Update version trend chart
        if (data.version_chart_data) {
            this.updateVersionChart(data.version_chart_data);
        }
        
        // Update risk gauge
        const securityScore = this.calculateSecurityScore(data);
        this.updateRiskGauge(securityScore);
    }

    calculateSecurityScore(data) {
        const totalProjects = data.total_projects || 0;
        const totalIssues = data.total_issues || 0;
        
        if (totalProjects === 0) return 100;
        
        const stats = data.severity_stats || {};
        const criticalCount = stats.Critical || 0;
        const highCount = stats.High || 0;
        const mediumCount = stats.Medium || 0;
        const lowCount = stats.Low || 0;
        
        const weightedScore = (criticalCount * 25) + (highCount * 15) + (mediumCount * 8) + (lowCount * 3);
        return Math.max(0, Math.min(100, 100 - Math.round(weightedScore / Math.max(1, totalProjects))));
    }

    async loadRecentActivity() {
        try {
            const data = await CommonUtils.apiCall('/api/dashboard/stats');
            
            if (data.success && data.data.recent_scans) {
                this.renderRecentActivity(data.data.recent_scans);
            }
        } catch (error) {
            console.error('Error loading recent activity:', error);
        }
    }

    renderRecentActivity(recentScans) {
        const container = document.getElementById('recent-activity');
        if (!container) return;

        if (recentScans.length === 0) {
            container.innerHTML = `
                <div class="text-center py-8 text-gray-500">
                    <i class="fas fa-history text-2xl mb-2"></i>
                    <p>No recent activity. Start by creating a project or running a quick scan.</p>
                </div>
            `;
            return;
        }

        container.innerHTML = `
            <div class="space-y-3">
                ${recentScans.map(scan => `
                    <div class="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                        <div class="flex items-center">
                            <div class="flex-shrink-0">
                                <i class="fas fa-shield-alt text-indigo-600"></i>
                            </div>
                            <div class="ml-3">
                                <p class="text-sm font-medium text-gray-900">
                                    ${CommonUtils.escapeHtml(scan.name)} v${scan.version}
                                </p>
                                <p class="text-xs text-gray-500">
                                    ${CommonUtils.formatDate(new Date(scan.created_at))}
                                </p>
                            </div>
                        </div>
                        <div class="flex items-center">
                            <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${CommonUtils.getRiskScoreClass(this.getRiskLevel(scan.risk_score || 0))}">
                                ${scan.risk_score || 0}/100
                            </span>
                        </div>
                    </div>
                `).join('')}
            </div>
        `;
    }

    getRiskLevel(score) {
        if (score >= 80) return 'Critical';
        if (score >= 60) return 'High';
        if (score >= 30) return 'Medium';
        return 'Low';
    }

    initCharts() {
        // Severity Chart
        const severityCtx = document.getElementById('severityChart');
        if (severityCtx) {
            this.charts.severity = new Chart(severityCtx.getContext('2d'), {
                type: 'doughnut',
                data: {
                    labels: ['No Data'],
                    datasets: [{
                        data: [1],
                        backgroundColor: [
                            '#dc2626', // Critical - Red
                            '#ea580c', // High - Orange
                            '#d97706', // Medium - Amber
                            '#65a30d'  // Low - Green
                        ],
                        borderWidth: 2,
                        borderColor: '#ffffff'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom'
                        }
                    }
                }
            });
        }

        // Version Trend Chart
        const versionCtx = document.getElementById('versionChart');
        if (versionCtx) {
            this.charts.version = new Chart(versionCtx.getContext('2d'), {
                type: 'line',
                data: {
                    labels: ['No Data'],
                    datasets: [{
                        label: 'Issues',
                        data: [0],
                        borderColor: '#3b82f6',
                        backgroundColor: 'rgba(59, 130, 246, 0.1)',
                        tension: 0.4,
                        fill: true
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: false
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });
        }

        // Risk Gauge
        const riskCtx = document.getElementById('riskGauge');
        if (riskCtx) {
            this.charts.risk = new Chart(riskCtx.getContext('2d'), {
                type: 'doughnut',
                data: {
                    datasets: [{
                        data: [100, 0],
                        backgroundColor: [
                            '#16a34a', // Score
                            '#e5e7eb'  // Background
                        ],
                        borderWidth: 0,
                        circumference: 180,
                        rotation: 270
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    cutout: '80%',
                    plugins: {
                        legend: {
                            display: false
                        },
                        tooltip: {
                            enabled: false
                        }
                    }
                }
            });
        }
    }

    updateSeverityChart(chartData) {
        if (this.charts.severity && chartData) {
            // Ensure we have valid data
            const labels = chartData.labels || ['No Data'];
            const values = chartData.values || [1];
            
            this.charts.severity.data.labels = labels;
            this.charts.severity.data.datasets[0].data = values;
            this.charts.severity.update('active');
        }
    }

    updateVersionChart(chartData) {
        if (this.charts.version && chartData) {
            // Ensure we have valid data
            const labels = chartData.labels || ['No Data'];
            const values = chartData.values || [0];
            
            this.charts.version.data.labels = labels;
            this.charts.version.data.datasets[0].data = values;
            this.charts.version.update('active');
        }
    }

    updateRiskGauge(score) {
        if (this.charts.risk && !isNaN(score) && score >= 0 && score <= 100) {
            // Animate the gauge update
            const currentScore = this.charts.risk.data.datasets[0].data[0] || 0;
            const targetScore = Math.round(score);
            
            // Animate score change
            this.animateGaugeScore(currentScore, targetScore);
            
            // Update color based on score with smooth transition
            let color = '#16a34a'; // Green (good)
            if (targetScore < 30) color = '#dc2626'; // Red (critical)
            else if (targetScore < 60) color = '#ea580c'; // Orange (high)
            else if (targetScore < 80) color = '#d97706'; // Amber (medium)
            
            this.charts.risk.data.datasets[0].backgroundColor[0] = color;
            this.charts.risk.update('active');
            
            // Update display with animation
            const displayElement = document.getElementById('risk-score-display');
            if (displayElement) {
                this.animateNumber(displayElement, currentScore, targetScore, 1000);
            }
        }
    }

    animateGaugeScore(start, end) {
        if (!this.charts.risk) return;
        
        const duration = 1000;
        const startTime = performance.now();
        
        const animate = (currentTime) => {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            const current = start + (end - start) * this.easeOutCubic(progress);
            this.charts.risk.data.datasets[0].data = [current, 100 - current];
            this.charts.risk.update('none');
            
            if (progress < 1) {
                requestAnimationFrame(animate);
            }
        };
        
        requestAnimationFrame(animate);
    }

    animateNumber(element, start, end, duration) {
        if (!element || isNaN(start) || isNaN(end)) return;
        
        const startTime = performance.now();
        const animate = (currentTime) => {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            const current = Math.floor(start + (end - start) * this.easeOutCubic(progress));
            element.textContent = current;
            
            if (progress < 1) {
                requestAnimationFrame(animate);
            }
        };
        
        requestAnimationFrame(animate);
    }

    easeOutCubic(t) {
        return 1 - Math.pow(1 - t, 3);
    }
}

// Global functions for compatibility
function loadDashboardStats() {
    if (window.dashboard) {
        window.dashboard.loadDashboardStats();
    }
}

// Document scan modal functions
function showDocumentScanModal() {
    document.getElementById('document-scan-modal').classList.remove('hidden');
    
    // Setup file input click handler
    const fileInput = document.getElementById('document-file');
    const dropZone = fileInput.parentElement;
    
    dropZone.onclick = () => fileInput.click();
    
    // Setup drag and drop
    dropZone.ondragover = (e) => {
        e.preventDefault();
        dropZone.classList.add('border-purple-400', 'bg-purple-50');
    };
    
    dropZone.ondragleave = () => {
        dropZone.classList.remove('border-purple-400', 'bg-purple-50');
    };
    
    dropZone.ondrop = (e) => {
        e.preventDefault();
        dropZone.classList.remove('border-purple-400', 'bg-purple-50');
        
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            fileInput.files = files;
            updateFileDisplay(files[0]);
        }
    };
    
    fileInput.onchange = (e) => {
        if (e.target.files.length > 0) {
            updateFileDisplay(e.target.files[0]);
        }
    };
}

function hideDocumentScanModal() {
    document.getElementById('document-scan-modal').classList.add('hidden');
    // Reset form
    document.getElementById('document-file').value = '';
    document.getElementById('document-filename').value = '';
}

function updateFileDisplay(file) {
    const dropZone = document.getElementById('document-file').parentElement;
    dropZone.innerHTML = `
        <i class="fas fa-file-check text-green-500 text-3xl mb-2"></i>
        <p class="text-sm text-gray-900 font-medium">${file.name}</p>
        <p class="text-xs text-gray-500">${(file.size / 1024).toFixed(1)} KB</p>
    `;
    
    // Auto-fill filename if empty
    const filenameInput = document.getElementById('document-filename');
    if (!filenameInput.value) {
        filenameInput.value = file.name;
    }
}

async function startDocumentScan() {
    const fileInput = document.getElementById('document-file');
    const filename = document.getElementById('document-filename').value;
    
    if (!fileInput.files || fileInput.files.length === 0) {
        CommonUtils.showNotification('Please select a file to scan', 'error');
        return;
    }
    
    const file = fileInput.files[0];
    
    try {
        // Show loading state
        CommonUtils.showNotification('Reading document...', 'info');
        
        // Read file content
        const content = await readFileContent(file);
        
        // Prepare scan data
        const scanData = {
            content: content,
            filename: filename || file.name,
            filters: {} // No filters for document scan
        };
        
        // Hide modal
        hideDocumentScanModal();
        
        // Show scanning notification
        CommonUtils.showNotification('Scanning document for security issues...', 'info');
        
        // Call quick scan API
        const response = await fetch('/api/quick-scan', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(scanData)
        });
        
        const result = await response.json();
        
        if (result.success) {
            // Show results in a modal or redirect to results
            showDocumentScanResults(result.data);
        } else {
            CommonUtils.showNotification(`Scan failed: ${result.error}`, 'error');
        }
        
    } catch (error) {
        console.error('Document scan error:', error);
        CommonUtils.showNotification('Failed to scan document', 'error');
    }
}

function readFileContent(file) {
    return new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = (e) => resolve(e.target.result);
        reader.onerror = (e) => reject(e);
        reader.readAsText(file);
    });
}

function showDocumentScanResults(results) {
    // Create a temporary results display
    const modal = document.createElement('div');
    modal.className = 'fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50';
    modal.innerHTML = `
        <div class="relative top-10 mx-auto p-5 border w-11/12 md:w-3/4 lg:w-1/2 shadow-lg rounded-md bg-white max-h-screen overflow-y-auto">
            <div class="flex items-center justify-between mb-4">
                <h3 class="text-lg font-medium text-gray-900">
                    <i class="fas fa-file-search text-purple-600 mr-2"></i>Document Scan Results
                </h3>
                <button onclick="this.parentElement.parentElement.parentElement.remove()" 
                        class="text-gray-400 hover:text-gray-600">
                    <i class="fas fa-times text-xl"></i>
                </button>
            </div>
            <div class="space-y-4">
                <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div class="bg-red-50 p-4 rounded-lg">
                        <div class="text-center">
                            <div class="text-2xl font-bold text-red-600">${results.summary?.total_issues || 0}</div>
                            <div class="text-sm text-gray-600">Total Issues</div>
                        </div>
                    </div>
                    <div class="bg-orange-50 p-4 rounded-lg">
                        <div class="text-center">
                            <div class="text-2xl font-bold text-orange-600">${results.summary?.severity_stats?.Critical || 0}</div>
                            <div class="text-sm text-gray-600">Critical</div>
                        </div>
                    </div>
                    <div class="bg-blue-50 p-4 rounded-lg">
                        <div class="text-center">
                            <div class="text-2xl font-bold text-blue-600">${results.summary?.risk_score?.score || 0}</div>
                            <div class="text-sm text-gray-600">Risk Score</div>
                        </div>
                    </div>
                </div>
                
                ${results.findings && results.findings.length > 0 ? `
                    <div class="mt-6">
                        <h4 class="text-md font-medium text-gray-900 mb-3">Security Issues Found:</h4>
                        <div class="space-y-2 max-h-64 overflow-y-auto">
                            ${results.findings.map(finding => `
                                <div class="border border-gray-200 rounded-lg p-3">
                                    <div class="flex items-center justify-between">
                                        <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${CommonUtils.getSeverityBgClass(finding.severity)}">
                                            ${finding.severity}
                                        </span>
                                        <span class="text-xs text-gray-500">${finding.type}</span>
                                    </div>
                                    <div class="mt-2">
                                        <p class="text-sm text-gray-900">${CommonUtils.escapeHtml(finding.description)}</p>
                                        ${finding.line ? `<p class="text-xs text-gray-500 mt-1">Line: ${finding.line}</p>` : ''}
                                    </div>
                                </div>
                            `).join('')}
                        </div>
                    </div>
                ` : `
                    <div class="text-center py-8">
                        <i class="fas fa-shield-check text-green-500 text-4xl mb-2"></i>
                        <p class="text-lg font-medium text-gray-900">No Security Issues Found!</p>
                        <p class="text-gray-500">Your document appears to be secure.</p>
                    </div>
                `}
                
                <div class="flex justify-end space-x-3 pt-4 border-t">
                    <button onclick="this.parentElement.parentElement.parentElement.parentElement.remove()" 
                            class="px-4 py-2 text-sm font-medium text-gray-700 bg-gray-200 rounded-md hover:bg-gray-300">
                        Close
                    </button>
                </div>
            </div>
        </div>
    `;
    
    document.body.appendChild(modal);
    
    // Show success notification
    CommonUtils.showNotification(`Document scan completed! Found ${results.summary?.total_issues || 0} issues.`, 
                                results.summary?.total_issues > 0 ? 'warning' : 'success');
}

// Initialize dashboard when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.dashboard = new SecureCodeDashboard();
});