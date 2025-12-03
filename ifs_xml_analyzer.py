import os
import re
import xml.etree.ElementTree as ET
from typing import Dict, List, Any
from dotenv import load_dotenv
from ifs_config_standards import load_ifs_standards, get_all_ifs_rules, IFS_SQL_QUALITY_RULES, IFS_PERFORMANCE_RULES, IFS_WORKFLOW_RULES
from config_type_detector import detect_configuration_type, get_applicable_rules, get_configuration_description
from dynamic_rule_checker import check_rules_by_type

load_dotenv()

class IFSConfigurationAnalyzer:
    """
    Analyzer for IFS XML Configuration Files
    Reviews XML files against IFS configuration standards
    """
    
    def __init__(self):
        # Load IFS standards
        self.standards = load_ifs_standards()
        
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
        Check XML against IFS configuration standards with intelligent rule selection
        
        This method now checks only the rules that are applicable to the detected configuration type.
        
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
        # TEMPORARY EXAMPLE STANDARDS FOR TESTING
        # Replace these with your actual IFS configuration standards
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
        # IFS CLOUD OFFICIAL STANDARDS VALIDATION
        # Based on: https://docs.ifs.com/techdocs/25r1/040_tailoring/225_configuration/150_config_best_practice/
        # ===================================================================
        
        # Get all IFS rules
        ifs_rules = get_all_ifs_rules()
        
        # Define deprecated SQL patterns (used by multiple checks)
        deprecated_sql_patterns = [
            'ExecuteOnlineSQL', 'Execute Online SQL', 'OnlineSQL', 
            'EXECUTE_ONLINE_SQL', 'ExecuteSQLOnline', 'ExecuteSQL',
            'execute_online_sql', 'executeonlinesql'
        ]
        
        # 1. Check for deprecated Execute Online SQL (IFS-VAL-001)
        if should_check_rule("IFS-VAL-001"):
            has_deprecated_sql = False
            for pattern in deprecated_sql_patterns:
                if pattern.lower() in content.lower():
                    has_deprecated_sql = True
                    issues.append({
                        "type": "IFS Deprecated Feature",
                        "severity": "high",
                        "line": None,
                        "description": f"Execute Online SQL event actions are deprecated in IFS Cloud (Rule: IFS-VAL-001)",
                        "suggestion": "Replace Execute Online SQL event actions with BPA Workflows. Workflows can handle data enrichment, validation, and user interaction without breaking layering rules"
                    })
                    track_rule("IFS-VAL-001", "Execute Online SQL Deprecated", "failed", "Deprecated Execute Online SQL found")
                    break  # Only report once
            
            if not has_deprecated_sql:
                track_rule("IFS-VAL-001", "Execute Online SQL Deprecated", "passed", "No deprecated Execute Online SQL found")
        
        # 2. Check for Custom Utility Package dependencies on configurations (IFS-VAL-002)
        forbidden_dependencies = ['CustomAttribute', 'CustomEnumeration', 'CustomEntity', 'CustomEvent']
        has_utility_package = False
        has_forbidden_dependency = False
        
        for elem in xml_tree.iter():
            # Check if this is a utility package
            if 'utility' in elem.tag.lower() or 'package' in elem.tag.lower():
                has_utility_package = True
            
            # Check for forbidden dependencies
            for dep in forbidden_dependencies:
                if dep in elem.tag or (elem.text and dep in elem.text):
                    has_forbidden_dependency = True
                    break
        
        if has_utility_package and has_forbidden_dependency:
            issues.append({
                "type": "IFS Layering Violation",
                "severity": "high",
                "line": None,
                "description": "Custom Utility Package appears to depend on Configuration objects (Rule: IFS-VAL-002)",
                "suggestion": "Remove dependencies on Custom Attributes, Custom Enumerations, Custom Entities, and Custom Events from Utility Packages. Use Workflows or Extend on the Outside instead"
            })
            track_rule("IFS-VAL-002", "Utility Package Layering", "failed", "Utility package depends on configuration objects")
        elif has_utility_package:
            track_rule("IFS-VAL-002", "Utility Package Layering", "passed", "Utility package does not depend on configuration objects")
        else:
            track_rule("IFS-VAL-002", "Utility Package Layering", "not_applicable", "No utility package found")
        
        # 3. Check for Custom View dependencies (IFS-VAL-003)
        has_custom_view = False
        for elem in xml_tree.iter():
            if 'view' in elem.tag.lower() and ('custom' in elem.tag.lower() or 'custom' in str(elem.attrib).lower()):
                has_custom_view = True
                # Check if it references custom attributes or entities
                if has_forbidden_dependency:
                    issues.append({
                        "type": "IFS Layering Violation",
                        "severity": "high",
                        "line": None,
                        "description": "Custom View depends on Custom Attributes or Custom Entities (Rule: IFS-VAL-003)",
                        "suggestion": "Use Query Designer instead of Custom Views that depend on Custom Attributes or Custom Entities. Query Designer is in the Configuration layer"
                    })
                    break
        
        # 4. Check ACP naming convention (IFS-NM-001)
        if should_check_rule("IFS-NM-001"):
            acp_elements = ['ApplicationConfigurationPackage', 'ACP', 'Package', 'ConfigurationPackage', 'APPLICATION_CONFIGURATION']
            acp_found = False
            for elem in xml_tree.iter():
                # Check if root element is APPLICATION_CONFIGURATION or if any element matches ACP types
                if xml_tree.tag == 'APPLICATION_CONFIGURATION' or any(acp_type in elem.tag for acp_type in acp_elements):
                    acp_found = True
                    # For APPLICATION_CONFIGURATION root, check the NAME element
                    if xml_tree.tag == 'APPLICATION_CONFIGURATION':
                        name_elem = xml_tree.find('.//NAME')
                        if name_elem is not None and name_elem.text:
                            name_attr = name_elem.text
                        else:
                            name_attr = None
                    else:
                        # Check for name attribute in other ACP types
                        name_attr = elem.attrib.get('name') or elem.attrib.get('Name') or elem.attrib.get('id')
                    
                    if name_attr:
                        # Check if it starts with common prefixes
                        valid_prefixes = ['IFS', 'ifs', 'IFS_', 'ifs_', 'OS_']
                        has_valid_prefix = any(name_attr.startswith(prefix) for prefix in valid_prefixes)
                        
                        # Also check if it's well-structured (PascalCase or with underscores)
                        is_well_structured = bool(re.match(r'^[A-Z][a-zA-Z0-9_]*$', name_attr))
                        
                        if not has_valid_prefix and not is_well_structured:
                            issues.append({
                                "type": "IFS Naming Convention",
                                "severity": "medium",
                                "line": None,
                                "description": f"ACP name '{name_attr}' should be prefixed with 'IFS', 'OS_', Partner Name, or consultant/user name (Rule: IFS-NM-001)",
                                "suggestion": "Prefix the ACP Name with 'IFS', 'OS_YYYY_XXX', Partner Name, or the consultant/user name who created the objects for easy tracing"
                            })
                            track_rule("IFS-NM-001", "ACP Naming Convention", "failed", f"ACP name '{name_attr}' doesn't follow convention")
                        else:
                            track_rule("IFS-NM-001", "ACP Naming Convention", "passed", f"ACP name '{name_attr}' follows convention")
                    break
            
            if not acp_found:
                track_rule("IFS-NM-001", "ACP Naming Convention", "not_applicable", "No ACP elements found")
        
        # Check ACP version numbering (IFS-ACP-002) if it's an ACP
        if should_check_rule("IFS-ACP-002"):
            if primary_type == 'APPLICATION_CONFIGURATION' and xml_tree.tag == 'APPLICATION_CONFIGURATION':
                version_elem = xml_tree.find('.//VERSION')
                if version_elem is not None and version_elem.text:
                    version = version_elem.text
                    # Check if version starts with reasonable format (1.0, 2.0, etc.)
                    if not re.match(r'^\d+\.\d+', version):
                        issues.append({
                            "type": "IFS Configuration Warning",
                            "severity": "low",
                            "line": None,
                            "description": f"ACP version '{version}' doesn't follow standard numbering format (Rule: IFS-ACP-002)",
                            "suggestion": "Use standard version format like 1.0, 1.1, 2.0 for ACP versions"
                        })
                        track_rule("IFS-ACP-002", "ACP Version Numbering", "failed", f"Version '{version}' doesn't follow standard format")
                    else:
                        track_rule("IFS-ACP-002", "ACP Version Numbering", "passed", f"Version '{version}' follows standard format")
                else:
                    issues.append({
                        "type": "IFS Configuration Warning",
                        "severity": "medium",
                        "line": None,
                        "description": "ACP is missing VERSION element (Rule: IFS-ACP-002)",
                        "suggestion": "Add VERSION element with format like 1.0 for proper version tracking"
                    })
                    track_rule("IFS-ACP-002", "ACP Version Numbering", "failed", "VERSION element missing")
            else:
                track_rule("IFS-ACP-002", "ACP Version Numbering", "not_applicable", "Not an ACP file")
        
        # 5. Check Association naming clarity (IFS-NM-002)
        association_elements = ['Association', 'EntityAssociation']
        for elem in xml_tree.iter():
            if any(assoc_type in elem.tag for assoc_type in association_elements):
                name_attr = elem.attrib.get('name') or elem.attrib.get('Name')
                if name_attr:
                    # Check if name is too generic or unclear
                    generic_names = ['assoc', 'association', 'rel', 'relation', 'link', 'ref', 'reference']
                    is_generic = name_attr.lower() in generic_names
                    
                    # Check if it's a single word (might not indicate relationship clearly)
                    is_single_word = len(name_attr.split('_')) == 1 and len(name_attr.split()) == 1
                    
                    if is_generic or (is_single_word and len(name_attr) < 8):
                        issues.append({
                            "type": "IFS Naming Convention",
                            "severity": "low",
                            "line": None,
                            "description": f"Association name '{name_attr}' may not clearly indicate parent/child relationship (Rule: IFS-NM-002)",
                            "suggestion": "Use an Association Name that clearly indicates the parent/child relationship (e.g., CustomerOrders, OrderLines, EmployeeDepartments)"
                        })
        
        # 6. Check for layering separation (IFS-ST-002)
        # Look for signs of customizations depending on configurations
        customization_indicators = ['custom', 'customization', 'extend', 'extension']
        configuration_indicators = ['CustomAttribute', 'CustomEnumeration', 'CustomEntity', 'CustomEvent']
        
        has_customization = any(indicator in content.lower() for indicator in customization_indicators)
        has_configuration = any(indicator in content for indicator in configuration_indicators)
        
        if has_customization and has_configuration:
            # Check if they appear to be linked (simple heuristic)
            for config_indicator in configuration_indicators:
                if config_indicator in content:
                    # Look for references in same context
                    context_window = 500  # characters
                    pos = content.find(config_indicator)
                    if pos != -1:
                        context = content[max(0, pos-context_window):pos+context_window].lower()
                        if any(cust in context for cust in customization_indicators):
                            issues.append({
                                "type": "IFS Layering Violation",
                                "severity": "high",
                                "line": None,
                                "description": "Possible customization depending on configuration detected (Rule: IFS-ST-002)",
                                "suggestion": "Maintain clear separation between Customization and Configuration layers. Customizations must not depend on Custom Attributes, Custom Enumerations, Custom Entities, or Custom Events"
                            })
                            break
        
        # 7. Repository check-in recommendation (IFS-SEC-001)
        # Check if there's any indication of version control or repository tracking
        has_version_info = False
        for elem in xml_tree.iter():
            if any(attr in elem.attrib for attr in ['version', 'Version', 'repository', 'Repository', 'vcs', 'git']):
                has_version_info = True
                break
        
        if not has_version_info and element_count > 10:  # Only for substantial configurations
            issues.append({
                "type": "IFS Best Practice",
                "severity": "low",
                "line": None,
                "description": "No version control information found (Rule: IFS-SEC-001)",
                "suggestion": "Check the ACP into the Customer Solution Repository so that impact analysis of updates can be performed"
            })
            track_rule("IFS-SEC-001", "Version Control Information", "failed", "No version control information found")
        elif has_version_info:
            track_rule("IFS-SEC-001", "Version Control Information", "passed", "Version control information present")
        else:
            track_rule("IFS-SEC-001", "Version Control Information", "not_applicable", "Configuration too small to require version control tracking")
        
        # 8. Workflow recommendation (IFS-BP-001)
        # If Execute Online SQL is found, suggest workflow
        if any(pattern.lower() in content.lower() for pattern in deprecated_sql_patterns):
            issues.append({
                "type": "IFS Modernization Recommendation",
                "severity": "medium",
                "line": None,
                "description": "Consider migrating to BPA Workflows (Rule: IFS-BP-001)",
                "suggestion": "Use Workflows for data enrichment, validation, and user interaction. Workflows exist in the Configuration layer and can manipulate both standard and Custom Attributes without breaking layering rules"
            })
        
        # ===================================================================
        # SQL QUALITY VALIDATION (IFS-SQL-xxx)
        # ===================================================================
        
        # IFS-SQL-001: GET Functions in WHERE Clause
        sql_get_patterns = [
            r'WHERE\s+.*\bGET_[A-Z_]+\s*\(',
            r'WHERE\s+.*\b[A-Z_]+_API\.Get_[A-Z_]+\s*\(',
            r'AND\s+.*\bGET_[A-Z_]+\s*\(',
            r'AND\s+.*\b[A-Z_]+_API\.Get_[A-Z_]+\s*\('
        ]
        
        has_get_in_where = False
        for pattern in sql_get_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                has_get_in_where = True
                issues.append({
                    "type": "SQL Performance Issue",
                    "severity": "high",
                    "line": None,
                    "description": "GET function used in WHERE clause - major performance issue (Rule: IFS-SQL-001)",
                    "suggestion": "Rewrite queries to use direct table/view access or JOIN operations instead of GET functions in WHERE clauses",
                    "rule_id": "IFS-SQL-001"
                })
                track_rule("IFS-SQL-001", "No GET Functions in WHERE Clause", "failed", "GET function found in WHERE clause")
                break
        
        if not has_get_in_where:
            # Check if there's any SQL at all
            if 'SELECT' in content.upper() or 'WHERE' in content.upper():
                track_rule("IFS-SQL-001", "No GET Functions in WHERE Clause", "passed", "No GET functions in WHERE clauses")
            else:
                track_rule("IFS-SQL-001", "No GET Functions in WHERE Clause", "not_applicable", "No SQL queries found")
        
        # IFS-SQL-002: _DB Columns for States and Enumerations
        # Check for state/status columns without _DB suffix
        state_columns = ['STATE', 'STATUS', 'OBJSTATE', 'ROWSTATE', 'TYPE']
        has_db_issue = False
        for col in state_columns:
            # Pattern: WHERE column = 'value' without _DB
            pattern = rf"(?:WHERE|AND)\s+{col}\s*=\s*['\"]"
            if re.search(pattern, content, re.IGNORECASE):
                # Check if _DB version also exists nearby
                db_pattern = rf"{col}_DB"
                if not re.search(db_pattern, content, re.IGNORECASE):
                    has_db_issue = True
                    issues.append({
                        "type": "SQL Translation Issue",
                        "severity": "high",
                        "line": None,
                        "description": f"Column '{col}' used without _DB suffix - will cause translation issues (Rule: IFS-SQL-002)",
                        "suggestion": f"Use {col}_DB instead of {col} when filtering to ensure consistent behavior across all languages",
                        "rule_id": "IFS-SQL-002"
                    })
        
        if has_db_issue:
            track_rule("IFS-SQL-002", "_DB Suffix for State Columns", "failed", "State columns used without _DB suffix")
        else:
            # Check if there are state columns at all
            has_state_columns = any(re.search(rf"\b{col}\b", content, re.IGNORECASE) for col in state_columns)
            if has_state_columns:
                track_rule("IFS-SQL-002", "_DB Suffix for State Columns", "passed", "All state columns use _DB suffix")
            else:
                track_rule("IFS-SQL-002", "_DB Suffix for State Columns", "not_applicable", "No state columns found")
        
        # IFS-SQL-003: Enabled on Reports Flag
        # Check if custom attributes are marked for reports
        for elem in xml_tree.iter():
            if 'CustomAttribute' in elem.tag or 'custom_attribute' in elem.tag.lower():
                enabled_for_reports = elem.attrib.get('EnabledOnReports') or elem.attrib.get('enabledOnReports')
                if enabled_for_reports and enabled_for_reports.lower() in ['true', '1', 'yes']:
                    issues.append({
                        "type": "IFS Configuration Warning",
                        "severity": "medium",
                        "line": None,
                        "description": "Custom attribute marked as 'Enabled on Reports' (Rule: IFS-SQL-003)",
                        "suggestion": "Only set 'Enabled on Reports' when field is actually used in Report Designer or SSRS Report to avoid unnecessary data exposure",
                        "rule_id": "IFS-SQL-003"
                    })
        
        # ===================================================================
        # PERFORMANCE BOTTLENECK DETECTION (IFS-PERF-xxx)
        # ===================================================================
        
        # IFS-PERF-001: Online SQL Event Actions (already covered above, but add specific performance context)
        if any(pattern.lower() in content.lower() for pattern in deprecated_sql_patterns):
            issues.append({
                "type": "Performance Bottleneck",
                "severity": "high",
                "line": None,
                "description": "Online SQL event action detected - blocks UI and causes performance issues (Rule: IFS-PERF-001)",
                "suggestion": "Replace with asynchronous workflows or background jobs for better performance",
                "rule_id": "IFS-PERF-001",
                "performance_impact": "Blocks user interface during execution"
            })
        
        # IFS-PERF-002: Quick Reports with Complex SQL
        # Check for quick report indicators
        is_quick_report = False
        for elem in xml_tree.iter():
            if 'QuickReport' in elem.tag or 'quick_report' in elem.tag.lower():
                is_quick_report = True
                break
        
        if is_quick_report:
            # Check for SQL complexity indicators
            sql_complexity_issues = []
            
            # Count JOINs
            join_count = len(re.findall(r'\bJOIN\b', content, re.IGNORECASE))
            if join_count > 5:
                sql_complexity_issues.append(f"Multiple JOINs detected ({join_count})")
            
            # Check for subqueries
            if re.search(r'SELECT.*FROM\s*\(.*SELECT', content, re.IGNORECASE | re.DOTALL):
                sql_complexity_issues.append("Subqueries detected in SELECT or FROM")
            
            # Check for DISTINCT
            if re.search(r'\bDISTINCT\b', content, re.IGNORECASE):
                sql_complexity_issues.append("DISTINCT operation detected")
            
            # Check for missing WHERE clause
            if 'SELECT' in content.upper() and 'WHERE' not in content.upper():
                sql_complexity_issues.append("No WHERE clause - may return excessive data")
            
            if sql_complexity_issues:
                issues.append({
                    "type": "Performance Bottleneck",
                    "severity": "medium",
                    "line": None,
                    "description": f"Quick report has complex SQL: {', '.join(sql_complexity_issues)} (Rule: IFS-PERF-002)",
                    "suggestion": "Optimize SQL, add appropriate indexes, use Query Designer for complex data sources",
                    "rule_id": "IFS-PERF-002"
                })
        
        # IFS-PERF-003: Read-Only Custom Attributes with SQL
        for elem in xml_tree.iter():
            if 'CustomAttribute' in elem.tag or 'custom_attribute' in elem.tag.lower():
                # Check if it's read-only and has SQL
                is_readonly = elem.attrib.get('ReadOnly') or elem.attrib.get('readonly')
                has_sql = False
                
                # Check child elements for SQL content
                for child in elem.iter():
                    if child.text and 'SELECT' in child.text.upper():
                        has_sql = True
                        break
                
                if is_readonly and has_sql:
                    issues.append({
                        "type": "Performance Bottleneck",
                        "severity": "medium",
                        "line": None,
                        "description": "Read-only custom attribute uses SQL - executes on every record load (Rule: IFS-PERF-003)",
                        "suggestion": "Consider using derived attributes, workflows, or background jobs to populate data",
                        "rule_id": "IFS-PERF-003",
                        "performance_impact": "Can cause N+1 query problems in lists/grids"
                    })
        
        # ===================================================================
        # WORKFLOW (BPA) VALIDATION (IFS-WF-xxx)
        # ===================================================================
        
        # Detect if this is a workflow configuration
        is_workflow = False
        for elem in xml_tree.iter():
            if any(wf_indicator in elem.tag.lower() for wf_indicator in ['workflow', 'bpa', 'process']):
                is_workflow = True
                break
        
        if is_workflow:
            # IFS-WF-001: Projections from Quick Reports
            if is_quick_report and any('projection' in elem.tag.lower() for elem in xml_tree.iter()):
                issues.append({
                    "type": "Workflow Design Issue",
                    "severity": "medium",
                    "line": None,
                    "description": "Projection created from Quick Report detected (Rule: IFS-WF-001)",
                    "suggestion": "Use proper entity-based projections or Query Designer for better performance and maintainability",
                    "rule_id": "IFS-WF-001"
                })
            
            # IFS-WF-002: Missing $select in API Read Tasks
            api_pattern_found = False
            has_select_param = False
            
            for elem in xml_tree.iter():
                elem_text = elem.text or ''
                elem_attribs = str(elem.attrib)
                combined = elem_text + elem_attribs
                
                # Check for API patterns
                if any(pattern in combined for pattern in ['/projection/v1/', '.svc/', '/int/v1/', 'ifsapplications']):
                    api_pattern_found = True
                    
                    # Check for $select parameter
                    if '$select' in combined or '%24select' in combined:
                        has_select_param = True
            
            if api_pattern_found and not has_select_param:
                issues.append({
                    "type": "Workflow Performance Issue",
                    "severity": "high",
                    "line": None,
                    "description": "API read task detected without $select parameter (Rule: IFS-WF-002)",
                    "suggestion": "Always use $select=field1,field2,field3 to specify only required fields",
                    "rule_id": "IFS-WF-002",
                    "performance_impact": "Retrieves all fields causing unnecessary data transfer and processing"
                })
            
            # IFS-WF-003: Missing Filters in API Read Tasks
            has_filter_param = False
            for elem in xml_tree.iter():
                elem_text = elem.text or ''
                elem_attribs = str(elem.attrib)
                combined = elem_text + elem_attribs
                
                if '$filter' in combined or '%24filter' in combined or 'WHERE' in combined.upper():
                    has_filter_param = True
                    break
            
            if api_pattern_found and not has_filter_param:
                issues.append({
                    "type": "Workflow Performance Issue",
                    "severity": "high",
                    "line": None,
                    "description": "API read task detected without $filter parameter (Rule: IFS-WF-003)",
                    "suggestion": "Apply appropriate $filter conditions to limit result sets",
                    "rule_id": "IFS-WF-003",
                    "performance_impact": "Can load thousands of records causing memory and performance issues"
                })
            
            # IFS-WF-004: Heavy Use of Loops
            loop_patterns = ['loop', 'foreach', 'while', 'iteration', 'recursive', 'repeat']
            loop_count = 0
            nested_loops = 0
            
            for pattern in loop_patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                loop_count += len(matches)
            
            # Check for nested loops (simplified heuristic)
            for elem in xml_tree.iter():
                if any(lp in elem.tag.lower() for lp in loop_patterns):
                    # Check if parent also has loop
                    parent = xml_tree.find('.//' + elem.tag + '/..')
                    if parent is not None and any(lp in parent.tag.lower() for lp in loop_patterns):
                        nested_loops += 1
            
            if loop_count > 3 or nested_loops > 0:
                issues.append({
                    "type": "Workflow Complexity Issue",
                    "severity": "high",
                    "line": None,
                    "description": f"Heavy use of loops detected (Count: {loop_count}, Nested: {nested_loops}) (Rule: IFS-WF-004)",
                    "suggestion": "Redesign to use batch processing or set-based operations where possible",
                    "rule_id": "IFS-WF-004"
                })
            
            # IFS-WF-005: Complex Conditional Logic
            condition_patterns = ['condition', 'if', 'else', 'switch', 'case', 'decision']
            condition_count = 0
            
            for pattern in condition_patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                condition_count += len(matches)
            
            # Check for parallel branches
            parallel_branch_count = len(re.findall(r'parallel|branch', content, re.IGNORECASE))
            
            if condition_count > 10 or parallel_branch_count > 5:
                issues.append({
                    "type": "Workflow Complexity Issue",
                    "severity": "medium",
                    "line": None,
                    "description": f"Complex conditional logic detected (Conditions: {condition_count}, Branches: {parallel_branch_count}) (Rule: IFS-WF-005)",
                    "suggestion": "Simplify logic, use lookup tables or configuration-driven approaches",
                    "rule_id": "IFS-WF-005"
                })
            
            # IFS-WF-006: Multiple External Integrations
            integration_patterns = ['REST', 'SOAP', 'HTTP', 'https://', 'http://', 'External', 'WebService']
            integration_count = 0
            
            for pattern in integration_patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                integration_count += len(matches)
            
            if integration_count > 2:
                issues.append({
                    "type": "Workflow Integration Issue",
                    "severity": "medium",
                    "line": None,
                    "description": f"Multiple external integrations detected (Count: {integration_count}) (Rule: IFS-WF-006)",
                    "suggestion": "Implement robust error handling, retry logic, and proper authentication management",
                    "rule_id": "IFS-WF-006"
                })
            
            # IFS-WF-007: Workflow Triggering Workflows
            workflow_call_patterns = ['call.*workflow', 'trigger.*workflow', 'invoke.*workflow', 'start.*workflow']
            workflow_calls = 0
            
            for pattern in workflow_call_patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                workflow_calls += len(matches)
            
            if workflow_calls > 0:
                issues.append({
                    "type": "Workflow Design Issue",
                    "severity": "high",
                    "line": None,
                    "description": f"Workflow triggering other workflows detected (Count: {workflow_calls}) (Rule: IFS-WF-007)",
                    "suggestion": "Consolidate logic or use event-driven architecture instead of workflow chains",
                    "rule_id": "IFS-WF-007",
                    "performance_impact": "Can cause cascading executions and resource exhaustion"
                })
            
            # IFS-WF-008: JavaScript Code Quality
            # Check for JavaScript content
            has_javascript = False
            javascript_content = ""
            
            for elem in xml_tree.iter():
                if elem.text and ('javascript' in elem.tag.lower() or 'script' in elem.tag.lower()):
                    has_javascript = True
                    javascript_content = elem.text
                    break
            
            if has_javascript:
                js_issues = []
                
                # Check for try-catch blocks
                if 'try' not in javascript_content.lower() or 'catch' not in javascript_content.lower():
                    js_issues.append("Missing error handling (try-catch)")
                
                # Check for var (should use let/const)
                if re.search(r'\bvar\b', javascript_content):
                    js_issues.append("Uses 'var' instead of 'let'/'const'")
                
                # Check for console.log (basic logging check)
                if 'console.log' not in javascript_content and 'log' not in javascript_content.lower():
                    js_issues.append("No logging for debugging")
                
                # Check for deprecated functions
                deprecated_js = ['eval(', 'with(', 'arguments.caller']
                for dep in deprecated_js:
                    if dep in javascript_content:
                        js_issues.append(f"Uses deprecated function: {dep}")
                
                if js_issues:
                    issues.append({
                        "type": "Workflow Code Quality",
                        "severity": "medium",
                        "line": None,
                        "description": f"JavaScript code quality issues: {', '.join(js_issues)} (Rule: IFS-WF-008)",
                        "suggestion": "Follow JavaScript best practices, implement proper error handling, add logging for debugging",
                        "rule_id": "IFS-WF-008"
                    })
        
        # ===================================================================
        # END OF VALIDATION LOGIC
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

