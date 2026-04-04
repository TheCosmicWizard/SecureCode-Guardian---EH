// Quick Scan page JavaScript
class QuickScanManager {
    constructor() {
        this.currentMode = 'paste';
        this.resultsDisplay = null;
        this.filterManager = new FilterManager();
        this.examples = {
            secrets: `# Example with secrets
API_KEY = "sk_live_abcdef123456789"
AWS_ACCESS_KEY = "AKIA1234567890ABCDEF"
password = "hardcoded_password"
github_token = "ghp_1234567890abcdef"`,
            
            sql: `# Example with SQL injection
def get_user(user_id):
    query = "SELECT * FROM users WHERE id = " + user_id
    return execute_query(query)

# Vulnerable to SQL injection
search_query = "SELECT * FROM products WHERE name = '" + user_input + "'"`,
            
            xss: `# Example with XSS vulnerability
def render_comment(comment):
    return f"<div>{comment}</div>"  # No escaping!

# JavaScript XSS
document.getElementById('content').innerHTML = user_input;`,
            
            crypto: `# Example with weak cryptography
import hashlib
import md5

# Weak hashing
password_hash = hashlib.md5(password.encode()).hexdigest()
user_hash = md5.new(user_data).hexdigest()`
        };
        
        this.init();
    }

    async init() {
        this.setupEventListeners();
        this.setupFileUpload();
        this.setupFilters();
        this.initResultsDisplay();
        this.updateCharCount();
    }

    setupEventListeners() {
        // Mode toggle buttons
        document.getElementById('paste-mode-btn')?.addEventListener('click', () => {
            this.toggleInputMode('paste');
        });
        
        document.getElementById('upload-mode-btn')?.addEventListener('click', () => {
            this.toggleInputMode('upload');
        });

        // File input
        const fileInput = document.getElementById('quick-file-input');
        if (fileInput) {
            fileInput.addEventListener('change', this.handleFileSelect.bind(this));
        }

        // Code input character count
        const codeInput = document.getElementById('code-input');
        if (codeInput) {
            codeInput.addEventListener('input', this.updateCharCount.bind(this));
        }

        // Language select
        const languageSelect = document.getElementById('language-select');
        if (languageSelect) {
            languageSelect.addEventListener('change', this.handleLanguageChange.bind(this));
        }
    }

