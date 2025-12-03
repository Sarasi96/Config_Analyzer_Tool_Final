"""
IFS Configuration Standards

This file contains the configuration standards for IFS XML files.
Add your IFS-specific configuration rules and standards here.
"""

class IFSConfigStandards:
    """
    IFS Configuration Standards
    
    Define your IFS configuration standards here.
    You can add rules, patterns, and validation criteria for XML configuration files.
    """
    
    def __init__(self):
        # Define your IFS configuration standards here
        self.standards = {
            'naming_conventions': {
                'description': 'Naming conventions for IFS configuration elements',
                'rules': [
                    # Example: Add your naming rules here
                    # {'pattern': r'^[A-Z][a-zA-Z0-9_]*$', 'element': 'ComponentName', 'severity': 'high'}
                ]
            },
            'structure_requirements': {
                'description': 'Required XML structure and hierarchy',
                'rules': [
                    # Example: Add your structure rules here
                    # {'required_element': 'Configuration', 'parent': 'root', 'severity': 'high'}
                ]
            },
            'attribute_requirements': {
                'description': 'Required attributes for specific elements',
                'rules': [
                    # Example: Add your attribute rules here
                    # {'element': 'Component', 'required_attributes': ['id', 'name'], 'severity': 'high'}
                ]
            },
            'value_validations': {
                'description': 'Validation rules for element values and attributes',
                'rules': [
                    # Example: Add your validation rules here
                    # {'element': 'Status', 'allowed_values': ['active', 'inactive'], 'severity': 'medium'}
                ]
            },
            'forbidden_patterns': {
                'description': 'Patterns that should not appear in configuration',
                'rules': [
                    # Example: Add forbidden patterns here
                    # {'pattern': r'password\s*=\s*["\'].*["\']', 'message': 'Hardcoded passwords not allowed', 'severity': 'high'}
                ]
            },
            'best_practices': {
                'description': 'Best practices for IFS configuration',
                'rules': [
                    # Example: Add best practice rules here
                    # {'check': 'documentation', 'message': 'All components should have documentation', 'severity': 'low'}
                ]
            }
        }
        
        # Add your specific IFS standards categories here
        self.ifs_specific_standards = {
            # ===================================================================
            # ADD YOUR IFS CONFIGURATION STANDARDS HERE
            # ===================================================================
            
            # Example structure (you can modify this):
            'component_standards': {
                'description': 'Standards for IFS component configuration',
                'rules': []
            },
            'security_standards': {
                'description': 'Security-related configuration standards',
                'rules': []
            },
            'performance_standards': {
                'description': 'Performance-related configuration standards',
                'rules': []
            },
            'integration_standards': {
                'description': 'Integration configuration standards',
                'rules': []
            }
            
            # ===================================================================
            # END OF IFS STANDARDS SECTION
            # ===================================================================
        }
    
    def get_all_standards(self):
        """Return all configuration standards"""
        return {**self.standards, **self.ifs_specific_standards}
    
    def get_standard_category(self, category: str):
        """Get standards for a specific category"""
        all_standards = self.get_all_standards()
        return all_standards.get(category, {})
    
    def add_custom_rule(self, category: str, rule: dict):
        """
        Add a custom rule to a standards category
        
        Args:
            category: The standards category (e.g., 'naming_conventions')
            rule: Dictionary containing the rule details
        """
        if category in self.standards:
            self.standards[category]['rules'].append(rule)
        elif category in self.ifs_specific_standards:
            self.ifs_specific_standards[category]['rules'].append(rule)
        else:
            # Create new category
            self.ifs_specific_standards[category] = {
                'description': f'Custom {category} standards',
                'rules': [rule]
            }


# ============================================================================
# IFS CONFIGURATION STANDARDS - ADD YOUR STANDARDS BELOW
# ============================================================================

