/**
 * Document Scan JavaScript
 * Handles file upload, scanning, and results display
 */

class DocumentScanner {
    constructor() {
        this.selectedFile = null;
        this.isScanning = false;
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.loadScanPatterns();
    }

    setupEventListeners() {
        const dropZone = document.getElementById('drop-zone');
        const fileInput = document.getElementById('file-input');
        const scanBtn = document.getElementById('scan-btn');
        const removeFileBtn = document.getElementById('remove-file');

        // Drag and drop events
        dropZone.addEventListener('click', () => {
            if (!this.isScanning) {
                fileInput.click();
            }
        });

        dropZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropZone.classList.add('dragover');
        });

        dropZone.addEventListener('dragleave', () => {
            dropZone.classList.remove('dragover');
        });

        dropZone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropZone.classList.remove('dragover');
            
            if (!this.isScanning && e.dataTransfer.files.length > 0) {
                this.handleFileSelect(e.dataTransfer.files[0]);
            }
        });

        // File input change
        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                this.handleFileSelect(e.target.files[0]);
            }
        });

        // Scan button
        scanBtn.addEventListener('click', () => {
            if (this.selectedFile && !this.isScanning) {
                this.startScan();
            }
        });

        // Remove file button
        removeFileBtn.addEventListener('click', () => {
            this.resetFileSelection();
        });
    }

    async loadScanPatterns() {
        try {
            const response = await fetch('/api/document-scan/patterns');
            const result = await response.json();
            
            if (result.success) {
                this.scanPatterns = result.data;
                console.log('Loaded scan patterns:', this.scanPatterns);
            }
        } catch (error) {
            console.error('Failed to load scan patterns:', error);
        }
    }

    handleFileSelect(file) {
        // Validate file
        if (!this.validateFile(file)) {
            return;
        }

        this.selectedFile = file;
        this.showFileInfo(file);
        this.updateScanButton(true);
    }

    validateFile(file) {
        const maxSize = 5 * 1024 * 1024; // 5MB
        const allowedExtensions = [
            '.txt', '.py', '.js', '.ts', '.java', '.cpp', '.c', '.h', '.php',
            '.rb', '.go', '.rs', '.swift', '.kt', '.scala', '.sh', '.bat',
            '.ps1', '.sql', '.json', '.xml', '.yaml', '.yml', '.html',
            '.css', '.scss', '.less', '.md', '.env', '.config', '.ini'
        ];

        // Check file size
        if (file.size > maxSize) {
            CommonUtils.showNotification('File too large. Maximum size is 5MB.', 'error');
            return false;
        }

        // Check file extension
        const extension = '.' + file.name.split('.').pop().toLowerCase();
        if (!allowedExtensions.includes(extension)) {
            CommonUtils.showNotification(`File type ${extension} is not supported.`, 'error');
            return false;
        }

        return true;
    }

    showFileInfo(file) {
        const fileInfo = document.getElementById('file-info');
        const fileName = document.getElementById('file-name');
        const fileSize = document.getElementById('file-size');

        fileName.textContent = file.name;
        fileSize.textContent = this.formatFileSize(file.size);
        
        fileInfo.classList.remove('hidden');
    }

    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    updateScanButton(enabled) {
        const scanBtn = document.getElementById('scan-btn');
        const scanBtnText = document.getElementById('scan-btn-text');

        scanBtn.disabled = !enabled;
        scanBtnText.textContent = enabled ? 'Scan Document' : 'Select File to Scan';
    }

    resetFileSelection() {
        this.selectedFile = null;
        document.getElementById('file-input').value = '';
        document.getElementById('file-info').classList.add('hidden');
        this.updateScanButton(false);
    }

    async startScan() {
        if (!this.selectedFile || this.isScanning) return;

        this.isScanning = true;
        this.showLoadingState();

        try {
            const formData = new FormData();
            formData.append('file', this.selectedFile);

            // Animate progress bar
            this.animateProgress();

            const response = await fetch('/api/document-scan', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (result.success) {
                this.displayResults(result.data);
            } else {
                throw new Error(result.error || 'Scan failed');
            }

        } catch (error) {
            console.error('Scan error:', error);
            CommonUtils.showNotification(`Scan failed: ${error.message}`, 'error');
            this.hideLoadingState();
        } finally {
            this.isScanning = false;
        }
    }

    showLoadingState() {
        document.getElementById('loading-state').classList.remove('hidden');
        document.getElementById('results-section').classList.add('hidden');
        document.getElementById('no-issues-state').classList.add('hidden');
    }

    hideLoadingState() {
        document.getElementById('loading-state').classList.add('hidden');
    }

    animateProgress() {
        const progressBar = document.getElementById('progress-bar');
        let progress = 0;
        
        const interval = setInterval(() => {
            progress += Math.random() * 15;
            if (progress > 90) progress = 90;
            
            progressBar.style.width = `${progress}%`;
            
            if (progress >= 90) {
                clearInterval(interval);
            }
        }, 200);

        // Complete progress when scan finishes
        setTimeout(() => {
            clearInterval(interval);
            progressBar.style.width = '100%';
        }, 2000);
    }

    displayResults(data) {
        this.hideLoadingState();

        if (data.issues.length === 0) {
            this.showNoIssuesState();
            return;
        }

        this.showResultsSection(data);
    }

    showNoIssuesState() {
        document.getElementById('no-issues-state').classList.remove('hidden');
    }

    showResultsSection(data) {
        document.getElementById('results-section').classList.remove('hidden');
        
        this.renderSummaryStats(data.summary);
        this.renderIssues(data.issues);
        
        CommonUtils.showNotification(
            `Scan completed! Found ${data.issues.length} security issue${data.issues.length !== 1 ? 's' : ''}.`,
            data.issues.length > 0 ? 'warning' : 'success'
        );
    }

    renderSummaryStats(summary) {
        const container = document.getElementById('summary-stats');
        const stats = [
            {
                icon: 'fas fa-bug',
                label: 'Total Issues',
                value: summary.total_issues,
                color: 'text-red-600',
                bgColor: 'bg-red-50'
            },
            {
                icon: 'fas fa-exclamation-triangle',
                label: 'Critical',
                value: summary.severity_stats.Critical || 0,
                color: 'text-red-700',
                bgColor: 'bg-red-100'
            },
            {
                icon: 'fas fa-exclamation',
                label: 'High',
                value: summary.severity_stats.High || 0,
                color: 'text-orange-600',
                bgColor: 'bg-orange-50'
            },
            {
                icon: 'fas fa-shield-alt',
                label: 'Risk Score',
                value: `${summary.risk_score.score}/100`,
                color: this.getRiskScoreColor(summary.risk_score.score),
                bgColor: this.getRiskScoreBg(summary.risk_score.score)
            }
        ];

        container.innerHTML = stats.map((stat, index) => `
            <div class="stats-card rounded-xl p-6" style="animation-delay: ${index * 0.1}s">
                <div class="flex items-center">
                    <div class="flex-shrink-0">
                        <div class="${stat.bgColor} p-3 rounded-lg">
                            <i class="${stat.icon} ${stat.color} text-xl"></i>
                        </div>
                    </div>
                    <div class="ml-4">
                        <p class="text-sm font-medium text-gray-500">${stat.label}</p>
                        <p class="text-2xl font-bold text-gray-900">${stat.value}</p>
                    </div>
                </div>
            </div>
        `).join('');
    }

    getRiskScoreColor(score) {
        if (score >= 80) return 'text-red-600';
        if (score >= 60) return 'text-orange-600';
        if (score >= 30) return 'text-yellow-600';
        return 'text-green-600';
    }

    getRiskScoreBg(score) {
        if (score >= 80) return 'bg-red-50';
        if (score >= 60) return 'bg-orange-50';
        if (score >= 30) return 'bg-yellow-50';
        return 'bg-green-50';
    }

    renderIssues(issues) {
        const container = document.getElementById('issues-container');
        
        if (issues.length === 0) {
            container.innerHTML = `
                <div class="text-center py-8">
                    <i class="fas fa-shield-check text-green-500 text-4xl mb-4"></i>
                    <p class="text-gray-600">No security issues found!</p>
                </div>
            `;
            return;
        }

        container.innerHTML = `
            <div class="space-y-4">
                ${issues.map((issue, index) => `
                    <div class="scan-result-card severity-${issue.severity.toLowerCase()} rounded-lg p-4" style="animation-delay: ${index * 0.05}s">
                        <div class="flex items-start justify-between">
                            <div class="flex-1">
                                <div class="flex items-center mb-2">
                                    <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-white bg-opacity-50">
                                        ${issue.severity}
                                    </span>
                                    <span class="ml-2 text-sm font-medium">${this.formatIssueType(issue.type)}</span>
                                </div>
                                <p class="text-sm mb-2">${CommonUtils.escapeHtml(issue.description)}</p>
                                <div class="flex items-center text-xs opacity-75">
                                    <i class="fas fa-map-marker-alt mr-1"></i>
                                    <span>Line ${issue.line}</span>
                                    ${issue.column ? `<span class="ml-2">Column ${issue.column}</span>` : ''}
                                </div>
                            </div>
                            <button onclick="showIssueDetails(${index})" class="ml-4 text-sm bg-white bg-opacity-50 hover:bg-opacity-75 px-3 py-1 rounded transition-all">
                                <i class="fas fa-eye mr-1"></i>Details
                            </button>
                        </div>
                    </div>
                `).join('')}
            </div>
        `;

        // Store issues for detail view
        this.currentIssues = issues;
    }

    formatIssueType(type) {
        return type.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
    }

    showIssueDetails(index) {
        const issue = this.currentIssues[index];
        if (!issue) return;

        const modal = document.createElement('div');
        modal.className = 'fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50';
        modal.innerHTML = `
            <div class="relative top-20 mx-auto p-5 border w-11/12 md:w-3/4 lg:w-1/2 shadow-lg rounded-md bg-white">
                <div class="flex items-center justify-between mb-4">
                    <h3 class="text-lg font-medium text-gray-900">Issue Details</h3>
                    <button onclick="this.parentElement.parentElement.parentElement.remove()" class="text-gray-400 hover:text-gray-600">
                        <i class="fas fa-times text-xl"></i>
                    </button>
                </div>
                <div class="space-y-4">
                    <div class="flex items-center space-x-3">
                        <span class="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium ${CommonUtils.getSeverityBgClass(issue.severity)}">
                            ${issue.severity}
                        </span>
                        <span class="text-sm font-medium text-gray-600">${this.formatIssueType(issue.type)}</span>
                    </div>
                    
                    <div>
                        <h4 class="text-sm font-medium text-gray-900 mb-2">Description</h4>
                        <p class="text-sm text-gray-700">${CommonUtils.escapeHtml(issue.description)}</p>
                    </div>
                    
                    <div class="grid grid-cols-2 gap-4">
                        <div>
                            <h4 class="text-sm font-medium text-gray-900 mb-1">Location</h4>
                            <p class="text-sm text-gray-700">Line ${issue.line}${issue.column ? `, Column ${issue.column}` : ''}</p>
                        </div>
                        <div>
                            <h4 class="text-sm font-medium text-gray-900 mb-1">File</h4>
                            <p class="text-sm text-gray-700 font-mono">${CommonUtils.escapeHtml(issue.file)}</p>
                        </div>
                    </div>
                    
                    ${issue.matched_text ? `
                        <div>
                            <h4 class="text-sm font-medium text-gray-900 mb-2">Matched Text</h4>
                            <div class="bg-gray-50 rounded-md p-3">
                                <code class="text-sm text-gray-700">${CommonUtils.escapeHtml(issue.matched_text)}</code>
                            </div>
                        </div>
                    ` : ''}
                    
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
    }
}

// Global functions
function resetScan() {
    if (window.documentScanner) {
        window.documentScanner.resetFileSelection();
        document.getElementById('results-section').classList.add('hidden');
        document.getElementById('no-issues-state').classList.add('hidden');
    }
}

function showIssueDetails(index) {
    if (window.documentScanner) {
        window.documentScanner.showIssueDetails(index);
    }
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.documentScanner = new DocumentScanner();
});