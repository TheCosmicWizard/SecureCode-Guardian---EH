from datetime import datetime
import json

class RiskEngine:
    def __init__(self):
        self.severity_weights = {
            'Critical': 10,
            'High': 7,
            'Medium': 4,
            'Low': 1
        }
        
        self.category_weights = {
            'secret': 1.5,      # Secrets are very critical
            'pattern': 1.2,     # Security patterns are important
            'dependency': 1.0,  # Dependencies baseline
            'error': 0.1        # Errors have minimal impact
        }
        
        # Risk thresholds
        self.risk_levels = {
            'Critical': 80,
            'High': 60,
            'Medium': 30,
            'Low': 0
        }
    
    def calculate_base_score(self, findings):
        """Calculate base risk score from findings"""
        if not findings:
            return 0
        
        total_score = 0
        for finding in findings:
            severity = finding.get('severity', 'Low')
            category = finding.get('type', 'error')
            
            base_points = self.severity_weights.get(severity, 1)
            category_multiplier = self.category_weights.get(category, 1.0)
            
            total_score += base_points * category_multiplier
        
        return min(total_score, 100)  # Cap at 100
    
    def apply_modifiers(self, base_score, findings, file_count=0):
        """Apply modifiers to base score"""
        modified_score = base_score
        
        # File count modifier (more files = potentially more risk)
        if file_count > 0:
            file_modifier = min(file_count / 100, 0.2)  # Max 20% increase
            modified_score += modified_score * file_modifier
        
        # Critical finding modifier
        critical_count = sum(1 for f in findings if f.get('severity') == 'Critical')
        if critical_count > 0:
            critical_modifier = min(critical_count * 0.1, 0.5)  # Max 50% increase
            modified_score += modified_score * critical_modifier
        
        # Secret exposure modifier
        secret_count = sum(1 for f in findings if f.get('type') == 'secret')
        if secret_count > 0:
            secret_modifier = min(secret_count * 0.15, 0.3)  # Max 30% increase
            modified_score += modified_score * secret_modifier
        
        # Dependency vulnerability modifier
        dep_vulns = sum(1 for f in findings if f.get('type') == 'dependency' and f.get('subtype') == 'vulnerability')
        if dep_vulns > 0:
            dep_modifier = min(dep_vulns * 0.1, 0.25)  # Max 25% increase
            modified_score += modified_score * dep_modifier
        
        return min(modified_score, 100)  # Cap at 100
    
    def get_risk_level(self, score):
        """Get risk level based on score"""
        if score >= self.risk_levels['Critical']:
            return 'Critical'
        elif score >= self.risk_levels['High']:
            return 'High'
        elif score >= self.risk_levels['Medium']:
            return 'Medium'
        else:
            return 'Low'
    
    def calculate_risk_score(self, findings, file_count=0):
        """Calculate overall risk score"""
        base_score = self.calculate_base_score(findings)
        final_score = self.apply_modifiers(base_score, findings, file_count)
        risk_level = self.get_risk_level(final_score)
        
        return {
            'score': round(final_score, 1),
            'level': risk_level,
            'base_score': round(base_score, 1),
            'modifiers_applied': round(final_score - base_score, 1)
        }
    
    def generate_risk_breakdown(self, findings):
        """Generate detailed risk breakdown"""
        breakdown = {
            'by_severity': {},
            'by_category': {},
            'by_file': {},
            'top_risks': []
        }
        
        # Count by severity
        for finding in findings:
            severity = finding.get('severity', 'Low')
            breakdown['by_severity'][severity] = breakdown['by_severity'].get(severity, 0) + 1
        
        # Count by category
        for finding in findings:
            category = finding.get('type', 'unknown')
            breakdown['by_category'][category] = breakdown['by_category'].get(category, 0) + 1
        
        # Count by file
        for finding in findings:
            file_path = finding.get('file', 'unknown')
            if file_path not in breakdown['by_file']:
                breakdown['by_file'][file_path] = {'count': 0, 'critical': 0, 'high': 0}
            
            breakdown['by_file'][file_path]['count'] += 1
            if finding.get('severity') == 'Critical':
                breakdown['by_file'][file_path]['critical'] += 1
            elif finding.get('severity') == 'High':
                breakdown['by_file'][file_path]['high'] += 1
        
        # Top risks (Critical and High severity)
        top_risks = [f for f in findings if f.get('severity') in ['Critical', 'High']]
        top_risks.sort(key=lambda x: (
            self.severity_weights.get(x.get('severity', 'Low'), 0),
            self.category_weights.get(x.get('type', 'error'), 0)
        ), reverse=True)
        
        breakdown['top_risks'] = top_risks[:10]  # Top 10 risks
        
        return breakdown
    
    def generate_recommendations(self, findings, risk_score):
        """Generate security recommendations"""
        recommendations = []
        
        # Critical findings recommendations
        critical_findings = [f for f in findings if f.get('severity') == 'Critical']
        if critical_findings:
            recommendations.append({
                'priority': 'Critical',
                'title': 'Address Critical Security Issues',
                'description': f'Found {len(critical_findings)} critical security issues that require immediate attention.',
                'actions': [
                    'Review and fix all critical vulnerabilities',
                    'Remove or secure exposed secrets',
                    'Update vulnerable dependencies'
                ]
            })
        
        # Secret exposure recommendations
        secret_findings = [f for f in findings if f.get('type') == 'secret']
        if secret_findings:
            recommendations.append({
                'priority': 'High',
                'title': 'Secure Exposed Secrets',
                'description': f'Found {len(secret_findings)} exposed secrets in your codebase.',
                'actions': [
                    'Move secrets to environment variables',
                    'Use secret management services',
                    'Rotate compromised credentials',
                    'Add secrets to .gitignore'
                ]
            })
        
        # Dependency recommendations
        dep_findings = [f for f in findings if f.get('type') == 'dependency']
        if dep_findings:
            recommendations.append({
                'priority': 'Medium',
                'title': 'Update Dependencies',
                'description': f'Found {len(dep_findings)} dependency issues.',
                'actions': [
                    'Update vulnerable packages to latest versions',
                    'Remove deprecated dependencies',
                    'Set up automated dependency scanning',
                    'Use dependency lock files'
                ]
            })
        
        # Pattern-based recommendations
        pattern_findings = [f for f in findings if f.get('type') == 'pattern']
        if pattern_findings:
            recommendations.append({
                'priority': 'Medium',
                'title': 'Fix Security Patterns',
                'description': f'Found {len(pattern_findings)} insecure coding patterns.',
                'actions': [
                    'Implement input validation and sanitization',
                    'Use parameterized queries for database operations',
                    'Enable CSRF protection',
                    'Use secure cryptographic algorithms'
                ]
            })
        
        # General recommendations based on risk level
        if risk_score['level'] == 'Critical':
            recommendations.insert(0, {
                'priority': 'Critical',
                'title': 'Immediate Security Review Required',
                'description': 'Your project has a critical risk score. Immediate action is required.',
                'actions': [
                    'Conduct thorough security review',
                    'Consider security audit by experts',
                    'Implement security testing in CI/CD',
                    'Create incident response plan'
                ]
            })
        
        return recommendations
    
    def generate_trend_analysis(self, current_findings, previous_findings=None):
        """Generate trend analysis comparing current vs previous scan"""
        if not previous_findings:
            return {
                'status': 'baseline',
                'message': 'This is your first scan - establishing security baseline'
            }
        
        current_score = self.calculate_risk_score(current_findings)['score']
        previous_score = self.calculate_risk_score(previous_findings)['score']
        
        score_change = current_score - previous_score
        
        current_critical = len([f for f in current_findings if f.get('severity') == 'Critical'])
        previous_critical = len([f for f in previous_findings if f.get('severity') == 'Critical'])
        
        if score_change < -5:
            status = 'improved'
            message = f'Security improved! Risk score decreased by {abs(score_change):.1f} points'
        elif score_change > 5:
            status = 'degraded'
            message = f'Security degraded. Risk score increased by {score_change:.1f} points'
        else:
            status = 'stable'
            message = 'Security status is stable with minimal changes'
        
        return {
            'status': status,
            'message': message,
            'score_change': score_change,
            'critical_change': current_critical - previous_critical,
            'current_score': current_score,
            'previous_score': previous_score
        }
    
    def export_risk_report(self, findings, risk_score, file_count=0):
        """Export comprehensive risk report"""
        breakdown = self.generate_risk_breakdown(findings)
        recommendations = self.generate_recommendations(findings, risk_score)
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'total_findings': len(findings),
                'risk_score': risk_score,
                'files_scanned': file_count,
                'risk_level': risk_score['level']
            },
            'breakdown': breakdown,
            'recommendations': recommendations,
            'findings': findings
        }
        
        return report