"""
INSTRUCTIONS FOR ADDING YOUR IFS STANDARDS:

1. Modify the IFSConfigStandards class above to add your standards
2. Or add standards here as functions/data structures

Example format for adding rules:

NAMING_STANDARDS = [
    {
        'rule_id': 'IFS-001',
        'name': 'Component Name Format',
        'description': 'Component names must follow PascalCase',
        'pattern': r'^[A-Z][a-zA-Z0-9]*$',
        'severity': 'high',
        'example_valid': 'CustomerOrder',
        'example_invalid': 'customer_order'
    },
    # Add more rules...
]

STRUCTURE_STANDARDS = [
    {
        'rule_id': 'IFS-002',
        'name': 'Required Root Element',
        'description': 'XML must have a Configuration root element',
        'required_element': 'Configuration',
        'severity': 'high'
    },
    # Add more rules...
]

ATTRIBUTE_STANDARDS = [
    {
        'rule_id': 'IFS-003',
        'name': 'Component Attributes',
        'description': 'Component elements must have id and version attributes',
        'element': 'Component',
        'required_attributes': ['id', 'version'],
        'severity': 'high'
    },
    # Add more rules...
]

You can also add your standards as:
- JSON files
- Database entries
- Python dictionaries
- Configuration files

The analyzer will read these standards and apply them to the XML files.
"""

# ============================================================================
# YOUR IFS STANDARDS GO HERE
# ============================================================================

# IFS Cloud Configuration Best Practices (from official documentation)
# Source: https://docs.ifs.com/techdocs/25r1/040_tailoring/225_configuration/150_config_best_practice/

IFS_NAMING_RULES = [
    {
        'rule_id': 'IFS-NM-001',
        'name': 'ACP Name Prefix',
        'description': 'Application Configuration Package (ACP) names should be prefixed with "IFS", Partner Name, or consultant/user name for easy tracing',
        'check_type': 'acp_naming',
        'severity': 'medium',
        'applies_to': ['ApplicationConfigurationPackage', 'ACP', 'Package'],
        'suggestion': 'Prefix the ACP Name with "IFS", Partner Name, or the consultant/user name who created the objects'
    },
    {
        'rule_id': 'IFS-NM-002',
        'name': 'Association Name Clarity',
        'description': 'Entity Association names should clearly indicate the parent/child relationship',
        'check_type': 'association_naming',
        'severity': 'low',
        'applies_to': ['Association', 'EntityAssociation'],
        'suggestion': 'Use an Association Name that clearly indicates the parent/child relationship (e.g., CustomerOrders, OrderLines)'
    }
]

IFS_STRUCTURE_RULES = [
    {
        'rule_id': 'IFS-ST-001',
        'name': 'Configuration Items in ACP',
        'description': 'All configuration items should be placed into an Application Configuration Package (ACP)',
        'check_type': 'acp_organization',
        'severity': 'medium',
        'suggestion': 'Put all configuration items into an ACP for better organization and to ensure no items are left behind'
    },
    {
        'rule_id': 'IFS-ST-002',
        'name': 'Layering Separation',
        'description': 'Clear separation between Customization layer and Configuration layer must be maintained',
        'check_type': 'layer_separation',
        'severity': 'high',
        'suggestion': 'Do not build Customizations on top of Configurations. Customizations must not depend on Custom Attributes, Custom Enumerations, Custom Entities, or Custom Events'
    }
]

IFS_VALIDATION_RULES = [
    {
        'rule_id': 'IFS-VAL-001',
        'name': 'Deprecated Execute Online SQL',
        'description': 'Execute Online SQL event actions are deprecated in IFS Cloud',
        'check_type': 'deprecated_sql_execution',
        'severity': 'high',
        'deprecated_patterns': [
            'ExecuteOnlineSQL',
            'Execute Online SQL',
            'OnlineSQL',
            'EXECUTE_ONLINE_SQL',
            'ExecuteSQLOnline'
        ],
        'suggestion': 'Replace Execute Online SQL event actions with BPA Workflows. Workflows can handle data enrichment, validation, and user interaction without breaking layering rules'
    },
    {
        'rule_id': 'IFS-VAL-002',
        'name': 'Custom Utility Package Dependencies',
        'description': 'Custom Utility Packages must not depend on Configuration objects',
        'check_type': 'utility_package_dependencies',
        'severity': 'high',
        'forbidden_dependencies': [
            'CustomAttribute',
            'CustomEnumeration',
            'CustomEntity',
            'CustomEvent'
        ],
        'suggestion': 'Remove dependencies on Custom Attributes, Custom Enumerations, Custom Entities, and Custom Events from Utility Packages. Use Workflows or Extend on the Outside instead'
    },
    {
        'rule_id': 'IFS-VAL-003',
        'name': 'Custom View Dependencies',
        'description': 'Custom Views must not include or depend on Custom Attributes or Custom Entities',
        'check_type': 'custom_view_dependencies',
        'severity': 'high',
        'suggestion': 'Use Query Designer instead of Custom Views that depend on Custom Attributes or Custom Entities'
    }
]

