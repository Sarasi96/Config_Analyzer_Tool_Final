"""
Dynamic Rule Checker
Loads rules from YAML and checks them based on configuration type
Enhanced with comprehensive XML-specific validation
"""

import yaml
import re
import xml.etree.ElementTree as ET


def load_rules_from_yaml(rules_file='knowledge_base/rules/ifs_config_rules.yaml'):
    """Load all rules from YAML file"""
    try:
        with open(rules_file, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
            return data.get('rules', [])
    except Exception as e:
        print(f"Error loading rules from {rules_file}: {e}")
        return []


def get_rule_by_id(rule_id, all_rules=None):
    """Get a specific rule by ID"""
    if all_rules is None:
        all_rules = load_rules_from_yaml()
    for rule in all_rules:
        if rule['id'] == rule_id:
            return rule
    return None


def find_element_text(xml_tree, tag_name):
    """Find text content of an element by tag name"""
    elem = xml_tree.find(f'.//{tag_name}')
    return elem.text.strip() if elem is not None and elem.text else None


def find_all_elements_text(xml_tree, tag_name):
    """Find all text content of elements by tag name"""
    elements = xml_tree.findall(f'.//{tag_name}')
    return [elem.text.strip() for elem in elements if elem.text]


def check_c_prefix(name, allow_exception=False):
    """Check if a name has the C_ prefix"""
    if not name:
        return False
    return name.startswith('C_') or (allow_exception and name.startswith('c_'))


def check_workflow_rules(xml_tree, content, rules_checked, issues, check_bpa_rules=True):
    """Check workflow-specific rules - Enhanced implementation
    
    This function validates workflow configurations against workflow validation rules:
    - IFS-WF-*: Workflow naming and structure rules (always checked)
    - IFS-BPA-*: Workflow validation rules (BPA best practices) - only for CUSTOM_OBJECT workflows
    
    Args:
        xml_tree: Parsed XML tree
        content: Raw XML content
        rules_checked: List to append checked rules
        issues: List to append issues found
        check_bpa_rules: If True, also check BPA validation rules (IFS-BPA-*). 
                        Should be False for APPLICATION_CONFIGURATION files.
    """
    
    # Load all rules
    all_rules = load_rules_from_yaml()
    
    # Filter workflow rules
    # Always include IFS-WF-* (naming rules)
    # Conditionally include IFS-BPA-* (validation rules) based on check_bpa_rules
    if check_bpa_rules:
        workflow_rules = [r for r in all_rules if r['id'].startswith('IFS-WF-') or r['id'].startswith('IFS-BPA-')]
    else:
        workflow_rules = [r for r in all_rules if r['id'].startswith('IFS-WF-')]
    
    # Extract key workflow elements from various possible locations
    process_key = find_element_text(xml_tree, 'PROCESS_KEY')
    if not process_key:
        # Try alternative locations
        process_key = find_element_text(xml_tree, 'ProcessKey')
        if not process_key:
            # Check in WORKFLOW element
            workflow_elem = xml_tree.find('.//WORKFLOW')
            if workflow_elem is not None:
                process_key = find_element_text(workflow_elem, 'PROCESS_KEY')
    
    deploy_name = find_element_text(xml_tree, 'DEPLOY_NAME')
    if not deploy_name:
        deploy_name = find_element_text(xml_tree, 'DeployName')
        if not deploy_name:
            workflow_elem = xml_tree.find('.//WORKFLOW')
            if workflow_elem is not None:
                deploy_name = find_element_text(workflow_elem, 'DEPLOY_NAME')
    
    workflow_name = find_element_text(xml_tree, 'NAME')
    
    # Extract BPA_DIAGRAM content for BPMN analysis
    # This is critical because BPMN content is nested and may be in CDATA
    # Also extract from raw content string in case XML parsing had issues
    bpa_diagram_content = ""
    
    # Method 1: Try to extract from parsed XML tree
    bpa_diagram_elem = xml_tree.find('.//BPA_DIAGRAM')
    if bpa_diagram_elem is not None:
        # Get text content (handles CDATA automatically)
        if bpa_diagram_elem.text:
            bpa_diagram_content = bpa_diagram_elem.text
        # Also try to get all text from nested elements
        all_text = " ".join(bpa_diagram_elem.itertext())
        if all_text and all_text not in bpa_diagram_content:
            bpa_diagram_content += " " + all_text
    
    # Method 2: Extract from raw content string (fallback if XML parsing had issues)
    # This handles cases where BPA_DIAGRAM contains XML that breaks parsing
    if not bpa_diagram_content or len(bpa_diagram_content) < 50:
        import re
        # Try to extract BPA_DIAGRAM content using regex
        bpa_pattern = r'<BPA_DIAGRAM[^>]*>(.*?)</BPA_DIAGRAM>'
        matches = re.findall(bpa_pattern, content, re.DOTALL | re.IGNORECASE)
        if matches:
            # Get the longest match (most complete)
            bpa_diagram_content = max(matches, key=len)
            # Remove CDATA markers if present
            bpa_diagram_content = bpa_diagram_content.replace('<![CDATA[', '').replace(']]>', '')
    
    # Combine content for searching - prioritize BPA_DIAGRAM content
    search_content = bpa_diagram_content if bpa_diagram_content else content
    # Also search in full content as fallback
    combined_content = bpa_diagram_content + " " + content if bpa_diagram_content else content
    
    for rule in workflow_rules:
        rule_id = rule['id']
        rule_name = rule['name']
        
        # IFS-WF-001: Check for bpa prefix
        if rule_id == 'IFS-WF-001':
            if process_key:
                if not process_key.startswith('bpa'):
                    issues.append({
                        "type": "Workflow Naming",
                        "severity": rule.get('severity', 'high'),
                        "line": None,
                        "description": f"Process Key '{process_key}' must start with 'bpa' prefix (Rule: {rule_id})",
                        "suggestion": f"Rename to 'bpa{process_key}'. {rule.get('recommendation', '')}"
                    })
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "failed",
                        "details": f"Process Key '{process_key}' missing 'bpa' prefix"
                    })
                else:
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "passed",
                        "details": f"Process Key '{process_key}' has correct 'bpa' prefix"
                    })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "No PROCESS_KEY found"
                })
        
        # IFS-WF-002: Check CamelCase
        elif rule_id == 'IFS-WF-002':
            if process_key:
                # Check if it's CamelCase (no underscores, hyphens, spaces)
                if '_' in process_key or '-' in process_key or ' ' in process_key:
                    issues.append({
                        "type": "Workflow Naming",
                        "severity": rule.get('severity', 'high'),
                        "line": None,
                        "description": f"Process Key '{process_key}' must use CamelCase (Rule: {rule_id})",
                        "suggestion": f"Remove underscores/hyphens. {rule.get('recommendation', '')}"
                    })
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "failed",
                        "details": f"Process Key '{process_key}' not in CamelCase"
                    })
                else:
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "passed",
                        "details": "Process Key uses CamelCase"
                    })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "No PROCESS_KEY found"
                })
        
        # IFS-WF-003: Descriptive Process Key Names
        elif rule_id == 'IFS-WF-003':
            if process_key:
                # Check length and descriptiveness (basic heuristic)
                clean_key = process_key.replace('bpa', '')
                if len(clean_key) < 5:
                    issues.append({
                        "type": "Workflow Naming",
                        "severity": rule.get('severity', 'medium'),
                        "line": None,
                        "description": f"Process Key '{process_key}' should be more descriptive (Rule: {rule_id})",
                        "suggestion": f"Use meaningful names that describe the workflow's purpose. {rule.get('recommendation', '')}"
                    })
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "failed",
                        "details": "Process Key too short to be descriptive"
                    })
                else:
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "passed",
                        "details": "Process Key appears descriptive"
                    })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "No PROCESS_KEY found"
                })
        
        # IFS-WF-004: Process Key Matches Deployment Name
        elif rule_id == 'IFS-WF-004':
            if process_key and deploy_name:
                if process_key != deploy_name:
                    issues.append({
                        "type": "Workflow Configuration",
                        "severity": rule.get('severity', 'medium'),
                        "line": None,
                        "description": f"Deployment Name '{deploy_name}' must match Process Key '{process_key}' (Rule: {rule_id})",
                        "suggestion": f"Set Deployment Name to '{process_key}'. {rule.get('recommendation', '')}"
                    })
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "failed",
                        "details": f"DEPLOY_NAME '{deploy_name}' != PROCESS_KEY '{process_key}'"
                    })
                else:
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "passed",
                        "details": "Deployment Name matches Process Key"
                    })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "PROCESS_KEY or DEPLOY_NAME not found"
                })
        
        # IFS-BPA-001: Check for $select parameter
        elif rule_id == 'IFS-BPA-001':
            # Enhanced detection of API Read tasks - search in BPA_DIAGRAM and full content
            has_api_read = (
                'ifsBpaProjectionAction' in combined_content or 
                'ifsBpaProjection' in combined_content or
                'BPA_PROJECTION_ACTION' in combined_content or
                ('READ' in combined_content and ('projection' in combined_content.lower() or 'api' in combined_content.lower()))
            )
            select_count = combined_content.count('$select')
            
            if has_api_read:
                if select_count == 0:
                    issues.append({
                        "type": "BPA Best Practice",
                        "severity": rule.get('severity', 'high'),
                        "line": None,
                        "description": f"API Read task missing $select parameter (Rule: {rule_id})",
                        "suggestion": f"Add $select to retrieve only required attributes. {rule.get('recommendation', '')}"
                    })
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "failed",
                        "details": "API Read task missing $select"
                    })
                else:
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "passed",
                        "details": f"API Read task uses $select ({select_count} found)"
                    })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "No API Read tasks found"
                })
        
        # IFS-BPA-002: Check for $filter parameter  
        elif rule_id == 'IFS-BPA-002':
            # Enhanced detection of API Read operations - search in BPA_DIAGRAM and full content
            has_api_read = (
                'ifsBpaProjectionAction' in combined_content or 
                'ifsBpaProjection' in combined_content or
                'BPA_PROJECTION_ACTION' in combined_content or
                ('READ' in combined_content and ('projection' in combined_content.lower() or 'api' in combined_content.lower()))
            )
            has_filter = '$filter' in combined_content
            
            if has_api_read:
                # This is a warning, not always required
                if not has_filter:
                    issues.append({
                        "type": "BPA Best Practice",
                        "severity": rule.get('severity', 'high'),
                        "line": None,
                        "description": f"API Read task should consider using $filter parameter (Rule: {rule_id})",
                        "suggestion": f"Add $filter to limit data loads where appropriate. {rule.get('recommendation', '')}"
                    })
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "warning",
                        "details": "API Read task without $filter - verify if filtering is needed"
                    })
                else:
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "passed",
                        "details": "API Read task uses $filter"
                    })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "No API Read tasks found"
                })
        
        # IFS-BPA-003: Check for loops
        elif rule_id == 'IFS-BPA-003':
            # Enhanced loop detection - search in BPA_DIAGRAM and full content
            has_loop = (
                'multiInstanceLoopCharacteristics' in combined_content or 
                'forEach' in combined_content or
                'loopCharacteristics' in combined_content or
                'multiInstance' in combined_content.lower() or
                'isSequential' in combined_content or
                ('collection' in combined_content.lower() and 'loop' in combined_content.lower())
            )
            
            if has_loop:
                # Check if there's any indication of iteration limits
                has_limit = (
                    'completionCondition' in combined_content or
                    'maximum' in combined_content.lower() or
                    'maxIterations' in combined_content or
                    '$top' in combined_content
                )
                
                issues.append({
                    "type": "BPA Performance",
                    "severity": rule.get('severity', 'critical'),
                    "line": None,
                    "description": f"Workflow contains loops - verify iteration limits (Rule: {rule_id})",
                    "suggestion": f"Ensure loops have maximum iteration limits to prevent performance issues. {rule.get('recommendation', '')}"
                })
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "warning" if not has_limit else "checked",
                    "details": f"Loop detected - {'iteration limit found' if has_limit else 'manual verification of limits required'}"
                })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "passed",
                    "details": "No loops detected"
                })
        
        # IFS-BPA-004: Workflow Complexity Assessment
        elif rule_id == 'IFS-BPA-004':
            # Count nesting levels and branches - search in BPA_DIAGRAM and full content
            parallel_count = combined_content.count('parallelGateway')
            exclusive_count = combined_content.count('exclusiveGateway')
            subprocess_count = combined_content.count('subProcess')
            
            complexity_score = parallel_count + exclusive_count + (subprocess_count * 2)
            
            if complexity_score > 10:
                issues.append({
                    "type": "Workflow Complexity",
                    "severity": rule.get('severity', 'high'),
                    "line": None,
                    "description": f"Workflow appears highly complex (complexity score: {complexity_score}) (Rule: {rule_id})",
                    "suggestion": f"Consider splitting into smaller sub-workflows. {rule.get('recommendation', '')}"
                })
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "warning",
                    "details": f"High complexity detected (score: {complexity_score})"
                })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "passed",
                    "details": f"Acceptable complexity (score: {complexity_score})"
                })
        
        # IFS-BPA-005: Cascading Workflow Impact
        elif rule_id == 'IFS-BPA-005':
            # Check for potential cascade triggers - search in BPA_DIAGRAM and full content
            has_event_trigger = 'messageEventDefinition' in combined_content or 'signalEventDefinition' in combined_content
            
            if has_event_trigger:
                issues.append({
                    "type": "Workflow Design",
                    "severity": rule.get('severity', 'critical'),
                    "line": None,
                    "description": f"Workflow may trigger other workflows - verify cascade protection (Rule: {rule_id})",
                    "suggestion": f"Document workflow dependencies and implement cascade depth limits. {rule.get('recommendation', '')}"
                })
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "warning",
                    "details": "Event triggers detected - verify cascade protection"
                })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "passed",
                    "details": "No event triggers detected"
                })
        
        # IFS-BPA-006: JavaScript Code Quality
        elif rule_id == 'IFS-BPA-006':
            # Check for script tasks - search in BPA_DIAGRAM and full content
            has_script = 'scriptTask' in combined_content or 'script' in combined_content.lower()
            
            if has_script:
                # Check for common issues
                has_eval = 'eval(' in combined_content
                has_console = 'console.log' in combined_content
                
                if has_eval:
                    issues.append({
                        "type": "Code Quality",
                        "severity": "critical",
                        "line": None,
                        "description": f"Workflow contains eval() - security risk (Rule: {rule_id})",
                        "suggestion": "Remove eval() usage. Use safer alternatives."
                    })
                
                if has_console:
                    issues.append({
                        "type": "Code Quality",
                        "severity": "medium",
                        "line": None,
                        "description": f"Workflow contains console.log - use proper logging (Rule: {rule_id})",
                        "suggestion": "Replace console.log with proper IFS logging mechanisms."
                    })
                
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "checked",
                    "details": "JavaScript code found - manual quality review recommended"
                })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "No JavaScript code found"
                })


