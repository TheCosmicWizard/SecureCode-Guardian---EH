// Common JavaScript functions for SecureCode Guardian

class CommonUtils {
    static escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    static formatDate(date) {
        return date.toLocaleDateString() + ' ' + date.toLocaleTimeString();
    }

    static formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    static getSeverityColor(severity) {
        const colors = {
            'Critical': '#dc2626',
            'High': '#ea580c',
            'Medium': '#d97706',
            'Low': '#65a30d'
        };
        return colors[severity] || '#6b7280';
    }

    static getSeverityBorderClass(severity) {
        const classes = {
            'Critical': 'border-red-500',
            'High': 'border-orange-500',
            'Medium': 'border-yellow-500',
            'Low': 'border-green-500'
        };
        return classes[severity] || 'border-gray-500';
    }

    static getSeverityTextClass(severity) {
        const classes = {
            'Critical': 'text-red-600',
            'High': 'text-orange-600',
            'Medium': 'text-yellow-600',
            'Low': 'text-green-600'
        };
        return classes[severity] || 'text-gray-600';
    }

    static getSeverityBgClass(severity) {
        const classes = {
            'Critical': 'bg-red-100 text-red-800',
            'High': 'bg-orange-100 text-orange-800',
            'Medium': 'bg-yellow-100 text-yellow-800',
            'Low': 'bg-green-100 text-green-800'
        };
        return classes[severity] || 'bg-gray-100 text-gray-800';
    }

    static getRiskScoreClass(level) {
        const classes = {
            'Critical': 'bg-red-100 text-red-800',
            'High': 'bg-orange-100 text-orange-800',
            'Medium': 'bg-yellow-100 text-yellow-800',
            'Low': 'bg-green-100 text-green-800'
        };
        return classes[level] || 'bg-gray-100 text-gray-800';
    }

    static showNotification(message, type = 'info', duration = 3000) {
        // Remove existing notifications
        const existing = document.querySelectorAll('.notification');
        existing.forEach(n => n.remove());

        // Create notification element
        const notification = document.createElement('div');
        notification.className = `notification ${type} fixed top-4 right-4 p-4 rounded-md shadow-lg z-50 min-w-80`;
        
        const bgColors = {
            'success': 'bg-green-500 text-white',
            'error': 'bg-red-500 text-white',
            'warning': 'bg-yellow-500 text-white',
            'info': 'bg-blue-500 text-white'
        };
        
        notification.className += ` ${bgColors[type] || bgColors.info}`;
        
        // Add icon
        const icons = {
            'success': 'fas fa-check-circle',
            'error': 'fas fa-exclamation-circle',
            'warning': 'fas fa-exclamation-triangle',
            'info': 'fas fa-info-circle'
        };
        
        notification.innerHTML = `
            <div class="flex items-center">
                <i class="${icons[type] || icons.info} mr-2"></i>
                <span>${message}</span>
                <button onclick="this.parentElement.parentElement.remove()" class="ml-4 text-white hover:text-gray-200">
                    <i class="fas fa-times"></i>
                </button>
            </div>
        `;

        document.body.appendChild(notification);

        // Auto remove after duration
        if (duration > 0) {
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.remove();
                }
            }, duration);
        }
    }

    static async apiCall(url, options = {}) {
        try {
            const response = await fetch(url, {
                headers: {
                    'Content-Type': 'application/json',
                    ...options.headers
                },
                ...options
            });

            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.error || `HTTP ${response.status}`);
            }

            return data;
        } catch (error) {
            console.error('API call failed:', error);
            throw error;
        }
    }

    static debounce(func, wait) {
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

    static throttle(func, limit) {
        let inThrottle;
        return function() {
            const args = arguments;
            const context = this;
            if (!inThrottle) {
                func.apply(context, args);
                inThrottle = true;
                setTimeout(() => inThrottle = false, limit);
            }
        }
    }
}

// Filter Management Class
class FilterManager {
    constructor() {
        this.filters = {
            severity: [],
            type: [],
            file: '',
            description: ''
        };
        this.callbacks = [];
    }

