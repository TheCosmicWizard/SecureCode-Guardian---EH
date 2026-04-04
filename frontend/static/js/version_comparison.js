/**
 * Version Comparison JavaScript
 * Handles version comparison functionality and visualization
 */

class VersionComparison {
    constructor() {
        this.selectedProject = null;
        this.projectVersions = [];
        this.trendsChart = null;
        this.init();
    }

    async init() {
        this.setupEventListeners();
        await this.loadProjects();
        this.initTrendsChart();
    }

    setupEventListeners() {
        const projectSelect = document.getElementById('project-select');
        const baseVersionSelect = document.getElementById('base-version-select');
        const compareVersionSelect = document.getElementById('compare-version-select');
        const compareBtn = document.getElementById('compare-btn');
        const refreshBtn = document.getElementById('refresh-btn');

        projectSelect.addEventListener('change', (e) => {
            this.onProjectChange(e.target.value);
        });

        baseVersionSelect.addEventListener('change', () => {
            this.updateCompareButton();
        });

        compareVersionSelect.addEventListener('change', () => {
            this.updateCompareButton();
        });

        compareBtn.addEventListener('click', () => {
            this.performComparison();
        });

        refreshBtn.addEventListener('click', () => {
            this.refreshData();
        });
    }

    async loadProjects() {
        try {
            const response = await fetch('/api/projects');
            const result = await response.json();

            if (result.success) {
                this.populateProjectSelect(result.data);
                this.hideLoading();
                this.showNoProjectState();
            } else {
                throw new Error(result.error);
            }
        } catch (error) {
            console.error('Failed to load projects:', error);
            CommonUtils.showNotification('Failed to load projects', 'error');
            this.hideLoading();
        }
    }

    populateProjectSelect(projects) {
        const select = document.getElementById('project-select');
        select.innerHTML = '<option value="">Select Project</option>';

        projects.forEach(project => {
            const option = document.createElement('option');
            option.value = project.id;
            option.textContent = `${project.name} (${project.version_count || 0} versions)`;
            select.appendChild(option);
        });
    }

    async onProjectChange(projectId) {
        if (!projectId) {
            this.selectedProject = null;
            this.showNoProjectState();
            return;
        }

        this.selectedProject = projectId;
        this.showLoading();

        try {
            await this.loadProjectVersions(projectId);
            await this.loadIssueTrends(projectId);
            this.showMainContent();
        } catch (error) {
            console.error('Failed to load project data:', error);
            CommonUtils.showNotification('Failed to load project data', 'error');
        }

        this.hideLoading();
    }

    async loadProjectVersions(projectId) {
        const response = await fetch(`/api/projects/${projectId}/versions`);
        const result = await response.json();

        if (result.success) {
            this.projectVersions = result.data;
            this.populateVersionSelects();
        } else {
            throw new Error(result.error);
        }
    }

    populateVersionSelects() {
        const baseSelect = document.getElementById('base-version-select');
        const compareSelect = document.getElementById('compare-version-select');

        // Clear existing options
        baseSelect.innerHTML = '<option value="">Select base version</option>';
        compareSelect.innerHTML = '<option value="">Select compare version</option>';

        // Sort versions by creation date (newest first)
        const sortedVersions = [...this.projectVersions].sort((a, b) => 
            new Date(b.created_at) - new Date(a.created_at)
        );

        sortedVersions.forEach(version => {
            const optionText = `${version.version} (${CommonUtils.formatDate(new Date(version.created_at))})`;
            
            // Base version option
            const baseOption = document.createElement('option');
            baseOption.value = version.id;
            baseOption.textContent = optionText;
            baseSelect.appendChild(baseOption);

            // Compare version option
            const compareOption = document.createElement('option');
            compareOption.value = version.id;
            compareOption.textContent = optionText;
            compareSelect.appendChild(compareOption);
        });

        // Auto-select latest two versions if available
        if (sortedVersions.length >= 2) {
            baseSelect.value = sortedVersions[1].id; // Second latest as base
            compareSelect.value = sortedVersions[0].id; // Latest as compare
            this.updateCompareButton();
        }
    }

    updateCompareButton() {
        const baseVersion = document.getElementById('base-version-select').value;
        const compareVersion = document.getElementById('compare-version-select').value;
        const compareBtn = document.getElementById('compare-btn');

        compareBtn.disabled = !baseVersion || !compareVersion || baseVersion === compareVersion;
    }