def check_aurena_rules(xml_tree, content, rules_checked, issues):
    """Check Aurena/Page Configuration rules - Enhanced implementation"""
    
    all_rules = load_rules_from_yaml()
    aurena_rules = [r for r in all_rules if r['id'].startswith('IFS-AURENA-') or r['id'].startswith('IFS-PAGE-')]
    
    # Extract key elements
    object_name = find_element_text(xml_tree, 'NAME')
    object_type = find_element_text(xml_tree, 'TYPE')
    
    for rule in aurena_rules:
        rule_id = rule['id']
        rule_name = rule['name']
        
        # IFS-AURENA-001, IFS-AURENA-002, IFS-AURENA-003: General Aurena configuration checks
        if rule_id.startswith('IFS-AURENA-'):
            # Check if this is actually an Aurena page group
            if object_type and object_type in ['AURENA_PAGE_GROUP', 'CLIENT_METADATA', 'PAGE_CONFIGURATION']:
                # Look for common Aurena elements
                has_page_config = 'Page' in content or 'CLIENT' in content or 'METADATA' in content
                
                if has_page_config:
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "checked",
                        "details": f"Aurena configuration detected - manual review recommended for {rule_name}"
                    })
                else:
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "passed",
                        "details": "Basic Aurena structure appears valid"
                    })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "Not an Aurena configuration"
                })
        
        # IFS-PAGE-001, IFS-PAGE-002: Page configuration specific checks
        elif rule_id.startswith('IFS-PAGE-'):
            if 'PAGE' in content.upper():
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "checked",
                    "details": "Page configuration detected - manual review recommended"
                })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "Not a page configuration"
                })


