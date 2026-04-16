// Enhanced Quick Scan Page JavaScript
// Handles file upload, code analysis, and results display with robust error handling

class QuickScanManager {
    constructor() {
        this.currentMode = 'paste';
        this.isScanning = false;
        this.maxFileSize = 1024 * 1024; // 1MB
        this.supportedExtensions = ['.py', '.js', '.ts', '.java', '.php', '.cpp', '.cs', '.go', '.rs', '.txt', '.json', '.xml', '.yaml', '.yml'];
        this.scanTimeout = 30000; // 30 seconds
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.setupFileUpload();
        this.updateCharCount();
        this.setupErrorHandling();
        console.log('QuickScanManager initialized with enhanced error handling');
    }

    setupErrorHandling() {
        // Global error handler for unhandled promises
        window.addEventListener('unhandledrejection', (event) => {
            console.error('Unhandled promise rejection:', event.reason);
            this.showError('An unexpected error occurred. Please try again.');
            this.resetScanState();
        });
    }

    setupEventListeners() {
        // Character count for code editor
        const codeEditor = document.getElementById('code-editor');
        if (codeEditor) {
            codeEditor.addEventListener('input', () => this.updateCharCount());
        }

        // File input change
        const fileInput = document.getElementById('file-input');
        if (fileInput) {
            fileInput.addEventListener('change', (e) => this.handleFileSelect(e));
        }

        // Scan form submission
        const scanForm = document.getElementById('scan-form');
        if (scanForm) {
            scanForm.addEventListener('submit', (e) => this.handleScanSubmit(e));
        }
    }

