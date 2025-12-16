"""
Rule Refiner Module
Validates and refines IFS configuration rules to ensure quality and consistency.
"""

def validate_semantic_clarity(rule_data, refinement_info):
    """
    Check if rule description is clear enough for keyword matching.
    
    The system uses keyword search to find relevant rules based on XML content.
    Rules need clear, descriptive text for accurate matching.
    
    Args:
        rule_data: Rule data dictionary
        refinement_info: Refinement info dict to update with warnings
    
    Returns:
        List of semantic clarity issues (warnings)
    """
    issues = []
    description = rule_data.get('description', '')
    
    # Check for vague terms
    vague_words = ['something', 'stuff', 'thing', 'various', 'etc']
    for word in vague_words:
        if word in description.lower():
            issues.append(f'Description contains vague term "{word}" that may reduce semantic matching accuracy')
            break
    
    # Check minimum word count for effective keyword search
    word_count = len(description.split())
    if word_count < 10:
        issues.append('Description may be too short for effective keyword search (recommend 10+ words)')
    
    # Check for context indicators
    context_words = ['when', 'if', 'should', 'must', 'required', 'applies']
    has_context = any(word in description.lower() for word in context_words)
    if not has_context:
        issues.append('Description should clarify when this rule applies (use words like "when", "if", "should", "must")')
    
    return issues


def validate_applicability(rule_data, refinement_info):
    """
    Validate applicability context fields for better rule filtering.
    
    Args:
        rule_data: Rule data dictionary
        refinement_info: Refinement info dict to update
    
    Returns:
        List of applicability warnings
    """
    warnings = []
    
    # Check if applies_to field exists
    if 'applies_to' not in rule_data:
        warnings.append('Consider adding "applies_to" field to help LLM understand when rule applies')
    else:
        applies_to = rule_data['applies_to']
        
        # Validate structure
        if not isinstance(applies_to, dict):
            warnings.append('"applies_to" should be a dictionary with xml_types, configurations, or elements')
        else:
            # Check for valid fields
            valid_fields = ['xml_types', 'configurations', 'elements']
            has_valid_field = any(field in applies_to for field in valid_fields)
            if not has_valid_field:
                warnings.append('"applies_to" should contain at least one of: xml_types, configurations, elements')
            
            # Validate xml_types is a list
            if 'xml_types' in applies_to and not isinstance(applies_to['xml_types'], list):
                warnings.append('"applies_to.xml_types" should be a list')
            
            # Validate configurations is a list
            if 'configurations' in applies_to and not isinstance(applies_to['configurations'], list):
                warnings.append('"applies_to.configurations" should be a list')
    
    # Check does_not_apply_to
    if 'does_not_apply_to' in rule_data:
        does_not_apply = rule_data['does_not_apply_to']
        if not isinstance(does_not_apply, dict):
            warnings.append('"does_not_apply_to" should be a dictionary')
    
    return warnings


def calculate_impact_analysis(rule_data, refinement_info):
    """
    Calculate and add impact metadata to rule.
    
    Args:
        rule_data: Rule data dictionary (will be modified)
        refinement_info: Refinement info dict
    
    Returns:
        Impact analysis dictionary
    """
    # If impact already exists, validate and return it
    if 'impact' in rule_data:
        impact = rule_data['impact']
        if isinstance(impact, dict):
            return impact
    
    # Calculate impact based on severity and category
    severity = rule_data.get('severity', '').lower()
    category = rule_data.get('category', '')
    
    # Default impact levels
    impact = {
        'performance': 'low',
        'user_experience': 'low',
        'data_integrity': 'low',
        'maintainability': 'medium',
        'deployment_risk': 'low'
    }
    
    # Adjust based on severity
    if severity in ['critical', 'high']:
        impact['deployment_risk'] = 'high'
        impact['maintainability'] = 'high'
    elif severity == 'medium':
        impact['deployment_risk'] = 'medium'
    
    # Adjust based on category
    if category in ['performance', 'sql_quality']:
        impact['performance'] = 'high'
        impact['user_experience'] = 'high'
    elif category == 'security_standards':
        impact['data_integrity'] = 'high'
        impact['deployment_risk'] = 'high'
    elif category == 'workflows':
        impact['user_experience'] = 'medium'
        impact['performance'] = 'medium'
    elif category in ['naming_conventions', 'structure_requirements']:
        impact['maintainability'] = 'high'
    elif category == 'deprecated_features':
        impact['maintainability'] = 'high'
        impact['deployment_risk'] = 'medium'
    
    return impact


def enhance_rule_for_embeddings(rule_data):
    """
    Prepare rule for better keyword search by enhancing metadata.
    
    Args:
        rule_data: Rule data dictionary (will be modified)
    
    Returns:
        Enhanced rule data with semantic_tags
    """
    # If semantic_tags already exists, return as-is
    if 'semantic_tags' in rule_data:
        return rule_data
    
    semantic_tags = []
    
    # Extract from category
    category = rule_data.get('category', '')
    if category:
        # Add category name variations
        semantic_tags.append(category.replace('_', ' '))
        semantic_tags.extend(category.split('_'))
    
    # Extract from existing tags
    if 'tags' in rule_data and isinstance(rule_data['tags'], list):
        semantic_tags.extend(rule_data['tags'])
    
    # Extract from severity
    severity = rule_data.get('severity', '')
    if severity:
        semantic_tags.append(severity)
    
    # Extract keywords from description (simple approach)
    description = rule_data.get('description', '')
    if description:
        # Common technical keywords to extract
        keywords = ['workflow', 'sql', 'performance', 'naming', 'security', 
                   'configuration', 'validation', 'attribute', 'event', 'report',
                   'lobby', 'api', 'database', 'query', 'field', 'custom']
        for keyword in keywords:
            if keyword in description.lower():
                semantic_tags.append(keyword)
    
    # Remove duplicates and empty strings
    semantic_tags = list(set(tag for tag in semantic_tags if tag))
    
    rule_data['semantic_tags'] = semantic_tags
    
    return rule_data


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
    
    # Semantic Clarity Check
    semantic_issues = validate_semantic_clarity(refined_rule, refinement_info)
    if semantic_issues:
        refinement_info['semantic_clarity_issues'] = semantic_issues
        refinement_info['warnings'].extend(semantic_issues)
    
    # Applicability Validation
    applicability_warnings = validate_applicability(refined_rule, refinement_info)
    if applicability_warnings:
        refinement_info['applicability_warnings'] = applicability_warnings
        refinement_info['warnings'].extend(applicability_warnings)
    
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
    
    # Impact Analysis
    impact_data = calculate_impact_analysis(refined_rule, refinement_info)
    if impact_data:
        refined_rule['impact'] = impact_data
        refinement_info['impact_analysis'] = impact_data
        refinement_info['enhancements'].append('Added impact analysis metadata')
    
    # Calculate final quality score based on warnings
    if len(refinement_info['warnings']) > 3:
        refinement_info['quality_score'] = 'needs-improvement'
    elif len(refinement_info['warnings']) == 0 and len(refinement_info['enhancements']) > 2:
        refinement_info['quality_score'] = 'excellent'
    
    # Enhance for embeddings
    refined_rule = enhance_rule_for_embeddings(refined_rule)
    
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