def check_custom_field_rules(xml_tree, content, rules_checked, issues):
    """Check Custom Field rules - Enhanced implementation"""
    
    all_rules = load_rules_from_yaml()
    field_rules = [r for r in all_rules if r['id'].startswith('IFS-ATTR-')]
    
    # Find custom field elements - multiple possible structures
    custom_fields = []
    
    # Look for custom field definitions
    for elem in xml_tree.iter():
        if 'CUSTOM_FIELD' in elem.tag or 'CustomField' in elem.tag or 'ATTRIBUTE' in elem.tag:
            field_name = None
            field_comment = None
            
            # Try to find name
            name_elem = elem.find('.//NAME')
            if name_elem is None:
                name_elem = elem.find('.//FIELD_NAME')
            if name_elem is None:
                name_elem = elem.find('.//ATTRIBUTE_NAME')
            
            if name_elem is not None and name_elem.text:
                field_name = name_elem.text.strip()
            
            # Try to find comment/description
            comment_elem = elem.find('.//COMMENT')
            if comment_elem is None:
                comment_elem = elem.find('.//DESCRIPTION')
            
            if comment_elem is not None and comment_elem.text:
                field_comment = comment_elem.text.strip()
            
            if field_name:
                custom_fields.append({
                    'name': field_name,
                    'comment': field_comment
                })
    
    # Also search in content for Cf_ prefixed fields (custom fields)
    cf_pattern = r'(?:Cf_|CF_)(\w+)'
    cf_matches = re.findall(cf_pattern, content)
    for match in cf_matches:
        field_name = f'Cf_{match}' if not match.startswith('Cf_') else match
        if not any(f['name'] == field_name for f in custom_fields):
            custom_fields.append({
                'name': field_name,
                'comment': None
            })
    
    for rule in field_rules:
        rule_id = rule['id']
        rule_name = rule['name']
        
        # IFS-ATTR-001: Check C_ prefix
        if rule_id == 'IFS-ATTR-001':
            if custom_fields:
                failed_fields = []
                for field in custom_fields:
                    field_name = field['name']
                    # Check for C_ prefix (case-insensitive)
                    if not (field_name.startswith('C_') or field_name.startswith('c_') or 
                            field_name.startswith('Cf_') or field_name.startswith('CF_')):
                        failed_fields.append(field_name)
                
                if failed_fields:
                    for field_name in failed_fields:
                        issues.append({
                            "type": "Custom Field Naming",
                            "severity": rule.get('severity', 'high'),
                            "line": None,
                            "description": f"Custom field '{field_name}' must be prefixed with 'C_' (Rule: {rule_id})",
                            "suggestion": f"Rename to 'C_{field_name}'. {rule.get('recommendation', '')}"
                        })
                    
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "failed",
                        "details": f"{len(failed_fields)} custom field(s) without C_ prefix: {', '.join(failed_fields[:3])}"
                    })
                else:
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "passed",
                        "details": f"All {len(custom_fields)} custom field(s) have proper C_ prefix"
                    })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "No custom fields found"
                })
        
        # IFS-ATTR-002: Check for documentation
        elif rule_id == 'IFS-ATTR-002':
            if custom_fields:
                fields_without_docs = []
                for field in custom_fields:
                    if not field['comment'] or len(field['comment']) < 10:
                        fields_without_docs.append(field['name'])
                
                if fields_without_docs:
                    for field_name in fields_without_docs:
                        issues.append({
                            "type": "Custom Field Documentation",
                            "severity": rule.get('severity', 'high'),
                            "line": None,
                            "description": f"Custom field '{field_name}' missing meaningful documentation (Rule: {rule_id})",
                            "suggestion": f"Add comment explaining purpose and referencing ticket ID. {rule.get('recommendation', '')}"
                        })
                    
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "failed",
                        "details": f"{len(fields_without_docs)} field(s) without proper documentation"
                    })
                else:
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "passed",
                        "details": f"All {len(custom_fields)} custom field(s) have documentation"
                    })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "No custom fields found"
                })


