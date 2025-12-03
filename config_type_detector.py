"""
Configuration Type Detector and Rule Mapper
Detects the type of IFS configuration and maps applicable rules
"""

# Configuration type detection patterns
CONFIG_TYPE_PATTERNS = {
    'APPLICATION_CONFIGURATION': {
        'name': 'Application Configuration Package (ACP)',
        'detection': {
            'root_element': 'APPLICATION_CONFIGURATION',
        },
        'sub_types': {
            'AURENA_PAGE_GROUP': 'Aurena Page Group / Client Metadata',
            'CUSTOM_FIELD': 'Custom Fields',
            'CUSTOM_EVENT': 'Custom Events',
            'CUSTOM_ENTITY': 'Custom Entity',
            'QUICK_REPORT': 'Quick Report',
            'WORKFLOW': 'BPA Workflow',
            'PROJECTION': 'Custom Projection',
            'QUERY': 'Query Designer',
        }
    },
    'CUSTOM_FIELD_CONFIG': {
        'name': 'Custom Field Configuration',
        'detection': {
            'elements': ['CustomField', 'CUSTOM_FIELD'],
        }
    },
    'WORKFLOW_CONFIG': {
        'name': 'Workflow/BPA Configuration',
        'detection': {
            'elements': ['Workflow', 'BPA', 'Process'],
        }
    }
}

