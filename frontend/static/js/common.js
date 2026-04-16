// Common JavaScript functions for SecureCode Guardian

// Debug logging for navigation issues
console.log('SecureCode Guardian - Common.js loaded');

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

    // Enhanced Toast Notification System
    static showToast(message, type = 'info', duration = 4000, title = null) {
        const container = document.getElementById('toast-container') || this.createToastContainer();
        
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        
        const icons = {
            'success': 'fas fa-check',
            'error': 'fas fa-exclamation-circle',
            'warning': 'fas fa-exclamation-triangle',
            'info': 'fas fa-info-circle'
        };
        
        const titles = {
            'success': title || 'Success',
            'error': title || 'Error',
            'warning': title || 'Warning',
            'info': title || 'Information'
        };
        
        toast.innerHTML = `
            <div class="toast-icon">
                <i class="${icons[type] || icons.info}"></i>
            </div>
            <div class="toast-content">
                <div class="toast-title">${titles[type]}</div>
                <div class="toast-message">${message}</div>
            </div>
            <button class="toast-close" onclick="this.parentElement.remove()">
                <i class="fas fa-times"></i>
            </button>
        `;

        container.appendChild(toast);

        // Trigger animation
        setTimeout(() => toast.classList.add('show'), 10);

        // Auto remove after duration
        if (duration > 0) {
            setTimeout(() => {
                toast.classList.add('hide');
                setTimeout(() => {
                    if (toast.parentNode) {
                        toast.remove();
                    }
                }, 300);
            }, duration);
        }

        return toast;
    }

    static createToastContainer() {
        const container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container';
        document.body.appendChild(container);
        return container;
    }

    // Legacy notification method for backward compatibility
    static showNotification(message, type = 'info', duration = 3000) {
        return this.showToast(message, type, duration);
    }

    // Unified API call method with better error handling
    static async apiCall(url, method = 'GET', data = null) {
        try {
            const options = {
                method: method,
                headers: {
                    'Content-Type': 'application/json'
                }
            };

            if (data && (method === 'POST' || method === 'PUT')) {
                options.body = JSON.stringify(data);
            }

            const response = await fetch(url, options);
            const result = await response.json();
            
            if (!response.ok) {
                throw new Error(result.error || `HTTP ${response.status}`);
            }

            return result;
        } catch (error) {
            console.error('API call failed:', error);
            throw error;
        }
    }

    // Loading Overlay System
    static showLoader(text = 'Processing...', subtext = 'Please wait while we complete your request') {
        const overlay = document.getElementById('loading-overlay');
        const textElement = document.getElementById('loading-text');
        const subtextElement = document.getElementById('loading-subtext');
        
        if (overlay) {
            if (textElement) textElement.textContent = text;
            if (subtextElement) subtextElement.textContent = subtext;
            overlay.classList.add('active');
        }
    }

    static hideLoader() {
        const overlay = document.getElementById('loading-overlay');
        if (overlay) {
            overlay.classList.remove('active');
        }
    }

    // Button Loading State
    static setButtonLoading(button, loading = true, originalText = null) {
        if (loading) {
            if (!button.dataset.originalText) {
                button.dataset.originalText = button.innerHTML;
            }
            button.classList.add('btn-loading');
            button.disabled = true;
            if (originalText) {
                button.innerHTML = originalText;
            }
        } else {
            button.classList.remove('btn-loading');
            button.disabled = false;
            if (button.dataset.originalText) {
                button.innerHTML = button.dataset.originalText;
                delete button.dataset.originalText;
            }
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

// Premium Theme Management System
class ThemeManager {
    constructor() {
        this.currentTheme = localStorage.getItem('theme') || 'light';
        this.isTransitioning = false;
        this.init();
    }

    init() {
        this.applyTheme(this.currentTheme);
        this.updateThemeIcon();
        this.setupThemeTransitions();
    }

    setupThemeTransitions() {
        // Add transition classes to body for smooth theme switching
        document.body.style.transition = 'background-color 300ms ease-in-out, color 300ms ease-in-out';
        
        // Setup CSS custom property transitions
        const style = document.createElement('style');
        style.textContent = `
            * {
                transition: background-color 300ms ease-in-out, 
                           color 300ms ease-in-out, 
                           border-color 300ms ease-in-out,
                           box-shadow 300ms ease-in-out !important;
            }
        `;
        document.head.appendChild(style);
    }

    async toggle() {
        if (this.isTransitioning) return;
        
        this.isTransitioning = true;
        const newTheme = this.currentTheme === 'light' ? 'dark' : 'light';
        
        // Start transition animation
        await this.animateThemeTransition(newTheme);
        
        this.currentTheme = newTheme;
        this.applyTheme(this.currentTheme);
        this.updateThemeIcon();
        localStorage.setItem('theme', this.currentTheme);
        
        // Show premium toast notification
        CommonUtils.showToast(
            `Switched to ${this.currentTheme} mode`,
            'info',
            2000,
            'Theme Changed'
        );
        
        this.isTransitioning = false;
    }

    async animateThemeTransition(newTheme) {
        return new Promise((resolve) => {
            // Add transition class
            document.body.classList.add('theme-transitioning');
            
            // Animate cards and components
            const cards = document.querySelectorAll('.premium-card, .severity-card, .issue-list');
            cards.forEach((card, index) => {
                setTimeout(() => {
                    card.style.transform = 'scale(0.98)';
                    setTimeout(() => {
                        card.style.transform = 'scale(1)';
                    }, 150);
                }, index * 50);
            });
            
            // Animate theme toggle
            const toggle = document.querySelector('.theme-toggle');
            if (toggle) {
                toggle.style.transform = 'scale(1.1)';
                setTimeout(() => {
                    toggle.style.transform = 'scale(1)';
                }, 200);
            }
            
            setTimeout(() => {
                document.body.classList.remove('theme-transitioning');
                resolve();
            }, 300);
        });
    }

    applyTheme(theme) {
        const body = document.body;
        const toggle = document.querySelector('.theme-toggle');
        
        if (theme === 'dark') {
            body.classList.add('dark-mode');
            if (toggle) toggle.classList.add('dark-mode');
        } else {
            body.classList.remove('dark-mode');
            if (toggle) toggle.classList.remove('dark-mode');
        }
        
        // Update meta theme-color for mobile browsers
        let metaThemeColor = document.querySelector('meta[name="theme-color"]');
        if (!metaThemeColor) {
            metaThemeColor = document.createElement('meta');
            metaThemeColor.name = 'theme-color';
            document.head.appendChild(metaThemeColor);
        }
        
        const bgColor = theme === 'dark' ? 'hsl(220, 30%, 10%)' : 'hsl(220, 30%, 98%)';
        metaThemeColor.content = bgColor;
    }

    updateThemeIcon() {
        const icon = document.getElementById('theme-icon');
        if (icon) {
            // Animate icon change
            icon.style.transform = 'scale(0)';
            setTimeout(() => {
                icon.className = this.currentTheme === 'light' ? 'fas fa-moon' : 'fas fa-sun';
                icon.style.transform = 'scale(1)';
            }, 150);
        }
    }

    getCurrentTheme() {
        return this.currentTheme;
    }

    // Method to calculate dynamic colors based on risk level
    static calculateRiskColor(riskScore) {
        const hueBase = 220;
        const hueError = 0;
        const hueWarning = 38;
        const hueSuccess = 142;
        
        let hue, saturation, lightness;
        
        if (riskScore >= 80) {
            // Safe - green spectrum
            hue = hueSuccess + 20;
            saturation = 65;
            lightness = 45;
        } else if (riskScore >= 50) {
            // Medium - yellow/orange spectrum
            hue = hueWarning + 20;
            saturation = 65;
            lightness = 55;
        } else if (riskScore >= 30) {
            // High - orange spectrum
            hue = hueWarning - 10;
            saturation = 70;
            lightness = 50;
        } else {
            // Critical - red spectrum
            hue = hueError + 10;
            saturation = 75;
            lightness = 55;
        }
        
        return `hsl(${hue}, ${saturation}%, ${lightness}%)`;
    }

    // Method to calculate severity colors dynamically
    static calculateSeverityColor(severity, isDark = false) {
        const severityMap = {
            'critical': { hue: 0, saturation: 75, lightness: isDark ? 60 : 55 },
            'high': { hue: 28, saturation: 70, lightness: isDark ? 55 : 50 },
            'medium': { hue: 58, saturation: 65, lightness: isDark ? 60 : 55 },
            'low': { hue: 152, saturation: 60, lightness: isDark ? 55 : 50 },
            'safe': { hue: 162, saturation: 65, lightness: isDark ? 50 : 45 }
        };
        
        const config = severityMap[severity.toLowerCase()] || severityMap['medium'];
        return `hsl(${config.hue}, ${config.saturation}%, ${config.lightness}%)`;
    }
}

// Enhanced Search and Filter System
class SearchFilterManager {
    constructor(containerId, options = {}) {
        this.container = document.getElementById(containerId);
        this.options = {
            placeholder: 'Search...',
            filters: [],
            onSearch: null,
            onFilter: null,
            debounceDelay: 300,
            ...options
        };
        
        this.searchTerm = '';
        this.activeFilters = new Set();
        this.init();
    }

    init() {
        if (!this.container) return;
        
        this.render();
        this.setupEventListeners();
    }

    render() {
        this.container.innerHTML = `
            <div class="flex flex-col sm:flex-row gap-4 mb-4">
                <div class="search-container flex-1">
                    <i class="search-icon fas fa-search"></i>
                    <input 
                        type="text" 
                        class="search-input" 
                        placeholder="${this.options.placeholder}"
                        id="search-input-${this.container.id}"
                    >
                </div>
                ${this.options.filters.length > 0 ? `
                    <div class="flex flex-wrap gap-2">
                        ${this.options.filters.map(filter => `
                            <button 
                                class="filter-btn px-3 py-2 text-sm border rounded-md transition-colors"
                                data-filter="${filter.value}"
                                style="border-color: var(--border-color); color: var(--text-secondary);"
                            >
                                <i class="${filter.icon || 'fas fa-filter'} mr-1"></i>
                                ${filter.label}
                            </button>
                        `).join('')}
                    </div>
                ` : ''}
            </div>
            ${this.activeFilters.size > 0 ? `
                <div class="flex flex-wrap gap-2 mb-4">
                    ${Array.from(this.activeFilters).map(filter => `
                        <div class="filter-chip">
                            <span>${filter}</span>
                            <button class="filter-chip-remove" data-remove="${filter}">
                                <i class="fas fa-times"></i>
                            </button>
                        </div>
                    `).join('')}
                </div>
            ` : ''}
        `;
    }

    setupEventListeners() {
        const searchInput = document.getElementById(`search-input-${this.container.id}`);
        if (searchInput) {
            searchInput.addEventListener('input', CommonUtils.debounce((e) => {
                this.searchTerm = e.target.value;
                this.triggerSearch();
            }, this.options.debounceDelay));
        }

        // Filter buttons
        this.container.addEventListener('click', (e) => {
            if (e.target.closest('.filter-btn')) {
                const filterValue = e.target.closest('.filter-btn').dataset.filter;
                this.toggleFilter(filterValue);
            }
            
            if (e.target.closest('.filter-chip-remove')) {
                const filterValue = e.target.closest('.filter-chip-remove').dataset.remove;
                this.removeFilter(filterValue);
            }
        });
    }

    toggleFilter(filterValue) {
        if (this.activeFilters.has(filterValue)) {
            this.activeFilters.delete(filterValue);
        } else {
            this.activeFilters.add(filterValue);
        }
        
        this.render();
        this.setupEventListeners();
        this.triggerFilter();
    }

    removeFilter(filterValue) {
        this.activeFilters.delete(filterValue);
        this.render();
        this.setupEventListeners();
        this.triggerFilter();
    }

    triggerSearch() {
        if (this.options.onSearch) {
            this.options.onSearch(this.searchTerm, Array.from(this.activeFilters));
        }
    }

    triggerFilter() {
        if (this.options.onFilter) {
            this.options.onFilter(Array.from(this.activeFilters), this.searchTerm);
        }
    }

    getSearchTerm() {
        return this.searchTerm;
    }

    getActiveFilters() {
        return Array.from(this.activeFilters);
    }

    clearAll() {
        this.searchTerm = '';
        this.activeFilters.clear();
        this.render();
        this.setupEventListeners();
        this.triggerSearch();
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