def check_custom_event_rules(xml_tree, content, rules_checked, issues):
    """Check Custom Event rules - Enhanced implementation
    
    IMPORTANT: These rules apply only to Events themselves, NOT to event parameters.
    Rules check:
    - IFS-EVT-001: C_ prefix on <NAME> element only
    - IFS-EVT-002: Meaningful names on <EVENT_ID> element only  
    - IFS-EVT-003: Description on <EVENT_DESCRIPTION/> element only
    """
    
    all_rules = load_rules_from_yaml()
    event_rules = [r for r in all_rules if r['id'].startswith('IFS-EVT-')]
    
    # Find custom event elements (exclude EVENT_PARAMETERS)
    custom_events = []
    
    # First, find all EVENT_PARAMETERS sections to exclude
    param_sections = xml_tree.findall('.//EVENT_PARAMETERS')
    param_sections.extend(xml_tree.findall('.//PARAMETERS'))
    
    # Find event containers (not inside parameters)
    event_containers = []
    for elem in xml_tree.iter():
        if 'CUSTOM_EVENT' in elem.tag or 'CustomEvent' in elem.tag or ('EVENT' in elem.tag and 'PARAMETER' not in elem.tag):
            # Check if this element is inside any EVENT_PARAMETERS
            is_in_params = False
            for param_section in param_sections:
                # Check if elem is a descendant of param_section
                for param_elem in param_section.iter():
                    if elem == param_elem:
                        is_in_params = True
                        break
                if is_in_params:
                    break
            
            if not is_in_params:
                event_containers.append(elem)
    
    # Extract event information from containers (excluding parameters)
    for elem in event_containers:
        event_id = None
        event_name = None
        event_desc = None
        
        # Find EVENT_ID element (must not be inside EVENT_PARAMETERS)
        for id_elem in elem.findall('.//EVENT_ID'):
            # Check if this EVENT_ID is inside EVENT_PARAMETERS
            is_in_params = False
            for param_section in param_sections:
                for param_elem in param_section.iter():
                    if id_elem == param_elem:
                        is_in_params = True
                        break
                if is_in_params:
                    break
            
            if not is_in_params and id_elem.text:
                event_id = id_elem.text.strip()
                break  # Take first valid EVENT_ID
        
        # Find NAME element (for event name, not parameters)
        # Check direct children first, then deeper
        name_candidates = []
        name_candidates.extend(elem.findall('./NAME'))
        name_candidates.extend(elem.findall('.//NAME'))
        
        for name_elem in name_candidates:
            # Check if this NAME is inside EVENT_PARAMETERS
            is_in_params = False
            for param_section in param_sections:
                for param_elem in param_section.iter():
                    if name_elem == param_elem:
                        is_in_params = True
                        break
                if is_in_params:
                    break
            
            if not is_in_params and name_elem.text:
                event_name = name_elem.text.strip()
                break  # Take first valid NAME
        
        # Find EVENT_DESCRIPTION element
        desc_candidates = []
        desc_candidates.extend(elem.findall('.//EVENT_DESCRIPTION'))
        desc_candidates.extend(elem.findall('.//DESCRIPTION'))
        
        for desc_elem in desc_candidates:
            # Check if this DESCRIPTION is inside EVENT_PARAMETERS
            is_in_params = False
            for param_section in param_sections:
                for param_elem in param_section.iter():
                    if desc_elem == param_elem:
                        is_in_params = True
                        break
                if is_in_params:
                    break
            
            if not is_in_params and desc_elem.text:
                event_desc = desc_elem.text.strip()
                break  # Take first valid DESCRIPTION
        
        # Only add if we found at least one of the event elements (not parameters)
        if event_id or event_name:
            custom_events.append({
                'id': event_id,  # EVENT_ID element
                'name': event_name,  # NAME element
                'description': event_desc  # EVENT_DESCRIPTION element
            })
    
    for rule in event_rules:
        rule_id = rule['id']
        rule_name = rule['name']
        
        # IFS-EVT-001: Check C_ prefix on <NAME> element only (not EVENT_ID or parameters)
        if rule_id == 'IFS-EVT-001':
            if custom_events:
                failed_events = []
                for event in custom_events:
                    # Check only the NAME element, not EVENT_ID
                    event_name = event.get('name')
                    if event_name:
                        if not check_c_prefix(event_name, allow_exception=True):
                            failed_events.append(event_name)
                
                if failed_events:
                    for event_name in failed_events:
                        issues.append({
                            "type": "Custom Event Naming",
                            "severity": rule.get('severity', 'high'),
                            "line": None,
                            "description": f"Custom event name '<NAME>{event_name}</NAME>' must be prefixed with 'C_' (Rule: {rule_id}). This rule applies only to event names, not event IDs or event parameters.",
                            "suggestion": f"Rename to 'C_{event_name}'. {rule.get('recommendation', '')}"
                        })
                    
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "failed",
                        "details": f"{len(failed_events)} event name(s) without C_ prefix in <NAME> element"
                    })
                else:
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "passed",
                        "details": f"All event names in <NAME> elements have proper C_ prefix"
                    })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "No custom events found"
                })
        
        # IFS-EVT-002: Check meaningful names on <EVENT_ID> element only (not NAME or parameters)
        elif rule_id == 'IFS-EVT-002':
            if custom_events:
                long_events = []
                non_meaningful_events = []
                for event in custom_events:
                    # Check only the EVENT_ID element, not NAME
                    event_id = event.get('id')
                    if event_id:
                        # Check length (max 25 characters)
                        if len(event_id) > 25:
                            long_events.append(event_id)
                        # Check if meaningful (basic heuristic: at least 5 chars, not just numbers/single char)
                        elif len(event_id) < 5 or event_id.replace('_', '').replace('C', '').isdigit():
                            non_meaningful_events.append(event_id)
                
                if long_events or non_meaningful_events:
                    for event_id in long_events:
                        issues.append({
                            "type": "Custom Event Naming",
                            "severity": rule.get('severity', 'medium'),
                            "line": None,
                            "description": f"Event ID '<EVENT_ID>{event_id}</EVENT_ID>' exceeds 25 character limit ({len(event_id)} chars) (Rule: {rule_id}). This rule applies only to event IDs, not event names or event parameters.",
                            "suggestion": f"Shorten event ID to 25 characters or less. {rule.get('recommendation', '')}"
                        })
                    
                    for event_id in non_meaningful_events:
                        issues.append({
                            "type": "Custom Event Naming",
                            "severity": rule.get('severity', 'medium'),
                            "line": None,
                            "description": f"Event ID '<EVENT_ID>{event_id}</EVENT_ID>' should use meaningful, descriptive names (Rule: {rule_id}). This rule applies only to event IDs, not event names or event parameters.",
                            "suggestion": f"Use a meaningful name that describes the event's purpose. {rule.get('recommendation', '')}"
                        })
                    
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "failed",
                        "details": f"{len(long_events) + len(non_meaningful_events)} event ID(s) in <EVENT_ID> elements need improvement"
                    })
                else:
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "passed",
                        "details": f"All event IDs in <EVENT_ID> elements are meaningful and within 25 character limit"
                    })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "No custom events found"
                })
        
        # IFS-EVT-003: Check for comprehensive description on <EVENT_DESCRIPTION/> element only (not parameters)
        elif rule_id == 'IFS-EVT-003':
            if custom_events:
                events_without_desc = []
                for event in custom_events:
                    # Check only the EVENT_DESCRIPTION element
                    event_desc = event.get('description')
                    event_id = event.get('id') or event.get('name') or 'Unknown'
                    
                    # Check if description exists and is meaningful (at least 20 chars)
                    if not event_desc or len(event_desc.strip()) < 20:
                        events_without_desc.append(event_id)
                
                if events_without_desc:
                    for event_id in events_without_desc:
                        issues.append({
                            "type": "Custom Event Documentation",
                            "severity": rule.get('severity', 'high'),
                            "line": None,
                            "description": f"Event '<EVENT_DESCRIPTION/>' missing comprehensive description for event '{event_id}' (Rule: {rule_id}). This rule applies only to event descriptions, not event parameters.",
                            "suggestion": f"Add description in <EVENT_DESCRIPTION/> explaining: trigger condition, action, expected outcome. {rule.get('recommendation', '')}"
                        })
                    
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "failed",
                        "details": f"{len(events_without_desc)} event(s) without proper description in <EVENT_DESCRIPTION/> element"
                    })
                else:
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "passed",
                        "details": f"All events have comprehensive descriptions in <EVENT_DESCRIPTION/> elements"
                    })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "No custom events found"
                })


