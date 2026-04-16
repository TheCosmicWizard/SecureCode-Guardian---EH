// Clean Dashboard Management System
class Dashboard {
    constructor() {
        this.stats = {
            critical: 0,
            high: 0,
            medium: 0,
            low: 0,
            totalIssues: 0,
            riskScore: 100
        };
        this.isLoading = false;
        this.trendsChart = null;
        this.projects = [];
        this.selectedProject = null;
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.loadDashboardData();
        this.loadProjects();
        this.initTrendsChart();
    }

    setupEventListeners() {
        // Auto-refresh every 30 seconds
        setInterval(() => {
            this.loadDashboardData();
        }, 30000);

        // Manual refresh on focus
        window.addEventListener('focus', () => {
            this.loadDashboardData();
        });

        // Trends project selection
        const trendsSelect = document.getElementById('trends-project-select');
        if (trendsSelect) {
            trendsSelect.addEventListener('change', (e) => {
                this.selectedProject = e.target.value;
                if (this.selectedProject) {
                    this.loadVersionTrends(this.selectedProject);
                } else {
                    this.clearTrendsChart();
                }
            });
        }
    }

    async loadDashboardData() {
        if (this.isLoading) return;
        
        this.isLoading = true;
        
        try {
            console.log('Loading dashboard data...');
            const response = await fetch('/api/dashboard/stats');
            const data = await response.json();
            console.log('Dashboard data received:', data);
            
            if (data.success) {
                this.updateStats(data.data || data.stats || {});
                this.updateRecentIssues(data.recent_issues || []);
            } else {
                console.error('Dashboard API error:', data.error);
                // Handle empty data gracefully
                this.updateStats({});
                this.updateRecentIssues([]);
                CommonUtils.showToast('Failed to load dashboard data: ' + (data.error || 'Unknown error'), 'error');
            }
        } catch (error) {
            console.error('Failed to load dashboard data:', error);
            this.showErrorState();
            CommonUtils.showToast('Failed to load dashboard data. Please check your connection.', 'error');
        } finally {
            this.isLoading = false;
        }
    }

    updateStats(stats) {
        console.log('Updating dashboard stats:', stats);
        
        // Extract severity stats safely
        const severityStats = stats.severity_stats || {};
        
        // Update internal stats
        this.stats = {
            critical: severityStats.Critical || 0,
            high: severityStats.High || 0,
            medium: severityStats.Medium || 0,
            low: severityStats.Low || 0,
            totalIssues: stats.total_issues || 0,
            riskScore: this.calculateRiskScore(
                severityStats.Critical || 0,
                severityStats.High || 0,
                severityStats.Medium || 0,
                severityStats.Low || 0
            )
        };

        // Update counters with proper element IDs
        this.updateCounter('critical-count', this.stats.critical);
        this.updateCounter('high-count', this.stats.high);
        this.updateCounter('medium-count', this.stats.medium);
        this.updateCounter('low-count', this.stats.low);
        this.updateCounter('total-issues', this.stats.totalIssues);
        this.updateCounter('total-projects', stats.total_projects || 0);
        
        // Debug the scans today update
        const scansToday = stats.scans_today || stats.total_scans || 0;
        console.log('Updating scans-today with value:', scansToday);
        this.updateCounter('scans-today', scansToday);

        // Update summary cards
        this.updateCounter('critical-summary', this.stats.critical);
        this.updateCounter('high-summary', this.stats.high);
        this.updateCounter('medium-summary', this.stats.medium);
        this.updateCounter('low-summary', this.stats.low);

        // Update risk score display
        this.updateCounter('risk-score', Math.round(this.stats.riskScore));

        // Update severity stack bar
        this.updateSeverityStackBar();
        
        // Update risk indicator
        this.updateRiskIndicator();
        
        // Update trend indicator
        this.updateTrendIndicator(stats.trend || 'no-change');
        
        // Update last scan time
        this.updateLastScanTime(stats.last_scan);
        
        console.log('Dashboard stats updated:', this.stats);
    }