    setupFileUpload() {
        const uploadArea = document.getElementById('upload-area');
        if (!uploadArea) return;

        // Drag and drop events
        uploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadArea.classList.add('border-primary-500', 'bg-primary-50');
        });

        uploadArea.addEventListener('dragleave', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('border-primary-500', 'bg-primary-50');
        });

        uploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadArea.classList.remove('border-primary-500', 'bg-primary-50');

            const files = e.dataTransfer.files;
            if (files.length > 0) {
                this.handleFile(files[0]);
            }
        });

        // Click to upload
        uploadArea.addEventListener('click', () => {
            document.getElementById('file-input').click();
        });
    }

    handleFileSelect(event) {
        const file = event.target.files[0];
        if (file) {
            this.handleFile(file);
        }
    }

    handleFile(file) {
        // Enhanced file validation
        if (!this.validateFile(file)) {
            return;
        }

        const reader = new FileReader();
        
        reader.onload = (e) => {
            try {
                const content = e.target.result;
                
                // Validate content
                if (!content || content.trim().length === 0) {
                    this.showError('The selected file appears to be empty.');
                    return;
                }

                document.getElementById('code-editor').value = content;
                document.getElementById('filename-input').value = file.name;
                this.updateCharCount();

                // Auto-detect language with enhanced mapping
                this.autoDetectLanguage(file.name);
                
                // Show file info
                this.showFileInfo(file);

                this.showSuccess(`File "${file.name}" loaded successfully`);
            } catch (error) {
                console.error('Error processing file:', error);
                this.showError('Failed to process the selected file. Please try again.');
            }
        };

        reader.onerror = () => {
            this.showError('Failed to read the selected file. Please try a different file.');
        };

        reader.readAsText(file);
    }

    validateFile(file) {
        // Check file size
        if (file.size > this.maxFileSize) {
            this.showError(`File size (${this.formatFileSize(file.size)}) exceeds the maximum limit of ${this.formatFileSize(this.maxFileSize)}.`);
            return false;
        }

        // Check file extension
        const extension = '.' + file.name.split('.').pop().toLowerCase();
        if (!this.supportedExtensions.includes(extension)) {
            this.showError(`File type "${extension}" is not supported. Please upload: ${this.supportedExtensions.join(', ')}`);
            return false;
        }

        return true;
    }

    autoDetectLanguage(filename) {
        const extension = filename.split('.').pop().toLowerCase();
        const languageMap = {
            'py': 'python',
            'js': 'javascript',
            'ts': 'typescript',
            'java': 'java',
            'php': 'php',
            'cpp': 'cpp',
            'cc': 'cpp',
            'cxx': 'cpp',
            'cs': 'csharp',
            'go': 'go',
            'rs': 'rust',
            'json': 'javascript',
            'xml': 'auto',
            'yaml': 'auto',
            'yml': 'auto'
        };

        const language = languageMap[extension] || 'auto';
        const languageSelect = document.getElementById('language-select');
        if (languageSelect) {
            languageSelect.value = language;
        }
    }

    showFileInfo(file) {
        const fileInfo = document.getElementById('file-info');
        const filename = document.getElementById('selected-filename');
        const filesize = document.getElementById('selected-filesize');

        if (fileInfo && filename && filesize) {
            filename.textContent = file.name;
            filesize.textContent = this.formatFileSize(file.size);
            fileInfo.classList.remove('hidden');
        }
    }

    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    updateCharCount() {
        const codeEditor = document.getElementById('code-editor');
        const charCount = document.getElementById('char-count');
        if (codeEditor && charCount) {
            charCount.textContent = codeEditor.value.length.toLocaleString();
        }
    }

    clearEditor() {
        document.getElementById('code-editor').value = '';
        document.getElementById('filename-input').value = '';
        const languageSelect = document.getElementById('language-select');
        if (languageSelect) {
            languageSelect.value = 'auto';
        }
        this.updateCharCount();
        this.clearFileSelection();

        // Reset results
        this.showInitialState();
        this.hideProgress();

        this.showSuccess('Editor cleared');
    }

    clearFileSelection() {
        const fileInfo = document.getElementById('file-info');
        const fileInput = document.getElementById('file-input');
        
        if (fileInfo) {
            fileInfo.classList.add('hidden');
        }
        if (fileInput) {
            fileInput.value = '';
        }
    }

    loadExample(type) {
        const examples = {
            'secrets': `# Example: Hardcoded secrets
API_KEY = "sk_live_abcdef123456789"
DATABASE_PASSWORD = "super_secret_password"
JWT_SECRET = "my-secret-key"

def connect_to_api():
    headers = {"Authorization": f"Bearer {API_KEY}"}
    return requests.get("https://api.example.com", headers=headers)`,

            'sql': `# Example: SQL Injection vulnerability
def get_user(user_id):
    query = "SELECT * FROM users WHERE id = " + user_id
    cursor.execute(query)  # Vulnerable to SQL injection
    return cursor.fetchone()

def login(username, password):
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    return db.execute(query)  # Also vulnerable`,

            'xss': `// Example: Cross-Site Scripting (XSS)
function displayUserInput(input) {
    document.getElementById('output').innerHTML = input;  // Vulnerable to XSS
}

function renderComment(comment) {
    return "<div>" + comment + "</div>";  // No sanitization
}`,

            'crypto': `# Example: Weak cryptography
import hashlib

def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()  # MD5 is weak

def encrypt_data(data):
    # Using deprecated/weak encryption
    return base64.b64encode(data.encode())  # Not encryption, just encoding`
        };

        const code = examples[type];
        if (code) {
            document.getElementById('code-editor').value = code;
            document.getElementById('filename-input').value = `example_${type}.py`;
            this.updateCharCount();
            CommonUtils.showToast(`Loaded ${type} example`, 'success');
        }
    }

    handleScanSubmit(event) {
        if (event) {
            event.preventDefault();
        }
        this.startQuickScan();
    }

    async startQuickScan() {
        if (this.isScanning) {
            this.showWarning('A scan is already in progress. Please wait for it to complete.');
            return;
        }

        const code = document.getElementById('code-editor').value.trim();
        const filename = document.getElementById('filename-input').value || 'code.txt';
        const language = document.getElementById('language-select')?.value || 'auto';

        // Enhanced validation
        if (!this.validateScanInput(code, filename)) {
            return;
        }

        this.isScanning = true;
        this.showProgress();
        this.hideInitialState();

        const scanButton = document.getElementById('scan-button');
        if (scanButton) {
            this.setButtonLoading(scanButton, true);
        }

        // Create timeout promise
        const timeoutPromise = new Promise((_, reject) => {
            setTimeout(() => reject(new Error('Scan timeout')), this.scanTimeout);
        });

        // Create scan promise
        const scanPromise = this.performScan(code, filename, language);

        try {
            // Race between scan and timeout
            const result = await Promise.race([scanPromise, timeoutPromise]);
            
            this.updateProgress(100, 'Scan completed!', 'Processing results...');
            
            setTimeout(() => {
                this.hideProgress();
                this.displayResults(result);
                this.resetScanState();
            }, 500);

        } catch (error) {
            console.error('Scan error:', error);
            this.hideProgress();
            this.resetScanState();
            
            if (error.message === 'Scan timeout') {
                this.showError('Scan timed out. Please try with smaller code or check your connection.');
            } else if (error.name === 'NetworkError' || error.message.includes('fetch')) {
                this.showError('Network error. Please check your connection and try again.');
            } else {
                this.showError(`Scan failed: ${error.message || 'Unknown error occurred'}`);
            }
            
            this.showInitialState();
        }
    }

    validateScanInput(code, filename) {
        if (!code) {
            this.showWarning('Please enter some code to scan.');
            document.getElementById('code-editor').focus();
            return false;
        }

        if (code.length < 10) {
            this.showWarning('Please enter more substantial code for meaningful analysis.');
            return false;
        }

        if (code.length > 100000) { // 100KB limit for quick scan
            this.showWarning('Code is too large for quick scan. Please use project scan for large files.');
            return false;
        }

        return true;
    }

    async performScan(code, filename, language) {
        // Simulate progress updates
        let progress = 0;
        const progressInterval = setInterval(() => {
            progress += Math.random() * 15;
            if (progress > 85) progress = 85;
            this.updateProgress(progress, this.getProgressMessage(progress), this.getProgressDetails(progress));
        }, 300);

        try {
            const response = await fetch('/api/scan/quick', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    content: code,
                    filename: filename,
                    language: language
                })
            });

            clearInterval(progressInterval);

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                throw new Error(errorData.error || `HTTP ${response.status}: ${response.statusText}`);
            }

            const data = await response.json();
            
            if (!data.success) {
                throw new Error(data.error || 'Scan failed without specific error');
            }

            return data;

        } catch (error) {
            clearInterval(progressInterval);
            throw error;
        }
    }

    getProgressMessage(progress) {
        if (progress < 20) return 'Initializing security analysis...';
        if (progress < 40) return 'Analyzing code structure...';
        if (progress < 60) return 'Detecting security patterns...';
        if (progress < 80) return 'Checking for vulnerabilities...';
        return 'Generating security report...';
    }

    getProgressDetails(progress) {
        if (progress < 20) return 'Setting up scan environment';
        if (progress < 40) return 'Parsing code and identifying components';
        if (progress < 60) return 'Running security pattern detection';
        if (progress < 80) return 'Analyzing potential vulnerabilities';
        return 'Compiling results and recommendations';
    }

    showProgress() {
        const progressSection = document.getElementById('scan-progress');
        if (progressSection) {
            progressSection.classList.remove('hidden');
        }
    }

    hideProgress() {
        const progressSection = document.getElementById('scan-progress');
        if (progressSection) {
            progressSection.classList.add('hidden');
        }
    }

    updateProgress(percentage, message, details) {
        const progressBar = document.getElementById('progress-bar');
        const progressTitle = document.getElementById('progress-title');
        const progressText = document.getElementById('progress-text');
        const progressDetails = document.getElementById('progress-details');

        if (progressBar) {
            progressBar.style.width = Math.min(100, Math.max(0, percentage)) + '%';
        }

        if (progressTitle && message) {
            progressTitle.textContent = message;
        }

        if (progressText) {
            if (message) {
                progressText.textContent = message;
            } else {
                if (percentage < 30) {
                    progressText.textContent = 'Analyzing code structure...';
                } else if (percentage < 60) {
                    progressText.textContent = 'Checking for vulnerabilities...';
                } else if (percentage < 100) {
                    progressText.textContent = 'Generating report...';
                } else {
                    progressText.textContent = 'Scan complete!';
                }
            }
        }

        if (progressDetails && details) {
            progressDetails.textContent = details;
        }
    }

    resetScanState() {
        this.isScanning = false;
        const scanButton = document.getElementById('scan-button');
        if (scanButton) {
            this.setButtonLoading(scanButton, false);
        }
    }

    setButtonLoading(button, loading) {
        if (loading) {
            button.disabled = true;
            button.innerHTML = '<i class="fas fa-spinner fa-spin mr-3"></i><span>Analyzing...</span>';
            button.classList.add('opacity-75', 'cursor-not-allowed');
        } else {
            button.disabled = false;
            button.innerHTML = '<i class="fas fa-search mr-3"></i><span>Analyze Code</span>';
            button.classList.remove('opacity-75', 'cursor-not-allowed');
        }
    }

    // Enhanced notification system
    showError(message) {
        this.showNotification(message, 'error');
    }

    showWarning(message) {
        this.showNotification(message, 'warning');
    }

    showSuccess(message) {
        this.showNotification(message, 'success');
    }

    showNotification(message, type = 'info') {
        // Use existing CommonUtils if available, otherwise create our own
        if (typeof CommonUtils !== 'undefined' && CommonUtils.showToast) {
            CommonUtils.showToast(message, type);
        } else {
            // Fallback notification system
            this.createToast(message, type);
        }
    }

    createToast(message, type) {
        const container = document.getElementById('error-container') || this.createToastContainer();
        
        const toast = document.createElement('div');
        const typeClasses = {
            'success': 'bg-success-50 border-success-200 text-success-800',
            'error': 'bg-error-50 border-error-200 text-error-800',
            'warning': 'bg-warning-50 border-warning-200 text-warning-800',
            'info': 'bg-primary-50 border-primary-200 text-primary-800'
        };

        const icons = {
            'success': 'fas fa-check-circle',
            'error': 'fas fa-exclamation-circle',
            'warning': 'fas fa-exclamation-triangle',
            'info': 'fas fa-info-circle'
        };

        toast.className = `flex items-center p-4 rounded-xl border shadow-lg transform translate-x-full opacity-0 transition-all duration-300 ${typeClasses[type] || typeClasses.info} mb-2`;

        toast.innerHTML = `
            <i class="${icons[type] || icons.info} mr-3 flex-shrink-0"></i>
            <div class="flex-1 text-sm font-medium">${message}</div>
            <button onclick="this.parentElement.remove()" class="ml-3 flex-shrink-0 opacity-70 hover:opacity-100 transition-opacity">
                <i class="fas fa-times"></i>
            </button>
        `;

        container.appendChild(toast);

        // Trigger animation
        setTimeout(() => {
            toast.classList.remove('translate-x-full', 'opacity-0');
        }, 10);

        // Auto remove after 5 seconds
        setTimeout(() => {
            if (toast.parentNode) {
                toast.classList.add('translate-x-full', 'opacity-0');
                setTimeout(() => toast.remove(), 300);
            }
        }, 5000);
    }

    createToastContainer() {
        const container = document.createElement('div');
        container.id = 'error-container';
        container.className = 'fixed top-4 right-4 z-50 space-y-2 max-w-sm';
        document.body.appendChild(container);
        return container;
    }

    showInitialState() {
        const initialState = document.getElementById('initial-state');
        const resultsContainer = document.getElementById('results-container');

        if (initialState) {
            initialState.classList.remove('hidden');
        }
        if (resultsContainer) {
            resultsContainer.classList.add('hidden');
        }
    }

    hideInitialState() {
        const initialState = document.getElementById('initial-state');
        if (initialState) {
            initialState.classList.add('hidden');
        }
    }

    displayResults(data) {
        if (!data || !data.success) {
            this.showError(data?.error || 'Scan failed - no results received');
            this.showInitialState();
            return;
        }

        const findings = data.data?.findings || data.findings || [];
        const resultsContainer = document.getElementById('results-container');
        const resultsSummary = document.getElementById('results-summary');
        const findingsList = document.getElementById('findings-list');

        if (!resultsContainer || !resultsSummary || !findingsList) {
            console.error('Results containers not found');
            this.showError('Unable to display results - page elements missing');
            return;
        }

        // Show results container
        resultsContainer.classList.remove('hidden');

        // Enhanced summary with better styling
        const severityCounts = this.calculateSeverityCounts(findings);
        const totalIssues = findings.length;

        resultsSummary.innerHTML = `
            <div class="bg-gradient-to-r from-gray-50 to-gray-100 dark:from-gray-800 dark:to-gray-700 rounded-2xl p-6 mb-6">
                <h4 class="text-lg font-bold text-gray-900 dark:text-white mb-4 flex items-center">
                    <i class="fas fa-chart-pie mr-2 text-primary-600"></i>
                    Scan Summary
                </h4>
                <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
                    ${this.renderSummaryCard('Critical', severityCounts.critical || 0, 'red', 'fas fa-exclamation-triangle')}
                    ${this.renderSummaryCard('High', severityCounts.high || 0, 'orange', 'fas fa-exclamation')}
                    ${this.renderSummaryCard('Medium', severityCounts.medium || 0, 'yellow', 'fas fa-info-circle')}
                    ${this.renderSummaryCard('Low', severityCounts.low || 0, 'green', 'fas fa-check-circle')}
                </div>
                <div class="mt-4 text-center">
                    <div class="text-2xl font-bold text-gray-900 dark:text-white">
                        ${totalIssues} Total Issue${totalIssues !== 1 ? 's' : ''} Found
                    </div>
                </div>
            </div>
        `;

        // Display findings with enhanced styling
        if (findings.length === 0) {
            findingsList.innerHTML = this.renderNoIssuesFound();
        } else {
            findingsList.innerHTML = `
                <div class="space-y-4">
                    ${findings.map((finding, index) => this.renderEnhancedFinding(finding, index)).join('')}
                </div>
            `;
        }

        // Show completion message
        const message = findings.length > 0 
            ? `Scan complete! Found ${findings.length} security issue${findings.length !== 1 ? 's' : ''}.`
            : 'Scan complete! No security issues found. Great job!';
        const type = findings.length > 0 ? 'warning' : 'success';
        
        this.showNotification(message, type);
    }

    calculateSeverityCounts(findings) {
        return findings.reduce((acc, finding) => {
            const severity = (finding.severity || 'low').toLowerCase();
            acc[severity] = (acc[severity] || 0) + 1;
            return acc;
        }, {});
    }

    renderSummaryCard(severity, count, color, icon) {
        return `
            <div class="text-center p-4 bg-white dark:bg-gray-800 rounded-xl border border-${color}-200 dark:border-${color}-800 hover:shadow-md transition-shadow">
                <div class="w-12 h-12 bg-${color}-100 dark:bg-${color}-900/30 rounded-xl flex items-center justify-center mx-auto mb-3">
                    <i class="${icon} text-${color}-600 dark:text-${color}-400 text-xl"></i>
                </div>
                <div class="text-2xl font-bold text-${color}-600 dark:text-${color}-400">${count}</div>
                <div class="text-sm font-medium text-${color}-700 dark:text-${color}-300">${severity}</div>
            </div>
        `;
    }

    renderNoIssuesFound() {
        return `
            <div class="text-center py-16 bg-gradient-to-br from-success-50 to-success-100 dark:from-success-900/20 dark:to-success-800/20 rounded-2xl border border-success-200 dark:border-success-800">
                <div class="w-24 h-24 bg-gradient-to-br from-success-500 to-success-600 rounded-2xl flex items-center justify-center mx-auto mb-6">
                    <i class="fas fa-shield-check text-white text-3xl"></i>
                </div>
                <h3 class="text-2xl font-bold text-success-800 dark:text-success-200 mb-4">No Vulnerabilities Found!</h3>
                <p class="text-lg text-success-700 dark:text-success-300 mb-6">Your code looks secure. Great job following security best practices!</p>
                <div class="flex justify-center space-x-6">
                    <div class="flex items-center text-success-600 dark:text-success-400">
                        <i class="fas fa-check mr-2"></i>
                        <span class="text-sm">No secrets detected</span>
                    </div>
                    <div class="flex items-center text-success-600 dark:text-success-400">
                        <i class="fas fa-check mr-2"></i>
                        <span class="text-sm">No vulnerabilities found</span>
                    </div>
                    <div class="flex items-center text-success-600 dark:text-success-400">
                        <i class="fas fa-check mr-2"></i>
                        <span class="text-sm">Code follows best practices</span>
                    </div>
                </div>
            </div>
        `;
    }

    renderEnhancedFinding(finding, index) {
        const severityColors = {
            'critical': { bg: 'bg-red-50 dark:bg-red-900/20', border: 'border-red-200 dark:border-red-800', text: 'text-red-800 dark:text-red-200', badge: 'bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-200' },
            'high': { bg: 'bg-orange-50 dark:bg-orange-900/20', border: 'border-orange-200 dark:border-orange-800', text: 'text-orange-800 dark:text-orange-200', badge: 'bg-orange-100 text-orange-800 dark:bg-orange-900/30 dark:text-orange-200' },
            'medium': { bg: 'bg-yellow-50 dark:bg-yellow-900/20', border: 'border-yellow-200 dark:border-yellow-800', text: 'text-yellow-800 dark:text-yellow-200', badge: 'bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-200' },
            'low': { bg: 'bg-green-50 dark:bg-green-900/20', border: 'border-green-200 dark:border-green-800', text: 'text-green-800 dark:text-green-200', badge: 'bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-200' }
        };

        const severity = (finding.severity || 'low').toLowerCase();
        const colors = severityColors[severity] || severityColors.low;

        return `
            <div class="border-2 ${colors.border} ${colors.bg} rounded-2xl p-6 hover:shadow-lg transition-all duration-200 transform hover:scale-[1.02]" style="animation-delay: ${index * 100}ms">
                <div class="flex items-start justify-between mb-4">
                    <div class="flex-1">
                        <div class="flex items-center mb-3">
                            <span class="inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold ${colors.badge}">
                                ${(finding.severity || 'Low').toUpperCase()}
                            </span>
                            ${finding.line ? `<span class="ml-3 text-sm ${colors.text} font-medium">Line ${finding.line}</span>` : ''}
                            ${finding.type ? `<span class="ml-3 inline-flex items-center px-2 py-1 rounded-lg text-xs font-medium bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300"><i class="fas fa-tag mr-1"></i>${this.escapeHtml(finding.type)}</span>` : ''}
                        </div>
                        <h4 class="text-lg font-semibold ${colors.text} mb-2">
                            ${this.escapeHtml(finding.description || 'Security issue detected')}
                        </h4>
                    </div>
                </div>
                ${finding.line_content ? `
                    <div class="bg-gray-900 dark:bg-gray-950 border border-gray-700 rounded-xl p-4 mb-4">
                        <div class="text-xs text-gray-400 mb-2 flex items-center">
                            <i class="fas fa-code mr-2"></i>
                            Code Context
                        </div>
                        <code class="text-sm text-gray-100 font-mono block whitespace-pre-wrap">${this.escapeHtml(finding.line_content)}</code>
                    </div>
                ` : ''}
                ${finding.details ? `
                    <div class="bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-600 rounded-xl p-4">
                        <div class="text-xs font-semibold text-gray-700 dark:text-gray-300 mb-2 flex items-center">
                            <i class="fas fa-info-circle mr-2"></i>
                            Additional Details
                        </div>
                        <p class="text-sm text-gray-600 dark:text-gray-400">${this.escapeHtml(finding.details)}</p>
                    </div>
                ` : ''}
            </div>
        `;
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    renderFinding(finding) {
        const severityColors = {
            'critical': 'bg-red-100 text-red-800 border-red-200',
            'high': 'bg-orange-100 text-orange-800 border-orange-200',
            'medium': 'bg-yellow-100 text-yellow-800 border-yellow-200',
            'low': 'bg-green-100 text-green-800 border-green-200'
        };

        const severity = finding.severity?.toLowerCase() || 'low';
        const severityClass = severityColors[severity] || severityColors.low;

        return `
            <div class="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
                <div class="flex items-start justify-between mb-3">
                    <div class="flex-1">
                        <div class="flex items-center mb-2">
                            <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${severityClass}">
                                ${finding.severity || 'Low'}
                            </span>
                            ${finding.line ? `<span class="ml-2 text-sm text-gray-500">Line ${finding.line}</span>` : ''}
                        </div>
                        <h4 class="text-sm font-medium text-gray-900 mb-1">
                            ${CommonUtils.escapeHtml(finding.description || 'Security issue detected')}
                        </h4>
                        ${finding.type ? `
                            <div class="text-xs text-gray-600 mb-2">
                                <i class="fas fa-tag mr-1"></i>
                                ${CommonUtils.escapeHtml(finding.type)}
                            </div>
                        ` : ''}
                    </div>
                </div>
                ${finding.line_content ? `
                    <div class="bg-gray-50 border rounded p-3 mt-3">
                        <code class="text-sm text-gray-800 font-mono">${CommonUtils.escapeHtml(finding.line_content)}</code>
                    </div>
                ` : ''}
                ${finding.details ? `
                    <p class="text-sm text-gray-600 mt-2">${CommonUtils.escapeHtml(finding.details)}</p>
                ` : ''}
            </div>
        `;
    }
}

// Global functions for backward compatibility
let quickScanManager;

function clearEditor() {
    if (quickScanManager) {
        quickScanManager.clearEditor();
    }
}

function clearFileSelection() {
    if (quickScanManager) {
        quickScanManager.clearFileSelection();
    }
}

function loadExample(type) {
    if (quickScanManager) {
        quickScanManager.loadExample(type);
    }
}

function startQuickScan() {
    if (quickScanManager) {
        quickScanManager.startQuickScan();
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    quickScanManager = new QuickScanManager();
    console.log('Enhanced Quick scan page initialized');
});