def check_acp_rules(xml_tree, content, rules_checked, issues):
    """Check Application Configuration Package rules - Enhanced implementation"""
    
    all_rules = load_rules_from_yaml()
    acp_rules = [r for r in all_rules if r['id'].startswith('IFS-ACP-')]
    
    # Check if this is an ACP
    root_tag = xml_tree.tag
    is_acp = root_tag == 'APPLICATION_CONFIGURATION'
    
    if not is_acp:
        for rule in acp_rules:
            rules_checked.append({
                "rule_id": rule['id'],
                "rule_name": rule['name'],
                "status": "not_applicable",
                "details": "Not an Application Configuration Package"
            })
        return
    
    # Extract ACP metadata
    acp_name = find_element_text(xml_tree, 'NAME')
    acp_version = find_element_text(xml_tree, 'VERSION')
    acp_description = find_element_text(xml_tree, 'DESCRIPTION')
    
    for rule in acp_rules:
        rule_id = rule['id']
        rule_name = rule['name']
        
        # IFS-ACP-001: ACP Naming Convention - OS_YYYY_XXX
        if rule_id == 'IFS-ACP-001':
            if acp_name:
                # Check format: OS_YYYY_XXX
                acp_name_pattern = r'^OS_\d{4}_\d{3}$'
                if not re.match(acp_name_pattern, acp_name):
                    issues.append({
                        "type": "ACP Naming",
                        "severity": rule.get('severity', 'critical'),
                        "line": None,
                        "description": f"ACP name '{acp_name}' must follow format OS_YYYY_XXX (Rule: {rule_id})",
                        "suggestion": f"Use format like OS_2025_001. {rule.get('recommendation', '')}"
                    })
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "failed",
                        "details": f"ACP name '{acp_name}' doesn't match required format"
                    })
                else:
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "passed",
                        "details": f"ACP name '{acp_name}' follows proper format"
                    })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "ACP name not found"
                })
        
        # IFS-ACP-002: Initial version should be 1.0
        elif rule_id == 'IFS-ACP-002':
            if acp_version:
                # This is a soft check - we can't determine if it's "initial" but we can warn
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "checked",
                    "details": f"ACP version is {acp_version} - verify initial version was 1.0"
                })
            else:
                issues.append({
                    "type": "ACP Versioning",
                    "severity": rule.get('severity', 'high'),
                    "line": None,
                    "description": f"ACP missing version number (Rule: {rule_id})",
                    "suggestion": f"Set version to 1.0 for new ACP. {rule.get('recommendation', '')}"
                })
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "failed",
                    "details": "ACP version not specified"
                })
        
        # IFS-ACP-003: Pre-production validation
        elif rule_id == 'IFS-ACP-003':
            # This is a process rule that can't be fully checked in XML
            rules_checked.append({
                "rule_id": rule_id,
                "rule_name": rule_name,
                "status": "info",
                "details": "Ensure ACP passes all validation checks before production deployment"
            })