    updateSeverityStackBar() {
        const totalIssues = this.stats.critical + this.stats.high + this.stats.medium + this.stats.low;
        
        // Calculate percentages
        const criticalPercent = totalIssues > 0 ? (this.stats.critical / totalIssues) * 100 : 0;
        const highPercent = totalIssues > 0 ? (this.stats.high / totalIssues) * 100 : 0;
        const mediumPercent = totalIssues > 0 ? (this.stats.medium / totalIssues) * 100 : 0;
        const lowPercent = totalIssues > 0 ? (this.stats.low / totalIssues) * 100 : 0;

        // Update stack segments
        const criticalSegment = document.getElementById('critical-segment');
        const highSegment = document.getElementById('high-segment');
        const mediumSegment = document.getElementById('medium-segment');
        const lowSegment = document.getElementById('low-segment');

        if (criticalSegment) {
            criticalSegment.style.width = `${criticalPercent}%`;
            criticalSegment.setAttribute('data-count', this.stats.critical);
        }
        
        if (highSegment) {
            highSegment.style.width = `${highPercent}%`;
            highSegment.setAttribute('data-count', this.stats.high);
        }
        
        if (mediumSegment) {
            mediumSegment.style.width = `${mediumPercent}%`;
            mediumSegment.setAttribute('data-count', this.stats.medium);
        }
        
        if (lowSegment) {
            lowSegment.style.width = `${lowPercent}%`;
            lowSegment.setAttribute('data-count', this.stats.low);
        }

        // Show empty state if no issues
        const stackBar = document.getElementById('severity-stack-bar');
        if (stackBar && totalIssues === 0) {
            stackBar.style.background = 'var(--success-bg)';
            stackBar.innerHTML = '<div class="empty-stack-message"><i class="fas fa-shield-check"></i> No security issues found</div>';
        }
    }

    updateTrendIndicator(trend) {
        const trendIndicator = document.getElementById('trend-indicator');
        if (!trendIndicator) return;

        const icon = trendIndicator.querySelector('i');
        const text = trendIndicator.querySelector('span');

        // Remove existing classes
        trendIndicator.classList.remove('increased', 'decreased', 'no-change');

        switch (trend) {
            case 'increased':
                trendIndicator.classList.add('increased');
                icon.className = 'fas fa-arrow-up';
                text.textContent = 'Issues increased from last scan';
                break;
            case 'decreased':
                trendIndicator.classList.add('decreased');
                icon.className = 'fas fa-arrow-down';
                text.textContent = 'Issues reduced from last scan';
                break;
            default:
                trendIndicator.classList.add('no-change');
                icon.className = 'fas fa-arrow-right';
                text.textContent = 'No change from last scan';
        }
    }

    calculateRiskScore(critical, high, medium, low) {
        const totalIssues = critical + high + medium + low;
        if (totalIssues === 0) return 100;
        
        const weightedScore = (critical * 10 + high * 7 + medium * 4 + low * 1);
        const maxPossibleScore = totalIssues * 10;
        const riskScore = Math.max(0, 100 - ((weightedScore / maxPossibleScore) * 100));
        
        return Math.round(riskScore);
    }

    updateCounter(elementId, value) {
        console.log(`Updating counter ${elementId} with value:`, value);
        const element = document.getElementById(elementId);
        if (element) {
            element.textContent = value;
            console.log(`Successfully updated ${elementId} to:`, value);
        } else {
            console.error(`Element with ID ${elementId} not found!`);
        }
    }

    updateRiskIndicator() {
        const riskText = document.getElementById('risk-level-text');
        const riskDisplay = document.getElementById('risk-score-display');
        const riskBar = document.getElementById('risk-bar');
        
        if (!riskText || !riskDisplay || !riskBar) return;
        
        // Determine risk level and apply appropriate class
        let riskLevel, riskClass;
        if (this.stats.riskScore >= 80) {
            riskLevel = 'Safe';
            riskClass = 'safe';
        } else if (this.stats.riskScore >= 50) {
            riskLevel = 'Moderate Risk';
            riskClass = 'moderate';
        } else {
            riskLevel = 'Critical Risk';
            riskClass = 'critical';
        }
        
        riskText.textContent = riskLevel;
        riskDisplay.textContent = this.stats.riskScore;
        riskDisplay.className = `risk-score-value risk-score-${riskClass}`;
        
        // Animate risk bar
        setTimeout(() => {
            riskBar.style.width = `${this.stats.riskScore}%`;
            riskBar.className = `risk-bar ${riskClass}`;
        }, 300);
    }

    updateRecentIssues(issues) {
        const container = document.getElementById('recent-issues-list');
        if (!container) return;

        if (!issues || issues.length === 0) {
            container.innerHTML = `
                <div class="empty-dashboard">
                    <div class="empty-dashboard-icon">
                        <i class="fas fa-shield-check"></i>
                    </div>
                    <h3 class="empty-dashboard-title">No recent security issues found</h3>
                    <p class="empty-dashboard-description">Your code looks secure! Run a scan to analyze new changes.</p>
                    <div class="dashboard-actions">
                        <a href="/quick-scan" class="btn btn-primary">
                            <i class="fas fa-bolt"></i>Start Quick Scan
                        </a>
                    </div>
                </div>
            `;
            return;
        }

        const issuesHtml = issues.slice(0, 5).map(issue => `
            <div class="issue-item">
                <div class="issue-severity-badge ${issue.severity.toLowerCase()}">${issue.severity}</div>
                <div class="issue-details">
                    <div class="issue-file">${this.escapeHtml(issue.file)}</div>
                    <div class="issue-description">${this.escapeHtml(issue.description)}</div>
                </div>
            </div>
        `).join('');

        container.innerHTML = issuesHtml;
    }