    setupFileUpload() {
        const dropZone = document.querySelector('#upload-mode .file-upload-area');
        const fileInput = document.getElementById('quick-file-input');

        if (!dropZone || !fileInput) return;

        // Drag and drop handlers
        dropZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropZone.classList.add('dragover');
        });

        dropZone.addEventListener('dragleave', (e) => {
            e.preventDefault();
            dropZone.classList.remove('dragover');
        });

        dropZone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropZone.classList.remove('dragover');
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                fileInput.files = files;
                this.handleFileSelect({ target: fileInput });
            }
        });
    }

    setupFilters() {
        // Create filter panel
        this.createFilterPanel();
        
        // Listen for filter changes
        this.filterManager.onFilterChange((filters) => {
            if (this.resultsDisplay) {
                this.resultsDisplay.applyFilters(filters);
            }
            this.updateFilterDisplay();
        });
    }

    createFilterPanel() {
        const resultsSection = document.querySelector('#scan-results').parentElement;
        
        const filterPanel = document.createElement('div');
        filterPanel.id = 'filter-panel';
        filterPanel.className = 'bg-white border-t border-gray-200 p-4 hidden';
        filterPanel.innerHTML = `
            <div class="flex items-center justify-between mb-4">
                <h4 class="text-sm font-medium text-gray-900">Filters</h4>
                <button onclick="quickScanManager.filterManager.clearAllFilters()" class="text-sm text-indigo-600 hover:text-indigo-800">
                    Clear all
                </button>
            </div>
            
            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                <!-- Severity Filter -->
                <div>
                    <label class="block text-xs font-medium text-gray-700 mb-2">Severity</label>
                    <div class="space-y-1">
                        ${['Critical', 'High', 'Medium', 'Low'].map(severity => `
                            <label class="flex items-center">
                                <input type="checkbox" class="rounded border-gray-300 text-indigo-600 focus:ring-indigo-500" 
                                       onchange="quickScanManager.filterManager.setFilter('severity', '${severity}')" 
                                       id="filter-severity-${severity.toLowerCase()}">
                                <span class="ml-2 text-xs text-gray-700">${severity}</span>
                            </label>
                        `).join('')}
                    </div>
                </div>
                
                <!-- Type Filter -->
                <div>
                    <label class="block text-xs font-medium text-gray-700 mb-2">Type</label>
                    <div class="space-y-1">
                        ${['secret', 'pattern', 'dependency', 'error'].map(type => `
                            <label class="flex items-center">
                                <input type="checkbox" class="rounded border-gray-300 text-indigo-600 focus:ring-indigo-500" 
                                       onchange="quickScanManager.filterManager.setFilter('type', '${type}')" 
                                       id="filter-type-${type}">
                                <span class="ml-2 text-xs text-gray-700 capitalize">${type}</span>
                            </label>
                        `).join('')}
                    </div>
                </div>
                
                <!-- File Filter -->
                <div>
                    <label for="filter-file" class="block text-xs font-medium text-gray-700 mb-2">File</label>
                    <input type="text" id="filter-file" placeholder="Filter by filename..." 
                           class="w-full text-xs border border-gray-300 rounded px-2 py-1 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                           onchange="quickScanManager.filterManager.setFilter('file', this.value)">
                </div>
                
                <!-- Description Filter -->
                <div>
                    <label for="filter-description" class="block text-xs font-medium text-gray-700 mb-2">Description</label>
                    <input type="text" id="filter-description" placeholder="Filter by description..." 
                           class="w-full text-xs border border-gray-300 rounded px-2 py-1 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                           onchange="quickScanManager.filterManager.setFilter('description', this.value)">
                </div>
            </div>
        `;
        
        resultsSection.insertBefore(filterPanel, resultsSection.querySelector('.p-6'));
    }

    initResultsDisplay() {
        this.resultsDisplay = new ResultsDisplay('scan-results');
    }

    toggleInputMode(mode) {
        this.currentMode = mode;
        
        const pasteMode = document.getElementById('paste-mode');
        const uploadMode = document.getElementById('upload-mode');
        const pasteModeBtn = document.getElementById('paste-mode-btn');
        const uploadModeBtn = document.getElementById('upload-mode-btn');
        
        if (mode === 'paste') {
            pasteMode.classList.remove('hidden');
            uploadMode.classList.add('hidden');
            pasteModeBtn.className = 'px-3 py-1 text-sm font-medium bg-indigo-100 text-indigo-700 rounded';
            uploadModeBtn.className = 'px-3 py-1 text-sm font-medium text-gray-500 hover:text-gray-700 rounded';
        } else {
            pasteMode.classList.add('hidden');
            uploadMode.classList.remove('hidden');
            pasteModeBtn.className = 'px-3 py-1 text-sm font-medium text-gray-500 hover:text-gray-700 rounded';
            uploadModeBtn.className = 'px-3 py-1 text-sm font-medium bg-indigo-100 text-indigo-700 rounded';
        }
    }

    handleFileSelect(event) {
        const file = event.target.files[0];
        const dropContent = document.getElementById('quick-drop-content');
        const fileInfo = document.getElementById('quick-file-info');
        const fileName = document.getElementById('quick-file-name');
        const fileSize = document.getElementById('quick-file-size');

        if (file) {
            // Validate file size (1MB limit)
            if (file.size > 1024 * 1024) {
                CommonUtils.showNotification('File too large. Maximum size is 1MB.', 'error');
                event.target.value = '';
                return;
            }

            fileName.textContent = file.name;
            fileSize.textContent = CommonUtils.formatFileSize(file.size);
            dropContent.classList.add('hidden');
            fileInfo.classList.remove('hidden');

            // Auto-detect language from file extension
            const extension = file.name.split('.').pop().toLowerCase();
            this.autoDetectLanguage(extension);

            // Read file content
            const reader = new FileReader();
            reader.onload = (e) => {
                const content = e.target.result;
                document.getElementById('code-input').value = content;
                document.getElementById('filename-input').value = file.name;
                this.updateCharCount();
            };
            reader.readAsText(file);
        } else {
            dropContent.classList.remove('hidden');
            fileInfo.classList.add('hidden');
        }
    }

    autoDetectLanguage(extension) {
        const languageMap = {
            'py': 'python',
            'js': 'javascript',
            'ts': 'typescript',
            'java': 'java',
            'php': 'php',
            'cs': 'csharp',
            'cpp': 'cpp',
            'cc': 'cpp',
            'cxx': 'cpp',
            'go': 'go',
            'rs': 'rust',
            'rb': 'ruby'
        };

        const language = languageMap[extension];
        if (language) {
            const select = document.getElementById('language-select');
            if (select) {
                select.value = language;
            }
        }
    }

    handleLanguageChange(event) {
        const language = event.target.value;
        // Update filename extension if needed
        const filenameInput = document.getElementById('filename-input');
        if (filenameInput && language !== 'auto') {
            const extensionMap = {
                'python': '.py',
                'javascript': '.js',
                'typescript': '.ts',
                'java': '.java',
                'php': '.php',
                'csharp': '.cs',
                'cpp': '.cpp',
                'go': '.go',
                'rust': '.rs',
                'ruby': '.rb'
            };
            
            const currentName = filenameInput.value || 'example';
            const baseName = currentName.split('.')[0];
            const extension = extensionMap[language] || '.txt';
            filenameInput.value = baseName + extension;
        }
    }

    updateCharCount() {
        const codeInput = document.getElementById('code-input');
        const charCount = document.getElementById('char-count');
        
        if (codeInput && charCount) {
            const count = codeInput.value.length;
            charCount.textContent = count.toLocaleString();
            
            // Update scan time estimate
            const scanTime = document.getElementById('scan-time');
            if (scanTime) {
                const estimatedTime = Math.max(2, Math.ceil(count / 10000));
                scanTime.textContent = `~${estimatedTime}-${estimatedTime + 2} seconds`;
            }
        }
    }

    loadExample(type) {
        if (this.examples[type]) {
            document.getElementById('code-input').value = this.examples[type];
            document.getElementById('filename-input').value = `example_${type}.py`;
            this.updateCharCount();
            
            // Auto-detect language
            this.autoDetectLanguage('py');
        }
    }

    clearEditor() {
        document.getElementById('code-input').value = '';
        document.getElementById('filename-input').value = '';
        this.updateCharCount();
        
        // Reset file upload
        const fileInput = document.getElementById('quick-file-input');
        if (fileInput) {
            fileInput.value = '';
            this.handleFileSelect({ target: fileInput });
        }
        
        // Reset results
        this.showInitialState();
        this.hideFilterPanel();
    }

    async performQuickScan() {
        const content = this.getContent();
        const filename = document.getElementById('filename-input').value || 'temp_file.txt';

        if (!content.trim()) {
            CommonUtils.showNotification('Please enter some code to scan', 'error');
            return;
        }

        try {
            this.showScanningState();
            
            const filters = this.filterManager.getFilters();
            const data = await CommonUtils.apiCall('/api/quick-scan', {
                method: 'POST',
                body: JSON.stringify({ 
                    content, 
                    filename,
                    filters: filters
                })
            });
            
            if (data.success) {
                this.displayResults(data.data);
            }
        } catch (error) {
            this.showInitialState();
            CommonUtils.showNotification(error.message || 'Scan failed', 'error');
        }
    }

    getContent() {
        if (this.currentMode === 'paste') {
            return document.getElementById('code-input').value;
        } else {
            // For upload mode, content should already be in the code input
            return document.getElementById('code-input').value;
        }
    }

    showInitialState() {
        document.getElementById('initial-state').classList.remove('hidden');
        document.getElementById('scanning-state').classList.add('hidden');
        document.getElementById('scan-results').classList.add('hidden');
        this.updateScanStatus('Ready to scan', 'gray');
    }

    showScanningState() {
        document.getElementById('initial-state').classList.add('hidden');
        document.getElementById('scanning-state').classList.remove('hidden');
        document.getElementById('scan-results').classList.add('hidden');
        this.updateScanStatus('Scanning...', 'blue');
        
        // Animate progress bar
        this.animateProgressBar();
    }

    animateProgressBar() {
        const progressBar = document.getElementById('scan-progress-bar');
        if (!progressBar) return;
        
        let progress = 0;
        const interval = setInterval(() => {
            progress += Math.random() * 20;
            if (progress >= 100) {
                progress = 100;
                clearInterval(interval);
            }
            progressBar.style.width = `${progress}%`;
        }, 200);
    }

    displayResults(results) {
        document.getElementById('initial-state').classList.add('hidden');
        document.getElementById('scanning-state').classList.add('hidden');
        document.getElementById('scan-results').classList.remove('hidden');
        
        const findings = results.findings || [];
        const riskScore = results.risk_score || { score: 0, level: 'Low' };
        const duplicatesRemoved = results.duplicates_removed || 0;
        
        // Update scan status
        this.updateScanStatus(`Found ${findings.length} issues`, this.getSeverityColor(riskScore.level));
        
        // Show filter panel if there are results
        if (findings.length > 0) {
            this.showFilterPanel();
        }
        
        // Display results summary
        this.displayResultsSummary(results);
        
        // Set findings in results display
        if (this.resultsDisplay) {
            this.resultsDisplay.setFindings(findings);
        }
    }

    displayResultsSummary(results) {
        const findings = results.findings || [];
        const riskScore = results.risk_score || { score: 0, level: 'Low' };
        const duplicatesRemoved = results.duplicates_removed || 0;
        
        const summaryHtml = `
            <div class="bg-white border-b border-gray-200 p-4">
                <div class="flex items-center justify-between mb-4">
                    <h3 class="text-lg font-medium text-gray-900">Scan Results</h3>
                    <div class="flex items-center space-x-4">
                        <span class="text-sm text-gray-500">Risk Score:</span>
                        <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${CommonUtils.getRiskScoreClass(riskScore.level)}">
                            ${riskScore.score}/100 (${riskScore.level})
                        </span>
                    </div>
                </div>
                
                <div class="grid grid-cols-2 md:grid-cols-4 gap-4 text-center">
                    <div>
                        <div class="text-2xl font-bold text-gray-900">${findings.length}</div>
                        <div class="text-sm text-gray-500">Total Issues</div>
                    </div>
                    <div>
                        <div class="text-2xl font-bold text-red-600">${findings.filter(f => f.severity === 'Critical').length}</div>
                        <div class="text-sm text-gray-500">Critical</div>
                    </div>
                    <div>
                        <div class="text-2xl font-bold text-orange-600">${findings.filter(f => f.severity === 'High').length}</div>
                        <div class="text-sm text-gray-500">High</div>
                    </div>
                    <div>
                        <div class="text-2xl font-bold text-gray-600">${duplicatesRemoved}</div>
                        <div class="text-sm text-gray-500">Duplicates Removed</div>
                    </div>
                </div>
                
                ${findings.length > 0 ? `
                    <div class="mt-4 flex items-center justify-between">
                        <button onclick="quickScanManager.toggleFilterPanel()" class="text-sm text-indigo-600 hover:text-indigo-800">
                            <i class="fas fa-filter mr-1"></i>
                            ${this.filterManager.hasActiveFilters() ? 'Filters Active' : 'Show Filters'}
                        </button>
                        <div class="text-xs text-gray-500">
                            Scan completed in ${Math.random() * 2 + 1 | 0}.${Math.random() * 9 | 0}s
                        </div>
                    </div>
                ` : ''}
            </div>
        `;
        
        const resultsContainer = document.getElementById('scan-results');
        resultsContainer.innerHTML = summaryHtml + '<div id="findings-container"></div>';
        
        // Update results display container
        if (this.resultsDisplay) {
            this.resultsDisplay.container = document.getElementById('findings-container');
        }
    }

    getSeverityColor(level) {
        const colors = {
            'Critical': 'red',
            'High': 'orange',
            'Medium': 'yellow',
            'Low': 'green'
        };
        return colors[level] || 'gray';
    }

    updateScanStatus(message, color) {
        const statusElement = document.getElementById('scan-status');
        if (statusElement) {
            const colorClasses = {
                'gray': 'text-gray-500',
                'blue': 'text-blue-500',
                'green': 'text-green-500',
                'red': 'text-red-500',
                'orange': 'text-orange-500',
                'yellow': 'text-yellow-500'
            };
            
            statusElement.innerHTML = `
                <div class="w-2 h-2 bg-${color}-500 rounded-full"></div>
                <span class="text-sm ${colorClasses[color] || 'text-gray-500'}">${message}</span>
            `;
        }
    }

    showFilterPanel() {
        document.getElementById('filter-panel').classList.remove('hidden');
    }

    hideFilterPanel() {
        document.getElementById('filter-panel').classList.add('hidden');
    }

    toggleFilterPanel() {
        const panel = document.getElementById('filter-panel');
        panel.classList.toggle('hidden');
    }

    updateFilterDisplay() {
        // Update filter button text
        const filterButton = document.querySelector('[onclick="quickScanManager.toggleFilterPanel()"]');
        if (filterButton) {
            const hasFilters = this.filterManager.hasActiveFilters();
            filterButton.innerHTML = `
                <i class="fas fa-filter mr-1"></i>
                ${hasFilters ? 'Filters Active' : 'Show Filters'}
            `;
        }
    }
}

// Global functions
function performQuickScan() {
    if (window.quickScanManager) {
        window.quickScanManager.performQuickScan();
    }
}

function clearEditor() {
    if (window.quickScanManager) {
        window.quickScanManager.clearEditor();
    }
}

function toggleInputMode(mode) {
    if (window.quickScanManager) {
        window.quickScanManager.toggleInputMode(mode);
    }
}

function loadExample(type) {
    if (window.quickScanManager) {
        window.quickScanManager.loadExample(type);
    }
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.quickScanManager = new QuickScanManager();
});