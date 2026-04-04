import os
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, black, white
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.platypus.flowables import HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

class ReportService:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
        
        # Color scheme
        self.colors = {
            'primary': HexColor('#1f2937'),
            'secondary': HexColor('#374151'),
            'accent': HexColor('#3b82f6'),
            'critical': HexColor('#dc2626'),
            'high': HexColor('#ea580c'),
            'medium': HexColor('#d97706'),
            'low': HexColor('#65a30d'),
            'success': HexColor('#16a34a'),
            'background': HexColor('#f9fafb')
        }
    
    def setup_custom_styles(self):
        """Setup custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            textColor=HexColor('#1f2937'),
            alignment=TA_CENTER
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceBefore=20,
            spaceAfter=12,
            textColor=HexColor('#374151'),
            borderWidth=1,
            borderColor=HexColor('#e5e7eb'),
            borderPadding=8
        ))
        
        self.styles.add(ParagraphStyle(
            name='FindingTitle',
            parent=self.styles['Heading3'],
            fontSize=12,
            spaceBefore=10,
            spaceAfter=6,
            textColor=HexColor('#1f2937')
        ))
        
        self.styles.add(ParagraphStyle(
            name='CodeBlock',
            parent=self.styles['Code'],
            fontSize=9,
            fontName='Courier',
            backgroundColor=HexColor('#f3f4f6'),
            borderWidth=1,
            borderColor=HexColor('#d1d5db'),
            borderPadding=8,
            leftIndent=20,
            rightIndent=20
        ))
    
    def get_severity_color(self, severity):
        """Get color for severity level"""
        return {
            'Critical': self.colors['critical'],
            'High': self.colors['high'],
            'Medium': self.colors['medium'],
            'Low': self.colors['low']
        }.get(severity, black)
    
    def create_header(self, version_info):
        """Create report header"""
        elements = []
        
        # Title
        title = Paragraph("🛡️ SecureCode Guardian", self.styles['CustomTitle'])
        elements.append(title)
        
        subtitle = Paragraph("Security Analysis Report", self.styles['Heading2'])
        elements.append(subtitle)
        elements.append(Spacer(1, 20))
        
        # Project info table
        project_data = [
            ['Project:', version_info.get('project_name', 'Unknown')],
            ['Version:', version_info.get('version', 'Unknown')],
            ['Scan Date:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
            ['Risk Score:', f"{version_info.get('risk_score', 0)}/100"]
        ]
        
        project_table = Table(project_data, colWidths=[2*inch, 4*inch])
        project_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), self.colors['background']),
            ('TEXTCOLOR', (0, 0), (-1, -1), black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#e5e7eb'))
        ]))
        
        elements.append(project_table)
        elements.append(Spacer(1, 30))
        
        return elements
    
    def create_executive_summary(self, findings):
        """Create executive summary"""
        elements = []
        
        elements.append(Paragraph("Executive Summary", self.styles['SectionHeader']))
        
        # Calculate summary stats
        total_findings = len(findings)
        severity_counts = {}
        type_counts = {}
        
        for finding in findings:
            severity = finding.get('severity', 'Low')
            finding_type = finding.get('type', 'unknown')
            
            severity_counts[severity] = severity_counts.get(severity, 0) + 1
            type_counts[finding_type] = type_counts.get(finding_type, 0) + 1
        
        # Summary text
        if total_findings == 0:
            summary_text = "✅ Excellent! No security issues were found in this scan."
        else:
            critical_count = severity_counts.get('Critical', 0)
            high_count = severity_counts.get('High', 0)
            
            if critical_count > 0:
                summary_text = f"⚠️ <b>CRITICAL:</b> {critical_count} critical security issues require immediate attention. "
            elif high_count > 0:
                summary_text = f"⚠️ <b>HIGH PRIORITY:</b> {high_count} high-severity issues found. "
            else:
                summary_text = "ℹ️ Security issues found but no critical vulnerabilities detected. "
            
            summary_text += f"Total findings: {total_findings}"
        
        elements.append(Paragraph(summary_text, self.styles['Normal']))
        elements.append(Spacer(1, 20))
        
        # Summary table
        if total_findings > 0:
            summary_data = [['Severity', 'Count', 'Percentage']]
            
            for severity in ['Critical', 'High', 'Medium', 'Low']:
                count = severity_counts.get(severity, 0)
                percentage = f"{(count/total_findings)*100:.1f}%" if total_findings > 0 else "0%"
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
            
            # Color code severity rows
            for i, severity in enumerate(['Critical', 'High', 'Medium', 'Low'], 1):
                color = self.get_severity_color(severity)
                summary_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, i), (0, i), color),
                    ('TEXTCOLOR', (0, i), (0, i), white)
                ]))
            
            elements.append(summary_table)
        
        elements.append(Spacer(1, 30))
        return elements
    
    def create_findings_section(self, findings):
        """Create detailed findings section"""
        elements = []
        
        if not findings:
            elements.append(Paragraph("No security issues found! 🎉", self.styles['SectionHeader']))
            return elements
        
        elements.append(Paragraph("Detailed Findings", self.styles['SectionHeader']))
        
        # Group findings by severity
        by_severity = {}
        for finding in findings:
            severity = finding.get('severity', 'Low')
            if severity not in by_severity:
                by_severity[severity] = []
            by_severity[severity].append(finding)
        
        # Process each severity level
        for severity in ['Critical', 'High', 'Medium', 'Low']:
            if severity not in by_severity:
                continue
            
            severity_findings = by_severity[severity]
            color = self.get_severity_color(severity)
            
            # Severity header
            severity_header = Paragraph(
                f"{severity} Severity ({len(severity_findings)} issues)",
                ParagraphStyle(
                    name=f'{severity}Header',
                    parent=self.styles['Heading3'],
                    textColor=color,
                    fontSize=14,
                    spaceBefore=20,
                    spaceAfter=10
                )
            )
            elements.append(severity_header)
            
            # Process findings
            for i, finding in enumerate(severity_findings, 1):
                elements.extend(self.create_finding_detail(finding, i))
        
        return elements
    
    def create_finding_detail(self, finding, index):
        """Create detail for a single finding"""
        elements = []
        
        # Finding title
        title_text = f"{index}. {finding.get('description', 'Security Issue')}"
        elements.append(Paragraph(title_text, self.styles['FindingTitle']))
        
        # Finding details table
        details_data = [
            ['File:', finding.get('file', 'Unknown')],
            ['Line:', str(finding.get('line', 'N/A'))],
            ['Type:', finding.get('type', 'Unknown').title()],
            ['Severity:', finding.get('severity', 'Low')]
        ]
        
        details_table = Table(details_data, colWidths=[1*inch, 4*inch])
        details_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), HexColor('#f9fafb')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, HexColor('#e5e7eb'))
        ]))
        
        elements.append(details_table)
        
        # Code context if available
        if finding.get('line_content'):
            elements.append(Spacer(1, 10))
            code_text = f"Code: {finding['line_content']}"
            elements.append(Paragraph(code_text, self.styles['CodeBlock']))
        
        # Additional details
        if finding.get('details'):
            elements.append(Spacer(1, 8))
            details_text = f"Details: {finding['details']}"
            elements.append(Paragraph(details_text, self.styles['Normal']))
        
        elements.append(Spacer(1, 15))
        elements.append(HRFlowable(width="100%", thickness=0.5, color=HexColor('#e5e7eb')))
        elements.append(Spacer(1, 10))
        
        return elements
    
    def create_recommendations(self, findings):
        """Create recommendations section"""
        elements = []
        
        elements.append(Paragraph("Security Recommendations", self.styles['SectionHeader']))
        
        recommendations = []
        
        # Generate recommendations based on findings
        critical_count = len([f for f in findings if f.get('severity') == 'Critical'])
        secret_count = len([f for f in findings if f.get('type') == 'secret'])
        pattern_count = len([f for f in findings if f.get('type') == 'pattern'])
        dep_count = len([f for f in findings if f.get('type') == 'dependency'])
        
        if critical_count > 0:
            recommendations.append("🚨 <b>IMMEDIATE ACTION REQUIRED:</b> Address all critical security vulnerabilities before deployment.")
        
        if secret_count > 0:
            recommendations.append("🔐 <b>Secure Secrets:</b> Remove hardcoded secrets and use environment variables or secret management services.")
        
        if pattern_count > 0:
            recommendations.append("🛡️ <b>Fix Security Patterns:</b> Implement proper input validation, use parameterized queries, and enable security features.")
        
        if dep_count > 0:
            recommendations.append("📦 <b>Update Dependencies:</b> Update vulnerable packages to their latest secure versions.")
        
        # General recommendations
        recommendations.extend([
            "🔍 <b>Regular Scanning:</b> Integrate security scanning into your CI/CD pipeline.",
            "📚 <b>Security Training:</b> Ensure your team follows secure coding practices.",
            "🔄 <b>Continuous Monitoring:</b> Set up automated security monitoring and alerting."
        ])
        
        for rec in recommendations:
            elements.append(Paragraph(f"• {rec}", self.styles['Normal']))
            elements.append(Spacer(1, 8))
        
        return elements
    
    def generate_pdf_report(self, findings, version_info):
        """Generate complete PDF report"""
        # Create reports directory if it doesn't exist
        os.makedirs('reports', exist_ok=True)
        
        # Generate filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"security_report_{version_info.get('version', 'unknown')}_{timestamp}.pdf"
        filepath = os.path.join('reports', filename)
        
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
        story.extend(self.create_header(version_info))
        
        # Executive Summary
        story.extend(self.create_executive_summary(findings))
        
        # Page break before detailed findings
        if findings:
            story.append(PageBreak())
        
        # Detailed Findings
        story.extend(self.create_findings_section(findings))
        
        # Page break before recommendations
        if findings:
            story.append(PageBreak())
        
        # Recommendations
        story.extend(self.create_recommendations(findings))
        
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