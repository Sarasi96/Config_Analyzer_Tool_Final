import os
import re
import xml.etree.ElementTree as ET
from typing import Dict, List, Any
from dotenv import load_dotenv
from config_type_detector import detect_configuration_type, get_applicable_rules, get_configuration_description
from dynamic_rule_checker import check_rules_by_type

load_dotenv()

class IFSConfigurationAnalyzer:
    """
    Analyzer for IFS XML Configuration Files
    Reviews XML files against IFS configuration standards
    """
    
    def __init__(self):
        # IFS standards are loaded from YAML file via dynamic_rule_checker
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
        
        # Analyze XML against IFS standards
        # First, detect configuration type
        primary_type, sub_types, type_description = detect_configuration_type(xml_tree, content)
        config_description = get_configuration_description(primary_type, sub_types)
        
        # Get applicable rules for this configuration type
        applicable_rule_ids = get_applicable_rules(primary_type, sub_types)
        
        # Check standards with intelligent rule selection
        issues, rules_checked = self.check_standards(xml_tree, content, filename, applicable_rule_ids, primary_type, sub_types)
        
        # Calculate summary
        summary = self.calculate_summary(issues)
        
        # Calculate overall score
        overall_score = self.calculate_score(summary)
        
        # Generate recommendations
        recommendations = self.generate_recommendations(issues, xml_tree)
        
        return {
            "summary": summary,
            "issues": issues,
            "overall_score": overall_score,
            "recommendations": recommendations,
            "config_type": "XML",
            "filename": filename,
            "rules_checked": rules_checked,
            "detected_config_type": primary_type,
            "detected_sub_types": sub_types,
            "config_description": config_description
        }
    
    def check_standards(self, xml_tree: ET.Element, content: str, filename: str, applicable_rule_ids: List[str], primary_type: str, sub_types: List[str]) -> tuple:
        """
        Check XML against configuration standards
        
        This method performs:
        1. General XML validation checks (XML structure, security, naming conventions)
        2. IFS-specific rules from YAML file (via check_rules_by_type)
        
        Args:
            xml_tree: Parsed XML tree
            content: Raw XML content
            filename: Name of the file
            applicable_rule_ids: List of rule IDs that apply to this config type
            primary_type: Primary configuration type detected
            sub_types: Sub-types detected in the configuration
            
        Returns:
            tuple: (issues, rules_checked) where rules_checked is a list of all rules that were evaluated
        """
        issues = []
        rules_checked = []
        
        # Helper function to check if a rule should be evaluated
        def should_check_rule(rule_id: str) -> bool:
            """Check if a rule is applicable to this configuration type"""
            return rule_id in applicable_rule_ids
        
        # Helper function to track rule checks
        def track_rule(rule_id: str, rule_name: str, status: str, details: str = ""):
            """Track a rule check with its result"""
            rules_checked.append({
                "rule_id": rule_id,
                "rule_name": rule_name,
                "status": status,  # 'passed', 'failed', 'not_applicable'
                "details": details
            })
        
        # ===================================================================
        # GENERAL XML VALIDATION CHECKS
        # These are non-IFS-specific XML quality checks
        # ===================================================================
        
        # 1. Check XML Declaration (always check for XML files)
        if should_check_rule("XML-001"):
            if not content.strip().startswith('<?xml'):
                issues.append({
                    "type": "XML Declaration",
                    "severity": "medium",
                    "line": 1,
                    "description": "XML file should start with XML declaration",
                    "suggestion": "Add <?xml version=\"1.0\" encoding=\"UTF-8\"?> at the beginning"
                })
                track_rule("XML-001", "XML Declaration Presence", "failed", "Missing XML declaration")
            else:
                track_rule("XML-001", "XML Declaration Presence", "passed", "XML declaration found")
        
        # 2. Check for empty elements
        for elem in xml_tree.iter():
            if elem.text is None and len(elem) == 0 and len(elem.attrib) == 0:
                issues.append({
                    "type": "Empty Element",
                    "severity": "low",
                    "line": None,
                    "description": f"Element '{elem.tag}' is empty with no attributes or content",
                    "suggestion": f"Consider removing empty element '{elem.tag}' or add content/attributes"
                })
        
        # 3. Check for required attributes in specific elements
        # Example: All elements should have a description or comment
        element_count = 0
        documented_elements = 0
        for elem in xml_tree.iter():
            element_count += 1
            if 'description' in elem.attrib or 'comment' in elem.attrib or 'doc' in elem.attrib:
                documented_elements += 1
        
        documentation_ratio = (documented_elements / element_count * 100) if element_count > 0 else 0
        if documentation_ratio < 30:
            issues.append({
                "type": "Documentation",
                "severity": "low",
                "line": None,
                "description": f"Only {documentation_ratio:.0f}% of elements have documentation attributes",
                "suggestion": "Add 'description' or 'comment' attributes to document configuration elements"
            })
        
        # 4. Check for hardcoded sensitive data (always check for security)
        if should_check_rule("SEC-001"):
            sensitive_patterns = [
                (r'password\s*=\s*["\'][^"\']+["\']', 'password'),
                (r'secret\s*=\s*["\'][^"\']+["\']', 'secret'),
                (r'apikey\s*=\s*["\'][^"\']+["\']', 'API key'),
                (r'token\s*=\s*["\'][^"\']+["\']', 'token'),
            ]
            
            has_sensitive_data = False
            for pattern, data_type in sensitive_patterns:
                if re.search(pattern, content, re.IGNORECASE):
                    has_sensitive_data = True
                    issues.append({
                        "type": "Security",
                        "severity": "high",
                        "line": None,
                        "description": f"Hardcoded {data_type} detected in configuration",
                        "suggestion": f"Remove hardcoded {data_type} and use secure credential management or environment variables"
                    })
            
            if has_sensitive_data:
                track_rule("SEC-001", "No Hardcoded Sensitive Data", "failed", "Hardcoded sensitive data found")
            else:
                track_rule("SEC-001", "No Hardcoded Sensitive Data", "passed", "No hardcoded sensitive data detected")
        
        # 5. Check for deprecated or problematic attributes
        for elem in xml_tree.iter():
            if 'deprecated' in elem.attrib and elem.attrib['deprecated'].lower() in ['true', '1', 'yes']:
                issues.append({
                    "type": "Deprecated Feature",
                    "severity": "medium",
                    "line": None,
                    "description": f"Element '{elem.tag}' is marked as deprecated",
                    "suggestion": f"Update configuration to use current standards instead of deprecated element '{elem.tag}'"
                })
        
        # 6. Check naming conventions for attributes
        for elem in xml_tree.iter():
            for attr_name in elem.attrib.keys():
                # Check for spaces in attribute names (should use camelCase or snake_case)
                if ' ' in attr_name:
                    issues.append({
                        "type": "Naming Convention",
                        "severity": "high",
                        "line": None,
                        "description": f"Attribute name '{attr_name}' contains spaces",
                        "suggestion": "Use camelCase or snake_case for attribute names (e.g., 'userName' or 'user_name')"
                    })
                
                # Check for uppercase attribute names (should be camelCase)
                if attr_name.isupper() and len(attr_name) > 1:
                    issues.append({
                        "type": "Naming Convention",
                        "severity": "low",
                        "line": None,
                        "description": f"Attribute name '{attr_name}' is all uppercase",
                        "suggestion": f"Use camelCase for attribute names: '{attr_name.lower()}'"
                    })
        
        # 7. Check for missing namespace declarations in root
        if xml_tree.tag and ':' not in xml_tree.tag:
            # Check if xmlns is defined
            has_namespace = any(key.startswith('{http') or key == 'xmlns' or key.startswith('xmlns:') 
                              for key in xml_tree.attrib.keys())
            if not has_namespace and element_count > 5:
                issues.append({
                    "type": "Namespace",
                    "severity": "low",
                    "line": 1,
                    "description": "No XML namespace defined in root element",
                    "suggestion": "Consider adding xmlns attribute to define XML namespace for better validation"
                })
        
        # 8. Check for duplicate IDs
        ids_found = {}
        for elem in xml_tree.iter():
            if 'id' in elem.attrib:
                elem_id = elem.attrib['id']
                if elem_id in ids_found:
                    issues.append({
                        "type": "Duplicate ID",
                        "severity": "high",
                        "line": None,
                        "description": f"Duplicate ID '{elem_id}' found in multiple elements",
                        "suggestion": f"Each ID must be unique. Change duplicate ID '{elem_id}' to a unique value"
                    })
                ids_found[elem_id] = elem.tag
        
        # 9. Check configuration size
        if len(content) > 50000:  # 50KB
            issues.append({
                "type": "Configuration Size",
                "severity": "low",
                "line": None,
                "description": f"Configuration file is large ({len(content)} characters)",
                "suggestion": "Consider splitting large configuration into smaller, modular files for better maintainability"
            })
        
        # 10. Check for proper boolean values
        for elem in xml_tree.iter():
            for attr_name, attr_value in elem.attrib.items():
                if attr_name.lower() in ['enabled', 'disabled', 'active', 'required', 'optional']:
                    if attr_value.lower() not in ['true', 'false', '1', '0', 'yes', 'no']:
                        issues.append({
                            "type": "Value Format",
                            "severity": "medium",
                            "line": None,
                            "description": f"Boolean attribute '{attr_name}' has non-standard value '{attr_value}'",
                            "suggestion": f"Use standard boolean values: 'true'/'false' or '1'/'0' for attribute '{attr_name}'"
                        })
        
        # ===================================================================
        # IFS-SPECIFIC RULES VALIDATION
        # All IFS rules are loaded from ifs_config_rules.yaml and checked
        # via dynamic_rule_checker.check_rules_by_type()
        # ===================================================================
        
        # ===================================================================
        # DYNAMIC RULE CHECKING BASED ON CONFIGURATION TYPE
        # ===================================================================
        
        # Check type-specific rules dynamically
        type_specific_issues, type_specific_rules = check_rules_by_type(
            primary_type, sub_types, xml_tree, content, applicable_rule_ids
        )
        
        # Merge type-specific results
        issues.extend(type_specific_issues)
        rules_checked.extend(type_specific_rules)
        
        return issues, rules_checked
    
    def validate_element_name(self, name: str) -> bool:
        """
        Validate element name against naming conventions
        You can customize this based on your IFS standards
        """
        # Example: PascalCase validation
        # return bool(re.match(r'^[A-Z][a-zA-Z0-9]*$', name))
        return True  # Placeholder
    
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
    
    def generate_recommendations(self, issues: List[Dict[str, Any]], xml_tree: ET.Element) -> List[str]:
        """Generate recommendations based on analysis"""
        recommendations = []
        
        # Group issues by type
        issue_types = {}
        for issue in issues:
            issue_type = issue.get('type', 'General')
            if issue_type not in issue_types:
                issue_types[issue_type] = 0
            issue_types[issue_type] += 1
        
        # Generate recommendations based on issue types
        if 'Security' in issue_types:
            recommendations.append("Review and address all security-related configuration issues")
        
        if 'Naming Convention' in issue_types or 'IFS Naming Convention' in issue_types:
            recommendations.append("Standardize naming conventions across the configuration according to IFS best practices")
        
        if 'Structure' in issue_types:
            recommendations.append("Review XML structure to ensure compliance with IFS standards")
        
        if 'Required Attribute' in issue_types:
            recommendations.append("Add all required attributes to configuration elements")
        
        # IFS-specific recommendations
        if 'IFS Deprecated Feature' in issue_types:
            recommendations.append("⚠️ CRITICAL: Migrate from deprecated Execute Online SQL to BPA Workflows as per IFS Cloud guidelines")
            recommendations.append("Plan a phased migration strategy to replace Execute Online SQL with Workflows, Extend on the Outside, or Extend on the Inside")
        
        if 'IFS Layering Violation' in issue_types:
            recommendations.append("⚠️ CRITICAL: Fix layering violations to prevent deployment issues and maintain supportability")
            recommendations.append("Ensure Customizations do not depend on Configuration objects (Custom Attributes, Enumerations, Entities, or Events)")
        
        if 'SQL Performance Issue' in issue_types or 'SQL Translation Issue' in issue_types:
            recommendations.append("⚠️ CRITICAL: Fix SQL quality issues - GET functions in WHERE and missing _DB columns cause major performance and translation problems")
            recommendations.append("Review all SQL statements: use JOINs instead of GET functions, always use _DB columns for states/enumerations")
        
        if 'Performance Bottleneck' in issue_types:
            recommendations.append("⚠️ HIGH PRIORITY: Address performance bottlenecks - Online SQL, complex queries, and excessive data loading impact user experience")
            recommendations.append("Replace synchronous SQL with asynchronous workflows, optimize quick reports, use proper filtering")
        
        if 'Workflow Performance Issue' in issue_types or 'Workflow Complexity Issue' in issue_types:
            recommendations.append("⚠️ CRITICAL: Workflow issues detected - Missing $select/$filter and excessive complexity cause performance problems")
            recommendations.append("Always use $select and $filter in API calls, simplify complex logic, avoid deep nesting and workflow chaining")
        
        if 'Workflow Design Issue' in issue_types or 'Workflow Integration Issue' in issue_types:
            recommendations.append("Review workflow design: use entity-based projections, implement proper error handling for integrations")
            recommendations.append("Avoid workflow chaining - consolidate logic or use event-driven patterns instead")
        
        if 'Workflow Code Quality' in issue_types:
            recommendations.append("Improve JavaScript code quality: add try-catch error handling, use let/const, include logging for debugging")
        
        if 'IFS Modernization Recommendation' in issue_types:
            recommendations.append("Consider adopting modern IFS Cloud patterns: Workflows for business logic, Query Designer for data sources")
        
        if 'IFS Best Practice' in issue_types or 'IFS Configuration Warning' in issue_types:
            recommendations.append("Implement IFS best practices: organize configurations in ACPs, use version control, follow naming conventions")
        
        # General IFS Cloud recommendations
        has_high_severity = any(issue.get('severity', '').lower() == 'high' for issue in issues)
        if has_high_severity:
            recommendations.append("High-severity issues detected. Address these before deploying to ensure compliance with IFS Cloud standards")
        
        if len(issues) == 0:
            recommendations.append("✅ Configuration meets current IFS Cloud standards")
            recommendations.append("Consider reviewing against updated IFS standards periodically for continuous compliance")
            recommendations.append("Ensure configuration is checked into Customer Solution Repository for impact analysis")
        else:
            # Add general IFS guidance
            recommendations.append("📚 Reference: IFS Cloud Configuration Best Practices (https://docs.ifs.com/techdocs/25r1/040_tailoring/225_configuration/150_config_best_practice/)")
        
        return recommendations


# Maintain backward compatibility
ConfigurationAnalyzer = IFSConfigurationAnalyzer

