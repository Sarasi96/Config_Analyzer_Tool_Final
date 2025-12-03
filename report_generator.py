from pygments import highlight
from pygments.lexers import get_lexer_by_name, guess_lexer_for_filename
from pygments.formatters import HtmlFormatter
from pygments.util import ClassNotFound
import json
from typing import Dict, Any

class ReportGenerator:
    def __init__(self):
        self.formatter = HtmlFormatter(
            style='default',
            linenos=True,
            linenostart=1,
            cssclass='code-highlight'
        )
    
    def generate_html_report(self, analysis: Dict[str, Any], code_content: str) -> str:
        """Generate HTML report with syntax highlighting and analysis results"""
        
        # Get language/config_type for syntax highlighting
        language = analysis.get('config_type', analysis.get('language', 'text')).lower()
        filename = analysis.get('filename', 'config.json')
        
        # Highlight code
        try:
            lexer = get_lexer_by_name(language)
        except ClassNotFound:
            try:
                lexer = guess_lexer_for_filename(filename, code_content)
            except ClassNotFound:
                lexer = get_lexer_by_name('text')
        
        highlighted_code = highlight(code_content, lexer, self.formatter)
        
        # Generate CSS
        css = self.formatter.get_style_defs('.code-highlight')
        
        # Generate HTML
        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>IFS Configuration Review Report - {filename}</title>
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        {css}
        
        /* CSS Variables for Light/Dark Theme */
        :root {{
            /* Light Theme (Default) */
            --bg-primary: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            --bg-secondary: #ffffff;
            --bg-tertiary: #fafafa;
            --bg-hover: #f0f4ff;
            --text-primary: #333333;
            --text-secondary: #666666;
            --text-inverse: #ffffff;
            --border-color: #dddddd;
            --border-light: #e9ecef;
            --shadow: rgba(0, 0, 0, 0.2);
            --shadow-light: rgba(0, 0, 0, 0.1);
            --accent-primary: #667eea;
            --accent-secondary: #764ba2;
            --success: #28a745;
            --danger: #dc3545;
            --warning: #ffc107;
            --info: #17a2b8;
        }}
        
        [data-theme="dark"] {{
            /* Dark Theme */
            --bg-primary: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            --bg-secondary: #1e1e2e;
            --bg-tertiary: #252538;
            --bg-hover: #2d2d44;
            --text-primary: #e0e0e0;
            --text-secondary: #b0b0b0;
            --text-inverse: #ffffff;
            --border-color: #404050;
            --border-light: #353545;
            --shadow: rgba(0, 0, 0, 0.5);
            --shadow-light: rgba(0, 0, 0, 0.3);
            --accent-primary: #7c8ef5;
            --accent-secondary: #9d6ff5;
            --success: #4caf50;
            --danger: #f44336;
            --warning: #ff9800;
            --info: #2196f3;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background: var(--bg-primary);
            color: var(--text-primary);
            transition: background 0.3s ease, color 0.3s ease;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: var(--bg-secondary);
            border-radius: 8px;
            box-shadow: 0 2px 10px var(--shadow);
            overflow: hidden;
            transition: background 0.3s ease;
        }}
        
        .header {{
            background: var(--bg-primary);
            color: var(--text-inverse);
            padding: 30px;
            text-align: center;
        }}
        
        .header h1 {{
            margin: 0;
            font-size: 2.5em;
            font-weight: 300;
        }}
        
        .header .subtitle {{
            margin: 10px 0 0 0;
            opacity: 0.9;
            font-size: 1.1em;
        }}
        
        .summary {{
            padding: 30px;
            border-bottom: 1px solid #e9ecef;
        }}
        
        .score-display {{
            text-align: center;
            margin-bottom: 30px;
        }}
        
        .score-circle {{
            width: 120px;
            height: 120px;
            border-radius: 50%;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 2em;
            font-weight: bold;
            color: white;
            margin-bottom: 15px;
        }}
        
        .score-excellent {{ background: #28a745; }}
        .score-good {{ background: #17a2b8; }}
        .score-fair {{ background: #ffc107; color: #212529; }}
        .score-poor {{ background: #dc3545; }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }}
        
        .stat-card {{
            background: var(--bg-tertiary);
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            border-left: 4px solid;
            transition: background 0.3s ease;
        }}
        
        .stat-card.total {{ border-left-color: var(--text-secondary); }}
        .stat-card.high {{ border-left-color: var(--danger); }}
        .stat-card.medium {{ border-left-color: var(--warning); }}
        .stat-card.low {{ border-left-color: var(--success); }}
        
        .stat-number {{
            font-size: 2em;
            font-weight: bold;
            margin-bottom: 5px;
            color: var(--text-primary);
        }}
        
        .stat-label {{
            color: var(--text-secondary);
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        .issues-section {{
            padding: 30px;
        }}
        
        .section-title {{
            font-size: 1.5em;
            margin-bottom: 20px;
            color: var(--text-primary);
            border-bottom: 2px solid var(--border-light);
            padding-bottom: 10px;
        }}
        
        .issue-item {{
            background: var(--bg-secondary);
            border: 1px solid var(--border-light);
            border-radius: 8px;
            margin-bottom: 15px;
            overflow: hidden;
            transition: box-shadow 0.2s, background 0.3s ease;
        }}
        
        .issue-item:hover {{
            box-shadow: 0 4px 12px var(--shadow-light);
        }}
        
        .issue-header {{
            padding: 15px 20px;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: var(--bg-tertiary);
            transition: background 0.3s ease;
        }}
        
        .issue-header:hover {{
            background: var(--bg-hover);
        }}
        
        .issue-type {{
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        
        .issue-badge {{
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.8em;
            font-weight: bold;
            text-transform: uppercase;
        }}
        
        .badge-comment {{ background: #e3f2fd; color: #1976d2; }}
        .badge-indentation {{ background: #f3e5f5; color: #7b1fa2; }}
        .badge-naming {{ background: #e8f5e8; color: #388e3c; }}
        .badge-structure {{ background: #fff3e0; color: #f57c00; }}
        .badge-security {{ background: #ffebee; color: #d32f2f; }}
        .badge-exception {{ background: #fce4ec; color: #c2185b; }}
        .badge-transaction {{ background: #e0f2f1; color: #00796b; }}
        .badge-performance {{ background: #fff8e1; color: #f57f17; }}
        .badge-database {{ background: #e1f5fe; color: #0277bd; }}
        .badge-ifs-comment {{ background: #ff5722; color: white; }}
        .badge-ifs-naming {{ background: #ff9800; color: white; }}
        .badge-ifs-structure {{ background: #f44336; color: white; }}
        .badge-ifs-deprecated-feature {{ background: #d32f2f; color: white; }}
        .badge-ifs-layering-violation {{ background: #c62828; color: white; }}
        .badge-ifs-naming-convention {{ background: #f57c00; color: white; }}
        .badge-ifs-best-practice {{ background: #1976d2; color: white; }}
        .badge-ifs-modernization-recommendation {{ background: #0288d1; color: white; }}
        .badge-ifs-configuration-warning {{ background: #ff9800; color: white; }}
        
        /* SQL Quality Issue Badges */
        .badge-sql-performance-issue {{ background: #d32f2f; color: white; }}
        .badge-sql-translation-issue {{ background: #c62828; color: white; }}
        
        /* Performance Bottleneck Badges */
        .badge-performance-bottleneck {{ background: #ff5722; color: white; }}
        
        /* Workflow Issue Badges */
        .badge-workflow-performance-issue {{ background: #d32f2f; color: white; }}
        .badge-workflow-complexity-issue {{ background: #f57c00; color: white; }}
        .badge-workflow-design-issue {{ background: #ff9800; color: white; }}
        .badge-workflow-integration-issue {{ background: #ff6f00; color: white; }}
        .badge-workflow-code-quality {{ background: #0288d1; color: white; }}
        
        .badge-unknown {{ background: #9e9e9e; color: white; }}
        
        .severity-badge {{
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.8em;
            font-weight: bold;
        }}
        
        .severity-high {{ background: var(--danger); color: var(--text-inverse); }}
        .severity-medium {{ background: var(--warning); color: var(--text-primary); }}
        .severity-low {{ background: var(--success); color: var(--text-inverse); }}
        
        .issue-content {{
            padding: 20px;
            background: var(--bg-secondary);
            transition: background 0.3s ease;
            display: none;
            border-top: 1px solid #e9ecef;
        }}
        
        .issue-content.active {{
            display: block;
        }}
        
        .issue-description {{
            margin-bottom: 15px;
            color: var(--text-primary);
        }}
        
        .issue-suggestion {{
            background: var(--bg-tertiary);
            padding: 15px;
            border-radius: 6px;
            border-left: 4px solid var(--success);
            transition: background 0.3s ease;
        }}
        
        .suggestion-label {{
            font-weight: bold;
            color: var(--success);
            margin-bottom: 8px;
        }}
        
        .code-section {{
            padding: 30px;
            background: var(--bg-tertiary);
            transition: background 0.3s ease;
        }}
        
        .code-container {{
            background: var(--bg-secondary);
            border-radius: 8px;
            overflow: hidden;
            box-shadow: 0 2px 8px var(--shadow-light);
            transition: background 0.3s ease;
        }}
        
        .code-header {{
            background: var(--text-secondary);
            color: var(--text-inverse);
            padding: 15px 20px;
            font-weight: bold;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        
        .code-content {{
            overflow-x: auto;
        }}
        
        .recommendations {{
            padding: 30px;
            background: var(--bg-tertiary);
            transition: background 0.3s ease;
        }}
        
        .recommendation-item {{
            background: var(--bg-secondary);
            padding: 20px;
            margin-bottom: 15px;
            border-radius: 8px;
            transition: background 0.3s ease;
            border-left: 4px solid #17a2b8;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        }}
        
        .download-btn {{
            background: var(--accent-primary);
            color: var(--text-inverse);
            padding: 12px 24px;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-size: 1em;
            margin-top: 20px;
            transition: all 0.2s;
        }}
        
        .download-btn:hover {{
            opacity: 0.9;
            transform: translateY(-2px);
        }}
        
        .improved-btn {{
            background: var(--success);
        }}
        
        .improved-btn:hover {{
            opacity: 0.9;
        }}
        
        .improved-code-section {{
            background: linear-gradient(135deg, #e8f5e8 0%, #f0f8f0 100%);
            border: 2px solid #28a745;
        }}
        
        .improved-badge {{
            background: #28a745;
            color: white;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.8em;
            font-weight: bold;
            margin-left: 15px;
        }}
        
        .toggle-icon {{
            transition: transform 0.2s;
        }}
        
        .toggle-icon.rotated {{
            transform: rotate(180deg);
        }}
        
        .issue-code-snippet {{
            margin: 15px 0;
            background: var(--bg-tertiary);
            border: 1px solid var(--warning);
            border-radius: 6px;
            overflow: hidden;
            transition: background 0.3s ease;
        }}
        
        .code-snippet-label {{
            background: var(--warning);
            color: var(--text-primary);
            padding: 8px 15px;
            font-weight: bold;
            font-size: 0.9em;
        }}
        
        .code-snippet-content {{
            padding: 15px;
            overflow-x: auto;
            background: var(--bg-secondary);
            transition: background 0.3s ease;
        }}
        
        .code-snippet-content pre {{
            margin: 0;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            line-height: 1.5;
            color: var(--text-primary);
        }}
        
        .code-snippet-content .highlight-line {{
            background-color: var(--bg-hover);
            padding: 2px 4px;
            border-radius: 3px;
            font-weight: bold;
        }}
        
        @media (max-width: 768px) {{
            .stats-grid {{
                grid-template-columns: repeat(2, 1fr);
            }}
            
            .header h1 {{
                font-size: 2em;
            }}
            
            .container {{
                margin: 10px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>IFS Configuration Review Report</h1>
            <div class="subtitle">{filename} • {analysis.get('config_type', analysis.get('language', 'Unknown'))}</div>
        </div>
        
        <!-- Summary section removed as per user request -->
        
        {self._generate_issues_section(analysis.get('issues', []), code_content, language)}
        
        {self._generate_rules_checked_section(analysis.get('rules_checked', []))}
        
        {self._generate_improved_code_section(analysis.get('improved_code', ''), filename, language)}
        
        <div class="code-section">
            <h2 class="section-title">Original Configuration</h2>
            <div class="code-container">
                <div class="code-header">
                    <span>{filename}</span>
                    <button class="download-btn" onclick="downloadCode()">Download Original Configuration</button>
                </div>
                <div class="code-content">
                    {highlighted_code}
                </div>
            </div>
        </div>
        
        {self._generate_recommendations_section(analysis.get('recommendations', []))}
    </div>
    
    <script>
        function toggleIssue(element) {{
            const content = element.nextElementSibling;
            const icon = element.querySelector('.toggle-icon');
            
            if (content.classList.contains('active')) {{
                content.classList.remove('active');
                icon.classList.remove('rotated');
            }} else {{
                content.classList.add('active');
                icon.classList.add('rotated');
            }}
        }}
        
        function downloadCode() {{
            const config = {json.dumps(code_content)};
            const blob = new Blob([config], {{ type: 'text/plain' }});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = '{filename}';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        }}
        
        function downloadImprovedCode() {{
            const improvedConfig = {json.dumps(analysis.get('improved_code', ''))};
            const blob = new Blob([improvedConfig], {{ type: 'text/plain' }});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = '{filename.replace('.', '_improved.')}';
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
        }}
        
        // Auto-expand first issue if any
        const firstIssue = document.querySelector('.issue-item');
        if (firstIssue) {{
            const header = firstIssue.querySelector('.issue-header');
            const content = firstIssue.querySelector('.issue-content');
            const icon = firstIssue.querySelector('.toggle-icon');
            content.classList.add('active');
            icon.classList.add('rotated');
        }}
        
        // Auto-detect theme from main tool (matches user's preference)
        // Load theme from localStorage (same key used by main tool)
        // This ensures the report matches the main tool's theme
        (function() {{
            const savedTheme = localStorage.getItem('theme') || 'light';
            document.documentElement.setAttribute('data-theme', savedTheme);
        }})();
    </script>
</body>
</html>
"""
        return html
    
    def _get_score_class(self, score: int) -> str:
        """Get CSS class based on score"""
        if score >= 80:
            return 'score-excellent'
        elif score >= 60:
            return 'score-good'
        elif score >= 40:
            return 'score-fair'
        else:
            return 'score-poor'
    
    def _generate_review_summary(self, analysis: Dict[str, Any]) -> str:
        """Generate comprehensive review summary without score"""
        issues = analysis.get('issues', [])
        summary = analysis.get('summary', {})
        
        # Group issues by type
        issues_by_type = {}
        for issue in issues:
            issue_type = issue.get('type', 'General')
            if issue_type not in issues_by_type:
                issues_by_type[issue_type] = []
            issues_by_type[issue_type].append(issue)
        
        # Generate status message based on severity distribution
        high_count = summary.get('high_severity', 0)
        medium_count = summary.get('medium_severity', 0)
        low_count = summary.get('low_severity', 0)
        total_issues = summary.get('total_issues', 0)
        
        if total_issues == 0:
            status_icon = '✓'
            status_message = 'Excellent! No issues found. Configuration is clean.'
            status_class = 'excellent'
        elif high_count > 0:
            status_icon = '⚠'
            status_message = f'Critical attention required: {high_count} high severity issue(s) detected.'
            status_class = 'poor'
        elif medium_count > 5:
            status_icon = '⚠'
            status_message = 'Configuration needs moderate improvements.'
            status_class = 'fair'
        elif medium_count > 0:
            status_icon = '✓'
            status_message = 'Configuration is generally good with some improvements needed.'
            status_class = 'good'
        else:
            status_icon = '✓'
            status_message = 'Configuration has only minor issues to address.'
            status_class = 'good'
        
        html = f'''
        <div style="margin-top: 30px; padding: 25px; background: #f8f9fa; border-radius: 8px; border-left: 4px solid #667eea;">
            <h3 style="margin: 0 0 20px 0; color: #495057; font-size: 1.3em;">📋 Comprehensive Review Summary</h3>
            
            <div style="background: white; padding: 20px; border-radius: 6px; margin-bottom: 20px;">
                <div style="display: flex; align-items: center; gap: 15px; margin-bottom: 15px;">
                    <span style="font-size: 2em;">{status_icon}</span>
                    <div>
                        <div style="font-weight: bold; font-size: 1.1em; color: #333;">{status_message}</div>
                        <div style="color: #666; font-size: 0.95em;">
                            Total Issues: {total_issues} 
                            {f'• High Priority: {high_count}' if high_count > 0 else ''}
                            {f'• Medium: {medium_count}' if medium_count > 0 else ''}
                            {f'• Low: {low_count}' if low_count > 0 else ''}
                        </div>
                    </div>
                </div>
            </div>
            
            <div style="background: white; padding: 20px; border-radius: 6px;">
                <h4 style="margin: 0 0 15px 0; color: #495057;">Issue Breakdown by Category</h4>
                '''
        
        if len(issues_by_type) > 0:
            html += '<div style="display: grid; gap: 10px;">'
            for issue_type, type_issues in sorted(issues_by_type.items()):
                high = sum(1 for i in type_issues if i.get('severity', '').lower() == 'high')
                medium = sum(1 for i in type_issues if i.get('severity', '').lower() == 'medium')
                low = sum(1 for i in type_issues if i.get('severity', '').lower() == 'low')
                
                # Get sample descriptions for this category
                sample_issues = type_issues[:3]  # Show up to 3 sample issues
                sample_html = ""
                for idx, sample in enumerate(sample_issues, 1):
                    sample_html += f'<div style="font-size: 0.85em; color: #6c757d; margin-left: 25px; margin-top: 5px;">• {sample.get("description", "")[:80]}...</div>'
                
                html += f'''
                <div style="background: #f8f9fa; padding: 15px; border-radius: 6px;">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div style="font-weight: 500; color: #495057;">
                            <i class="fas fa-exclamation-circle" style="color: #667eea; margin-right: 8px;"></i>
                            {issue_type}
                        </div>
                        <div style="display: flex; gap: 15px; font-size: 0.9em;">
                            {f'<span style="color: #dc3545; font-weight: 600;">High: {high}</span>' if high > 0 else ''}
                            {f'<span style="color: #ffc107; font-weight: 600;">Medium: {medium}</span>' if medium > 0 else ''}
                            {f'<span style="color: #28a745;">Low: {low}</span>' if low > 0 else ''}
                            <span style="font-weight: bold; color: #667eea;">Total: {len(type_issues)}</span>
                        </div>
                    </div>
                    {sample_html if len(sample_issues) > 0 else ''}
                </div>
                '''
            html += '</div>'
        else:
            html += '<div style="text-align: center; color: #28a745; padding: 20px;"><i class="fas fa-check-circle" style="font-size: 2em; margin-bottom: 10px;"></i><br>No issues found! Configuration is clean.</div>'
        
        html += '''
            </div>
            
            <div style="background: white; padding: 20px; border-radius: 6px; margin-top: 20px;">
                <h4 style="margin: 0 0 15px 0; color: #495057;">Priority Actions</h4>
        '''
        
        # High priority issues
        high_issues = [i for i in issues if i.get('severity', '').lower() == 'high']
        if high_issues:
            html += f'''
            <div style="background: #fff3cd; border-left: 4px solid #dc3545; padding: 15px; border-radius: 4px; margin-bottom: 10px;">
                <div style="font-weight: bold; color: #721c24; margin-bottom: 8px;">
                    🔴 {len(high_issues)} High Priority Issue(s) - Immediate Action Required
                </div>
                <div style="color: #856404; font-size: 0.9em;">
                    These issues may impact functionality, security, or compliance. Address them first.
                </div>
            '''
            # Add first 3 high priority issues details
            for idx, issue in enumerate(high_issues[:3], 1):
                html += f'''
                <div style="margin-top: 10px; padding: 10px; background: white; border-radius: 4px;">
                    <div style="font-weight: 600; color: #333; font-size: 0.9em;">{idx}. {issue.get('type', 'Issue')}</div>
                    <div style="color: #666; font-size: 0.85em; margin-top: 3px;">{issue.get('description', '')}</div>
                    <div style="color: #667eea; font-size: 0.8em; margin-top: 3px;"><strong>Suggestion:</strong> {issue.get('suggestion', '')[:100]}...</div>
                </div>
                '''
            if len(high_issues) > 3:
                html += f'<div style="text-align: center; color: #856404; margin-top: 10px; font-size: 0.85em;">... and {len(high_issues) - 3} more high priority issue(s). See details below.</div>'
            html += '</div>'
        
        # Medium priority issues
        medium_issues = [i for i in issues if i.get('severity', '').lower() == 'medium']
        if medium_issues:
            html += f'''
            <div style="background: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; border-radius: 4px; margin-bottom: 10px;">
                <div style="font-weight: bold; color: #856404; margin-bottom: 8px;">
                    🟡 {len(medium_issues)} Medium Priority Issue(s) - Should Be Addressed
                </div>
                <div style="color: #856404; font-size: 0.9em;">
                    These issues should be fixed to maintain code quality and prevent future problems.
                </div>
            </div>
            '''
        
        # Low priority issues
        low_issues = [i for i in issues if i.get('severity', '').lower() == 'low']
        if low_issues:
            html += f'''
            <div style="background: #d1ecf1; border-left: 4px solid #17a2b8; padding: 15px; border-radius: 4px; margin-bottom: 10px;">
                <div style="font-weight: bold; color: #0c5460; margin-bottom: 8px;">
                    🔵 {len(low_issues)} Low Priority Issue(s) - Minor Improvements
                </div>
                <div style="color: #0c5460; font-size: 0.9em;">
                    These are minor issues or suggestions for improvement.
                </div>
            </div>
            '''
        
        if total_issues == 0:
            html += '''
            <div style="background: #d4edda; border-left: 4px solid #28a745; padding: 15px; border-radius: 4px;">
                <div style="font-weight: bold; color: #155724; margin-bottom: 8px;">
                    ✅ No Issues Found
                </div>
                <div style="color: #155724; font-size: 0.9em;">
                    Great! This configuration meets all quality standards.
                </div>
            </div>
            '''
        
        html += '''
            </div>
        </div>
        '''
        
        return html
    
    def _generate_issues_section(self, issues: list, code_content: str, language: str) -> str:
        """Generate issues section HTML"""
        if not issues:
            return f"""
            <div class="issues-section">
                <h2 class="section-title">Issues Found</h2>
                <div style="text-align: center; padding: 40px; color: #28a745; font-size: 1.2em;">
                    🎉 No issues found! Your configuration looks great!
                </div>
            </div>
            """
        
        issues_html = '<div class="issues-section"><h2 class="section-title">Issues Found</h2>'
        
        for issue in issues:
            issue_type = issue.get('type', 'Unknown')
            issue_type_display = issue_type
            # Normalize issue type for CSS class (convert to lowercase, replace spaces and special chars)
            issue_type_normalized = issue_type.lower().replace(' ', '-').replace('/', '-').replace('_', '-')
            # Check if we have a specific badge class, otherwise use 'unknown'
            known_badges = ['comment', 'indentation', 'naming', 'structure', 'security', 'exception', 
                          'transaction', 'performance', 'database', 'ifs-comment', 'ifs-naming', 'ifs-structure']
            if issue_type_normalized not in known_badges:
                issue_type_normalized = 'unknown'
            severity = issue.get('severity', 'Low').lower()
            line = issue.get('line')
            description = issue.get('description', 'No description provided')
            suggestion = issue.get('suggestion', 'No suggestion provided')
            
            # Extract code snippet if line number is available
            code_snippet_html = ''
            if line is not None and code_content:
                try:
                    # Convert line to int if it's a string
                    line_num = int(line) if isinstance(line, (str, int)) else None
                    if line_num and line_num > 0:
                        code_snippet = self._extract_code_snippet(code_content, line_num, language)
                        if code_snippet:
                            code_snippet_html = f"""
                    <div class="issue-code-snippet">
                            <div class="code-snippet-label">📝 Configuration with Issue:</div>
                        <div class="code-snippet-content">
                            {code_snippet}
                        </div>
                    </div>
                    """
                except (ValueError, TypeError):
                    # If line number can't be converted, skip code snippet
                    pass
            
            issues_html += f"""
            <div class="issue-item">
                <div class="issue-header" onclick="toggleIssue(this)">
                    <div class="issue-type">
                        <span class="issue-badge badge-{issue_type_normalized}">{issue_type_display}</span>
                        <span class="severity-badge severity-{severity}">{severity}</span>
                        {f'<span style="color: #6c757d;">Line {line}</span>' if line else ''}
                    </div>
                    <span class="toggle-icon">▼</span>
                </div>
                <div class="issue-content">
                    <div class="issue-description">
                        <strong>Issue:</strong> {description}
                    </div>
                    {code_snippet_html}
                    <div class="issue-suggestion">
                        <div class="suggestion-label">💡 Suggestion:</div>
                        {suggestion}
                    </div>
                </div>
            </div>
            """
        
        issues_html += '</div>'
        return issues_html
    
    def _extract_code_snippet(self, code_content: str, line_number: int, language: str, context_lines: int = 3) -> str:
        """Extract code snippet around the issue line with syntax highlighting"""
        try:
            lines = code_content.split('\n')
            total_lines = len(lines)
            
            # Calculate start and end lines (with context)
            start_line = max(0, line_number - context_lines - 1)  # -1 because line numbers are 1-indexed
            end_line = min(total_lines, line_number + context_lines)
            
            # Extract the snippet
            snippet_lines = lines[start_line:end_line]
            
            # Create snippet with line numbers
            snippet_html = '<pre>'
            for i, line in enumerate(snippet_lines, start=start_line + 1):
                # Highlight the problematic line
                if i == line_number:
                    snippet_html += f'<span class="highlight-line">{i:4d} | {self._escape_html(line)}</span>\n'
                else:
                    snippet_html += f'<span>{i:4d} | {self._escape_html(line)}</span>\n'
            snippet_html += '</pre>'
            
            return snippet_html
        except Exception as e:
            # Fallback: return plain text snippet
            try:
                lines = code_content.split('\n')
                if line_number > 0 and line_number <= len(lines):
                    line_idx = line_number - 1
                    start = max(0, line_idx - context_lines)
                    end = min(len(lines), line_idx + context_lines + 1)
                    snippet = '\n'.join(f'{i+1:4d} | {lines[i]}' for i in range(start, end))
                    return f'<pre>{self._escape_html(snippet)}</pre>'
            except:
                pass
            return ''
    
    def _escape_html(self, text: str) -> str:
        """Escape HTML special characters"""
        return (text.replace('&', '&amp;')
                   .replace('<', '&lt;')
                   .replace('>', '&gt;')
                   .replace('"', '&quot;')
                   .replace("'", '&#39;'))
    
    
    def _generate_rules_checked_section(self, rules_checked: list) -> str:
        """Generate rules checked section HTML showing all rules that were evaluated"""
        if not rules_checked:
            return ''
        
        # Group rules by status
        passed_rules = [r for r in rules_checked if r.get('status') == 'passed']
        failed_rules = [r for r in rules_checked if r.get('status') == 'failed']
        not_applicable_rules = [r for r in rules_checked if r.get('status') == 'not_applicable']
        
        # Calculate statistics
        total_rules = len(rules_checked)
        passed_count = len(passed_rules)
        failed_count = len(failed_rules)
        not_applicable_count = len(not_applicable_rules)
        pass_rate = (passed_count / total_rules * 100) if total_rules > 0 else 0
        
        html = f'''
        <div class="rules-section" style="padding: 30px; background: var(--bg-tertiary); transition: background 0.3s ease;">
            <h2 class="section-title" style="color: var(--accent-primary); border-color: var(--accent-primary);">
                <i class="fas fa-clipboard-check"></i> Failed Rules ({failed_count} Total)
            </h2>
        '''
        
        # Failed Rules
        if failed_rules:
            html += '''
            <div style="background: var(--bg-secondary); padding: 25px; border-radius: 8px; margin-bottom: 20px; border-left: 4px solid var(--danger);">
                <h3 style="margin: 0 0 15px 0; color: var(--danger); font-size: 1.1em;">
                    <i class="fas fa-times-circle"></i> Failed Rules
                </h3>
                <div style="display: grid; gap: 12px;">
            '''
            for rule in failed_rules:
                html += f'''
                <div style="background: var(--bg-tertiary); padding: 15px; border-radius: 6px; transition: background 0.2s;">
                    <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 8px;">
                        <div style="font-weight: bold; color: var(--text-primary); font-size: 1em;">
                            <span style="background: var(--danger); color: var(--text-inverse); padding: 3px 8px; border-radius: 4px; font-size: 0.85em; margin-right: 8px;">
                                {self._escape_html(rule.get('rule_id', 'N/A'))}
                            </span>
                            {self._escape_html(rule.get('rule_name', 'Unknown Rule'))}
                        </div>
                        <span style="background: var(--danger); color: var(--text-inverse); padding: 4px 10px; border-radius: 12px; font-size: 0.8em; font-weight: bold;">FAILED</span>
                    </div>
                    <div style="color: var(--text-secondary); font-size: 0.9em;">
                        {self._escape_html(rule.get('details', 'No details available'))}
                    </div>
                </div>
                '''
            html += '''
                </div>
            </div>
            '''
        
        # Only show passed and not applicable rules sections if there are no failed rules
        # This way users can focus on what needs fixing
        
        html += '</div>'
        return html
    
    def _generate_recommendations_section(self, recommendations: list) -> str:
        """Generate comprehensive recommendations section HTML"""
        if not recommendations:
            return ''
        
        # Categorize recommendations
        critical_recs = [r for r in recommendations if '[CRITICAL]' in r or 'High-severity' in r]
        important_recs = [r for r in recommendations if r not in critical_recs and ('Consider' in r or 'Ensure' in r or 'Plan' in r)]
        general_recs = [r for r in recommendations if r not in critical_recs and r not in important_recs and '[OK]' not in r and '[REF]' not in r]
        success_recs = [r for r in recommendations if '[OK]' in r]
        reference_recs = [r for r in recommendations if '[REF]' in r or 'Reference' in r]
        
        recommendations_html = '''
        <div class="recommendations" style="margin: 30px 0;">
            <h2 class="section-title" style="color: #667eea; border-color: #667eea;">💡 Recommendations & Action Items</h2>
        '''
        
        # Critical Recommendations
        if critical_recs:
            recommendations_html += '''
            <div style="background: #fff3cd; border-left: 4px solid #dc3545; padding: 20px; border-radius: 6px; margin-bottom: 20px;">
                <h3 style="margin: 0 0 15px 0; color: #721c24; font-size: 1.1em;">
                    🚨 Critical Actions Required
                </h3>
                <div style="color: #856404;">
            '''
            for i, rec in enumerate(critical_recs, 1):
                clean_rec = rec.replace('[CRITICAL]', '').strip()
                recommendations_html += f'''
                <div style="margin-bottom: 12px; padding: 12px; background: white; border-radius: 4px;">
                    <div style="font-weight: 600; color: #dc3545; margin-bottom: 5px;">
                        {i}. Critical Priority
                    </div>
                    <div style="color: #495057;">
                        {clean_rec}
                    </div>
                </div>
                '''
            recommendations_html += '</div></div>'
        
        # Important Recommendations
        if important_recs:
            recommendations_html += '''
            <div style="background: #e7f3ff; border-left: 4px solid #0066cc; padding: 20px; border-radius: 6px; margin-bottom: 20px;">
                <h3 style="margin: 0 0 15px 0; color: #004085; font-size: 1.1em;">
                    📌 Important Recommendations
                </h3>
                <div style="color: #004085;">
            '''
            for i, rec in enumerate(important_recs, 1):
                recommendations_html += f'''
                <div style="margin-bottom: 10px; padding: 10px; background: white; border-radius: 4px;">
                    <span style="font-weight: 600; color: #0066cc;">{i}.</span> {rec}
                </div>
                '''
            recommendations_html += '</div></div>'
        
        # General Recommendations
        if general_recs:
            recommendations_html += '''
            <div style="background: #f8f9fa; border-left: 4px solid #667eea; padding: 20px; border-radius: 6px; margin-bottom: 20px;">
                <h3 style="margin: 0 0 15px 0; color: #495057; font-size: 1.1em;">
                    📋 General Guidance
                </h3>
            '''
            for i, rec in enumerate(general_recs, 1):
                recommendations_html += f'''
                <div style="margin-bottom: 8px; padding: 10px; background: white; border-radius: 4px; color: #495057;">
                    <span style="font-weight: 600; color: #667eea;">{i}.</span> {rec}
                </div>
                '''
            recommendations_html += '</div>'
        
        # Success Messages
        if success_recs:
            recommendations_html += '''
            <div style="background: #d4edda; border-left: 4px solid #28a745; padding: 20px; border-radius: 6px; margin-bottom: 20px;">
                <h3 style="margin: 0 0 15px 0; color: #155724; font-size: 1.1em;">
                    ✅ Status
                </h3>
            '''
            for rec in success_recs:
                recommendations_html += f'''
                <div style="margin-bottom: 8px; color: #155724;">
                    {rec}
                </div>
                '''
            recommendations_html += '</div>'
        
        # References and Resources
        if reference_recs:
            recommendations_html += '''
            <div style="background: #e8f4f8; border-left: 4px solid #17a2b8; padding: 20px; border-radius: 6px; margin-bottom: 20px;">
                <h3 style="margin: 0 0 15px 0; color: #0c5460; font-size: 1.1em;">
                    📚 References & Resources
                </h3>
            '''
            for rec in reference_recs:
                recommendations_html += f'''
                <div style="margin-bottom: 8px; color: #0c5460; font-size: 0.95em;">
                    {rec}
                </div>
                '''
            recommendations_html += '</div>'
        
        # Add IFS Best Practices Summary Box
        recommendations_html += '''
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 6px; margin-top: 20px;">
            <h3 style="margin: 0 0 15px 0; color: white; font-size: 1.1em;">
                🎯 IFS Cloud Best Practices Summary
            </h3>
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 15px;">
                <div style="background: rgba(255, 255, 255, 0.1); padding: 15px; border-radius: 4px;">
                    <div style="font-weight: bold; margin-bottom: 5px;">✅ Use Workflows</div>
                    <div style="font-size: 0.9em; opacity: 0.95;">Replace Execute Online SQL with BPA Workflows for business logic</div>
                </div>
                <div style="background: rgba(255, 255, 255, 0.1); padding: 15px; border-radius: 4px;">
                    <div style="font-weight: bold; margin-bottom: 5px;">✅ Query Designer</div>
                    <div style="font-size: 0.9em; opacity: 0.95;">Use Query Designer for data sources instead of Custom Views</div>
                </div>
                <div style="background: rgba(255, 255, 255, 0.1); padding: 15px; border-radius: 4px;">
                    <div style="font-weight: bold; margin-bottom: 5px;">✅ Respect Layering</div>
                    <div style="font-size: 0.9em; opacity: 0.95;">Keep Customizations and Configurations separated</div>
                </div>
                <div style="background: rgba(255, 255, 255, 0.1); padding: 15px; border-radius: 4px;">
                    <div style="font-weight: bold; margin-bottom: 5px;">✅ Organize in ACPs</div>
                    <div style="font-size: 0.9em; opacity: 0.95;">Place all configurations in Application Configuration Packages</div>
                </div>
                <div style="background: rgba(255, 255, 255, 0.1); padding: 15px; border-radius: 4px;">
                    <div style="font-weight: bold; margin-bottom: 5px;">✅ Version Control</div>
                    <div style="font-size: 0.9em; opacity: 0.95;">Check ACPs into Customer Solution Repository</div>
                </div>
                <div style="background: rgba(255, 255, 255, 0.1); padding: 15px; border-radius: 4px;">
                    <div style="font-weight: bold; margin-bottom: 5px;">✅ Follow Naming</div>
                    <div style="font-size: 0.9em; opacity: 0.95;">Use descriptive names with appropriate prefixes</div>
                </div>
            </div>
        </div>
        '''
        
        recommendations_html += '</div>'
        return recommendations_html
    
    def _generate_improved_code_section(self, improved_code: str, filename: str, language: str) -> str:
        """Generate improved code section HTML"""
        if not improved_code:
            return ''
        
        # Highlight the improved code
        try:
            lexer = get_lexer_by_name(language.lower())
        except ClassNotFound:
            try:
                lexer = guess_lexer_for_filename(filename, improved_code)
            except ClassNotFound:
                lexer = get_lexer_by_name('text')
        
        highlighted_improved_code = highlight(improved_code, lexer, self.formatter)
        
        return f'''
        <div class="code-section improved-code-section">
            <h2 class="section-title">
                <i class="fas fa-magic"></i> Improved Configuration
                <span class="improved-badge">All Issues Fixed</span>
            </h2>
            <div class="code-container">
                <div class="code-header">
                    <span>{filename} (Improved)</span>
                    <button class="download-btn improved-btn" onclick="downloadImprovedCode()">
                        <i class="fas fa-download"></i> Download Improved Configuration
                    </button>
                </div>
                <div class="code-content">
                    {highlighted_improved_code}
                </div>
            </div>
        </div>
        '''
    
    def generate_combined_html_report(self, analyses: list) -> str:
        """Generate combined HTML report with summaries for multiple XML files"""
        
        if not analyses:
            return "<html><body><h1>No analyses to report</h1></body></html>"
        
        # Calculate overall statistics
        total_files = len(analyses)
        total_issues = sum(a.get('summary', {}).get('total_issues', 0) for a in analyses)
        total_high = sum(a.get('summary', {}).get('high_severity', 0) for a in analyses)
        total_medium = sum(a.get('summary', {}).get('medium_severity', 0) for a in analyses)
        total_low = sum(a.get('summary', {}).get('low_severity', 0) for a in analyses)
        avg_score = sum(a.get('overall_score', 0) for a in analyses) / total_files if total_files > 0 else 0
        
        # Generate HTML
        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Combined Configuration Analysis Report</title>
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        /* CSS Variables for Light/Dark Theme */
        :root {{
            /* Light Theme (Default) */
            --bg-primary: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            --bg-secondary: #ffffff;
            --bg-tertiary: #fafafa;
            --bg-hover: #f0f4ff;
            --text-primary: #333333;
            --text-secondary: #666666;
            --text-inverse: #ffffff;
            --border-color: #dddddd;
            --border-light: #e9ecef;
            --shadow: rgba(0, 0, 0, 0.2);
            --shadow-light: rgba(0, 0, 0, 0.1);
            --accent-primary: #667eea;
            --accent-secondary: #764ba2;
            --success: #28a745;
            --danger: #dc3545;
            --warning: #ffc107;
            --info: #17a2b8;
        }}
        
        [data-theme="dark"] {{
            /* Dark Theme */
            --bg-primary: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            --bg-secondary: #1e1e2e;
            --bg-tertiary: #252538;
            --bg-hover: #2d2d44;
            --text-primary: #e0e0e0;
            --text-secondary: #b0b0b0;
            --text-inverse: #ffffff;
            --border-color: #404050;
            --border-light: #353545;
            --shadow: rgba(0, 0, 0, 0.5);
            --shadow-light: rgba(0, 0, 0, 0.3);
            --accent-primary: #7c8ef5;
            --accent-secondary: #9d6ff5;
            --success: #4caf50;
            --danger: #f44336;
            --warning: #ff9800;
            --info: #2196f3;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background: var(--bg-primary);
            color: var(--text-primary);
            transition: background 0.3s ease, color 0.3s ease;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: var(--bg-secondary);
            border-radius: 8px;
            box-shadow: 0 2px 10px var(--shadow);
            overflow: hidden;
            transition: background 0.3s ease;
        }}
        
        .header {{
            background: var(--bg-primary);
            color: var(--text-inverse);
            padding: 40px;
            text-align: center;
        }}
        
        .header h1 {{
            margin: 0;
            font-size: 2.5em;
            font-weight: 300;
        }}
        
        .header .subtitle {{
            margin: 10px 0 0 0;
            opacity: 0.9;
            font-size: 1.1em;
        }}
        
        .summary {{
            padding: 30px;
            border-bottom: 1px solid var(--border-light);
            background: var(--bg-secondary);
            transition: background 0.3s ease;
        }}
        
        .score-display {{
            text-align: center;
            margin-bottom: 30px;
        }}
        
        .score-circle {{
            width: 120px;
            height: 120px;
            border-radius: 50%;
            display: inline-flex;
            align-items: center;
            justify-content: center;
            font-size: 2em;
            font-weight: bold;
            color: var(--text-inverse);
            margin-bottom: 15px;
        }}
        
        .score-excellent {{ background: var(--success); }}
        .score-good {{ background: var(--info); }}
        .score-fair {{ background: var(--warning); color: var(--text-primary); }}
        .score-poor {{ background: var(--danger); }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }}
        
        .stat-card {{
            background: var(--bg-tertiary);
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            border-left: 4px solid;
            transition: background 0.3s ease;
        }}
        
        .stat-card.total {{ border-left-color: var(--text-secondary); }}
        .stat-card.high {{ border-left-color: var(--danger); }}
        .stat-card.medium {{ border-left-color: var(--warning); }}
        .stat-card.low {{ border-left-color: var(--success); }}
        .stat-card.files {{ border-left-color: var(--accent-primary); }}
        
        .stat-number {{
            font-size: 2em;
            font-weight: bold;
            margin-bottom: 5px;
            color: var(--text-primary);
        }}
        
        .stat-label {{
            color: var(--text-secondary);
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        
        .files-section {{
            padding: 30px;
            background: var(--bg-secondary);
            transition: background 0.3s ease;
        }}
        
        .section-title {{
            font-size: 1.5em;
            margin-bottom: 20px;
            color: var(--text-primary);
            border-bottom: 2px solid var(--border-light);
            padding-bottom: 10px;
        }}
        
        .file-summary {{
            background: var(--bg-secondary);
            border: 1px solid var(--border-light);
            border-radius: 8px;
            margin-bottom: 20px;
            overflow: hidden;
            transition: box-shadow 0.2s, background 0.3s ease;
        }}
        
        .file-summary:hover {{
            box-shadow: 0 4px 12px var(--shadow-light);
        }}
        
        .file-header {{
            padding: 20px;
            background: var(--bg-tertiary);
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: space-between;
            border-bottom: 1px solid var(--border-light);
            transition: background 0.3s ease;
        }}
        
        .file-header:hover {{
            background: var(--bg-hover);
        }}
        
        .file-info {{
            flex: 1;
        }}
        
        .file-name {{
            font-weight: bold;
            font-size: 1.1em;
            color: var(--text-primary);
            margin-bottom: 5px;
        }}
        
        .file-path {{
            color: var(--text-secondary);
            font-size: 0.9em;
            font-family: monospace;
        }}
        
        .file-score {{
            display: flex;
            align-items: center;
            gap: 15px;
        }}
        
        .mini-score-circle {{
            width: 60px;
            height: 60px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.2em;
            font-weight: bold;
            color: var(--text-inverse);
        }}
        
        .file-stats {{
            display: flex;
            gap: 15px;
            font-size: 0.9em;
        }}
        
        .stat-badge {{
            padding: 4px 10px;
            border-radius: 12px;
            font-weight: bold;
            font-size: 0.85em;
        }}
        
        .badge-high {{ background: var(--bg-tertiary); color: var(--danger); }}
        .badge-medium {{ background: var(--bg-tertiary); color: var(--warning); }}
        .badge-low {{ background: var(--bg-tertiary); color: var(--success); }}
        
        .file-content {{
            padding: 20px;
            display: none;
            border-top: 1px solid var(--border-light);
            background: var(--bg-secondary);
            transition: background 0.3s ease;
        }}
        
        .file-content.active {{
            display: block;
        }}
        
        .toggle-icon {{
            transition: transform 0.2s;
            font-size: 1.2em;
            color: var(--accent-primary);
        }}
        
        .toggle-icon.rotated {{
            transform: rotate(180deg);
        }}
        
        .issues-preview {{
            margin-top: 15px;
        }}
        
        .issue-preview-item {{
            background: var(--bg-tertiary);
            padding: 10px 15px;
            margin-bottom: 8px;
            border-radius: 6px;
            border-left: 3px solid;
            font-size: 0.9em;
            transition: background 0.3s ease;
        }}
        
        .issue-preview-item.high {{ border-left-color: var(--danger); }}
        .issue-preview-item.medium {{ border-left-color: var(--warning); }}
        .issue-preview-item.low {{ border-left-color: var(--success); }}
        
        .issue-preview-type {{
            font-weight: bold;
            color: var(--text-primary);
            margin-bottom: 5px;
        }}
        
        .issue-preview-desc {{
            color: var(--text-secondary);
        }}
        
        @media (max-width: 768px) {{
            .file-header {{
                flex-direction: column;
                align-items: flex-start;
                gap: 15px;
            }}
            
            .file-score {{
                width: 100%;
                justify-content: space-between;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Combined Configuration Analysis Report</h1>
            <div class="subtitle">{total_files} XML file(s) analyzed</div>
        </div>
        
        <!-- Summary section removed as per user request -->
        
        <div class="files-section">
            <h2 class="section-title">File Analysis Summary</h2>
            {self._generate_file_summaries(analyses)}
        </div>
    </div>
    
    <script>
        function toggleFileSummary(element) {{
            const content = element.nextElementSibling;
            const icon = element.querySelector('.toggle-icon');
            
            if (content.classList.contains('active')) {{
                content.classList.remove('active');
                icon.classList.remove('rotated');
            }} else {{
                content.classList.add('active');
                icon.classList.add('rotated');
            }}
        }}
        
        // Auto-expand first file summary
        const firstSummary = document.querySelector('.file-summary');
        if (firstSummary) {{
            const header = firstSummary.querySelector('.file-header');
            const content = firstSummary.querySelector('.file-content');
            const icon = firstSummary.querySelector('.toggle-icon');
            content.classList.add('active');
            icon.classList.add('rotated');
        }}
        
        // Auto-detect theme from main tool (matches user's preference)
        // Load theme from localStorage (same key used by main tool)
        // This ensures the report matches the main tool's theme
        (function() {{
            const savedTheme = localStorage.getItem('theme') || 'light';
            document.documentElement.setAttribute('data-theme', savedTheme);
        }})();
    </script>
</body>
</html>
"""
        return html
    
    def _generate_file_summaries(self, analyses: list) -> str:
        """Generate HTML for individual file summaries"""
        summaries_html = ''
        
        for analysis in analyses:
            filename = analysis.get('file_name', analysis.get('filename', 'Unknown'))
            file_path = analysis.get('file_path', '')  # Already normalized in app.py
            score = analysis.get('overall_score', 0)
            summary = analysis.get('summary', {})
            issues = analysis.get('issues', [])
            
            # Get top 5 issues (prioritize high severity)
            high_issues = [i for i in issues if i.get('severity', '').lower() == 'high']
            medium_issues = [i for i in issues if i.get('severity', '').lower() == 'medium']
            low_issues = [i for i in issues if i.get('severity', '').lower() == 'low']
            
            top_issues = (high_issues[:3] + medium_issues[:2] + low_issues[:2])[:5]
            
            # Generate issues preview
            issues_preview_html = ''
            if top_issues:
                issues_preview_html = '<div class="issues-preview">'
                for issue in top_issues:
                    severity = issue.get('severity', 'low').lower()
                    issue_type = issue.get('type', 'General')
                    description = issue.get('description', 'No description')
                    # Truncate long descriptions
                    if len(description) > 150:
                        description = description[:150] + '...'
                    issues_preview_html += f'''
                    <div class="issue-preview-item {severity}">
                        <div class="issue-preview-type">{issue_type}</div>
                        <div class="issue-preview-desc">{self._escape_html(description)}</div>
                    </div>
                    '''
                issues_preview_html += '</div>'
            else:
                issues_preview_html = '<div style="text-align: center; padding: 20px; color: #28a745;"><i class="fas fa-check-circle" style="font-size: 2em; margin-bottom: 10px;"></i><br>No issues found!</div>'
            
            summaries_html += f'''
            <div class="file-summary">
                <div class="file-header" onclick="toggleFileSummary(this)">
                    <div class="file-info">
                        <div class="file-name">{self._escape_html(filename)}</div>
                        <div class="file-path">{self._escape_html(file_path)}</div>
                    </div>
                    <div class="file-score">
                        <!-- Statistics removed as per user request -->
                        <span class="toggle-icon">▼</span>
                    </div>
                </div>
                <div class="file-content">
                    <!-- Configuration details and issues preview removed as per user request -->
                    <!-- Only showing failed rules -->
                    {self._generate_rules_summary_for_file(analysis.get('rules_checked', []))}
                </div>
            </div>
            '''
        
        return summaries_html
    
    def _generate_rules_summary_for_file(self, rules_checked: list) -> str:
        """Generate a compact rules summary for file in combined report - showing only failed rules"""
        if not rules_checked:
            return ''
        
        failed_rules = [r for r in rules_checked if r.get('status') == 'failed']
        
        # If no failed rules, show a success message
        if not failed_rules:
            return '''
            <div style="margin-top: 20px; background: var(--bg-secondary); padding: 15px; border-radius: 6px; border: 1px solid var(--border-light);">
                <h4 style="margin: 0 0 12px 0; color: var(--success); font-size: 1em;">
                    <i class="fas fa-check-circle"></i> All Rules Passed
                </h4>
                <div style="text-align: center; padding: 20px; color: var(--success);">
                    <i class="fas fa-check-circle" style="font-size: 2em; margin-bottom: 10px;"></i><br>
                    No failed rules!
                </div>
            </div>
            '''
        
        failed_count = len(failed_rules)
        
        # Generate rules list HTML - only failed rules
        rules_list_html = ''
        
        # Failed rules
        rules_list_html += '<div style="margin-top: 15px;"><h5 style="margin: 0 0 8px 0; color: var(--danger); font-size: 0.9em;"><i class="fas fa-times-circle"></i> Failed Rules:</h5>'
        for rule in failed_rules:
            rules_list_html += f'''
            <div style="background: var(--bg-tertiary); padding: 8px 10px; margin-bottom: 6px; border-radius: 4px; border-left: 3px solid var(--danger); font-size: 0.85em;">
                <div style="font-weight: 600; color: var(--text-primary);">
                    <span style="background: var(--danger); color: white; padding: 2px 6px; border-radius: 3px; font-size: 0.75em; margin-right: 6px;">{self._escape_html(rule.get('rule_id', 'N/A'))}</span>
                    {self._escape_html(rule.get('rule_name', 'Unknown'))}
                </div>
                {f'<div style="color: var(--text-secondary); font-size: 0.85em; margin-top: 3px; margin-left: 50px;">{self._escape_html(rule.get("details", ""))}</div>' if rule.get('details') else ''}
            </div>
            '''
        rules_list_html += '</div>'
        
        return f'''
        <div style="margin-top: 20px; background: var(--bg-secondary); padding: 15px; border-radius: 6px; border: 1px solid var(--border-light);">
            <h4 style="margin: 0 0 12px 0; color: var(--text-primary); font-size: 1em;">
                <i class="fas fa-clipboard-check"></i> Failed Rules ({failed_count} Total)
            </h4>
            {rules_list_html}
        </div>
        '''
