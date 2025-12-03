"""
Rule Refiner Module
Validates and refines IFS configuration rules to ensure quality and consistency.
"""

def refine_and_validate_rule(rule_data):
    """
    Validates and refines a rule definition.
    
    Args:
        rule_data (dict): Rule data containing id, code, name, category, severity, etc.
    
    Returns:
        tuple: (is_valid, refined_rule, refinement_info)
            - is_valid (bool): Whether the rule passes validation
            - refined_rule (dict): The refined/enhanced rule data
            - refinement_info (dict): Information about refinements and warnings
    """
    
    # Initialize refinement info
    refinement_info = {
        'quality_score': 'good',
        'enhancements': [],
        'warnings': [],
        'validation_errors': []
    }
    
    # Required fields validation
    required_fields = ['id', 'name', 'category', 'severity']
    for field in required_fields:
        if not rule_data.get(field):
            refinement_info['validation_errors'].append(f"Missing required field: {field}")
    
    # If there are validation errors, return invalid
    if refinement_info['validation_errors']:
        return False, rule_data, refinement_info
    
    # Create refined rule (copy of original)
    refined_rule = rule_data.copy()
    
    # Validate and refine ID format
    rule_id = rule_data.get('id', '')
    if not rule_id.startswith('IFS-'):
        refinement_info['warnings'].append('Rule ID should start with "IFS-"')
        refinement_info['quality_score'] = 'fair'
    
    # Validate severity
    valid_severities = ['critical', 'high', 'medium', 'low', 'info']
    severity = rule_data.get('severity', '').lower()
    if severity not in valid_severities:
        refinement_info['validation_errors'].append(
            f"Invalid severity '{severity}'. Must be one of: {', '.join(valid_severities)}"
        )
        return False, rule_data, refinement_info
    
    # Validate category
    valid_categories = [
        'naming_conventions', 'structure_requirements', 'deprecated_features',
        'validation_rules', 'security_standards', 'best_practices',
        'layering_principles', 'sql_quality', 'performance', 'workflows'
    ]
    category = rule_data.get('category', '')
    if category not in valid_categories:
        refinement_info['warnings'].append(
            f"Category '{category}' is not a standard category"
        )
    
    # Check description length
    description = rule_data.get('description', '')
    if len(description) < 20:
        refinement_info['warnings'].append('Description is too short (should be at least 20 characters)')
        refinement_info['quality_score'] = 'needs-improvement'
    elif len(description) > 500:
        refinement_info['enhancements'].append('Description is detailed')
        refinement_info['quality_score'] = 'excellent'
    
    # Check if recommendation exists
    recommendation = rule_data.get('recommendation', '')
    if not recommendation:
        refinement_info['warnings'].append('No recommendation provided')
    elif len(recommendation) < 10:
        refinement_info['warnings'].append('Recommendation is too brief')
    else:
        refinement_info['enhancements'].append('Includes clear recommendation')
    
    # Check if rationale exists
    rationale = rule_data.get('rationale', '')
    if rationale and len(rationale) > 20:
        refinement_info['enhancements'].append('Includes detailed rationale')
        if refinement_info['quality_score'] == 'good':
            refinement_info['quality_score'] = 'excellent'
    
    # Ensure code field exists (can be derived from ID)
    if not refined_rule.get('code'):
        if rule_id.startswith('IFS-'):
            refined_rule['code'] = rule_id.replace('IFS-', '')
            refinement_info['enhancements'].append('Auto-generated code from ID')
    
    # Ensure tags is a list
    if 'tags' in refined_rule:
        if isinstance(refined_rule['tags'], str):
            refined_rule['tags'] = [tag.strip() for tag in refined_rule['tags'].split(',')]
            refinement_info['enhancements'].append('Converted tags to list format')
        elif not isinstance(refined_rule['tags'], list):
            refined_rule['tags'] = []
    else:
        refined_rule['tags'] = []
    
    # Calculate final quality score based on warnings
    if len(refinement_info['warnings']) > 3:
        refinement_info['quality_score'] = 'needs-improvement'
    elif len(refinement_info['warnings']) == 0 and len(refinement_info['enhancements']) > 2:
        refinement_info['quality_score'] = 'excellent'
    
    # Rule is valid if no validation errors
    is_valid = len(refinement_info['validation_errors']) == 0
    
    return is_valid, refined_rule, refinement_info


def validate_rule_structure(rule_data):
    """
    Quick validation of rule structure without refinement.
    
    Args:
        rule_data (dict): Rule data to validate
    
    Returns:
        tuple: (is_valid, errors)
    """
    errors = []
    
    # Check required fields
    required = ['id', 'name', 'category', 'severity', 'description', 'recommendation']
    for field in required:
        if not rule_data.get(field):
            errors.append(f"Missing required field: {field}")
    
    # Validate severity value
    if rule_data.get('severity') not in ['critical', 'high', 'medium', 'low', 'info']:
        errors.append("Invalid severity value")
    
    return len(errors) == 0, errors