def check_naming_convention_rules(xml_tree, content, rules_checked, issues, primary_type, sub_types):
    """Check naming convention rules (IFS-NM-*)"""
    
    all_rules = load_rules_from_yaml()
    naming_rules = [r for r in all_rules if r['id'].startswith('IFS-NM-')]
    
    object_name = find_element_text(xml_tree, 'NAME')
    
    for rule in naming_rules:
        rule_id = rule['id']
        rule_name = rule['name']
        
        # IFS-NM-001: General naming standards (covered by specific rules)
        if rule_id == 'IFS-NM-001':
            rules_checked.append({
                "rule_id": rule_id,
                "rule_name": rule_name,
                "status": "info",
                "details": "Naming standards checked via specific category rules"
            })
        
        # IFS-NM-002: Custom entity naming
        elif rule_id == 'IFS-NM-002':
            if 'CUSTOM_ENTITY' in sub_types or primary_type == 'CUSTOM_ENTITY':
                if object_name and not check_c_prefix(object_name, allow_exception=True):
                    issues.append({
                        "type": "Naming Convention",
                        "severity": rule.get('severity', 'high'),
                        "line": None,
                        "description": f"Custom entity '{object_name}' should use C_ prefix (Rule: {rule_id})",
                        "suggestion": f"Rename to 'C_{object_name}'. {rule.get('recommendation', '')}"
                    })
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "failed",
                        "details": f"Custom entity name missing C_ prefix"
                    })
                else:
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "passed",
                        "details": "Custom entity naming follows convention"
                    })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "Not a custom entity"
                })