    updateLastScanTime(lastScan) {
        const element = document.getElementById('last-scan-date');
        if (!element) return;

        if (lastScan) {
            element.textContent = this.formatTime(lastScan);
        } else {
            element.textContent = 'Never';
        }
    }

    formatTime(timestamp) {
        if (!timestamp) return 'Unknown';
        
        const date = new Date(timestamp);
        const now = new Date();
        const diff = now - date;
        
        if (diff < 60000) return 'Just now';
        if (diff < 3600000) return `${Math.floor(diff / 60000)}m ago`;
        if (diff < 86400000) return `${Math.floor(diff / 3600000)}h ago`;
        return date.toLocaleDateString();
    }

    escapeHtml(text) {
        if (!text) return '';
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    showErrorState() {
        const container = document.getElementById('recent-issues-list');
        if (container) {
            container.innerHTML = `
                <div class="empty-dashboard">
                    <div class="empty-dashboard-icon">
                        <i class="fas fa-exclamation-triangle"></i>
                    </div>
                    <h3 class="empty-dashboard-title">Failed to load data</h3>
                    <p class="empty-dashboard-description">Please check your connection and try again.</p>
                    <div class="dashboard-actions">
                        <button onclick="dashboard.loadDashboardData()" class="btn btn-primary">
                            <i class="fas fa-refresh"></i>Retry
                        </button>
                    </div>
                </div>
            `;
        }
    }

    async loadProjects() {
        try {
            const response = await fetch('/api/projects');
            const data = await response.json();
            
            if (data.success) {
                this.projects = data.data || [];
                this.populateProjectSelect();
            }
        } catch (error) {
            console.error('Failed to load projects:', error);
        }
    }

    populateProjectSelect() {
        const select = document.getElementById('trends-project-select');
        if (!select) return;

        select.innerHTML = '<option value="">Select Project</option>';
        
        this.projects.forEach(project => {
            const option = document.createElement('option');
            option.value = project.id;
            option.textContent = `${project.name} (${project.version_count || 0} versions)`;
            select.appendChild(option);
        });

        // Auto-select first project if available
        if (this.projects.length > 0) {
            select.value = this.projects[0].id;
            this.selectedProject = this.projects[0].id;
            this.loadVersionTrends(this.selectedProject);
        }
    }

    initTrendsChart() {
        const ctx = document.getElementById('versionTrendsChart');
        if (!ctx) return;

        this.trendsChart = new Chart(ctx.getContext('2d'), {
            type: 'line',
            data: {
                labels: [],
                datasets: [
                    {
                        label: 'Total Issues',
                        data: [],
                        borderColor: '#6366f1',
                        backgroundColor: 'rgba(99, 102, 241, 0.1)',
                        tension: 0.4,
                        fill: true
                    },
                    {
                        label: 'Critical',
                        data: [],
                        borderColor: '#dc2626',
                        backgroundColor: 'rgba(220, 38, 38, 0.1)',
                        tension: 0.4
                    },
                    {
                        label: 'High',
                        data: [],
                        borderColor: '#ea580c',
                        backgroundColor: 'rgba(234, 88, 12, 0.1)',
                        tension: 0.4
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'top'
                    },
                    tooltip: {
                        mode: 'index',
                        intersect: false
                    }
                },
                scales: {
                    x: {
                        display: true,
                        title: {
                            display: true,
                            text: 'Version'
                        }
                    },
                    y: {
                        display: true,
                        title: {
                            display: true,
                            text: 'Number of Issues'
                        },
                        beginAtZero: true
                    }
                },
                interaction: {
                    mode: 'nearest',
                    axis: 'x',
                    intersect: false
                }
            }
        });
    }

    async loadVersionTrends(projectId) {
        if (!projectId) return;

        try {
            console.log(`Loading version trends for project ${projectId}...`);
            const response = await fetch(`/api/projects/${projectId}/issue-trends?limit=10`);
            const data = await response.json();
            
            if (data.success && data.data && data.data.trends) {
                this.updateTrendsChart(data.data.trends);
            } else {
                console.error('Version trends API error:', data.error);
                this.showTrendsError();
            }
        } catch (error) {
            console.error('Failed to load version trends:', error);
            this.showTrendsError();
        }
    }

    updateTrendsChart(trends) {
        if (!this.trendsChart || !trends || trends.length === 0) {
            this.showEmptyTrendsChart();
            return;
        }

        // Reverse to show chronological order
        const reversedTrends = [...trends].reverse();

        const labels = reversedTrends.map(trend => `v${trend.version || 'Unknown'}`);
        const totalIssues = reversedTrends.map(trend => Math.max(0, trend.total_issues || 0));
        const criticalIssues = reversedTrends.map(trend => Math.max(0, trend.critical || 0));
        const highIssues = reversedTrends.map(trend => Math.max(0, trend.high || 0));

        this.trendsChart.data.labels = labels;
        this.trendsChart.data.datasets[0].data = totalIssues;
        this.trendsChart.data.datasets[1].data = criticalIssues;
        this.trendsChart.data.datasets[2].data = highIssues;

        this.trendsChart.update();
    }

    showEmptyTrendsChart() {
        if (!this.trendsChart) return;

        this.trendsChart.data.labels = ['No Data'];
        this.trendsChart.data.datasets[0].data = [0];
        this.trendsChart.data.datasets[1].data = [0];
        this.trendsChart.data.datasets[2].data = [0];
        this.trendsChart.update();
    }

    showTrendsError() {
        if (!this.trendsChart) return;

        this.trendsChart.data.labels = ['Error'];
        this.trendsChart.data.datasets[0].data = [0];
        this.trendsChart.data.datasets[1].data = [0];
        this.trendsChart.data.datasets[2].data = [0];
        this.trendsChart.update();
    }

    clearTrendsChart() {
        if (!this.trendsChart) return;

        this.trendsChart.data.labels = [];
        this.trendsChart.data.datasets[0].data = [];
        this.trendsChart.data.datasets[1].data = [];
        this.trendsChart.data.datasets[2].data = [];
        this.trendsChart.update();
    }
}

// Global dashboard instance
let dashboard;

// Legacy function for backward compatibility
function loadDashboardStats() {
    if (!dashboard) {
        dashboard = new Dashboard();
    } else {
        dashboard.loadDashboardData();
    }
}

// Global refresh trends function
function refreshTrends() {
    if (dashboard && dashboard.selectedProject) {
        dashboard.loadVersionTrends(dashboard.selectedProject);
        CommonUtils.showToast('Trends refreshed', 'success', 2000);
    } else {
        dashboard.loadProjects();
    }
}

// Elite risk calculation function
function calculateRiskScore(critical, high, medium, low) {
    const totalIssues = critical + high + medium + low;
    if (totalIssues === 0) return 100;

    const weightedScore = (critical * 10 + high * 7 + medium * 4 + low * 1);
    const maxPossibleScore = totalIssues * 10;
    const riskScore = Math.max(0, 100 - ((weightedScore / maxPossibleScore) * 100));

    return Math.round(riskScore);
}

// Update elite risk indicator
function updateRiskIndicator(riskScore) {
    const riskDisplay = document.getElementById('risk-score');
    const riskLabel = document.getElementById('risk-label');
    const riskFill = document.getElementById('risk-fill');
    const riskCard = document.getElementById('risk-level-card');

    if (!riskDisplay || !riskLabel || !riskFill || !riskCard) return;

    // Determine risk level and apply appropriate styling
    let riskLevel, iconClass, fillClass;
    if (riskScore >= 80) {
        riskLevel = 'Safe';
        iconClass = 'bg-success-100';
        fillClass = 'bg-success-500';
    } else if (riskScore >= 50) {
        riskLevel = 'Moderate';
        iconClass = 'bg-warning-100';
        fillClass = 'bg-warning-500';
    } else {
        riskLevel = 'Critical';
        iconClass = 'bg-error-100';
        fillClass = 'bg-error-500';
    }

    // Update display with elite animations
    riskDisplay.textContent = riskScore;
    riskLabel.textContent = riskLevel;

    // Update icon background
    const iconContainer = riskCard.querySelector('.w-12.h-12');
    if (iconContainer) {
        iconContainer.className = `w-12 h-12 ${iconClass} rounded-lg flex items-center justify-center`;
    }

    // Update progress bar
    riskFill.className = `${fillClass} h-2 rounded-full transition-all duration-500`;

    // Animate risk bar with elite transition
    setTimeout(() => {
        riskFill.style.width = `${riskScore}%`;
    }, 300);
}

// Elite refresh function
function refreshDashboard() {
    const button = event.target.closest('button');
    const icon = button.querySelector('i');

    // Add loading animation
    icon.classList.add('fa-spin');
    button.disabled = true;

    // Simulate refresh
    setTimeout(() => {
        if (typeof loadDashboardStats === 'function') {
            loadDashboardStats();
        }

        // Remove loading animation
        icon.classList.remove('fa-spin');
        button.disabled = false;
    }, 1000);
}

// Initialize dashboard when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    dashboard = new Dashboard();
});

// Export for use in other modules
window.Dashboard = Dashboard;
window.loadDashboardStats = loadDashboardStats;