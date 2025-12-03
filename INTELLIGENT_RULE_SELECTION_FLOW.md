# 🎯 Intelligent Rule Selection - Complete Flow

## How It Works: Step-by-Step

```
┌─────────────────────────────────────────────────────────────┐
│  USER UPLOADS XML FILE                                       │
└───────────────────┬─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 1: PARSE XML                                           │
│  ─────────────────────────────────────────────────────      │
│  • Read XML content                                          │
│  • Parse to XML tree structure                               │
│  • Validate syntax                                           │
└───────────────────┬─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 2: DETECT CONFIGURATION TYPE                           │
│  ─────────────────────────────────────────────────────────  │
│  Function: detect_configuration_type(xml_tree, content)      │
│                                                              │
│  2.1 Check root element:                                     │
│      ├─ <APPLICATION_CONFIGURATION> → ACP                    │
│      ├─ <CUSTOM_OBJECT> → Custom Object                      │
│      ├─ <WORKFLOW> → Workflow Config                         │
│      └─ Other → Generic XML                                  │
│                                                              │
│  2.2 Extract sub-types:                                      │
│      For ACP: Extract all <TYPE> from <ITEMS_ROW>            │
│      For CUSTOM_OBJECT: Extract single <TYPE> element        │
│                                                              │
│  2.3 Return: (primary_type, sub_types[], description)        │
└───────────────────┬─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 3: GET APPLICABLE RULES                                │
│  ─────────────────────────────────────────────────────────  │
│  Function: get_applicable_rules(primary_type, sub_types)     │
│                                                              │
│  3.1 Initialize empty rules list                             │
│                                                              │
│  3.2 For each rule in RULE_APPLICABILITY:                    │
│      • Check if rule applies to ALL ('*')                    │
│      • Check if rule applies to primary_type                 │
│      • Check if rule applies to any sub_type                 │
│      • If match: add rule_id to list                         │
│                                                              │
│  3.3 Return: List of applicable rule IDs                     │
└───────────────────┬─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 4: CHECK ONLY APPLICABLE RULES                         │
│  ─────────────────────────────────────────────────────────  │
│  Function: check_standards(xml_tree, content, applicable_rules)│
│                                                              │
│  4.1 For each rule in applicable_rules:                      │
│      • Load rule definition from YAML                        │
│      • Execute rule check logic                              │
│      • Record: passed/failed/not_applicable                  │
│                                                              │
│  4.2 Return: (issues[], rules_checked[])                     │
└───────────────────┬─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 5: GENERATE REPORT                                     │
│  ─────────────────────────────────────────────────────────  │
│  • Calculate summary (total, high, medium, low issues)       │
│  • Calculate overall score                                   │
│  • Generate recommendations                                  │
│  • Include configuration type detected                       │
│  • Include list of rules checked                             │
│                                                              │
│  Return: Complete analysis report                            │
└───────────────────┬─────────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────────┐
│  DISPLAY TO USER                                             │
│  ─────────────────────────────────────────────────────────  │
│  React UI shows:                                             │
│  • Configuration Type & Description                          │
│  • Rules Checked (only applicable ones)                      │
│  • Issues Found                                              │
│  • Recommendations                                           │
└─────────────────────────────────────────────────────────────┘
```

---

## 📋 Example 1: Workflow Configuration

### Input XML:
```xml
<?xml version="1.0"?>
<CUSTOM_OBJECT>
  <NAME>CAddSurveyQuestions</NAME>
  <TYPE>WORKFLOW</TYPE>
  <WORKFLOW>
    <PROCESS_KEY>CAddSurveyQuestions</PROCESS_KEY>
  </WORKFLOW>
</CUSTOM_OBJECT>
```

### Step-by-Step Processing:

#### STEP 1: Parse XML ✅
```
Parsed successfully
Root element: CUSTOM_OBJECT
```

#### STEP 2: Detect Configuration Type
```python
# In config_type_detector.py

root_tag = xml_tree.tag  # "CUSTOM_OBJECT"

if root_tag == 'CUSTOM_OBJECT':
    primary_type = 'CUSTOM_OBJECT'
    
    type_elem = xml_tree.find('.//TYPE')  # Found: "WORKFLOW"
    object_type = type_elem.text  # "WORKFLOW"
    sub_types.append('WORKFLOW')
    
    # Also add BUSINESS_PROCESS_AUTOMATION equivalent
    if object_type == 'WORKFLOW':
        sub_types.append('BUSINESS_PROCESS_AUTOMATION')
    
    description = 'Custom Object | Type: Workflow/BPA'

return ('CUSTOM_OBJECT', ['WORKFLOW'], description)
```

**Result:**
- ✅ Primary Type: `CUSTOM_OBJECT`
- ✅ Sub-Types: `['WORKFLOW']`
- ✅ Description: "Custom Object | Type: Workflow/BPA"