def check_performance_rules(xml_tree, content, rules_checked, issues):
    """Check performance-related rules (IFS-PERF-*, IFS-SQL-*)"""
    
    all_rules = load_rules_from_yaml()
    perf_rules = [r for r in all_rules if r['id'].startswith('IFS-PERF-') or r['id'].startswith('IFS-SQL-')]
    
    for rule in perf_rules:
        rule_id = rule['id']
        rule_name = rule['name']
        
        # IFS-PERF-001: Custom Event Online SQL Performance
        if rule_id == 'IFS-PERF-001':
            has_online_sql = 'ONLINE' in content.upper() and 'SQL' in content.upper()
            if has_online_sql:
                issues.append({
                    "type": "Performance",
                    "severity": rule.get('severity', 'critical'),
                    "line": None,
                    "description": f"Online SQL detected - requires performance validation (Rule: {rule_id})",
                    "suggestion": f"Validate query execution time <500ms. {rule.get('recommendation', '')}"
                })
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "warning",
                    "details": "Online SQL requires performance validation"
                })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "No online SQL found"
                })
        
        # IFS-PERF-002: Quick Report SQL Performance
        elif rule_id == 'IFS-PERF-002':
            has_report_sql = 'QUICK_REPORT' in content.upper() or 'SELECT' in content.upper()
            if has_report_sql:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "info",
                    "details": "SQL detected - validate report performance <5 seconds"
                })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "No report SQL found"
                })
        
        # IFS-PERF-003: Read-only Attribute SQL Performance
        elif rule_id == 'IFS-PERF-003':
            has_readonly_attr = 'READONLY' in content.upper() or 'READ_ONLY' in content.upper()
            if has_readonly_attr and 'SELECT' in content.upper():
                issues.append({
                    "type": "Performance",
                    "severity": rule.get('severity', 'critical'),
                    "line": None,
                    "description": f"Read-only attribute with SQL - critical performance validation required (Rule: {rule_id})",
                    "suggestion": f"Ensure query executes in <100ms. {rule.get('recommendation', '')}"
                })
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "warning",
                    "details": "Read-only attribute SQL requires critical performance validation"
                })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "No read-only attribute SQL found"
                })
        
        # IFS-SQL-001: SELECT * usage
        elif rule_id == 'IFS-SQL-001':
            select_star_pattern = r'SELECT\s+\*\s+FROM'
            if re.search(select_star_pattern, content, re.IGNORECASE):
                issues.append({
                    "type": "SQL Quality",
                    "severity": rule.get('severity', 'high'),
                    "line": None,
                    "description": f"SELECT * detected - specify required columns explicitly (Rule: {rule_id})",
                    "suggestion": "Replace SELECT * with specific column names"
                })
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "failed",
                    "details": "SELECT * usage detected"
                })
            else:
                if 'SELECT' in content.upper():
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "passed",
                        "details": "No SELECT * usage found"
                    })
                else:
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "not_applicable",
                        "details": "No SQL queries found"
                    })
        
        # IFS-SQL-002: WHERE clause usage
        elif rule_id == 'IFS-SQL-002':
            if 'SELECT' in content.upper():
                # Count SELECT vs WHERE
                select_count = content.upper().count('SELECT')
                where_count = content.upper().count('WHERE')
                
                if select_count > where_count:
                    issues.append({
                        "type": "SQL Quality",
                        "severity": rule.get('severity', 'medium'),
                        "line": None,
                        "description": f"Some SELECT queries may be missing WHERE clauses (Rule: {rule_id})",
                        "suggestion": "Ensure all queries have appropriate filtering"
                    })
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "warning",
                        "details": f"Found {select_count} SELECT, {where_count} WHERE - verify filtering"
                    })
                else:
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "passed",
                        "details": "WHERE clauses appear to be used appropriately"
                    })
            else:
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "not_applicable",
                    "details": "No SQL queries found"
                })
        
        # IFS-SQL-003: SQL injection vulnerabilities
        elif rule_id == 'IFS-SQL-003':
            # Check for string concatenation in SQL
            dangerous_patterns = [
                r"'\s*\+\s*",  # ' + variable
                r"'\s*\|\|\s*",  # ' || variable  
                r"CONCAT\s*\(",  # CONCAT usage
            ]
            
            found_dangerous = False
            for pattern in dangerous_patterns:
                if re.search(pattern, content, re.IGNORECASE):
                    found_dangerous = True
                    break
            
            if found_dangerous:
                issues.append({
                    "type": "SQL Security",
                    "severity": "critical",
                    "line": None,
                    "description": f"Potential SQL injection vulnerability detected (Rule: {rule_id})",
                    "suggestion": "Use parameterized queries or prepared statements"
                })
                rules_checked.append({
                    "rule_id": rule_id,
                    "rule_name": rule_name,
                    "status": "failed",
                    "details": "Potential SQL injection vulnerability found"
                })
            else:
                if 'SELECT' in content.upper():
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "passed",
                        "details": "No obvious SQL injection vulnerabilities"
                    })
                else:
                    rules_checked.append({
                        "rule_id": rule_id,
                        "rule_name": rule_name,
                        "status": "not_applicable",
                        "details": "No SQL queries found"
                    })


def check_migration_rules(xml_tree, content, rules_checked, issues):
    """Check migration job rules (IFS-MIG-*)"""
    
    all_rules = load_rules_from_yaml()
    mig_rules = [r for r in all_rules if r['id'].startswith('IFS-MIG-')]
    
    is_migration = 'MIGRATION' in content.upper() or 'DATA_MIGRATION' in content.upper()
    
    for rule in mig_rules:
        if is_migration:
            rules_checked.append({
                "rule_id": rule['id'],
                "rule_name": rule['name'],
                "status": "info",
                "details": "Migration job detected - manual review recommended"
            })
        else:
            rules_checked.append({
                "rule_id": rule['id'],
                "rule_name": rule['name'],
                "status": "not_applicable",
                "details": "Not a migration job"
            })


def check_report_rules(xml_tree, content, rules_checked, issues):
    """Check quick report rules (IFS-REP-*)"""
    
    all_rules = load_rules_from_yaml()
    rep_rules = [r for r in all_rules if r['id'].startswith('IFS-REP-')]
    
    is_report = 'QUICK_REPORT' in content.upper() or 'REPORT' in content.upper()
    
    for rule in rep_rules:
        if is_report:
            rules_checked.append({
                "rule_id": rule['id'],
                "rule_name": rule['name'],
                "status": "info",
                "details": "Quick report detected - manual review recommended"
            })
        else:
            rules_checked.append({
                "rule_id": rule['id'],
                "rule_name": rule['name'],
                "status": "not_applicable",
                "details": "Not a quick report"
            })