# Rule applicability mapping
RULE_APPLICABILITY = {
    # General XML rules - apply to all
    'XML-001': ['*'],
    'SEC-001': ['*'],
    
    # ACP-specific rules (APPLICATION_CONFIGURATION)
    'IFS-NM-001': ['APPLICATION_CONFIGURATION'],
    'IFS-ACP-001': ['APPLICATION_CONFIGURATION'],
    'IFS-ACP-002': ['APPLICATION_CONFIGURATION'],
    'IFS-ACP-003': ['APPLICATION_CONFIGURATION'],
    'IFS-SEC-001': ['APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
    
    # Custom objects rules
    'IFS-CO-001': ['CUSTOM_OBJECT'],
    'IFS-CO-002': ['CUSTOM_OBJECT', 'PAGE_CONFIGURATION'],
    'IFS-CO-003': ['CUSTOM_OBJECT'],
    
    # Page Configuration rules
    'IFS-PAGE-001': ['CUSTOM_OBJECT', 'PAGE_CONFIGURATION'],
    'IFS-PAGE-002': ['CUSTOM_OBJECT', 'PAGE_CONFIGURATION'],
    
    # Custom fields rules
    'IFS-ATTR-001': ['CUSTOM_FIELD', 'APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
    'IFS-ATTR-002': ['CUSTOM_FIELD', 'APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
    
    # Custom events rules
    'IFS-EVT-001': ['CUSTOM_EVENT', 'APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
    'IFS-EVT-002': ['CUSTOM_EVENT', 'APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
    'IFS-EVT-003': ['CUSTOM_EVENT', 'APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
    
    # Deprecated features
    'IFS-VAL-001': ['APPLICATION_CONFIGURATION', 'WORKFLOW_CONFIG', 'CUSTOM_OBJECT'],
    'IFS-VAL-002': ['APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
    'IFS-VAL-003': ['APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
    
    # SQL quality rules
    'IFS-SQL-001': ['APPLICATION_CONFIGURATION', 'QUERY', 'QUICK_REPORT', 'CUSTOM_OBJECT'],
    'IFS-SQL-002': ['APPLICATION_CONFIGURATION', 'QUERY', 'QUICK_REPORT', 'CUSTOM_OBJECT'],
    'IFS-SQL-003': ['APPLICATION_CONFIGURATION', 'CUSTOM_FIELD', 'CUSTOM_OBJECT'],
    
    # Performance rules
    'IFS-PERF-001': ['APPLICATION_CONFIGURATION', 'WORKFLOW_CONFIG', 'CUSTOM_OBJECT'],
    'IFS-PERF-002': ['APPLICATION_CONFIGURATION', 'QUICK_REPORT', 'CUSTOM_OBJECT'],
    'IFS-PERF-003': ['APPLICATION_CONFIGURATION', 'CUSTOM_FIELD', 'CUSTOM_OBJECT'],
    
    # Workflow rules (IFS-WF-*)
    'IFS-WF-001': ['WORKFLOW_CONFIG', 'WORKFLOW', 'APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
    'IFS-WF-002': ['WORKFLOW_CONFIG', 'WORKFLOW', 'APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
    'IFS-WF-003': ['WORKFLOW_CONFIG', 'WORKFLOW', 'APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
    'IFS-WF-004': ['WORKFLOW_CONFIG', 'WORKFLOW', 'APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
    
    # BPA/Workflow Validation rules (IFS-BPA-*)
    'IFS-BPA-001': ['WORKFLOW_CONFIG', 'WORKFLOW', 'APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
    'IFS-BPA-002': ['WORKFLOW_CONFIG', 'WORKFLOW', 'APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
    'IFS-BPA-003': ['WORKFLOW_CONFIG', 'WORKFLOW', 'APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
    'IFS-BPA-004': ['WORKFLOW_CONFIG', 'WORKFLOW', 'APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
    'IFS-BPA-005': ['WORKFLOW_CONFIG', 'WORKFLOW', 'APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
    'IFS-BPA-006': ['WORKFLOW_CONFIG', 'WORKFLOW', 'APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
    
    # Naming conventions
    'IFS-NM-002': ['APPLICATION_CONFIGURATION', 'CUSTOM_ENTITY', 'CUSTOM_OBJECT'],
    
    # Aurena/Client Metadata specific rules
    'IFS-AURENA-001': ['APPLICATION_CONFIGURATION', 'AURENA_PAGE_GROUP', 'CUSTOM_OBJECT', 'PAGE_CONFIGURATION'],
    'IFS-AURENA-002': ['APPLICATION_CONFIGURATION', 'AURENA_PAGE_GROUP', 'CUSTOM_OBJECT', 'PAGE_CONFIGURATION'],
    'IFS-AURENA-003': ['APPLICATION_CONFIGURATION', 'AURENA_PAGE_GROUP', 'CUSTOM_OBJECT', 'PAGE_CONFIGURATION'],
    
    # Migration Job rules (IFS-MIG-*)
    'IFS-MIG-001': ['APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT', 'MIGRATION'],
    'IFS-MIG-002': ['APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT', 'MIGRATION'],
    'IFS-MIG-003': ['APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT', 'MIGRATION'],
    'IFS-MIG-004': ['APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT', 'MIGRATION'],
    
    # Quick Report rules (IFS-REP-*)
    'IFS-REP-001': ['APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT', 'QUICK_REPORT', 'REPORT'],
    'IFS-REP-002': ['APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT', 'QUICK_REPORT', 'REPORT'],
    
    # Lobby Element rules (IFS-LOB-*)
    'IFS-LOB-001': ['APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT', 'LOBBY', 'DASHBOARD'],
    'IFS-LOB-002': ['APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT', 'LOBBY', 'DASHBOARD'],
    'IFS-LOB-003': ['APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT', 'LOBBY', 'DASHBOARD'],
    'IFS-LOB-004': ['APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT', 'LOBBY', 'DASHBOARD'],
    'IFS-LOB-005': ['APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT', 'LOBBY', 'DASHBOARD'],
    
    # Configuration Best Practices (IFS-CFG-*) - apply broadly
    'IFS-CFG-001': ['*'],
    'IFS-CFG-002': ['*'],
    'IFS-CFG-003': ['*'],
    'IFS-CFG-004': ['*'],
    'IFS-CFG-005': ['*'],
    'IFS-CFG-006': ['*'],
    'IFS-CFG-007': ['*'],
    'IFS-CFG-008': ['*'],
    'IFS-CFG-009': ['*'],
    'IFS-CFG-010': ['*'],
    'IFS-CFG-011': ['*'],
    'IFS-CFG-012': ['*'],
    'IFS-CFG-013': ['*'],
    'IFS-CFG-014': ['*'],
    'IFS-CFG-015': ['*'],
}


def detect_configuration_type(xml_tree, content):
    """
    Detect the configuration type from XML structure
    
    Enhanced to detect:
    - APPLICATION_CONFIGURATION: ACP files with various sub-types
    - CUSTOM_OBJECT: Custom objects with TYPE detection
    
    Returns:
        tuple: (primary_type, sub_types[], description)
    """
    primary_type = None
    sub_types = []
    description = "Unknown Configuration"
    
    # Check root element
    root_tag = xml_tree.tag
    
    # Detect APPLICATION_CONFIGURATION (ACP files)
    if root_tag == 'APPLICATION_CONFIGURATION':
        primary_type = 'APPLICATION_CONFIGURATION'
        description = 'Application Configuration Package (ACP)'
        
        # Detect sub-types from ITEMS
        for items_row in xml_tree.findall('.//ITEMS_ROW'):
            type_elem = items_row.find('TYPE')
            if type_elem is not None and type_elem.text:
                sub_type = type_elem.text
                if sub_type not in sub_types:
                    sub_types.append(sub_type)
                    
        # Also check for workflow indicators
        if 'workflow' in content.lower() or 'bpa' in content.lower():
            if 'WORKFLOW' not in sub_types:
                sub_types.append('WORKFLOW')
                
        # Check for custom fields
        if 'customfield' in content.lower() or 'custom_field' in content.lower():
            if 'CUSTOM_FIELD' not in sub_types:
                sub_types.append('CUSTOM_FIELD')
                
        # Check for custom events
        if 'customevent' in content.lower() or 'custom_event' in content.lower():
            if 'CUSTOM_EVENT' not in sub_types:
                sub_types.append('CUSTOM_EVENT')
    
    # Detect CUSTOM_OBJECT - Extract TYPE element
    elif root_tag == 'CUSTOM_OBJECT':
        primary_type = 'CUSTOM_OBJECT'
        
        # Find TYPE element to determine specific object type
        type_elem = xml_tree.find('.//TYPE')
        if type_elem is not None and type_elem.text:
            object_type = type_elem.text.strip()
            sub_types.append(object_type)
            
            # Map TYPE to friendly description
            type_descriptions = {
                'AURENA_PAGE_GROUP': 'Aurena Page Group / Client Metadata',
                'CUSTOM_FIELD': 'Custom Fields Configuration',
                'CUSTOM_EVENT': 'Custom Events Configuration',
                'CUSTOM_ENTITY': 'Custom Entity',
                'QUICK_REPORT': 'Quick Report',
                'WORKFLOW': 'BPA Workflow',
                'BUSINESS_PROCESS_AUTOMATION': 'Business Process Automation (BPA)',
                'PROJECTION': 'Custom Projection',
                'QUERY': 'Query Designer',
                'PAGE_CONFIGURATION': 'Page Configuration',
                'CLIENT_METADATA': 'Client Metadata',
                'CUSTOM_MENU': 'Custom Menu',
                'SEARCH_DOMAIN': 'Search Domain',
            }
            
            description = type_descriptions.get(object_type, f'Custom Object ({object_type})')
            
            # Also add WORKFLOW to sub_types if BUSINESS_PROCESS_AUTOMATION is detected
            if object_type == 'BUSINESS_PROCESS_AUTOMATION' and 'WORKFLOW' not in sub_types:
                sub_types.append('WORKFLOW')
        else:
            description = 'Custom Object (Type Unknown)'
            # If no TYPE found, try to infer from content
            if 'page_configuration' in content.lower() or 'aurena' in content.lower():
                sub_types.append('PAGE_CONFIGURATION')
                description = 'Custom Object (Page Configuration)'
            elif 'custom_field' in content.lower():
                sub_types.append('CUSTOM_FIELD')
                description = 'Custom Object (Custom Field)'
    
    # Check for standalone workflow
    elif any(tag in root_tag.lower() for tag in ['workflow', 'bpa', 'process']):
        primary_type = 'WORKFLOW_CONFIG'
        description = 'Workflow/BPA Configuration'
        sub_types = ['WORKFLOW']
    
    # Check for custom field config
    elif any(tag in root_tag.lower() for tag in ['customfield', 'custom_field']):
        primary_type = 'CUSTOM_FIELD_CONFIG'
        description = 'Custom Field Configuration'
        sub_types = ['CUSTOM_FIELD']
    
    # Check for Page Configuration
    elif 'page_configuration' in root_tag.lower():
        primary_type = 'PAGE_CONFIGURATION'
        description = 'Page Configuration'
        sub_types = ['PAGE_CONFIGURATION']
    
    # Default to generic XML if no specific type detected
    if not primary_type:
        primary_type = 'XML'
        description = 'Generic XML Configuration'
    
    return primary_type, sub_types, description


def get_applicable_rules(primary_type, sub_types):
    """
    Get list of rule IDs that should be checked for this configuration type
    
    Args:
        primary_type: Primary configuration type
        sub_types: List of sub-types detected
        
    Returns:
        list: Rule IDs that should be checked
    """
    applicable_rules = []
    
    for rule_id, applicable_types in RULE_APPLICABILITY.items():
        # Check if rule applies to all types
        if '*' in applicable_types:
            applicable_rules.append(rule_id)
            continue
        
        # Check if rule applies to primary type
        if primary_type in applicable_types:
            applicable_rules.append(rule_id)
            continue
        
        # Check if rule applies to any sub-type
        if any(sub_type in applicable_types for sub_type in sub_types):
            applicable_rules.append(rule_id)
            continue
    
    return applicable_rules


def get_configuration_description(primary_type, sub_types):
    """
    Get a detailed description of the detected configuration
    
    Returns:
        str: Description of configuration type
    """
    descriptions = []
    
    if primary_type == 'APPLICATION_CONFIGURATION':
        descriptions.append('Application Configuration Package (ACP)')
        
        # Add sub-type descriptions
        sub_type_names = {
            'AURENA_PAGE_GROUP': 'Aurena Page Group',
            'CUSTOM_FIELD': 'Custom Fields',
            'CUSTOM_EVENT': 'Custom Events',
            'CUSTOM_ENTITY': 'Custom Entity',
            'QUICK_REPORT': 'Quick Report',
            'WORKFLOW': 'Workflow/BPA',
            'BUSINESS_PROCESS_AUTOMATION': 'Business Process Automation',
            'PROJECTION': 'Custom Projection',
            'QUERY': 'Query Designer',
        }
        
        if sub_types:
            sub_names = [sub_type_names.get(st, st) for st in sub_types]
            descriptions.append(f"Contains: {', '.join(sub_names)}")
    
    elif primary_type == 'CUSTOM_OBJECT':
        descriptions.append('Custom Object')
        
        # Add TYPE-specific descriptions
        type_names = {
            'AURENA_PAGE_GROUP': 'Aurena Page Group',
            'PAGE_CONFIGURATION': 'Page Configuration',
            'CUSTOM_FIELD': 'Custom Field',
            'CUSTOM_EVENT': 'Custom Event',
            'CUSTOM_ENTITY': 'Custom Entity',
            'QUICK_REPORT': 'Quick Report',
            'WORKFLOW': 'Workflow/BPA',
            'BUSINESS_PROCESS_AUTOMATION': 'Business Process Automation',
            'PROJECTION': 'Custom Projection',
            'QUERY': 'Query Designer',
            'CLIENT_METADATA': 'Client Metadata',
            'CUSTOM_MENU': 'Custom Menu',
            'SEARCH_DOMAIN': 'Search Domain',
        }
        
        if sub_types:
            type_names_list = [type_names.get(st, st) for st in sub_types]
            descriptions.append(f"Type: {', '.join(type_names_list)}")
    
    elif primary_type == 'WORKFLOW_CONFIG':
        descriptions.append('Workflow/BPA Configuration')
    
    elif primary_type == 'CUSTOM_FIELD_CONFIG':
        descriptions.append('Custom Field Configuration')
    
    elif primary_type == 'PAGE_CONFIGURATION':
        descriptions.append('Page Configuration')
    
    else:
        descriptions.append('XML Configuration')
    
    return ' | '.join(descriptions)

