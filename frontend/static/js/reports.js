/**
 * Reports page functionality - Simplified and optimized
 */

// Global variables
let currentProjects = [];
let isLoading = false;

/**
 * Initialize reports page
 */
function initReports() {
    console.log('Reports page initialized');
    loadProjects();
}

/**
 * Load projects for reports
 */
async function loadProjects() {
    try {
        isLoading = true;
        const response = await CommonUtils.apiCall('/api/projects');
        
        if (response.success) {
            currentProjects = response.data || [];
            renderProjectsList();
        } else {
            showError(document.getElementById('projects-list'), response.error);
        }
    } catch (error) {
        console.error('Failed to load projects:', error);
        showError(document.getElementById('projects-list'), 'Failed to load projects');
    } finally {
        isLoading = false;
    }
}

/**
 * Render projects list
 */
function renderProjectsList() {
    const container = document.getElementById('projects-list');
    if (!container) return;

    if (currentProjects.length === 0) {
        container.innerHTML = `
            <div class="text-center py-12">
                <i class="fas fa-folder-open text-gray-400 text-4xl mb-4"></i>
                <h3 class="text-lg font-medium text-gray-900 mb-2">No projects found</h3>
                <p class="text-gray-500">Create a project first to generate reports</p>
            </div>
        `;
        return;
    }

    container.innerHTML = currentProjects.map(project => `
        <div class="bg-white rounded-lg shadow hover:shadow-md transition-shadow p-6">
            <div class="flex items-center justify-between mb-4">
                <h3 class="text-lg font-medium text-gray-900">${CommonUtils.escapeHtml(project.name)}</h3>
                <span class="text-sm text-gray-500">${project.version_count || 0} versions</span>
            </div>
            
            ${project.description ? `
                <p class="text-gray-600 text-sm mb-4">${CommonUtils.escapeHtml(project.description)}</p>
            ` : ''}
            
            <div class="flex items-center justify-between">
                <div class="text-sm text-gray-500">
                    Last updated: ${CommonUtils.formatDate(new Date(project.updated_at || project.created_at))}
                </div>
                <button onclick="generateProjectReport(${project.id})" 
                        class="bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-md text-sm font-medium">
                    <i class="fas fa-file-pdf mr-2"></i>Generate Report
                </button>
            </div>
        </div>
    `).join('');
}

/**
 * Generate report for project
 */
async function generateProjectReport(projectId) {
    try {
        CommonUtils.showToast('Generating project report...', 'info');
        
        // Get latest version for the project
        const versionsResponse = await CommonUtils.apiCall(`/api/projects/${projectId}/versions`);
        
        if (!versionsResponse.success || !versionsResponse.data.length) {
            CommonUtils.showToast('No scan results found for this project', 'warning');
            return;
        }
        
        const latestVersion = versionsResponse.data[0];
        
        // Generate report for latest version
        const response = await fetch(`/api/reports/version/${latestVersion.id}`);
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `security_report_${latestVersion.version}.pdf`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);
            
            CommonUtils.showToast('Report downloaded successfully!', 'success');
        } else {
            throw new Error('Failed to generate report');
        }
    } catch (error) {
        console.error('Report generation failed:', error);
        CommonUtils.showToast('Failed to generate report: ' + error.message, 'error');
    }
}

/**
 * Show error state
 */
function showError(element, message = 'An error occurred') {
    if (element) {
        element.innerHTML = `
            <div class="text-center py-8">
                <i class="fas fa-exclamation-triangle text-red-400 text-3xl mb-4"></i>
                <p class="text-red-500">${message}</p>
                <button onclick="loadProjects()" class="mt-4 bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg text-sm font-medium transition-colors">
                    <i class="fas fa-retry mr-2"></i>Retry
                </button>
            </div>
        `;
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    if (document.getElementById('projects-list')) {
        initReports();
    }
});