def check_lobby_rules(xml_tree, content, rules_checked, issues):
    """Check lobby element rules (IFS-LOB-*)"""
    
    all_rules = load_rules_from_yaml()
    lob_rules = [r for r in all_rules if r['id'].startswith('IFS-LOB-')]
    
    is_lobby = 'LOBBY' in content.upper() or 'DASHBOARD' in content.upper() or 'WIDGET' in content.upper()
    
    for rule in lob_rules:
        if is_lobby:
            rules_checked.append({
                "rule_id": rule['id'],
                "rule_name": rule['name'],
                "status": "info",
                "details": "Lobby element detected - manual review recommended"
            })
        else:
            rules_checked.append({
                "rule_id": rule['id'],
                "rule_name": rule['name'],
                "status": "not_applicable",
                "details": "Not a lobby element"
            })


def check_config_best_practices(xml_tree, content, rules_checked, issues):
    """Check configuration best practice rules (IFS-CFG-*)"""
    
    all_rules = load_rules_from_yaml()
    cfg_rules = [r for r in all_rules if r['id'].startswith('IFS-CFG-')]
    
    for rule in cfg_rules:
        # These are mostly process/governance rules
        rules_checked.append({
            "rule_id": rule['id'],
            "rule_name": rule['name'],
            "status": "info",
            "details": "Best practice rule - review governance documentation"
        })


def check_rules_by_type(primary_type, sub_types, xml_tree, content, applicable_rule_ids):
    """
    Check rules based on detected configuration type
    
    Args:
        primary_type: Primary configuration type (e.g., 'CUSTOM_OBJECT')
        sub_types: List of sub-types (e.g., ['WORKFLOW'])
        xml_tree: Parsed XML tree
        content: Raw XML content
        applicable_rule_ids: List of rule IDs that should be checked
        
    Returns:
        tuple: (issues, rules_checked)
    """
    issues = []
    rules_checked = []
    
    # Check ACP rules for APPLICATION_CONFIGURATION
    if primary_type == 'APPLICATION_CONFIGURATION':
        check_acp_rules(xml_tree, content, rules_checked, issues)
    
    # Check workflow rules if WORKFLOW is in sub_types
    # BPA validation rules (IFS-BPA-*) should ONLY be checked for CUSTOM_OBJECT with TYPE='WORKFLOW'
    # NOT for APPLICATION_CONFIGURATION files, even if they contain workflow items
    workflow_detected = False
    if 'WORKFLOW' in sub_types or 'BUSINESS_PROCESS_AUTOMATION' in sub_types:
        # Only check BPA validation rules for CUSTOM_OBJECT workflows, not ACP files
        check_bpa = (primary_type == 'CUSTOM_OBJECT' or primary_type == 'WORKFLOW_CONFIG')
        check_workflow_rules(xml_tree, content, rules_checked, issues, check_bpa_rules=check_bpa)
        workflow_detected = True
    
    # Also check for workflow indicators in content even if not explicitly detected
    # This catches edge cases where workflow might not be in sub_types
    if not workflow_detected and ('workflow' in content.lower() or 'bpa' in content.lower() or 
          'PROCESS_KEY' in content or 'processKey' in content):
        # Additional check: verify it's actually a workflow structure
        has_workflow_structure = (
            xml_tree.find('.//WORKFLOW') is not None or
            xml_tree.find('.//PROCESS_KEY') is not None or
            'bpmn' in content.lower() or
            'camunda' in content.lower()
        )
        if has_workflow_structure:
            # Only check BPA validation rules for CUSTOM_OBJECT workflows, not ACP files
            check_bpa = (primary_type == 'CUSTOM_OBJECT' or primary_type == 'WORKFLOW_CONFIG')
            check_workflow_rules(xml_tree, content, rules_checked, issues, check_bpa_rules=check_bpa)
    
    # Check Aurena rules if AURENA_PAGE_GROUP is in sub_types
    if 'AURENA_PAGE_GROUP' in sub_types or 'PAGE_CONFIGURATION' in sub_types:
        check_aurena_rules(xml_tree, content, rules_checked, issues)
    
    # Check Custom Field rules
    if 'CUSTOM_FIELD' in sub_types:
        check_custom_field_rules(xml_tree, content, rules_checked, issues)
    
    # Check Custom Event rules
    if 'CUSTOM_EVENT' in sub_types:
        check_custom_event_rules(xml_tree, content, rules_checked, issues)
    
    # Check naming convention rules (applies to most types)
    check_naming_convention_rules(xml_tree, content, rules_checked, issues, primary_type, sub_types)
    
    # Check performance rules (applies to SQL-containing configs)
    if 'SELECT' in content.upper() or 'SQL' in content.upper():
        check_performance_rules(xml_tree, content, rules_checked, issues)
    
    # Check migration rules
    if 'MIGRATION' in content.upper():
        check_migration_rules(xml_tree, content, rules_checked, issues)
    
    # Check report rules
    if 'QUICK_REPORT' in sub_types or 'REPORT' in content.upper():
        check_report_rules(xml_tree, content, rules_checked, issues)
    
    # Check lobby rules
    if 'LOBBY' in content.upper() or 'DASHBOARD' in content.upper():
        check_lobby_rules(xml_tree, content, rules_checked, issues)
    
    # Check configuration best practices (general)
    check_config_best_practices(xml_tree, content, rules_checked, issues)
    
    # Filter rules_checked to only include applicable ones
    rules_checked = [r for r in rules_checked if r['rule_id'] in applicable_rule_ids]
    
    return issues, rules_checked

