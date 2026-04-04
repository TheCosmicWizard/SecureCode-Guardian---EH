-- SecureCode Guardian Database Schema

CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS project_versions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    version TEXT NOT NULL,
    file_path TEXT NOT NULL,
    scan_status TEXT DEFAULT 'pending',
    risk_score INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects (id),
    UNIQUE(project_id, version)
);

CREATE TABLE IF NOT EXISTS scan_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    version_id INTEGER NOT NULL,
    issue_type TEXT NOT NULL,
    severity TEXT NOT NULL,
    file_path TEXT NOT NULL,
    line_number INTEGER,
    description TEXT NOT NULL,
    details TEXT,
    status TEXT DEFAULT 'open',
    issue_status TEXT DEFAULT 'new', -- new, existing, resolved
    issue_hash TEXT, -- unique identifier for issue matching
    introduced_version_id INTEGER, -- version where issue was first found
    resolved_version_id INTEGER, -- version where issue was resolved
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (version_id) REFERENCES project_versions (id),
    FOREIGN KEY (introduced_version_id) REFERENCES project_versions (id),
    FOREIGN KEY (resolved_version_id) REFERENCES project_versions (id)
);

-- Table for tracking issue lifecycle across versions
CREATE TABLE IF NOT EXISTS issue_tracking (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    issue_hash TEXT NOT NULL,
    issue_type TEXT NOT NULL,
    severity TEXT NOT NULL,
    file_path TEXT NOT NULL,
    line_number INTEGER,
    description TEXT NOT NULL,
    first_seen_version_id INTEGER NOT NULL,
    last_seen_version_id INTEGER,
    resolved_version_id INTEGER,
    status TEXT DEFAULT 'active', -- active, resolved
    occurrence_count INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects (id),
    FOREIGN KEY (first_seen_version_id) REFERENCES project_versions (id),
    FOREIGN KEY (last_seen_version_id) REFERENCES project_versions (id),
    FOREIGN KEY (resolved_version_id) REFERENCES project_versions (id),
    UNIQUE(project_id, issue_hash)
);

-- Table for version comparisons
CREATE TABLE IF NOT EXISTS version_comparisons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    base_version_id INTEGER NOT NULL,
    compare_version_id INTEGER NOT NULL,
    new_issues_count INTEGER DEFAULT 0,
    existing_issues_count INTEGER DEFAULT 0,
    resolved_issues_count INTEGER DEFAULT 0,
    comparison_data TEXT, -- JSON data with detailed comparison
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects (id),
    FOREIGN KEY (base_version_id) REFERENCES project_versions (id),
    FOREIGN KEY (compare_version_id) REFERENCES project_versions (id),
    UNIQUE(base_version_id, compare_version_id)
);

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_project_versions_project_id ON project_versions(project_id);
CREATE INDEX IF NOT EXISTS idx_scan_results_version_id ON scan_results(version_id);
CREATE INDEX IF NOT EXISTS idx_scan_results_severity ON scan_results(severity);
CREATE INDEX IF NOT EXISTS idx_scan_results_status ON scan_results(status);
CREATE INDEX IF NOT EXISTS idx_scan_results_issue_hash ON scan_results(issue_hash);
CREATE INDEX IF NOT EXISTS idx_scan_results_issue_status ON scan_results(issue_status);
CREATE INDEX IF NOT EXISTS idx_issue_tracking_project_id ON issue_tracking(project_id);
CREATE INDEX IF NOT EXISTS idx_issue_tracking_hash ON issue_tracking(issue_hash);
CREATE INDEX IF NOT EXISTS idx_issue_tracking_status ON issue_tracking(status);
CREATE INDEX IF NOT EXISTS idx_version_comparisons_project ON version_comparisons(project_id);
CREATE INDEX IF NOT EXISTS idx_version_comparisons_versions ON version_comparisons(base_version_id, compare_version_id);