    async performComparison() {
        const baseVersionId = document.getElementById('base-version-select').value;
        const compareVersionId = document.getElementById('compare-version-select').value;

        if (!baseVersionId || !compareVersionId) return;

        try {
            CommonUtils.showNotification('Comparing versions...', 'info');

            const response = await fetch(
                `/api/projects/${this.selectedProject}/versions/${baseVersionId}/compare/${compareVersionId}`
            );
            const result = await response.json();

            if (result.success) {
                this.displayComparisonResults(result.data);
                CommonUtils.showNotification('Version comparison completed', 'success');
            } else {
                throw new Error(result.error);
            }
        } catch (error) {
            console.error('Comparison failed:', error);
            CommonUtils.showNotification(`Comparison failed: ${error.message}`, 'error');
        }
    }

    displayComparisonResults(data) {
        // Update summary counts
        document.getElementById('new-issues-count').textContent = data.summary.new_count;
        document.getElementById('existing-issues-count').textContent = data.summary.existing_count;
        document.getElementById('resolved-issues-count').textContent = data.summary.resolved_count;

        // Populate issue lists
        this.populateIssueList('new-issues-list', data.new, 'issue-new');
        this.populateIssueList('existing-issues-list', data.existing, 'issue-existing');
        this.populateIssueList('resolved-issues-list', data.resolved, 'issue-resolved');

        // Show results
        document.getElementById('comparison-results').classList.remove('hidden');
    }

    populateIssueList(containerId, issues, cssClass) {
        const container = document.getElementById(containerId);

        if (issues.length === 0) {
            container.innerHTML = `
                <div class="text-center py-8 text-gray-500">
                    <i class="fas fa-check-circle text-2xl mb-2"></i>
                    <p>No issues in this category</p>
                </div>
            `;
            return;
        }

        container.innerHTML = `
            <div class="space-y-3">
                ${issues.map((issue, index) => `
                    <div class="${cssClass} rounded-lg p-4" style="animation-delay: ${index * 0.05}s">
                        <div class="flex items-start justify-between">
                            <div class="flex-1">
                                <div class="flex items-center mb-2">
                                    <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${CommonUtils.getSeverityBgClass(issue.severity)}">
                                        ${issue.severity}
                                    </span>
                                    <span class="ml-2 text-sm font-medium">${this.formatIssueType(issue.issue_type)}</span>
                                </div>
                                <p class="text-sm text-gray-700 mb-2">${CommonUtils.escapeHtml(issue.description)}</p>
                                <div class="flex items-center text-xs text-gray-500">
                                    <i class="fas fa-file-code mr-1"></i>
                                    <span class="truncate">${CommonUtils.escapeHtml(issue.file_path)}</span>
                                    ${issue.line_number ? `<span class="ml-2">Line ${issue.line_number}</span>` : ''}
                                </div>
                            </div>
                        </div>
                    </div>
                `).join('')}
            </div>
        `;
    }

    formatIssueType(type) {
        return type.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
    }

    async loadIssueTrends(projectId) {
        try {
            const response = await fetch(`/api/projects/${projectId}/issue-trends?limit=10`);
            const result = await response.json();

            if (result.success) {
                this.updateTrendsChart(result.data.trends);
            }
        } catch (error) {
            console.error('Failed to load issue trends:', error);
        }
    }

    initTrendsChart() {
        const ctx = document.getElementById('trendsChart');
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

    updateTrendsChart(trends) {
        if (!this.trendsChart || !trends) return;

        // Reverse to show chronological order
        const reversedTrends = [...trends].reverse();

        const labels = reversedTrends.map(trend => trend.version);
        const totalIssues = reversedTrends.map(trend => trend.total_issues || 0);
        const criticalIssues = reversedTrends.map(trend => trend.critical || 0);
        const highIssues = reversedTrends.map(trend => trend.high || 0);

        this.trendsChart.data.labels = labels;
        this.trendsChart.data.datasets[0].data = totalIssues;
        this.trendsChart.data.datasets[1].data = criticalIssues;
        this.trendsChart.data.datasets[2].data = highIssues;

        this.trendsChart.update();
    }

    async refreshData() {
        if (this.selectedProject) {
            await this.onProjectChange(this.selectedProject);
            CommonUtils.showNotification('Data refreshed', 'success');
        } else {
            await this.loadProjects();
        }
    }

    showLoading() {
        document.getElementById('loading-state').classList.remove('hidden');
        document.getElementById('no-project-state').classList.add('hidden');
        document.getElementById('main-content').classList.add('hidden');
    }

    hideLoading() {
        document.getElementById('loading-state').classList.add('hidden');
    }

    showNoProjectState() {
        document.getElementById('no-project-state').classList.remove('hidden');
        document.getElementById('main-content').classList.add('hidden');
    }

    showMainContent() {
        document.getElementById('main-content').classList.remove('hidden');
        document.getElementById('no-project-state').classList.add('hidden');
    }
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.versionComparison = new VersionComparison();
});