IFS_SECURITY_RULES = [
    {
        'rule_id': 'IFS-SEC-001',
        'name': 'Repository Check-in',
        'description': 'ACPs should be checked into the Customer Solution Repository for impact analysis',
        'check_type': 'repository_tracking',
        'severity': 'medium',
        'suggestion': 'Check the ACP into the Customer Solution Repository so that Impact analysis of updates can be performed'
    }
]

IFS_SQL_QUALITY_RULES = [
    {
        'rule_id': 'IFS-SQL-001',
        'name': 'GET Functions in WHERE Clause',
        'description': 'GET functions should not be used in WHERE clauses as they cause performance issues',
        'check_type': 'sql_get_in_where',
        'severity': 'high',
        'patterns': [
            r'WHERE\s+.*\bGET_[A-Z_]+\s*\(',
            r'WHERE\s+.*\b[A-Z_]+_API\.Get_[A-Z_]+\s*\(',
            r'AND\s+.*\bGET_[A-Z_]+\s*\(',
            r'AND\s+.*\b[A-Z_]+_API\.Get_[A-Z_]+\s*\('
        ],
        'applies_to': ['Custom Events', 'Quick Reports', 'Custom Attributes'],
        'suggestion': 'Rewrite queries to use direct table/view access or JOIN operations instead of GET functions in WHERE clauses'
    },
    {
        'rule_id': 'IFS-SQL-002',
        'name': '_DB Columns for States and Enumerations',
        'description': 'Always use _DB columns when filtering states and enumerations to avoid translation issues',
        'check_type': 'sql_db_columns',
        'severity': 'high',
        'state_column_patterns': [
            r"WHERE\s+(\w+)\s*=\s*['\"](?!.*_DB)",  # WHERE state = 'value' (without _DB)
            r"AND\s+(\w+)\s*=\s*['\"](?!.*_DB)",    # AND status = 'value' (without _DB)
        ],
        'common_columns': ['STATE', 'STATUS', 'OBJSTATE', 'ROWSTATE', 'TYPE'],
        'suggestion': 'Use _DB columns (e.g., STATE_DB, STATUS_DB) instead of translated columns to ensure consistent filtering across all languages'
    },
    {
        'rule_id': 'IFS-SQL-003',
        'name': 'Enabled on Reports Flag',
        'description': '"Enabled on Reports" should only be set when the field is actually used in Report Designer or SSRS Report',
        'check_type': 'report_enabled_flag',
        'severity': 'medium',
        'suggestion': 'Only set "Enabled on Reports" when field is actually used to avoid unnecessary data exposure and performance overhead'
    }
]

IFS_PERFORMANCE_RULES = [
    {
        'rule_id': 'IFS-PERF-001',
        'name': 'Online SQL Event Actions',
        'description': 'Custom event actions of type Online SQL can cause performance bottlenecks',
        'check_type': 'online_sql_performance',
        'severity': 'high',
        'suggestion': 'Replace with asynchronous workflows or background jobs for better performance',
        'performance_impact': 'Blocks user interface during execution'
    },
    {
        'rule_id': 'IFS-PERF-002',
        'name': 'Quick Reports with Complex SQL',
        'description': 'Quick reports with complex SQL SELECT statements may cause performance issues',
        'check_type': 'complex_sql_report',
        'severity': 'medium',
        'complexity_indicators': {
            'max_joins': 5,
            'check_subqueries': True,
            'check_distinct': True,
            'check_missing_where': True
        },
        'suggestion': 'Optimize SQL, add appropriate indexes, use Query Designer for complex data sources'
    },
    {
        'rule_id': 'IFS-PERF-003',
        'name': 'Read-Only Custom Attributes with SQL',
        'description': 'Read-only custom attributes using SQL to fetch data execute on every record load',
        'check_type': 'custom_attribute_sql',
        'severity': 'medium',
        'suggestion': 'Consider using derived attributes, workflows, or background jobs to populate data',
        'performance_impact': 'Can cause N+1 query problems in lists/grids'
    }
]

