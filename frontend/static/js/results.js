// Complete Results page JavaScript with animations and validation
class ResultsManager {
    constructor() {
        this.versionId = null;
        this.allResults = [];
        this.filteredResults = [];
        this.currentFilters = {};
        this.init();
    }

    async init() {
        console.log('ResultsManager initializing...');
        
        // Get version ID from URL - support both version_id and scan_id parameters
        const urlParams = new URLSearchParams(window.location.search);
        this.versionId = urlParams.get('version_id');
        const scanId = urlParams.get('scan_id');
        
        console.log('Version ID from URL:', this.versionId);
        console.log('Scan ID from URL:', scanId);
        
        // If we have scan_id but no version_id, try to get version_id from scan_id
        if (!this.versionId && scanId) {
            console.log('No version_id found, attempting to resolve from scan_id...');
            try {
                const response = await fetch(`/api/scan/${scanId}/version`);
                if (response.ok) {
                    const data = await response.json();
                    if (data.success && data.data.version_id) {
                        this.versionId = data.data.version_id;
                        console.log('Resolved version_id from scan_id:', this.versionId);
                        
                        // Update URL to use version_id for consistency
                        const newUrl = new URL(window.location);
                        newUrl.searchParams.delete('scan_id');
                        newUrl.searchParams.set('version_id', this.versionId);
                        window.history.replaceState({}, '', newUrl);
                    }
                }
            } catch (error) {
                console.error('Error resolving version_id from scan_id:', error);
            }
        }
        
        if (!this.versionId) {
            console.error('No version ID provided in URL');
            this.showError('No version ID provided');
            return;
        }

        // Initialize modern search/filter component
        try {
            this.initializeSearchFilter();
            console.log('Search filter initialized');
        } catch (error) {
            console.error('Error initializing search filter:', error);
        }

        await this.loadResults();
        this.setupEventListeners();
        
        console.log('ResultsManager initialization complete');
    }

    initializeSearchFilter() {
        // Initialize enhanced search and filter component
        this.searchFilterManager = new SearchFilterManager('results-search-filter', {
            placeholder: 'Search security issues...',
            filters: [
                { label: 'Critical', value: 'Critical', icon: 'fas fa-exclamation-triangle' },
                { label: 'High', value: 'High', icon: 'fas fa-exclamation' },
                { label: 'Medium', value: 'Medium', icon: 'fas fa-info-circle' },
                { label: 'Low', value: 'Low', icon: 'fas fa-check-circle' },
                { label: 'Secrets', value: 'secret', icon: 'fas fa-key' },
                { label: 'Patterns', value: 'pattern', icon: 'fas fa-search' },
                { label: 'Dependencies', value: 'dependency', icon: 'fas fa-cube' }
            ],
            onSearch: (searchTerm, filters) => {
                this.applyModernFilters(searchTerm, filters);
            },
            onFilter: (filters, searchTerm) => {
                this.applyModernFilters(searchTerm, filters);
            }
        });
    }

    applyModernFilters(searchTerm, filters) {
        this.filteredResults = this.allResults.filter(result => {
            // Search term filter
            if (searchTerm && !result.description.toLowerCase().includes(searchTerm.toLowerCase()) &&
                !result.file.toLowerCase().includes(searchTerm.toLowerCase())) {
                return false;
            }
            
            // Active filters
            if (filters.length > 0) {
                const matchesSeverity = filters.includes(result.severity);
                const matchesType = filters.includes(result.type);
                
                if (!matchesSeverity && !matchesType) {
                    return false;
                }
            }
            
            return true;
        });
        
        this.renderResults();
        
        // Show filter notification
        if (searchTerm || filters.length > 0) {
            CommonUtils.showToast(
                `Showing ${this.filteredResults.length} of ${this.allResults.length} results`,
                'info',
                2000,
                'Filters Applied'
            );
        }
    }

