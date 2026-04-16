"""
Report generation service
"""
import os
from datetime import datetime
from math import isfinite
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from database.db_manager import DatabaseManager
from services.result_service import ResultService

class ReportService:
    """Service for report generation"""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.result_service = ResultService()  # Use reusable result service
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
        
        # Color scheme
        self.colors = {
            'primary': HexColor('#1e40af'),
            'secondary': HexColor('#3b82f6'),
            'success': HexColor('#10b981'),
            'warning': HexColor('#f59e0b'),
            'danger': HexColor('#ef4444'),
            'dark': HexColor('#1f2937'),
            'light': HexColor('#f9fafb')
        }
    
    def setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=24,
            spaceAfter=30,
            textColor=HexColor('#1e40af'),
            alignment=TA_CENTER
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=12,
            textColor=HexColor('#1f2937'),
            borderWidth=1,
            borderColor=HexColor('#e5e7eb'),
            borderPadding=8,
            backColor=HexColor('#f9fafb')
        ))
        
        # Subsection style
        self.styles.add(ParagraphStyle(
            name='SubSection',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=8,
            textColor=HexColor('#374151')
        ))
    
    def generate_report(self, version_id):
        """
        Main report generation method called by API routes
        Returns dict with success status and file info
        """
        try:
            # Validate version exists
            exists, error = self.result_service.validate_version_exists(version_id)
            if not exists:
                return {
                    'success': False,
                    'error': error
                }
            
            # Generate PDF report
            file_path = self.generate_pdf_report(version_id)
            
            # Extract filename for response
            filename = os.path.basename(file_path)
            
            return {
                'success': True,
                'file_path': file_path,
                'filename': filename
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_version_info(self, version_id):
        """Get version information for report generation"""
        try:
            version_info = self.db_manager.get_version_by_id(version_id)
            if not version_info:
                raise FileNotFoundError('Version not found')
            return version_info
        except Exception as e:
            raise FileNotFoundError('Version not found')
    
    def _safe_numeric_value(self, value, default=0):
        """Safely convert value to numeric, preventing NaN and None"""
        try:
            if value is None:
                return default
            
            # Convert to float first
            num_val = float(value)
            
            # Check for NaN or infinity using math.isfinite
            if not isfinite(num_val):
                return default
            
            return max(0, num_val)  # Ensure non-negative
        except (ValueError, TypeError):
            return default
    
    def generate_pdf_report(self, version_id):
        """Generate PDF report for a version with comprehensive error handling"""
        try:
            # Use reusable result service to get data
            result_data = self.result_service.get_results_for_report(version_id)
            
            if not result_data['success']:
                raise ValueError(result_data['error'])
            
            # Extract data from result service
            results = result_data['results']
            version_info = result_data['version_info']
            
            # Validate data
            if not version_info:
                raise ValueError("Version information not found")
            
            # Ensure version info has safe numeric values
            version_info['risk_score'] = self._safe_numeric_value(version_info.get('risk_score'), 0)
            
            # Create reports directory
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_dir)
            reports_dir = os.path.join(project_root, 'reports')
            os.makedirs(reports_dir, exist_ok=True)
            
            # Generate filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            version_str = str(version_info.get('version', 'unknown')).replace('/', '_')
            filename = f"security_report_{version_str}_{timestamp}.pdf"
            filepath = os.path.join(reports_dir, filename)
            
            # Create PDF document
            doc = SimpleDocTemplate(
                filepath,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=18
            )
            
            # Build report content
            story = []
            
            # Header
            story.extend(self._create_header(version_info))
            
            # Executive Summary
            story.extend(self._create_executive_summary(results))
            
            # Page break before detailed findings
            if results:
                story.append(PageBreak())
            
            # Detailed Findings with file names and line numbers
            story.extend(self._create_findings_section(results))
            
            # Page break before recommendations
            if results:
                story.append(PageBreak())
            
            # Recommendations
            story.extend(self._create_recommendations(results))
            
            # Footer
            story.append(Spacer(1, 50))
            footer_text = f"Generated by SecureCode Guardian on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            story.append(Paragraph(footer_text, ParagraphStyle(
                name='Footer',
                parent=self.styles['Normal'],
                fontSize=8,
                textColor=HexColor('#6b7280'),
                alignment=TA_CENTER
            )))
            
            # Build PDF
            doc.build(story)
            
            return filepath
            
        except Exception as e:
            # Log the error and re-raise with more context
            import traceback
            traceback.print_exc()
            raise Exception(f"Report generation failed: {str(e)}")
    
    def _create_header(self, version_info):
        """Create report header with safe numeric values"""
        elements = []
        
        # Title
        elements.append(Paragraph("🛡️ Security Analysis Report", self.styles['CustomTitle']))
        elements.append(Spacer(1, 20))
        
        # Project info table with safe values
        risk_score = self._safe_numeric_value(version_info.get('risk_score'), 0)
        
        project_data = [
            ['Project:', str(version_info.get('project_name', 'Unknown'))],
            ['Version:', str(version_info.get('version', 'Unknown'))],
            ['Scan Date:', str(version_info.get('created_at', 'Unknown'))],
            ['Risk Score:', f"{risk_score:.1f}/100"]
        ]
        
        project_table = Table(project_data, colWidths=[2*inch, 4*inch])
        project_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), self.colors['light']),
            ('TEXTCOLOR', (0, 0), (-1, -1), self.colors['dark']),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#e5e7eb'))
        ]))
        
        elements.append(project_table)
        elements.append(Spacer(1, 30))
        
        return elements
    
    def _create_executive_summary(self, findings):
        """Create executive summary with NaN prevention"""
        elements = []
        
        elements.append(Paragraph("Executive Summary", self.styles['SectionHeader']))
        
        # Calculate summary stats with safe numeric handling
        total_findings = max(0, len(findings) if findings else 0)
        severity_counts = {}
        
        for finding in findings:
            severity = finding.get('severity', 'Low')
            if severity:  # Only count non-empty severities
                severity_counts[severity] = severity_counts.get(severity, 0) + 1
        
        # Ensure all severity levels have safe numeric values
        severity_counts = {}
        for severity in ['Critical', 'High', 'Medium', 'Low']:
            count = 0
            for finding in findings:
                if finding.get('severity') == severity:
                    count += 1
            severity_counts[severity] = max(0, count)  # Ensure non-negative
        
        # Summary text with safe numeric handling
        if total_findings == 0:
            summary_text = "✅ Excellent! No security issues were found in this scan."
        else:
            critical_count = max(0, severity_counts.get('Critical', 0))
            high_count = max(0, severity_counts.get('High', 0))
            
            if critical_count > 0:
                summary_text = f"⚠️ <b>CRITICAL:</b> {critical_count} critical security issues require immediate attention. "
            elif high_count > 0:
                summary_text = f"⚠️ <b>HIGH PRIORITY:</b> {high_count} high-severity issues found. "
            else:
                summary_text = "ℹ️ Security issues found but no critical vulnerabilities detected. "
            
            summary_text += f"Total findings: {total_findings}"
        
        elements.append(Paragraph(summary_text, self.styles['Normal']))
        elements.append(Spacer(1, 20))
        
        # Summary table with NaN prevention
        if total_findings > 0:
            summary_data = [['Severity', 'Count', 'Percentage']]
            
            for severity in ['Critical', 'High', 'Medium', 'Low']:
                count = max(0, severity_counts.get(severity, 0))
                
                # CRITICAL FIX: Prevent division by zero and NaN
                if total_findings > 0:
                    percentage_val = (count / total_findings) * 100
                    # Ensure percentage is a valid number
                    if not (percentage_val == percentage_val) or not isfinite(percentage_val):  # Check for NaN/Infinity
                        percentage_val = 0.0
                    percentage = f"{percentage_val:.1f}%"
                else:
                    percentage = "0.0%"
                
                summary_data.append([severity, str(count), percentage])
            
            summary_table = Table(summary_data, colWidths=[2*inch, 1*inch, 1.5*inch])
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), self.colors['primary']),
                ('TEXTCOLOR', (0, 0), (-1, 0), white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('GRID', (0, 0), (-1, -1), 1, HexColor('#e5e7eb'))
            ]))
            
            elements.append(summary_table)
        
        elements.append(Spacer(1, 30))
        return elements
    
    def _create_findings_section(self, findings):
        """Create detailed findings section"""
        elements = []
        
        if not findings:
            elements.append(Paragraph("No Security Issues Found", self.styles['SectionHeader']))
            elements.append(Paragraph("🎉 Great job! Your code appears to be secure.", self.styles['Normal']))
            return elements
        
        elements.append(Paragraph("Detailed Security Findings", self.styles['SectionHeader']))
        
        # Group findings by severity
        severity_groups = {}
        for finding in findings:
            severity = finding.get('severity', 'Low')
            if severity not in severity_groups:
                severity_groups[severity] = []
            severity_groups[severity].append(finding)
        
        # Process each severity group
        for severity in ['Critical', 'High', 'Medium', 'Low']:
            if severity in severity_groups:
                elements.append(Paragraph(f"{severity} Severity Issues", self.styles['SubSection']))
                
                for i, finding in enumerate(severity_groups[severity], 1):
                    elements.extend(self._create_finding_detail(finding, i))
                
                elements.append(Spacer(1, 20))
        
        return elements
    
    def _create_finding_detail(self, finding, index):
        """Create detailed finding information with file name and line number"""
        elements = []
        
        # Finding header
        title = f"{index}. {finding.get('type', 'Unknown').replace('_', ' ').title()}"
        elements.append(Paragraph(title, self.styles['Heading3']))
        
        # Finding details with file name and line number prominently displayed
        file_name = finding.get('file_name', finding.get('file', 'Unknown'))
        line_display = finding.get('line_display', finding.get('line', 'N/A'))
        
        details = [
            f"<b>📁 File:</b> {file_name}",
            f"<b>📍 Line:</b> {line_display}",
            f"<b>⚠️ Severity:</b> {finding.get('severity', 'Unknown')}",
            f"<b>🔍 Description:</b> {finding.get('description', 'No description available')}"
        ]
        
        # Add full file path if different from file name
        full_path = finding.get('file_path', finding.get('file', ''))
        if full_path and full_path != file_name:
            details.insert(1, f"<b>📂 Full Path:</b> <font size='8'>{full_path}</font>")
        
        for detail in details:
            elements.append(Paragraph(detail, self.styles['Normal']))
        
        elements.append(Spacer(1, 12))
        return elements
    
    def _create_recommendations(self, findings):
        """Create recommendations section"""
        elements = []
        
        elements.append(Paragraph("Security Recommendations", self.styles['SectionHeader']))
        
        if not findings:
            elements.append(Paragraph("Continue following security best practices to maintain your secure codebase.", self.styles['Normal']))
            return elements
        
        # General recommendations
        recommendations = [
            "🔐 <b>Immediate Actions:</b> Address all Critical and High severity issues first",
            "🔍 <b>Code Review:</b> Implement peer code reviews focusing on security",
            "🛡️ <b>Security Training:</b> Ensure team members are trained on secure coding practices",
            "🔄 <b>Regular Scanning:</b> Integrate security scanning into your CI/CD pipeline",
            "📚 <b>Documentation:</b> Document security policies and procedures"
        ]
        
        for rec in recommendations:
            elements.append(Paragraph(rec, self.styles['Normal']))
            elements.append(Spacer(1, 8))
        
        return elements