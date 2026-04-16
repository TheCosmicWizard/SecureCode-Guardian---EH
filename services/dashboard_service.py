"""
Dashboard service - centralized dashboard data management
"""
from database.db_manager import DatabaseManager

class DashboardService:
    """Service for dashboard data and statistics"""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
    
    def get_stats(self):
        """Get comprehensive dashboard statistics with meaningful metrics"""
        try:
            raw_stats = self.db_manager.get_dashboard_stats()
            
            # Validate and clean all numeric values
            validated_stats = {
                'total_projects': self._safe_numeric_value(raw_stats.get('total_projects'), 0),
                'total_issues': self._safe_numeric_value(raw_stats.get('total_issues'), 0),
                'total_scans': self._safe_numeric_value(raw_stats.get('total_scans'), 0),
                'scans_today': self._safe_numeric_value(raw_stats.get('scans_today'), 0),
                'severity_stats': {},
                'recent_scans': [],
                'severity_chart_data': {},
                'version_chart_data': {},
                'risk_metrics': {}
            }
            
            # Validate severity stats
            severity_stats = raw_stats.get('severity_stats', {})
            for severity in ['Critical', 'High', 'Medium', 'Low']:
                validated_stats['severity_stats'][severity] = self._safe_numeric_value(
                    severity_stats.get(severity), 0
                )
            
            # Calculate meaningful risk metrics
            validated_stats['risk_metrics'] = self._calculate_risk_metrics(validated_stats['severity_stats'])
            
            # Validate recent scans
            recent_scans = raw_stats.get('recent_scans', [])
            for scan in recent_scans:
                if isinstance(scan, dict):
                    validated_scan = scan.copy()
                    validated_scan['risk_score'] = self._safe_numeric_value(scan.get('risk_score'), 0)
                    validated_stats['recent_scans'].append(validated_scan)
            
            # Validate chart data
            validated_stats['severity_chart_data'] = self._validate_chart_data(
                raw_stats.get('severity_chart_data', {})
            )
            validated_stats['version_chart_data'] = self._validate_chart_data(
                raw_stats.get('version_chart_data', {})
            )
            
            return validated_stats
            
        except Exception as e:
            import traceback
            traceback.print_exc()
            # Return fallback data on error
            fallback_data = {
                'total_projects': 0,
                'total_issues': 0,
                'total_scans': 0,
                'scans_today': 0,
                'severity_stats': {'Critical': 0, 'High': 0, 'Medium': 0, 'Low': 0},
                'recent_scans': [],
                'severity_chart_data': {'labels': ['No Data'], 'values': [1]},
                'version_chart_data': {'labels': ['No Data'], 'values': [0]},
                'risk_metrics': {
                    'security_score': 100,
                    'risk_level': 'Low',
                    'risk_indicator': 'green',
                    'total_critical_high': 0,
                    'improvement_trend': 'stable'
                }
            }
            return fallback_data
    
    def _safe_numeric_value(self, value, default=0):
        """Safely convert value to numeric, preventing NaN and None"""
        try:
            if value is None:
                return default
            
            # Convert to float first
            num_val = float(value)
            
            # Check for NaN or infinity
            import math
            if not (num_val == num_val) or not math.isfinite(num_val):
                return default
            
            return max(0, num_val)  # Ensure non-negative
        except (ValueError, TypeError):
            return default
    
    def _validate_chart_data(self, chart_data):
        """Validate and clean chart data to prevent NaN values"""
        if not isinstance(chart_data, dict):
            return {'labels': ['No Data'], 'values': [0]}
        
        # Validate labels
        labels = chart_data.get('labels', [])
        if not isinstance(labels, list) or not labels:
            labels = ['No Data']
        
        # Validate and clean values
        values = chart_data.get('values', [])
        if not isinstance(values, list):
            values = [0]
        
        # Clean each value
        cleaned_values = []
        for value in values:
            cleaned_values.append(self._safe_numeric_value(value, 0))
        
        # Ensure we have at least one value
        if not cleaned_values:
            cleaned_values = [0]
        
        # Ensure labels and values have same length
        while len(labels) < len(cleaned_values):
            labels.append(f'Item {len(labels) + 1}')
        while len(cleaned_values) < len(labels):
            cleaned_values.append(0)
        
        return {
            'labels': labels,
            'values': cleaned_values
        }
    
    def _calculate_risk_metrics(self, severity_stats):
        """Calculate meaningful risk metrics and security score"""
        try:
            critical = max(0, severity_stats.get('Critical', 0))
            high = max(0, severity_stats.get('High', 0))
            medium = max(0, severity_stats.get('Medium', 0))
            low = max(0, severity_stats.get('Low', 0))
            
            total_issues = critical + high + medium + low
            
            # Calculate weighted security score (0-100, higher is better)
            if total_issues == 0:
                security_score = 100
                risk_level = 'Low'
                risk_indicator = 'green'
            else:
                # Weighted scoring: Critical=10, High=7, Medium=4, Low=1
                weighted_score = (critical * 10) + (high * 7) + (medium * 4) + (low * 1)
                max_possible = total_issues * 10
                
                # Calculate risk percentage (0-100, higher is worse)
                risk_percentage = (weighted_score / max_possible) * 100
                
                # Convert to security score (0-100, higher is better)
                security_score = max(0, min(100, 100 - risk_percentage))
                
                # Determine risk level and indicator
                if security_score >= 80:
                    risk_level = 'Low'
                    risk_indicator = 'green'
                elif security_score >= 60:
                    risk_level = 'Medium'
                    risk_indicator = 'yellow'
                elif security_score >= 30:
                    risk_level = 'High'
                    risk_indicator = 'orange'
                else:
                    risk_level = 'Critical'
                    risk_indicator = 'red'
            
            # Calculate critical + high issues for priority focus
            total_critical_high = critical + high
            
            # Simple trend analysis (could be enhanced with historical data)
            if total_critical_high == 0:
                improvement_trend = 'excellent'
            elif total_critical_high <= 2:
                improvement_trend = 'good'
            elif total_critical_high <= 5:
                improvement_trend = 'needs_attention'
            else:
                improvement_trend = 'critical'
            
            return {
                'security_score': round(security_score, 1),
                'risk_level': risk_level,
                'risk_indicator': risk_indicator,
                'total_critical_high': total_critical_high,
                'improvement_trend': improvement_trend,
                'breakdown': {
                    'critical': critical,
                    'high': high,
                    'medium': medium,
                    'low': low,
                    'total': total_issues
                }
            }
            
        except Exception as e:
            # Return safe defaults on error
            return {
                'security_score': 100,
                'risk_level': 'Low',
                'risk_indicator': 'green',
                'total_critical_high': 0,
                'improvement_trend': 'stable',
                'breakdown': {'critical': 0, 'high': 0, 'medium': 0, 'low': 0, 'total': 0}
            }
    
    def get_project_summary(self, project_id):
        """Get summary for a specific project"""
        try:
            project = self.db_manager.get_project_by_id(project_id)
            if not project:
                return None
            
            versions = self.db_manager.get_project_versions(project_id)
            
            # Calculate project statistics
            total_issues = 0
            severity_counts = {'Critical': 0, 'High': 0, 'Medium': 0, 'Low': 0}
            
            for version in versions:
                total_issues += version.get('issue_count', 0)
                # Add severity breakdown if available
            
            return {
                'project': project,
                'versions': versions,
                'total_issues': total_issues,
                'severity_breakdown': severity_counts,
                'version_count': len(versions)
            }
        except Exception as e:
            raise Exception(f"Failed to get project summary: {str(e)}")
    
    def get_recent_activity(self, limit=10):
        """Get recent scan activity"""
        try:
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT p.name as project_name, pv.version, pv.scan_status,
                           pv.risk_score, pv.created_at, pv.id as version_id
                    FROM project_versions pv
                    JOIN projects p ON pv.project_id = p.id
                    ORDER BY pv.created_at DESC
                    LIMIT ?
                """, (limit,))
                
                return [dict(row) for row in cursor.fetchall()]
        except Exception as e:
            return []
    
    def get_system_health(self):
        """Get system health metrics"""
        try:
            import os
            import psutil
            
            # Get basic system info
            cpu_count = os.cpu_count() or 1
            memory = psutil.virtual_memory()
            
            # Get database stats
            with self.db_manager.get_connection() as conn:
                cursor = conn.cursor()
                
                # Count total records
                cursor.execute("SELECT COUNT(*) as count FROM projects")
                project_count = cursor.fetchone()['count']
                
                cursor.execute("SELECT COUNT(*) as count FROM project_versions")
                version_count = cursor.fetchone()['count']
                
                cursor.execute("SELECT COUNT(*) as count FROM scan_results")
                result_count = cursor.fetchone()['count']
            
            return {
                'system': {
                    'cpu_cores': cpu_count,
                    'memory_total_gb': round(memory.total / (1024**3), 2),
                    'memory_available_gb': round(memory.available / (1024**3), 2),
                    'memory_usage_percent': memory.percent
                },
                'database': {
                    'projects': project_count,
                    'versions': version_count,
                    'scan_results': result_count
                }
            }
        except ImportError:
            # Fallback without psutil
            return {
                'system': {
                    'cpu_cores': os.cpu_count() or 1,
                    'memory_info': 'Not available'
                },
                'database': {
                    'projects': 0,
                    'versions': 0,
                    'scan_results': 0
                }
            }
        except Exception as e:
            return {'error': str(e)}