IFS_WORKFLOW_RULES = [
    {
        'rule_id': 'IFS-WF-001',
        'name': 'Projections from Quick Reports',
        'description': 'Projections created from Quick Reports may have performance limitations',
        'check_type': 'projection_from_quickreport',
        'severity': 'medium',
        'suggestion': 'Use proper entity-based projections or Query Designer for better performance and maintainability'
    },
    {
        'rule_id': 'IFS-WF-002',
        'name': 'Missing $select in API Read Tasks',
        'description': 'API read tasks must use $select to retrieve only necessary attributes',
        'check_type': 'api_missing_select',
        'severity': 'high',
        'api_patterns': [
            r'/main/ifsapplications-[^/]+/projection/v1/',
            r'\.svc/',
            r'/int/v1/'
        ],
        'suggestion': 'Always use $select=field1,field2,field3 to specify only required fields',
        'performance_impact': 'Retrieves all fields causing unnecessary data transfer and processing'
    },
    {
        'rule_id': 'IFS-WF-003',
        'name': 'Missing Filters in API Read Tasks',
        'description': 'API read tasks must have appropriate filters to limit data loads',
        'check_type': 'api_missing_filter',
        'severity': 'high',
        'suggestion': 'Apply appropriate $filter conditions to limit result sets',
        'performance_impact': 'Can load thousands of records causing memory and performance issues'
    },
    {
        'rule_id': 'IFS-WF-004',
        'name': 'Heavy Use of Loops',
        'description': 'Excessive loops, recursion, or dynamic routing can cause performance and complexity issues',
        'check_type': 'workflow_heavy_loops',
        'severity': 'high',
        'detection_patterns': ['loop', 'foreach', 'while', 'iteration', 'recursive'],
        'suggestion': 'Redesign to use batch processing or set-based operations where possible'
    },
    {
        'rule_id': 'IFS-WF-005',
        'name': 'Complex Conditional Logic',
        'description': 'Deeply nested conditions or multiple parallel branches increase complexity and maintenance burden',
        'check_type': 'workflow_complex_conditions',
        'severity': 'medium',
        'thresholds': {
            'max_nesting_depth': 3,
            'max_parallel_branches': 5
        },
        'suggestion': 'Simplify logic, use lookup tables or configuration-driven approaches'
    },
    {
        'rule_id': 'IFS-WF-006',
        'name': 'Multiple External Integrations',
        'description': 'Multiple integrations with external systems require proper error handling and authentication',
        'check_type': 'workflow_external_integrations',
        'severity': 'medium',
        'integration_patterns': ['REST', 'SOAP', 'HTTP', 'API', 'External'],
        'suggestion': 'Implement robust error handling, retry logic, and proper authentication management'
    },
    {
        'rule_id': 'IFS-WF-007',
        'name': 'Workflow Triggering Workflows',
        'description': 'Workflows triggering other workflows increase system load and complexity',
        'check_type': 'workflow_chaining',
        'severity': 'high',
        'suggestion': 'Consolidate logic or use event-driven architecture instead of workflow chains',
        'performance_impact': 'Can cause cascading executions and resource exhaustion'
    },
    {
        'rule_id': 'IFS-WF-008',
        'name': 'JavaScript Code Quality',
        'description': 'JavaScript tasks within workflows must follow coding standards',
        'check_type': 'workflow_javascript_quality',
        'severity': 'medium',
        'quality_checks': [
            'error_handling',
            'variable_declarations',
            'logging',
            'complexity',
            'deprecated_functions'
        ],
        'suggestion': 'Follow JavaScript best practices, implement proper error handling, add logging for debugging'
    }
]

