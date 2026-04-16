// Project Detail Page JavaScript
// Handles upload functionality, modals, and project interactions

class ProjectDetailManager {
    constructor() {
        this.currentProject = null;
        this.uploadInProgress = false;
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.setupFileUpload();
        
        // Get project data from template
        const projectData = document.getElementById('project-data');
        if (projectData) {
            this.currentProject = JSON.parse(projectData.textContent);
        }
    }

    setupEventListeners() {
        // Upload form submission
        const uploadForm = document.getElementById('upload-form');
        if (uploadForm) {
            uploadForm.addEventListener('submit', (e) => this.handleUploadSubmit(e));
        }

        // File input change
        const fileInput = document.getElementById('version-file');
        if (fileInput) {
            fileInput.addEventListener('change', (e) => this.handleFileSelect(e));
        }

        // Modal close on escape key
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                this.hideUploadModal();
            }
        });
    }

    setupFileUpload() {
        const fileUploadArea = document.getElementById('file-upload-area');
        const fileInput = document.getElementById('version-file');

        if (!fileUploadArea || !fileInput) return;

        // Drag and drop events
        fileUploadArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            fileUploadArea.classList.add('border-primary-500', 'bg-primary-50');
        });

        fileUploadArea.addEventListener('dragleave', (e) => {
            e.preventDefault();
            fileUploadArea.classList.remove('border-primary-500', 'bg-primary-50');
        });

        fileUploadArea.addEventListener('drop', (e) => {
            e.preventDefault();
            fileUploadArea.classList.remove('border-primary-500', 'bg-primary-50');
            
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                fileInput.files = files;
                this.handleFileSelect({ target: { files } });
            }
        });

        // Click to upload
        fileUploadArea.addEventListener('click', () => {
            fileInput.click();
        });
    }

    handleFileSelect(event) {
        const file = event.target.files[0];
        if (file) {
            this.showFileInfo(file);
        } else {
            this.hideFileInfo();
        }
    }

    showFileInfo(file) {
        const fileInfo = document.getElementById('file-info');
        const fileName = document.getElementById('file-name');
        const fileSize = document.getElementById('file-size');

        if (fileInfo && fileName && fileSize) {
            fileName.textContent = file.name;
            fileSize.textContent = this.formatFileSize(file.size);
            fileInfo.classList.remove('hidden');
        }
    }

    hideFileInfo() {
        const fileInfo = document.getElementById('file-info');
        if (fileInfo) {
            fileInfo.classList.add('hidden');
        }
    }

    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    async handleUploadSubmit(event) {
        event.preventDefault();

        if (this.uploadInProgress) return;

        const formData = new FormData(event.target);
        const file = formData.get('file');

        if (!file || file.size === 0) {
            CommonUtils.showToast('Please select a file to upload', 'error');
            return;
        }

        if (file.size > 50 * 1024 * 1024) { // 50MB limit
            CommonUtils.showToast('File size must be less than 50MB', 'error');
            return;
        }

        await this.uploadVersion(formData);
    }

    async uploadVersion(formData) {
        this.uploadInProgress = true;

        try {
            // Hide upload modal and show progress
            this.hideUploadModal();
            this.showProgressModal();

            this.updateProgress(0, 'Uploading file...', 'Preparing upload...');

            console.log('Starting upload...');
            const response = await fetch('/upload-version', {
                method: 'POST',
                body: formData
            });

            console.log('Upload response status:', response.status);
            
            if (!response.ok) {
                const errorText = await response.text();
                console.error('Upload failed with status:', response.status, errorText);
                throw new Error(`Upload failed: ${response.status} ${response.statusText}`);
            }

            const data = await response.json();
            console.log('Upload response data:', data);

            if (data.success) {
                this.updateProgress(50, 'Upload complete, starting scan...', 'Processing your project files...');

                // Poll for scan progress
                const scanId = data.data.scan_id;
                console.log('Starting progress polling for scan ID:', scanId);
                await this.pollScanProgress(scanId);

            } else {
                throw new Error(data.error || 'Upload failed');
            }

        } catch (error) {
            console.error('Upload error:', error);
            this.updateProgress(0, 'Upload failed', error.message);
            CommonUtils.showToast('Upload failed: ' + error.message, 'error');

            setTimeout(() => {
                this.hideProgressModal();
                this.uploadInProgress = false;
            }, 3000);
        }
    }

    async pollScanProgress(scanId) {
        let attempts = 0;
        const maxAttempts = 60; // 2 minutes max
        
        const pollInterval = setInterval(async () => {
            attempts++;
            
            try {
                console.log(`Polling scan progress: ${scanId}, attempt ${attempts}`);
                const response = await fetch(`/api/scan/${scanId}/progress`);
                
                if (!response.ok) {
                    throw new Error(`HTTP ${response.status}: ${response.statusText}`);
                }
                
                const data = await response.json();
                console.log('Progress response:', data);

                if (data.success) {
                    const progress = data.data;
                    const percentage = progress.progress || 0;
                    const status = progress.status || 'processing';
                    const message = progress.details?.message || progress.message || 'Scanning...';

                    this.updateProgress(percentage, message, `Status: ${status}`);

                    if (status === 'completed') {
                        clearInterval(pollInterval);
                        this.updateProgress(100, 'Scan completed!', 'Redirecting to results...');

                        setTimeout(() => {
                            this.hideProgressModal();
                            this.uploadInProgress = false;

                            // Refresh the page to show new version
                            location.reload();
                        }, 2000);

                    } else if (status === 'failed' || status === 'error') {
                        clearInterval(pollInterval);
                        throw new Error(progress.error || progress.message || 'Scan failed');
                    }
                } else {
                    throw new Error(data.error || 'Failed to get progress');
                }
            } catch (error) {
                console.error('Progress polling error:', error);
                
                // If we've tried many times or got a definitive error, stop
                if (attempts >= maxAttempts || error.message.includes('404') || error.message.includes('500')) {
                    clearInterval(pollInterval);
                    this.updateProgress(0, 'Scan failed', error.message);
                    CommonUtils.showToast('Scan failed: ' + error.message, 'error');

                    setTimeout(() => {
                        this.hideProgressModal();
                        this.uploadInProgress = false;
                    }, 3000);
                }
                // Otherwise, continue polling (network issues might be temporary)
            }
        }, 2000); // Poll every 2 seconds
        
        // Safety timeout - stop polling after max attempts
        setTimeout(() => {
            if (this.uploadInProgress) {
                clearInterval(pollInterval);
                this.updateProgress(0, 'Scan timeout', 'The scan took too long to complete');
                CommonUtils.showToast('Scan timeout - please try again', 'error');
                
                setTimeout(() => {
                    this.hideProgressModal();
                    this.uploadInProgress = false;
                }, 3000);
            }
        }, maxAttempts * 2000);
    }

    updateProgress(percentage, message, details) {
        const progressBar = document.getElementById('upload-progress');
        const progressMessage = document.getElementById('progress-message');
        const progressPercentage = document.getElementById('progress-percentage');
        const progressDetails = document.getElementById('progress-details');

        if (progressBar) progressBar.style.width = percentage + '%';
        if (progressMessage) progressMessage.textContent = message;
        if (progressPercentage) progressPercentage.textContent = Math.round(percentage) + '%';
        if (progressDetails) progressDetails.textContent = details;
    }

    // Modal Management
    showUploadModal() {
        const modal = document.getElementById('upload-modal');
        if (modal) {
            modal.classList.remove('hidden');
            // Focus on version input
            const versionInput = document.getElementById('version-number');
            if (versionInput) {
                setTimeout(() => versionInput.focus(), 100);
            }
        }
    }

    hideUploadModal() {
        if (this.uploadInProgress) return;

        const modal = document.getElementById('upload-modal');
        if (modal) {
            modal.classList.add('hidden');
            // Reset form
            const form = document.getElementById('upload-form');
            if (form) form.reset();
            this.hideFileInfo();
        }
    }

    showProgressModal() {
        const modal = document.getElementById('progress-modal');
        if (modal) {
            modal.classList.remove('hidden');
        }
    }

    hideProgressModal() {
        const modal = document.getElementById('progress-modal');
        if (modal) {
            modal.classList.add('hidden');
        }
    }

    // Navigation Functions
    viewResults(versionId) {
        window.location.href = `/results?version_id=${versionId}`;
    }

    downloadVersion(versionId) {
        CommonUtils.showToast('Download functionality coming soon!', 'info');
    }

    refreshProject() {
        location.reload();
    }
}

// Global functions for backward compatibility
let projectDetailManager;

function showUploadModal() {
    if (projectDetailManager) {
        projectDetailManager.showUploadModal();
    }
}

function hideUploadModal() {
    if (projectDetailManager) {
        projectDetailManager.hideUploadModal();
    }
}

function viewResults(versionId) {
    if (projectDetailManager) {
        projectDetailManager.viewResults(versionId);
    }
}

function downloadVersion(versionId) {
    if (projectDetailManager) {
        projectDetailManager.downloadVersion(versionId);
    }
}

function refreshProject() {
    if (projectDetailManager) {
        projectDetailManager.refreshProject();
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    projectDetailManager = new ProjectDetailManager();
    console.log('Project detail page initialized');
});