#### STEP 3: Get Applicable Rules
```python
# In config_type_detector.py

applicable_rules = []

# Check RULE_APPLICABILITY mapping
for rule_id, applicable_types in RULE_APPLICABILITY.items():
    
    # Example checks:
    
    # XML-001: ['*'] → Always applies ✅
    if '*' in applicable_types:
        applicable_rules.append('XML-001')
    
    # IFS-WF-001: ['WORKFLOW_CONFIG', 'WORKFLOW', 'CUSTOM_OBJECT']
    # Primary type CUSTOM_OBJECT is in list ✅
    if 'CUSTOM_OBJECT' in applicable_types:
        applicable_rules.append('IFS-WF-001')
    
    # IFS-BPA-001: ['WORKFLOW', 'CUSTOM_OBJECT']
    # Sub-type WORKFLOW is in list ✅
    if 'WORKFLOW' in sub_types and 'WORKFLOW' in applicable_types:
        applicable_rules.append('IFS-BPA-001')
    
    # IFS-AURENA-001: ['AURENA_PAGE_GROUP', 'PAGE_CONFIGURATION']
    # No match ❌ - Skip this rule
    
return ['XML-001', 'SEC-001', 'IFS-CO-001', 'IFS-CO-002', 'IFS-CO-003',
        'IFS-WF-001', 'IFS-WF-002', 'IFS-WF-003', 'IFS-WF-004',
        'IFS-BPA-001', 'IFS-BPA-002', 'IFS-BPA-003', 'IFS-BPA-004',
        'IFS-BPA-005', 'IFS-BPA-006', 'IFS-PERF-001', 'IFS-VAL-001']
```

**Result:**
- ✅ 17 applicable rules identified
- ❌ Aurena rules NOT included (not relevant)
- ❌ Custom field rules NOT included (not relevant)
- ❌ Query rules NOT included (not relevant)

#### STEP 4: Check Only Applicable Rules
```python
# In ifs_xml_analyzer.py

def check_standards(xml_tree, content, filename, applicable_rule_ids):
    issues = []
    rules_checked = []
    
    # Only check rules that are in applicable_rule_ids
    
    # Check IFS-WF-001 (in applicable list) ✅
    if 'IFS-WF-001' in applicable_rule_ids:
        process_key = extract_value(xml, '//PROCESS_KEY')
        if not process_key.startswith('bpa'):
            issues.append({
                'rule_id': 'IFS-WF-001',
                'severity': 'high',
                'description': 'Process Key missing bpa prefix',
                'current_value': process_key,
                'expected_value': f'bpa{process_key}'
            })
            rules_checked.append({
                'rule_id': 'IFS-WF-001',
                'status': 'failed'
            })
    
    # Check IFS-AURENA-001 (NOT in applicable list) ❌ SKIP
    # This rule will NOT be checked
    
    return (issues, rules_checked)
```

**Result:**
- ✅ Checked: 17 workflow-specific rules
- ✅ Found: 3 issues (missing bpa prefix, missing filter, loop warning)
- ✅ Passed: 14 rules
- ❌ Skipped: 50+ irrelevant rules (Aurena, Custom Fields, etc.)

#### STEP 5: Generate Report
```json
{
  "config_type": "CUSTOM_OBJECT",
  "config_description": "Custom Object | Type: Workflow/BPA",
  "detected_sub_types": ["WORKFLOW"],
  "rules_checked": [
    {"rule_id": "XML-001", "status": "passed"},
    {"rule_id": "IFS-WF-001", "status": "failed"},
    {"rule_id": "IFS-BPA-001", "status": "passed"},
    ...
  ],
  "summary": {
    "total_issues": 3,
    "high_severity": 2,
    "medium_severity": 0,
    "low_severity": 1
  },
  "issues": [...]
}
```

---

## 📋 Example 2: ACP with Aurena Page Group

### Input XML:
```xml
<?xml version="1.0"?>
<APPLICATION_CONFIGURATION>
  <NAME>Page Configuration: BusinessOpportunity</NAME>
  <ITEMS>
    <ITEMS_ROW>
      <TYPE>AURENA_PAGE_GROUP</TYPE>
    </ITEMS_ROW>
  </ITEMS>
</APPLICATION_CONFIGURATION>
```

### Processing:

#### STEP 2: Detect Configuration Type
```python
root_tag = 'APPLICATION_CONFIGURATION'

primary_type = 'APPLICATION_CONFIGURATION'
sub_types = []

# Extract types from ITEMS_ROW
for items_row in xml_tree.findall('.//ITEMS_ROW'):
    type_elem = items_row.find('TYPE')
    if type_elem.text == 'AURENA_PAGE_GROUP':
        sub_types.append('AURENA_PAGE_GROUP')

return ('APPLICATION_CONFIGURATION', ['AURENA_PAGE_GROUP'], 
        'Application Configuration Package (ACP) | Contains: Aurena Page Group')
```

**Result:**
- ✅ Primary: `APPLICATION_CONFIGURATION`
- ✅ Sub-Types: `['AURENA_PAGE_GROUP']`

