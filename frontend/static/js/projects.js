// Projects page JavaScript
class ProjectsManager {
    constructor() {
        this.projects = [];
        this.currentScanId = null;
        this.filterManager = new FilterManager();
        this.init();
    }

    async init() {
        await this.loadProjects();
        this.setupEventListeners();
        this.setupFileUpload();
    }

    setupEventListeners() {
        // Upload form
        const uploadForm = document.getElementById('upload-form');
        if (uploadForm) {
            uploadForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.uploadProject();
            });
        }

        // File input change
        const fileInput = document.getElementById('project-file');
        if (fileInput) {
            fileInput.addEventListener('change', this.handleFileSelect.bind(this));
        }
    }

    setupFileUpload() {
        const dropZone = document.getElementById('drop-zone');
        const fileInput = document.getElementById('project-file');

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

        // Click to browse
        dropZone.addEventListener('click', (e) => {
            if (e.target.tagName !== 'BUTTON') {
                fileInput.click();
            }
        });
    }

    handleFileSelect(event) {
        const file = event.target.files[0];
        const dropZoneContent = document.getElementById('drop-zone-content');
        const fileInfo = document.getElementById('file-info');
        const fileName = document.getElementById('file-name');
        const fileSize = document.getElementById('file-size');

        if (file) {
            fileName.textContent = file.name;
            fileSize.textContent = CommonUtils.formatFileSize(file.size);
            dropZoneContent.classList.add('hidden');
            fileInfo.classList.remove('hidden');
        } else {
            dropZoneContent.classList.remove('hidden');
            fileInfo.classList.add('hidden');
        }
    }

    async loadProjects() {
        const loadingState = document.getElementById('loading-state');
        const projectsGrid = document.getElementById('projects-grid');
        const emptyState = document.getElementById('empty-state');

        try {
            // Show loading state
            if (loadingState) loadingState.classList.remove('hidden');
            if (projectsGrid) projectsGrid.classList.add('hidden');
            if (emptyState) emptyState.classList.add('hidden');

            console.log('Loading projects...');
            const data = await CommonUtils.apiCall('/api/projects');
            console.log('Projects loaded:', data);
            
            if (data.success) {
                this.projects = data.data || [];
                this.renderProjects();
            } else {
                throw new Error(data.error || 'Failed to load projects');
            }
        } catch (error) {
            console.error('Error loading projects:', error);
            CommonUtils.showToast('Failed to load projects: ' + error.message, 'error');
            
            // Show empty state on error
            if (emptyState) {
                emptyState.classList.remove('hidden');
                emptyState.innerHTML = `
                    <div class="empty-projects">
                        <div class="empty-icon">
                            <i class="fas fa-exclamation-triangle"></i>
                        </div>
                        <h3 class="empty-title">Error loading projects</h3>
                        <p class="empty-description">Please check your connection and try again</p>
                        <div class="empty-actions">
                            <button onclick="projectsManager.loadProjects()" class="btn btn-primary">
                                <i class="fas fa-refresh"></i>Retry
                            </button>
                        </div>
                    </div>
                `;
            }
        } finally {
            // Always hide loading state
            if (loadingState) loadingState.classList.add('hidden');
        }
    }

    renderProjects() {
        const projectsGrid = document.getElementById('projects-grid');
        const emptyState = document.getElementById('empty-state');

        if (this.projects.length === 0) {
            projectsGrid.classList.add('hidden');
            emptyState.classList.remove('hidden');
            return;
        }

        emptyState.classList.add('hidden');
        projectsGrid.classList.remove('hidden');

        projectsGrid.innerHTML = this.projects.map(project => this.renderProjectCard(project)).join('');
    }

    renderProjectCard(project) {
        const lastScan = project.last_scan ? 
            CommonUtils.formatDate(new Date(project.last_scan)) : 'Never';
        
        const riskScore = project.risk_score || 0;
        const riskLevel = this.getRiskLevel(riskScore);
        const riskClass = CommonUtils.getRiskScoreClass(riskLevel);

        return `
            <div class="bg-white rounded-lg shadow hover:shadow-md transition-shadow">
                <div class="p-6">
                    <div class="flex items-center justify-between mb-4">
                        <h3 class="text-lg font-medium text-gray-900 truncate">
                            ${CommonUtils.escapeHtml(project.name)}
                        </h3>
                        <div class="flex items-center space-x-2">
                            <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${riskClass}">
                                ${riskScore}/100
                            </span>
                        </div>
                    </div>
                    
                    ${project.description ? `
                        <p class="text-gray-600 text-sm mb-4 line-clamp-2">
                            ${CommonUtils.escapeHtml(project.description)}
                        </p>
                    ` : ''}
                    
                    <div class="space-y-2 mb-4">
                        <div class="flex items-center text-sm text-gray-500">
                            <i class="fas fa-code-branch mr-2"></i>
                            <span>${project.version_count || 0} versions</span>
                        </div>
                        <div class="flex items-center text-sm text-gray-500">
                            <i class="fas fa-clock mr-2"></i>
                            <span>Last scan: ${lastScan}</span>
                        </div>
                        <div class="flex items-center text-sm text-gray-500">
                            <i class="fas fa-calendar mr-2"></i>
                            <span>Created: ${CommonUtils.formatDate(new Date(project.created_at))}</span>
                        </div>
                    </div>
                    
                    <div class="flex space-x-2">
                        <button onclick="projectsManager.showUploadModal(${project.id})" 
                                class="flex-1 bg-indigo-600 hover:bg-indigo-700 text-white px-3 py-2 rounded-md text-sm font-medium">
                            <i class="fas fa-upload mr-1"></i>Upload
                        </button>
                        <button onclick="projectsManager.viewProject(${project.id})" 
                                class="flex-1 bg-gray-100 hover:bg-gray-200 text-gray-700 px-3 py-2 rounded-md text-sm font-medium">
                            <i class="fas fa-eye mr-1"></i>View
                        </button>
                        <button onclick="projectsManager.showProjectMenu(${project.id})" 
                                class="bg-gray-100 hover:bg-gray-200 text-gray-700 px-3 py-2 rounded-md text-sm font-medium">
                            <i class="fas fa-ellipsis-v"></i>
                        </button>
                    </div>
                </div>
            </div>
        `;
    }

    getRiskLevel(score) {
        if (score >= 80) return 'Critical';
        if (score >= 60) return 'High';
        if (score >= 30) return 'Medium';
        return 'Low';
    }

    showUploadModal(projectId) {
        document.getElementById('upload-project-id').value = projectId;
        document.getElementById('upload-modal').classList.remove('hidden');
        document.getElementById('version-name').focus();
    }

    hideUploadModal() {
        document.getElementById('upload-modal').classList.add('hidden');
        document.getElementById('upload-form').reset();
        this.hideUploadProgress();
        this.currentScanId = null;
        
        // Reset file display
        const dropZoneContent = document.getElementById('drop-zone-content');
        const fileInfo = document.getElementById('file-info');
        dropZoneContent.classList.remove('hidden');
        fileInfo.classList.add('hidden');
    }

    async uploadProject() {
        const projectId = document.getElementById('upload-project-id').value;
        const version = document.getElementById('version-name').value.trim();
        const file = document.getElementById('project-file').files[0];
        const parallelScan = document.getElementById('parallel-scan').checked;
        const deepScan = document.getElementById('deep-scan').checked;

        // Validate inputs
        if (!file) {
            CommonUtils.showNotification('Please select a file', 'error');
            return;
        }

        if (!version) {
            CommonUtils.showNotification('Please enter a version name', 'error');
            document.getElementById('version-name').focus();
            return;
        }

        // Validate version format
        if (!/^[a-zA-Z0-9\.\-_]+$/.test(version)) {
            CommonUtils.showNotification('Version name can only contain letters, numbers, dots, hyphens, and underscores', 'error');
            document.getElementById('version-name').focus();
            return;
        }

        if (version.length > 50) {
            CommonUtils.showNotification('Version name must be less than 50 characters', 'error');
            document.getElementById('version-name').focus();
            return;
        }

        // Validate file size (50MB limit)
        const maxSize = 50 * 1024 * 1024; // 50MB
        if (file.size > maxSize) {
            CommonUtils.showNotification('File size must be less than 50MB', 'error');
            return;
        }

        // Validate file type
        const allowedExtensions = ['.zip', '.tar', '.gz', '.tgz', '.tar.gz'];
        const fileName = file.name.toLowerCase();
        const isValidType = allowedExtensions.some(ext => fileName.endsWith(ext));
        
        if (!isValidType) {
            CommonUtils.showNotification('Please upload a valid archive file (.zip, .tar, .gz, .tgz)', 'error');
            return;
        }

        const formData = new FormData();
        formData.append('file', file);
        formData.append('version', version);
        formData.append('parallel_scan', parallelScan);
        formData.append('deep_scan', deepScan);
        formData.append('project_id', projectId);

        try {
            this.showUploadProgress();
            this.unknownStatusRetries = 0; // Reset retry counter
            
            const response = await fetch(`/api/scan/project/${projectId}`, {
                method: 'POST',
                body: formData
            });

            const data = await response.json();
            
            if (data.success) {
                this.currentScanId = data.data.scan_id;
                this.monitorScanProgress();
            } else {
                this.hideUploadProgress();
                CommonUtils.showNotification(data.error || 'Upload failed', 'error');
            }
        } catch (error) {
            this.hideUploadProgress();
            CommonUtils.showNotification('Upload failed', 'error');
        }
    }

    async monitorScanProgress() {
        if (!this.currentScanId) return;

        try {
            const data = await CommonUtils.apiCall(`/api/scan/${this.currentScanId}/progress`);
            
            if (data.success) {
                const progress = data.data;
                this.updateUploadProgress(progress);
                
                // Check for completion or failure
                if (progress.status === 'completed') {
                    setTimeout(() => {
                        this.hideUploadModal();
                        this.loadProjects();
                        const details = progress.details || {};
                        const message = details.findings_count !== undefined ? 
                            `Scan completed! Found ${details.findings_count} issues.` : 
                            'Scan completed successfully!';
                        CommonUtils.showNotification(message, 'success');
                    }, 1000);
                } else if (progress.status === 'failed') {
                    this.hideUploadProgress();
                    const errorMsg = progress.details?.error || progress.details?.message || 'Scan failed';
                    CommonUtils.showNotification(errorMsg, 'error');
                } else if (progress.status === 'unknown') {
                    // Scan might have been cleaned up or lost, retry a few times then stop
                    if (!this.unknownStatusRetries) this.unknownStatusRetries = 0;
                    this.unknownStatusRetries++;
                    
                    if (this.unknownStatusRetries > 3) {
                        this.hideUploadProgress();
                        CommonUtils.showNotification('Scan status unknown. Please check results manually.', 'warning');
                    } else {
                        // Retry with longer delay
                        setTimeout(() => this.monitorScanProgress(), 3000);
                    }
                } else {
                    // Continue monitoring with exponential backoff for efficiency
                    const delay = progress.progress > 90 ? 500 : 1000;
                    setTimeout(() => this.monitorScanProgress(), delay);
                }
            } else {
                // API call failed, stop monitoring
                this.hideUploadProgress();
                CommonUtils.showNotification('Lost connection to scan progress', 'error');
            }
        } catch (error) {
            console.error('Error monitoring scan:', error);
            // Continue monitoring but with longer delay
            setTimeout(() => this.monitorScanProgress(), 2000);
        }
    }

    showUploadProgress() {
        document.getElementById('upload-progress').classList.remove('hidden');
        document.getElementById('upload-btn').disabled = true;
        document.getElementById('upload-btn').innerHTML = '<i class="fas fa-spinner fa-spin mr-2"></i>Uploading...';
    }

    hideUploadProgress() {
        document.getElementById('upload-progress').classList.add('hidden');
        document.getElementById('upload-btn').disabled = false;
        document.getElementById('upload-btn').innerHTML = '<i class="fas fa-upload mr-2"></i>Upload & Scan';
    }

    updateUploadProgress(progress) {
        const progressBar = document.getElementById('progress-bar-fill');
        const progressLabel = document.getElementById('progress-label');
        const progressPercent = document.getElementById('progress-percent');
        const progressDetails = document.getElementById('progress-details');
        const progressStats = document.getElementById('progress-stats');

        if (progressBar) {
            progressBar.style.width = `${progress.progress}%`;
        }

        if (progressPercent) {
            progressPercent.textContent = `${progress.progress}%`;
        }

        if (progressLabel) {
            const statusLabels = {
                'initializing': 'Initializing scan...',
                'uploading': 'Processing upload...',
                'extracting': 'Extracting files...',
                'processing': 'Processing files...',
                'scanning': 'Scanning for vulnerabilities...',
                'analyzing': 'Analyzing results...',
                'saving': 'Saving results...',
                'completed': 'Scan completed!',
                'failed': 'Scan failed'
            };
            progressLabel.textContent = statusLabels[progress.status] || 'Processing...';
        }

        if (progressDetails && progress.details) {
            let detailsText = progress.details.message || '';
            
            // Add additional context based on status
            if (progress.status === 'scanning' && progress.details.batch_progress) {
                detailsText += ` (${progress.details.batch_progress})`;
            }
            
            progressDetails.textContent = detailsText;
        }

        if (progressStats && progress.details) {
            const stats = [];
            
            if (progress.details.current_file) {
                const fileName = progress.details.current_file.split('/').pop();
                stats.push(`Current: ${fileName}`);
            }
            
            if (progress.details.findings_count !== undefined) {
                stats.push(`Issues found: ${progress.details.findings_count}`);
            }
            
            if (progress.details.duplicates_removed !== undefined) {
                stats.push(`Duplicates removed: ${progress.details.duplicates_removed}`);
            }
            
            progressStats.textContent = stats.join(' • ');
        }

        // Update button state based on progress
        const uploadBtn = document.getElementById('upload-btn');
        if (uploadBtn) {
            if (progress.status === 'completed') {
                uploadBtn.innerHTML = '<i class="fas fa-check mr-2"></i>Completed';
                uploadBtn.className = uploadBtn.className.replace('bg-indigo-600', 'bg-green-600');
            } else if (progress.status === 'failed') {
                uploadBtn.innerHTML = '<i class="fas fa-exclamation-triangle mr-2"></i>Failed';
                uploadBtn.className = uploadBtn.className.replace('bg-indigo-600', 'bg-red-600');
            } else {
                uploadBtn.innerHTML = '<i class="fas fa-spinner fa-spin mr-2"></i>Processing...';
            }
        }
    }

    async viewProject(projectId) {
        try {
            const data = await CommonUtils.apiCall(`/api/projects/${projectId}/versions`);
            
            if (data.success) {
                this.showProjectDetails(projectId, data.data);
            }
        } catch (error) {
            CommonUtils.showNotification('Failed to load project details', 'error');
        }
    }

    showProjectDetails(projectId, versions) {
        const project = this.projects.find(p => p.id === projectId);
        if (!project) return;

        const modal = document.getElementById('project-details-modal');
        const title = document.getElementById('project-details-title');
        const content = document.getElementById('project-details-content');

        title.textContent = project.name;
        
        content.innerHTML = `
            <div class="space-y-6">
                <div>
                    <h4 class="text-sm font-medium text-gray-900 mb-2">Project Information</h4>
                    <div class="bg-gray-50 rounded-lg p-4">
                        <dl class="grid grid-cols-1 gap-x-4 gap-y-2 sm:grid-cols-2">
                            <div>
                                <dt class="text-sm font-medium text-gray-500">Name</dt>
                                <dd class="text-sm text-gray-900">${CommonUtils.escapeHtml(project.name)}</dd>
                            </div>
                            <div>
                                <dt class="text-sm font-medium text-gray-500">Created</dt>
                                <dd class="text-sm text-gray-900">${CommonUtils.formatDate(new Date(project.created_at))}</dd>
                            </div>
                            ${project.description ? `
                                <div class="sm:col-span-2">
                                    <dt class="text-sm font-medium text-gray-500">Description</dt>
                                    <dd class="text-sm text-gray-900">${CommonUtils.escapeHtml(project.description)}</dd>
                                </div>
                            ` : ''}
                        </dl>
                    </div>
                </div>

                <div>
                    <h4 class="text-sm font-medium text-gray-900 mb-2">Versions (${versions.length})</h4>
                    ${versions.length > 0 ? `
                        <div class="space-y-2">
                            ${versions.map(version => `
                                <div class="bg-white border rounded-lg p-4">
                                    <div class="flex items-center justify-between">
                                        <div>
                                            <h5 class="text-sm font-medium text-gray-900">Version ${version.version}</h5>
                                            <p class="text-xs text-gray-500">
                                                Scanned: ${CommonUtils.formatDate(new Date(version.created_at))} • 
                                                Status: ${version.scan_status} • 
                                                Issues: ${version.issue_count || 0}
                                            </p>
                                        </div>
                                        <div class="flex items-center space-x-2">
                                            <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${CommonUtils.getRiskScoreClass(this.getRiskLevel(version.risk_score || 0))}">
                                                ${version.risk_score || 0}/100
                                            </span>
                                            <button onclick="projectsManager.viewResults(${version.id})" class="text-indigo-600 hover:text-indigo-900 text-sm">
                                                View Results
                                            </button>
                                        </div>
                                    </div>
                                </div>
                            `).join('')}
                        </div>
                    ` : `
                        <div class="text-center py-8 text-gray-500">
                            <i class="fas fa-code-branch text-2xl mb-2"></i>
                            <p>No versions yet. Upload your first version to get started.</p>
                        </div>
                    `}
                </div>
            </div>
        `;

        modal.classList.remove('hidden');
    }

    hideProjectDetailsModal() {
        document.getElementById('project-details-modal').classList.add('hidden');
    }

    async viewResults(versionId) {
        // Navigate to results page with version ID
        window.location.href = `/results?version_id=${versionId}`;
    }

    showProjectMenu(projectId) {
        const project = this.projects.find(p => p.id === projectId);
        if (!project) return;

        // Create context menu
        const menu = document.createElement('div');
        menu.className = 'absolute right-0 mt-2 w-48 bg-white rounded-md shadow-lg z-10 border';
        menu.innerHTML = `
            <div class="py-1">
                <button onclick="projectsManager.editProject(${projectId})" 
                        class="block w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100">
                    <i class="fas fa-edit mr-2"></i>Edit Project
                </button>
                <button onclick="projectsManager.duplicateProject(${projectId})" 
                        class="block w-full text-left px-4 py-2 text-sm text-gray-700 hover:bg-gray-100">
                    <i class="fas fa-copy mr-2"></i>Duplicate Project
                </button>
                <hr class="my-1">
                <button onclick="projectsManager.confirmDeleteProject(${projectId})" 
                        class="block w-full text-left px-4 py-2 text-sm text-red-600 hover:bg-red-50">
                    <i class="fas fa-trash mr-2"></i>Delete Project
                </button>
            </div>
        `;

        // Position and show menu
        const button = event.target.closest('button');
        const rect = button.getBoundingClientRect();
        menu.style.position = 'fixed';
        menu.style.top = `${rect.bottom + 5}px`;
        menu.style.right = `${window.innerWidth - rect.right}px`;

        document.body.appendChild(menu);

        // Close menu when clicking outside
        const closeMenu = (e) => {
            if (!menu.contains(e.target)) {
                menu.remove();
                document.removeEventListener('click', closeMenu);
            }
        };
        setTimeout(() => document.addEventListener('click', closeMenu), 100);
    }

    editProject(projectId) {
        const project = this.projects.find(p => p.id === projectId);
        if (!project) return;

        // Show edit modal
        const modal = document.createElement('div');
        modal.className = 'fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50';
        modal.innerHTML = `
            <div class="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
                <div class="mt-3">
                    <h3 class="text-lg font-medium text-gray-900 mb-4">Edit Project</h3>
                    <form id="edit-project-form">
                        <div class="mb-4">
                            <label class="block text-sm font-medium text-gray-700 mb-2">Project Name *</label>
                            <input type="text" id="edit-project-name" value="${CommonUtils.escapeHtml(project.name)}" 
                                   class="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                                   required maxlength="100" pattern="[a-zA-Z0-9\\s\\-_]+">
                            <div class="text-red-500 text-sm mt-1 hidden" id="edit-name-error"></div>
                        </div>
                        <div class="mb-4">
                            <label class="block text-sm font-medium text-gray-700 mb-2">Description</label>
                            <textarea id="edit-project-description" rows="3" 
                                      class="w-full border border-gray-300 rounded-md px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
                                      maxlength="500">${CommonUtils.escapeHtml(project.description || '')}</textarea>
                            <div class="text-gray-500 text-sm mt-1">
                                <span id="edit-desc-count">${(project.description || '').length}</span>/500 characters
                            </div>
                        </div>
                        <div class="flex justify-end space-x-3">
                            <button type="button" onclick="this.closest('.fixed').remove()" 
                                    class="bg-gray-300 hover:bg-gray-400 text-gray-700 px-4 py-2 rounded-md">
                                Cancel
                            </button>
                            <button type="submit" 
                                    class="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-md">
                                Update Project
                            </button>
                        </div>
                    </form>
                </div>
            </div>
        `;

        document.body.appendChild(modal);

        // Add input validation
        this.setupProjectFormValidation('edit-project-form', 'edit-project-name', 'edit-project-description', 'edit-name-error', 'edit-desc-count');

        // Handle form submission
        document.getElementById('edit-project-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const name = document.getElementById('edit-project-name').value.trim();
            const description = document.getElementById('edit-project-description').value.trim();
            
            if (!this.validateProjectName(name, 'edit-name-error')) return;

            try {
                const data = await CommonUtils.apiCall(`/api/projects/${projectId}`, 'PUT', {
                    name: name,
                    description: description
                });

                if (data.success) {
                    modal.remove();
                    await this.loadProjects();
                    CommonUtils.showNotification('Project updated successfully', 'success');
                } else {
                    CommonUtils.showNotification(data.error || 'Failed to update project', 'error');
                }
            } catch (error) {
                CommonUtils.showNotification('Failed to update project', 'error');
            }
        });
    }

    confirmDeleteProject(projectId) {
        const project = this.projects.find(p => p.id === projectId);
        if (!project) return;

        // Show confirmation modal
        const modal = document.createElement('div');
        modal.className = 'fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50';
        modal.innerHTML = `
            <div class="relative top-20 mx-auto p-5 border w-96 shadow-lg rounded-md bg-white">
                <div class="mt-3 text-center">
                    <div class="mx-auto flex items-center justify-center h-12 w-12 rounded-full bg-red-100 mb-4">
                        <i class="fas fa-exclamation-triangle text-red-600 text-xl"></i>
                    </div>
                    <h3 class="text-lg font-medium text-gray-900 mb-2">Delete Project</h3>
                    <p class="text-sm text-gray-500 mb-4">
                        Are you sure you want to delete "<strong>${CommonUtils.escapeHtml(project.name)}</strong>"? 
                        This will permanently delete all versions and scan results. This action cannot be undone.
                    </p>
                    <div class="flex justify-center space-x-3">
                        <button onclick="this.closest('.fixed').remove()" 
                                class="bg-gray-300 hover:bg-gray-400 text-gray-700 px-4 py-2 rounded-md">
                            Cancel
                        </button>
                        <button onclick="projectsManager.deleteProject(${projectId}); this.closest('.fixed').remove()" 
                                class="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-md">
                            Delete Project
                        </button>
                    </div>
                </div>
            </div>
        `;

        document.body.appendChild(modal);
    }

    async deleteProject(projectId) {
        try {
            const data = await CommonUtils.apiCall(`/api/projects/${projectId}`, 'DELETE');

            if (data.success) {
                await this.loadProjects();
                CommonUtils.showNotification('Project deleted successfully', 'success');
            } else {
                CommonUtils.showNotification(data.error || 'Failed to delete project', 'error');
            }
        } catch (error) {
            CommonUtils.showNotification('Failed to delete project', 'error');
        }
    }

    setupProjectFormValidation(formId, nameId, descId, errorId, countId) {
        const nameInput = document.getElementById(nameId);
        const descInput = document.getElementById(descId);
        const errorDiv = document.getElementById(errorId);
        const countSpan = document.getElementById(countId);

        // Real-time name validation
        nameInput.addEventListener('input', () => {
            this.validateProjectName(nameInput.value, errorId);
        });

        // Description character count
        descInput.addEventListener('input', () => {
            const length = descInput.value.length;
            countSpan.textContent = length;
            
            if (length > 500) {
                countSpan.className = 'text-red-500 font-medium';
            } else if (length > 450) {
                countSpan.className = 'text-yellow-500 font-medium';
            } else {
                countSpan.className = '';
            }
        });
    }

    validateProjectName(name, errorElementId) {
        const errorDiv = document.getElementById(errorElementId);
        
        if (!name || name.length < 1) {
            errorDiv.textContent = 'Project name is required';
            errorDiv.classList.remove('hidden');
            return false;
        }
        
        if (name.length > 100) {
            errorDiv.textContent = 'Project name must be less than 100 characters';
            errorDiv.classList.remove('hidden');
            return false;
        }
        
        if (!/^[a-zA-Z0-9\s\-_]+$/.test(name)) {
            errorDiv.textContent = 'Project name can only contain letters, numbers, spaces, hyphens, and underscores';
            errorDiv.classList.remove('hidden');
            return false;
        }
        
        errorDiv.classList.add('hidden');
        return true;
    }

    async refreshProjects() {
        await this.loadProjects();
        CommonUtils.showNotification('Projects refreshed', 'success');
    }
}

// Global functions for backward compatibility
function refreshProjects() {
    if (window.projectsManager) {
        window.projectsManager.refreshProjects();
    }
}

function hideUploadModal() {
    if (window.projectsManager) {
        window.projectsManager.hideUploadModal();
    }
}

function hideProjectDetailsModal() {
    if (window.projectsManager) {
        window.projectsManager.hideProjectDetailsModal();
    }
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.projectsManager = new ProjectsManager();
});