    setupEventListeners() {
        // Filter inputs with debouncing
        const filterInputs = ['severity-filter', 'type-filter', 'file-filter', 'search-filter'];
        filterInputs.forEach(id => {
            const element = document.getElementById(id);
            if (element) {
                element.addEventListener('input', this.debounce(() => {
                    this.applyFiltersAuto();
                }, 300));
            }
        });

        // Enter key for search
        document.getElementById('search-filter')?.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.applyFilters();
            }
        });
    }

    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }

    async loadResults() {
        try {
            console.log('Loading results for version ID:', this.versionId);
            this.showLoading();
            
            const apiUrl = `/api/scan/api/versions/${this.versionId}/results`;
            console.log('Calling API:', apiUrl);
            
            const data = await CommonUtils.apiCall(apiUrl);
            console.log('API response:', data);
            
            if (data.success) {
                this.allResults = data.data.results || [];
                this.filteredResults = [...this.allResults];
                
                console.log('Loaded results:', this.allResults.length, 'items');
                
                this.displayVersionInfo(data.data.version_info);
                this.displayStatistics(data.data.statistics);
                this.renderResults();
                this.showMainContent();
            } else {
                console.error('API returned error:', data.error);
                this.showError(data.error || 'Failed to load results');
            }
        } catch (error) {
            console.error('Error loading results:', error);
            this.showError('Failed to load scan results: ' + error.message);
        }
    }

    displayVersionInfo(versionInfo) {
        if (!versionInfo) return;
        
        document.getElementById('project-title').textContent = 
            `${versionInfo.project_name} - Scan Results`;
        document.getElementById('version-info').textContent = 
            `Version ${versionInfo.version} • Scanned on ${CommonUtils.formatDate(new Date(versionInfo.created_at))}`;
        
        // Update risk score with animation
        const riskScore = versionInfo.risk_score || 0;
        const riskBadge = document.getElementById('risk-score-badge');
        const riskScoreElement = document.getElementById('risk-score');
        
        // Animate risk score counting up
        this.animateNumber(riskScoreElement, 0, riskScore, 1000);
        
        // Set risk score color
        riskBadge.className = `px-3 py-1 rounded-full text-sm font-medium ${CommonUtils.getRiskScoreClass(this.getRiskLevel(riskScore))}`;
    }

    displayStatistics(statistics) {
        if (!statistics) return;
        
        const stats = statistics.severity_stats || {};
        const totalIssues = statistics.total_issues || 0;
        
        // Animate statistics with staggered delays and progress bars
        this.animateNumber(document.getElementById('total-issues'), 0, totalIssues, 800);
        this.animateProgressBar('total-issues-progress', totalIssues, Math.max(totalIssues, 10), 1000);
        
        setTimeout(() => {
            const criticalCount = stats.Critical || 0;
            this.animateNumber(document.getElementById('critical-count'), 0, criticalCount, 600);
            this.animateProgressBar('critical-progress', criticalCount, Math.max(totalIssues, 1), 800);
        }, 200);
        
        setTimeout(() => {
            const highCount = stats.High || 0;
            this.animateNumber(document.getElementById('high-count'), 0, highCount, 600);
            this.animateProgressBar('high-progress', highCount, Math.max(totalIssues, 1), 800);
        }, 400);
        
        // Calculate files affected with enhanced animation
        const filesAffected = Object.keys(statistics.file_stats || {}).length;
        setTimeout(() => {
            this.animateNumber(document.getElementById('files-affected'), 0, filesAffected, 600);
            this.animateProgressBar('files-progress', filesAffected, Math.max(filesAffected, 5), 800);
        }, 600);
        
        // Add floating animation to statistics cards
        this.addFloatingAnimation();
    }

    animateProgressBar(elementId, value, maxValue, duration) {
        const element = document.getElementById(elementId);
        if (!element) return;
        
        const percentage = Math.min(100, (value / maxValue) * 100);
        
        setTimeout(() => {
            element.style.width = `${percentage}%`;
        }, 100);
    }

    addFloatingAnimation() {
        const cards = document.querySelectorAll('.fade-in');
        cards.forEach((card, index) => {
            setTimeout(() => {
                card.classList.add('floating');
            }, index * 200);
        });
    }

    animateNumber(element, start, end, duration) {
        if (!element) return;
        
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

    getRiskLevel(score) {
        if (score >= 80) return 'Critical';
        if (score >= 60) return 'High';
        if (score >= 30) return 'Medium';
        return 'Low';
    }

    renderResults() {
        const tableBody = document.getElementById('results-table-body');
        const emptyResults = document.getElementById('empty-results');
        const resultsCount = document.getElementById('results-count');
        
        if (!tableBody) return;
        
        // Update results count
        resultsCount.textContent = `${this.filteredResults.length} issue${this.filteredResults.length !== 1 ? 's' : ''}`;
        
        if (this.filteredResults.length === 0) {
            tableBody.innerHTML = '';
            emptyResults.classList.remove('hidden');
            return;
        }
        
        emptyResults.classList.add('hidden');
        
        // Render results with animations
        tableBody.innerHTML = this.filteredResults.map((result, index) => {
            return `
                <tr class="hover:bg-gray-50 fade-in" style="animation-delay: ${index * 50}ms">
                    <td class="px-6 py-4 whitespace-nowrap">
                        <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${CommonUtils.getSeverityBgClass(result.severity)}">
                            ${result.severity}
                        </span>
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        <span class="inline-flex items-center px-2 py-1 rounded text-xs font-medium bg-gray-100 text-gray-800">
                            ${CommonUtils.escapeHtml(result.type)}
                        </span>
                    </td>
                    <td class="px-6 py-4 text-sm text-gray-900">
                        <div class="flex items-center">
                            <i class="fas fa-file-code text-gray-400 mr-2"></i>
                            <span class="truncate max-w-xs" title="${CommonUtils.escapeHtml(result.file)}">
                                ${CommonUtils.escapeHtml(result.file)}
                            </span>
                        </div>
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        ${result.line || '-'}
                    </td>
                    <td class="px-6 py-4 text-sm text-gray-900">
                        <div class="max-w-xs truncate" title="${CommonUtils.escapeHtml(result.description)}">
                            ${CommonUtils.escapeHtml(result.description)}
                        </div>
                    </td>
                    <td class="px-6 py-4 whitespace-nowrap text-sm font-medium">
                        <button onclick="showIssueDetails(${result.id})" 
                                class="text-indigo-600 hover:text-indigo-900 transition-colors">
                            <i class="fas fa-eye mr-1"></i>Details
                        </button>
                    </td>
                </tr>
            `;
        }).join('');
    }

    applyFilters() {
        const severity = document.getElementById('severity-filter')?.value;
        const type = document.getElementById('type-filter')?.value;
        const file = document.getElementById('file-filter')?.value;
        const search = document.getElementById('search-filter')?.value;
        
        this.currentFilters = { severity, type, file, search };
        
        this.filteredResults = this.allResults.filter(result => {
            if (severity && result.severity !== severity) return false;
            if (type && result.type !== type) return false;
            if (file && !result.file.toLowerCase().includes(file.toLowerCase())) return false;
            if (search && !result.description.toLowerCase().includes(search.toLowerCase())) return false;
            return true;
        });
        
        this.renderResults();
        
        // Show filter applied notification
        if (Object.values(this.currentFilters).some(v => v)) {
            CommonUtils.showNotification(`Filters applied. Showing ${this.filteredResults.length} of ${this.allResults.length} results.`, 'info', 2000);
        }
    }

    applyFiltersAuto() {
        this.applyFilters();
    }

    clearFilters() {
        document.getElementById('severity-filter').value = '';
        document.getElementById('type-filter').value = '';
        document.getElementById('file-filter').value = '';
        document.getElementById('search-filter').value = '';
        
        this.currentFilters = {};
        this.filteredResults = [...this.allResults];
        this.renderResults();
        
        CommonUtils.showNotification('Filters cleared', 'success', 1500);
    }

    showLoading() {
        document.getElementById('loading-state').classList.remove('hidden');
        document.getElementById('error-state').classList.add('hidden');
        document.getElementById('main-content').classList.add('hidden');
    }

    showError(message) {
        document.getElementById('error-message').textContent = message;
        document.getElementById('loading-state').classList.add('hidden');
        document.getElementById('error-state').classList.remove('hidden');
        document.getElementById('main-content').classList.add('hidden');
    }

    showMainContent() {
        document.getElementById('loading-state').classList.add('hidden');
        document.getElementById('error-state').classList.add('hidden');
        document.getElementById('main-content').classList.remove('hidden');
    }

    async generateReport() {
        const button = document.querySelector('button[onclick="generateReport()"]');
        
        try {
            // Use enhanced loading system
            CommonUtils.setButtonLoading(button, true);
            CommonUtils.showLoader('Generating PDF Report...', 'Creating comprehensive security analysis document');
            
            const response = await fetch(`/api/scan/api/versions/${this.versionId}/report`);
            
            CommonUtils.hideLoader();
            CommonUtils.setButtonLoading(button, false);
            
            if (response.ok) {
                const blob = await response.blob();
                const url = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `security_report_${this.versionId}.pdf`;
                document.body.appendChild(a);
                a.click();
                window.URL.revokeObjectURL(url);
                document.body.removeChild(a);
                
                CommonUtils.showToast('Report downloaded successfully!', 'success', 4000, 'Download Complete');
            } else {
                throw new Error('Failed to generate report');
            }
        } catch (error) {
            console.error('Error generating report:', error);
            CommonUtils.hideLoader();
            CommonUtils.setButtonLoading(button, false);
            CommonUtils.showToast('Failed to generate report: ' + error.message, 'error', 5000, 'Generation Failed');
        }
    }

    exportResults() {
        try {
            const csvContent = this.convertToCSV(this.filteredResults);
            const blob = new Blob([csvContent], { type: 'text/csv' });
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `security_results_${this.versionId}.csv`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            
            CommonUtils.showNotification('Results exported successfully!', 'success');
        } catch (error) {
            console.error('Error exporting results:', error);
            CommonUtils.showNotification('Failed to export results', 'error');
        }
    }

    convertToCSV(results) {
        const headers = ['Severity', 'Type', 'File', 'Line', 'Description', 'Details'];
        const csvRows = [headers.join(',')];
        
        results.forEach(result => {
            const row = [
                result.severity,
                result.type,
                `"${result.file}"`,
                result.line || '',
                `"${result.description.replace(/"/g, '""')}"`,
                `"${(result.details || '').replace(/"/g, '""')}"`
            ];
            csvRows.push(row.join(','));
        });
        
        return csvRows.join('\n');
    }

    showIssueDetails(issueId) {
        const issue = this.allResults.find(r => r.id === issueId);
        if (!issue) return;
        
        const modal = document.getElementById('issue-modal');
        const content = document.getElementById('issue-modal-content');
        
        content.innerHTML = `
            <div class="space-y-4">
                <div class="flex items-center space-x-3">
                    <span class="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${CommonUtils.getSeverityBgClass(issue.severity)}">
                        ${issue.severity}
                    </span>
                    <span class="inline-flex items-center px-2 py-1 rounded text-xs font-medium bg-gray-100 text-gray-800">
                        ${CommonUtils.escapeHtml(issue.type)}
                    </span>
                </div>
                
                <div>
                    <h4 class="text-sm font-medium text-gray-900 mb-2">Description</h4>
                    <p class="text-sm text-gray-700">${CommonUtils.escapeHtml(issue.description)}</p>
                </div>
                
                <div class="grid grid-cols-2 gap-4">
                    <div>
                        <h4 class="text-sm font-medium text-gray-900 mb-1">File</h4>
                        <p class="text-sm text-gray-700 font-mono">${CommonUtils.escapeHtml(issue.file)}</p>
                    </div>
                    <div>
                        <h4 class="text-sm font-medium text-gray-900 mb-1">Line</h4>
                        <p class="text-sm text-gray-700">${issue.line || 'N/A'}</p>
                    </div>
                </div>
                
                ${issue.details ? `
                    <div>
                        <h4 class="text-sm font-medium text-gray-900 mb-2">Additional Details</h4>
                        <div class="bg-gray-50 rounded-md p-3">
                            <p class="text-sm text-gray-700">${CommonUtils.escapeHtml(issue.details)}</p>
                        </div>
                    </div>
                ` : ''}
                
                <div class="flex justify-end space-x-3 pt-4 border-t">
                    <button onclick="hideIssueModal()" 
                            class="px-4 py-2 text-sm font-medium text-gray-700 bg-gray-200 rounded-md hover:bg-gray-300">
                        Close
                    </button>
                </div>
            </div>
        `;
        
        modal.classList.remove('hidden');
    }
}

// Global functions
function applyFilters() {
    if (window.resultsManager) {
        window.resultsManager.applyFilters();
    }
}

function clearFilters() {
    if (window.resultsManager) {
        window.resultsManager.clearFilters();
    }
}

function generateReport() {
    if (window.resultsManager) {
        window.resultsManager.generateReport();
    }
}

function viewResultsPage() {
    // Refresh the current results page
    if (window.resultsManager) {
        window.resultsManager.loadResults();
        CommonUtils.showNotification('Results refreshed', 'success', 1500);
    }
}

function exportResults() {
    if (window.resultsManager) {
        window.resultsManager.exportResults();
    }
}

function showIssueDetails(issueId) {
    if (window.resultsManager) {
        window.resultsManager.showIssueDetails(issueId);
    }
}

function hideIssueModal() {
    document.getElementById('issue-modal').classList.add('hidden');
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.resultsManager = new ResultsManager();
});