    setFilter(key, value) {
        if (Array.isArray(this.filters[key])) {
            if (this.filters[key].includes(value)) {
                this.filters[key] = this.filters[key].filter(v => v !== value);
            } else {
                this.filters[key].push(value);
            }
        } else {
            this.filters[key] = value;
        }
        this.notifyCallbacks();
    }

    clearFilter(key) {
        if (Array.isArray(this.filters[key])) {
            this.filters[key] = [];
        } else {
            this.filters[key] = '';
        }
        this.notifyCallbacks();
    }

    clearAllFilters() {
        this.filters = {
            severity: [],
            type: [],
            file: '',
            description: ''
        };
        this.notifyCallbacks();
    }

    getFilters() {
        return { ...this.filters };
    }

    hasActiveFilters() {
        return this.filters.severity.length > 0 ||
               this.filters.type.length > 0 ||
               this.filters.file !== '' ||
               this.filters.description !== '';
    }

    onFilterChange(callback) {
        this.callbacks.push(callback);
    }

    notifyCallbacks() {
        this.callbacks.forEach(callback => callback(this.getFilters()));
    }
}

// Results Display Class
class ResultsDisplay {
    constructor(containerId) {
        this.container = document.getElementById(containerId);
        this.originalFindings = [];
        this.filteredFindings = [];
        this.filterManager = new FilterManager();
        
        this.filterManager.onFilterChange((filters) => {
            this.applyFilters(filters);
        });
    }

    setFindings(findings) {
        this.originalFindings = findings;
        this.filteredFindings = [...findings];
        this.render();
    }

    applyFilters(filters) {
        this.filteredFindings = this.originalFindings.filter(finding => {
            // Severity filter
            if (filters.severity.length > 0 && !filters.severity.includes(finding.severity)) {
                return false;
            }
            
            // Type filter
            if (filters.type.length > 0 && !filters.type.includes(finding.type)) {
                return false;
            }
            
            // File filter
            if (filters.file && !finding.file.toLowerCase().includes(filters.file.toLowerCase())) {
                return false;
            }
            
            // Description filter
            if (filters.description && !finding.description.toLowerCase().includes(filters.description.toLowerCase())) {
                return false;
            }
            
            return true;
        });
        
        this.render();
    }

    render() {
        if (!this.container) return;

        if (this.filteredFindings.length === 0) {
            this.renderEmptyState();
            return;
        }

        // Group findings by severity
        const groupedFindings = this.groupBySeverity(this.filteredFindings);
        
        let html = '';
        
        // Render filter summary
        if (this.filterManager.hasActiveFilters()) {
            html += this.renderFilterSummary();
        }
        
        // Render findings by severity
        ['Critical', 'High', 'Medium', 'Low'].forEach(severity => {
            if (groupedFindings[severity] && groupedFindings[severity].length > 0) {
                html += this.renderSeverityGroup(severity, groupedFindings[severity]);
            }
        });

        this.container.innerHTML = html;
    }

    renderFilterSummary() {
        const activeFilters = this.filterManager.getFilters();
        const total = this.originalFindings.length;
        const filtered = this.filteredFindings.length;
        
        return `
            <div class="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4">
                <div class="flex items-center justify-between">
                    <div class="flex items-center">
                        <i class="fas fa-filter text-blue-600 mr-2"></i>
                        <span class="text-blue-800">Showing ${filtered} of ${total} findings</span>
                    </div>
                    <button onclick="resultsDisplay.filterManager.clearAllFilters()" class="text-blue-600 hover:text-blue-800 text-sm">
                        Clear all filters
                    </button>
                </div>
            </div>
        `;
    }

    renderEmptyState() {
        const hasFilters = this.filterManager.hasActiveFilters();
        
        this.container.innerHTML = `
            <div class="text-center py-12">
                <div class="mx-auto h-16 w-16 text-gray-400 mb-4">
                    <i class="fas fa-${hasFilters ? 'filter' : 'shield-alt'} text-4xl"></i>
                </div>
                <h4 class="text-lg font-medium text-gray-900 mb-2">
                    ${hasFilters ? 'No findings match your filters' : 'No security issues found!'}
                </h4>
                <p class="text-gray-500">
                    ${hasFilters ? 'Try adjusting your filter criteria' : 'Your code looks secure! 🎉'}
                </p>
                ${hasFilters ? `
                    <button onclick="resultsDisplay.filterManager.clearAllFilters()" class="mt-4 bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md text-sm">
                        Clear Filters
                    </button>
                ` : ''}
            </div>
        `;
    }