IFS_BEST_PRACTICES = [
    {
        'rule_id': 'IFS-BP-001',
        'name': 'Use Workflows for Advanced Requirements',
        'description': 'Use BPA Workflows for advanced requirements instead of Execute Online SQL',
        'check_type': 'workflow_recommendation',
        'severity': 'info',
        'use_cases': [
            'Data Enrichment (updating fields/creating data records)',
            'Data Validation and notifications',
            'User Interaction and dialog windows'
        ],
        'suggestion': 'Consider using Workflows for data enrichment, validation, and user interaction. Workflows exist in the Configuration layer and can manipulate both standard and Custom Attributes'
    },
    {
        'rule_id': 'IFS-BP-002',
        'name': 'Use Query Designer for Data Sources',
        'description': 'Use IFS Cloud Query Designer for new data sources',
        'check_type': 'query_designer_recommendation',
        'severity': 'info',
        'use_cases': [
            'Page Configurations',
            'Lobbies',
            'Integrations'
        ],
        'suggestion': 'Use Query Designer instead of Custom Utility Packages for creating data sources. Query Designer is in the Configuration layer and can query Custom Attributes without breaking layering rules'
    },
    {
        'rule_id': 'IFS-BP-003',
        'name': 'ACP Organization Strategy',
        'description': 'Organize ACPs per block of functionality during development, consolidate when stable',
        'check_type': 'acp_organization_strategy',
        'severity': 'info',
        'suggestion': 'Create an ACP per block of functionality during development (e.g., custom fields and events linked together). Consider consolidating into fewer, larger ACPs once stable'
    },
    {
        'rule_id': 'IFS-BP-004',
        'name': 'Phase Out Legacy Patterns',
        'description': 'Phase out Execute Online SQL and Custom Utility Packages dependent on configurations',
        'check_type': 'legacy_pattern_migration',
        'severity': 'medium',
        'suggestion': 'For upgrading customers: analyze and replace Execute Online SQL and dependent Custom Utility Packages with Workflows, Extend on the Outside, or Extend on the Inside'
    }
]

# ============================================================================
# END OF STANDARDS DEFINITION
# ============================================================================


def load_ifs_standards():
    """
    Load and return IFS configuration standards
    This function will be called by the analyzer
    """
    standards = IFSConfigStandards()
    
    # Load IFS Cloud official standards into the standards object
    for rule in IFS_NAMING_RULES:
        standards.add_custom_rule('naming_conventions', rule)
    
    for rule in IFS_STRUCTURE_RULES:
        standards.add_custom_rule('structure_requirements', rule)
    
    for rule in IFS_VALIDATION_RULES:
        standards.add_custom_rule('value_validations', rule)
    
    for rule in IFS_SECURITY_RULES:
        standards.add_custom_rule('security_standards', rule)
    
    for rule in IFS_SQL_QUALITY_RULES:
        standards.add_custom_rule('sql_quality', rule)
    
    for rule in IFS_PERFORMANCE_RULES:
        standards.add_custom_rule('performance_standards', rule)
    
    for rule in IFS_WORKFLOW_RULES:
        standards.add_custom_rule('workflow_standards', rule)
    
    for rule in IFS_BEST_PRACTICES:
        standards.add_custom_rule('best_practices', rule)
    
    return standards


def get_all_ifs_rules():
    """
    Get all IFS rules as a flat list for easy iteration
    """
    return {
        'naming_rules': IFS_NAMING_RULES,
        'structure_rules': IFS_STRUCTURE_RULES,
        'validation_rules': IFS_VALIDATION_RULES,
        'security_rules': IFS_SECURITY_RULES,
        'sql_quality_rules': IFS_SQL_QUALITY_RULES,
        'performance_rules': IFS_PERFORMANCE_RULES,
        'workflow_rules': IFS_WORKFLOW_RULES,
        'best_practices': IFS_BEST_PRACTICES
    }