#### STEP 3: Get Applicable Rules
```python
applicable_rules = []

# Universal rules
'XML-001' → ['*'] ✅
'SEC-001' → ['*'] ✅

# ACP rules
'IFS-ACP-001' → ['APPLICATION_CONFIGURATION'] ✅
'IFS-ACP-002' → ['APPLICATION_CONFIGURATION'] ✅
'IFS-ACP-003' → ['APPLICATION_CONFIGURATION'] ✅

# Aurena rules  
'IFS-AURENA-001' → ['AURENA_PAGE_GROUP'] ✅ (sub-type match)
'IFS-AURENA-002' → ['AURENA_PAGE_GROUP'] ✅
'IFS-AURENA-003' → ['AURENA_PAGE_GROUP'] ✅

# Workflow rules
'IFS-WF-001' → ['WORKFLOW'] ❌ (no match, not a workflow)

return ['XML-001', 'SEC-001', 'IFS-ACP-001', 'IFS-ACP-002', 'IFS-ACP-003',
        'IFS-AURENA-001', 'IFS-AURENA-002', 'IFS-AURENA-003', ...]
```

**Result:**
- ✅ ACP rules included
- ✅ Aurena rules included
- ❌ Workflow rules excluded (not relevant)
- ❌ Custom field rules excluded (not relevant)

---

## 🗺️ Rule Mapping Reference

### RULE_APPLICABILITY Dictionary Structure:

```python
RULE_APPLICABILITY = {
    # Format: 'RULE_ID': [list_of_applicable_types]
    
    # Universal (always checked)
    'XML-001': ['*'],
    'SEC-001': ['*'],
    
    # ACP-specific
    'IFS-ACP-001': ['APPLICATION_CONFIGURATION'],
    'IFS-ACP-002': ['APPLICATION_CONFIGURATION'],
    
    # Custom Object-specific
    'IFS-CO-001': ['CUSTOM_OBJECT'],
    'IFS-CO-002': ['CUSTOM_OBJECT'],
    
    # Workflow-specific (multiple types)
    'IFS-WF-001': ['WORKFLOW_CONFIG', 'WORKFLOW', 'CUSTOM_OBJECT'],
    'IFS-BPA-001': ['WORKFLOW', 'CUSTOM_OBJECT'],
    
    # Aurena-specific
    'IFS-AURENA-001': ['AURENA_PAGE_GROUP', 'PAGE_CONFIGURATION'],
    
    # Type-specific (applies to multiple primary types)
    'IFS-ATTR-001': ['CUSTOM_FIELD', 'APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
}
```

### Logic:

```python
def get_applicable_rules(primary_type, sub_types):
    applicable_rules = []
    
    for rule_id, applicable_types in RULE_APPLICABILITY.items():
        # Check 1: Universal rules
        if '*' in applicable_types:
            applicable_rules.append(rule_id)
            continue
        
        # Check 2: Primary type match
        if primary_type in applicable_types:
            applicable_rules.append(rule_id)
            continue
        
        # Check 3: Any sub-type match
        if any(sub_type in applicable_types for sub_type in sub_types):
            applicable_rules.append(rule_id)
            continue
    
    return applicable_rules
```

---

## 📊 Benefits of Intelligent Rule Selection

### Before (All Rules Checked):
```
Workflow File Analysis:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Total Rules Checked: 150
  ✅ Passed: 100
  ⚠️  Failed: 3
  ℹ️  Not Applicable: 47

❌ Problem: 47 rules don't apply to workflows!
   (Aurena rules, Custom Field rules, Query rules, etc.)
   
Result: Confusing report with irrelevant information
```

### After (Intelligent Selection):
```
Workflow File Analysis:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Configuration Type: Custom Object | Type: Workflow/BPA

Total Rules Checked: 17 (only relevant rules)
  ✅ Passed: 14
  ⚠️  Failed: 3
  
✅ All rules are relevant to workflows!
   No clutter from unrelated rules
   
Result: Clear, focused, actionable report
```

---

## 🎯 Summary

### The System:
1. ✅ **Identifies configuration type** from XML structure
2. ✅ **Extracts sub-types** from TYPE elements
3. ✅ **Maps to applicable rules** using RULE_APPLICABILITY
4. ✅ **Checks only relevant rules**
5. ✅ **Generates focused report**

### Supported Types:
- **APPLICATION_CONFIGURATION** → ACP rules + sub-type rules
- **CUSTOM_OBJECT** → Custom Object rules + TYPE-specific rules
- **WORKFLOW_CONFIG** → Workflow rules
- **CUSTOM_FIELD_CONFIG** → Custom Field rules
- **PAGE_CONFIGURATION** → Page Configuration rules

### Key Functions:
1. `detect_configuration_type()` - Identifies type and sub-types
2. `get_applicable_rules()` - Filters rules based on type
3. `check_standards()` - Checks only applicable rules

**The system automatically adapts to any XML configuration type!** 🎉

