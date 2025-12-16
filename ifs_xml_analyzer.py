import os
import re
import xml.etree.ElementTree as ET
from typing import Dict, List, Any
from dotenv import load_dotenv
from llm_validator import validate_with_llm

load_dotenv()

class IFSConfigurationAnalyzer:
    """
    Analyzer for IFS XML Configuration Files
    Reviews XML files against IFS configuration standards
    """
    
    def __init__(self):
        """Initialize the IFS Configuration Analyzer"""
        pass
        
    def detect_file_type(self, filename: str, content: str) -> str:
        """Detect file type from filename and content"""
        ext = os.path.splitext(filename)[1].lower()
        
        if ext == '.xml':
            return 'XML'
        elif ext == '.json':
            return 'JSON'
        elif ext == '.yaml' or ext == '.yml':
            return 'YAML'
        
        # Check content for XML
        if content.strip().startswith('<?xml') or content.strip().startswith('<'):
            return 'XML'
        
        return 'Unknown'
    
    def parse_xml(self, content: str) -> tuple:
        """
        Parse XML content and return the tree and any parsing errors
        Handles cases where BPA_DIAGRAM contains nested XML declarations
        
        Returns: (tree, error_message)
        """
        try:
            root = ET.fromstring(content)
            return root, None
        except ET.ParseError as e:
            # Try to fix common issues with nested XML in BPA_DIAGRAM
            # If BPA_DIAGRAM contains XML declaration, wrap it in CDATA
            if 'BPA_DIAGRAM' in content and '<?xml' in content:
                try:
                    # Extract BPA_DIAGRAM content and wrap in CDATA
                    import re
                    # Find BPA_DIAGRAM tags
                    pattern = r'(<BPA_DIAGRAM[^>]*>)(.*?)(</BPA_DIAGRAM>)'
                    def wrap_in_cdata(match):
                        tag_open = match.group(1)
                        inner_content = match.group(2)
                        tag_close = match.group(3)
                        # If inner content has XML declaration and isn't already in CDATA
                        if '<?xml' in inner_content and '<![CDATA[' not in inner_content:
                            inner_content = '<![CDATA[' + inner_content + ']]>'
                        return tag_open + inner_content + tag_close
                    
                    fixed_content = re.sub(pattern, wrap_in_cdata, content, flags=re.DOTALL | re.IGNORECASE)
                    root = ET.fromstring(fixed_content)
                    return root, None
                except Exception as e2:
                    # If fixing didn't work, return original error
                    return None, f"XML Parse Error: {str(e)}"
            return None, f"XML Parse Error: {str(e)}"
        except Exception as e:
            return None, f"Error parsing XML: {str(e)}"
    
    def analyze_configuration(self, filename: str, content: str) -> Dict[str, Any]:
        """
        Analyze IFS configuration file against standards
        
        Args:
            filename: Name of the configuration file
            content: Content of the configuration file
            
        Returns:
            Dictionary containing analysis results including rules checked
        """
        file_type = self.detect_file_type(filename, content)
        
        if file_type != 'XML':
            return {
                "summary": {
                    "total_issues": 1,
                    "high_severity": 1,
                    "medium_severity": 0,
                    "low_severity": 0
                },
                "issues": [{
                    "type": "File Type",
                    "severity": "high",
                    "line": None,
                    "description": f"Expected XML file but got {file_type}",
                    "suggestion": "Please provide an XML configuration file"
                }],
                "overall_score": 0,
                "recommendations": ["Convert file to XML format according to IFS standards"],
                "config_type": file_type,
                "filename": filename
            }
        
        # Parse XML
        xml_tree, parse_error = self.parse_xml(content)
        
        if parse_error:
            return {
                "summary": {
                    "total_issues": 1,
                    "high_severity": 1,
                    "medium_severity": 0,
                    "low_severity": 0
                },
                "issues": [{
                    "type": "XML Parsing",
                    "severity": "high",
                    "line": None,
                    "description": parse_error,
                    "suggestion": "Fix XML syntax errors. Ensure the file is well-formed XML."
                }],
                "overall_score": 0,
                "recommendations": [
                    "Validate XML syntax",
                    "Ensure all tags are properly closed",
                    "Check for invalid characters"
                ],
                "config_type": "XML",
                "filename": filename
            }
        
        # Analyze XML against IFS standards using LLM-based validation
        print("[INFO] Using LLM-based validation with parallel processing")
        
        try:
            validation_result = validate_with_llm(
                xml_content=content,
                xml_tree=xml_tree,
                rules_yaml_path='knowledge_base/rules/ifs_config_rules.yaml'
            )
            
            # Check for validation errors
            if 'error' in validation_result:
                print(f"[ERROR] LLM validation failed: {validation_result['error']}")
                return {
                    "summary": {
                        "total_issues": 1,
                        "high_severity": 1,
                        "medium_severity": 0,
                        "low_severity": 0
                    },
                    "issues": [{
                        "type": "Validation Error",
                        "severity": "high",
                        "line": None,
                        "description": f"LLM validation failed: {validation_result['error']}",
                        "suggestion": "Please check the configuration file and try again"
                    }],
                    "overall_score": 0,
                    "recommendations": ["Retry validation", "Check LLM service availability"],
                    "config_type": "XML",
                    "filename": filename
                }
            
            # Extract results from LLM validation
            primary_type = validation_result.get('configuration_type', 'Unknown')
            sub_types = validation_result.get('detected_sub_types', [])
            rules_checked = validation_result.get('checked_rules', [])
            failed_rules = validation_result.get('failed_rules', [])
            
            # Convert failed_rules to issues format
            issues = []
            for failed_rule in failed_rules:
                issues.append({
                    "type": failed_rule.get('rule_id', 'Unknown'),
                    "severity": failed_rule.get('severity', 'medium'),
                    "line": None,
                    "description": failed_rule.get('description', ''),
                    "suggestion": failed_rule.get('recommendation', ''),
                    "rule_id": failed_rule.get('rule_id', '')
                })
            
            # Calculate summary
            summary = validation_result.get('summary', {
                'total_rules_checked': len(rules_checked),
                'failed': len(failed_rules),
                'passed': len(rules_checked) - len(failed_rules)
            })
            
            # Convert to analyzer summary format
            analyzer_summary = {
                "total_issues": summary.get('failed', 0),
                "high_severity": len([i for i in issues if i.get('severity') in ['critical', 'high']]),
                "medium_severity": len([i for i in issues if i.get('severity') == 'medium']),
                "low_severity": len([i for i in issues if i.get('severity') in ['low', 'info']])
            }
            
            # Calculate overall score
            overall_score = self.calculate_score(analyzer_summary)
            
            # Extract recommendations from failed rules
            recommendations = [failed_rule.get('recommendation', '') for failed_rule in failed_rules if failed_rule.get('recommendation')]
            
            config_description = f"{primary_type} - {', '.join(sub_types)}" if sub_types else primary_type
            
            analysis_result = {
                "summary": analyzer_summary,
                "issues": issues,
                "overall_score": overall_score,
                "recommendations": recommendations,  # Send all recommendations
                "config_type": "XML",
                "filename": filename,
                "rules_checked": rules_checked,
                "detected_config_type": primary_type,
                "detected_sub_types": sub_types,
                "config_description": config_description,
                "validation_summary": summary  # Include LLM validation summary
            }
            
            return analysis_result
            
        except Exception as e:
            print(f"[ERROR] Exception during LLM validation: {e}")
            import traceback
            traceback.print_exc()
            
            return {
                "summary": {
                    "total_issues": 1,
                    "high_severity": 1,
                    "medium_severity": 0,
                    "low_severity": 0
                },
                "issues": [{
                    "type": "Validation Exception",
                    "severity": "high",
                    "line": None,
                    "description": f"Exception during validation: {str(e)}",
                    "suggestion": "Please check the logs and try again"
                }],
                "overall_score": 0,
                "recommendations": ["Check system logs", "Verify LLM service is running"],
                "config_type": "XML",
                "filename": filename
            }
    
    # Legacy methods removed - now using LLM-based validation
    # check_standards() and generate_recommendations() have been replaced by validate_with_llm()
    
    def calculate_summary(self, issues: List[Dict[str, Any]]) -> Dict[str, int]:
        """Calculate issue summary by severity"""
        summary = {
            "total_issues": len(issues),
            "high_severity": 0,
            "medium_severity": 0,
            "low_severity": 0
        }
        
        for issue in issues:
            severity = issue.get('severity', 'low').lower()
            if severity == 'high':
                summary['high_severity'] += 1
            elif severity == 'medium':
                summary['medium_severity'] += 1
            else:
                summary['low_severity'] += 1
        
        return summary
    
    def calculate_score(self, summary: Dict[str, int]) -> int:
        """
        Calculate overall configuration quality score (0-100)
        
        Scoring system:
        - Start with 100
        - Deduct points based on issues:
          - High severity: -10 points each
          - Medium severity: -5 points each
          - Low severity: -2 points each
        """
        score = 100
        score -= summary['high_severity'] * 10
        score -= summary['medium_severity'] * 5
        score -= summary['low_severity'] * 2
        
        # Ensure score is between 0 and 100
        return max(0, min(100, score))


# Maintain backward compatibility
ConfigurationAnalyzer = IFSConfigurationAnalyzer