    groupBySeverity(findings) {
        const groups = {};
        findings.forEach(finding => {
            const severity = finding.severity || 'Low';
            if (!groups[severity]) {
                groups[severity] = [];
            }
            groups[severity].push(finding);
        });
        return groups;
    }

    renderSeverityGroup(severity, findings) {
        const color = CommonUtils.getSeverityColor(severity);
        
        return `
            <div class="mb-6">
                <h3 class="text-lg font-medium mb-3" style="color: ${color}">
                    <i class="fas fa-exclamation-triangle mr-2"></i>
                    ${severity} Severity (${findings.length})
                </h3>
                <div class="space-y-3">
                    ${findings.map(finding => this.renderFinding(finding)).join('')}
                </div>
            </div>
        `;
    }

    renderFinding(finding) {
        const borderClass = CommonUtils.getSeverityBorderClass(finding.severity);
        const textClass = CommonUtils.getSeverityTextClass(finding.severity);
        
        return `
            <div class="border-l-4 ${borderClass} bg-gray-50 p-4 rounded-r-lg">
                <div class="flex items-start justify-between">
                    <div class="flex-1">
                        <h4 class="text-sm font-medium text-gray-900 mb-1">
                            ${CommonUtils.escapeHtml(finding.description)}
                        </h4>
                        <div class="text-xs text-gray-600 mb-2">
                            <span class="inline-flex items-center">
                                <i class="fas fa-file mr-1"></i>
                                ${CommonUtils.escapeHtml(finding.file)}
                            </span>
                            ${finding.line ? `
                                <span class="ml-3 inline-flex items-center">
                                    <i class="fas fa-map-marker-alt mr-1"></i>
                                    Line ${finding.line}
                                </span>
                            ` : ''}
                            <span class="ml-3 inline-flex items-center">
                                <i class="fas fa-tag mr-1"></i>
                                ${CommonUtils.escapeHtml(finding.type || 'unknown')}
                            </span>
                        </div>
                        ${finding.line_content ? `
                            <div class="bg-gray-100 border rounded p-2 mt-2">
                                <code class="text-xs text-gray-800">${CommonUtils.escapeHtml(finding.line_content)}</code>
                            </div>
                        ` : ''}
                        ${finding.details ? `
                            <p class="text-xs text-gray-600 mt-2">${CommonUtils.escapeHtml(finding.details)}</p>
                        ` : ''}
                    </div>
                    <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${CommonUtils.getSeverityBgClass(finding.severity)}">
                        ${finding.severity}
                    </span>
                </div>
            </div>
        `;
    }
}

// Global functions for modal management
function showNewProjectModal() {
    document.getElementById('new-project-modal').classList.remove('hidden');
    document.getElementById('project-name').focus();
}

function hideNewProjectModal() {
    document.getElementById('new-project-modal').classList.add('hidden');
    document.getElementById('new-project-form').reset();
}

// Global project creation
async function createProject() {
    const name = document.getElementById('project-name').value;
    const description = document.getElementById('project-description').value;

    try {
        const data = await CommonUtils.apiCall('/api/projects', {
            method: 'POST',
            body: JSON.stringify({ name, description })
        });

        if (data.success) {
            hideNewProjectModal();
            CommonUtils.showNotification('Project created successfully!', 'success');
            
            // Refresh projects if we're on the projects page
            if (typeof refreshProjects === 'function') {
                refreshProjects();
            }
            
            // Refresh dashboard if we're on the dashboard
            if (typeof loadDashboardStats === 'function') {
                loadDashboardStats();
            }
        }
    } catch (error) {
        CommonUtils.showNotification(error.message || 'Failed to create project', 'error');
    }
}

// Setup new project form
document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('new-project-form');
    if (form) {
        form.addEventListener('submit', (e) => {
            e.preventDefault();
            createProject();
        });
    }
});

// Export for use in other modules
window.CommonUtils = CommonUtils;
window.FilterManager = FilterManager;
window.ResultsDisplay = ResultsDisplay;