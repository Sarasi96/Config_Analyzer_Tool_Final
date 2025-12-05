# Intelligent Rule Selection System

## Overview

The IFS Configuration Analyzer now implements **intelligent rule selection** based on XML content analysis. Rules are automatically filtered and applied based on the configuration type detected in the XML file.

---

## 🎯 How It Works

### 1. **APPLICATION_CONFIGURATION Detection**

When an XML file starts with `<APPLICATION_CONFIGURATION>`:

```xml
<?xml version="1.0"?>
<APPLICATION_CONFIGURATION>
  <ITEMS>
    <ITEMS_ROW>
      <TYPE>AURENA_PAGE_GROUP</TYPE>
      ...
    </ITEMS_ROW>
  </ITEMS>
</APPLICATION_CONFIGURATION>
```

**The system will:**
- ✅ Identify it as an **ACP (Application Configuration Package)** file
- ✅ Extract all `<TYPE>` elements from `<ITEMS_ROW>` sections
- ✅ Apply **ACP-specific rules** + **TYPE-specific rules**

**Example Types Detected:**
- `AURENA_PAGE_GROUP` → Aurena Page Group / Client Metadata rules
- `CUSTOM_FIELD` → Custom Field rules
- `CUSTOM_EVENT` → Custom Event rules
- `WORKFLOW` → Workflow/BPA rules
- `QUICK_REPORT` → Quick Report rules
- `PROJECTION` → Custom Projection rules
- `QUERY` → Query Designer rules

---

### 2. **CUSTOM_OBJECT Detection**

When an XML file starts with `<CUSTOM_OBJECT>`:

```xml
<?xml version="1.0"?>
<CUSTOM_OBJECT>
  <TYPE>PAGE_CONFIGURATION</TYPE>
  ...
</CUSTOM_OBJECT>
```

**The system will:**
- ✅ Identify it as a **Custom Object** file
- ✅ Extract the `<TYPE>` element to determine the specific object type
- ✅ Apply **Custom Object rules** + **TYPE-specific rules**

**Example Types:**
- `PAGE_CONFIGURATION` → Page Configuration rules
- `CUSTOM_FIELD` → Custom Field rules
- `CLIENT_METADATA` → Client Metadata rules
- `CUSTOM_MENU` → Custom Menu rules
- `SEARCH_DOMAIN` → Search Domain rules

---

## 📋 Rule Categories Applied

### Universal Rules (Apply to ALL files)
- ✅ XML Structure Validation
- ✅ Security Standards
- ✅ General Best Practices

### ACP-Specific Rules (`<APPLICATION_CONFIGURATION>`)
- `IFS-NM-001`: Naming conventions for ACP
- `IFS-ACP-001`: ACP package structure
- `IFS-ACP-002`: ACP metadata requirements
- `IFS-ACP-003`: ACP versioning standards
- Plus all TYPE-specific rules based on detected types

### Custom Object Rules (`<CUSTOM_OBJECT>`)
- `IFS-CO-001`: Custom object structure
- `IFS-CO-002`: Custom object naming
- `IFS-CO-003`: Custom object validation
- Plus all TYPE-specific rules

### TYPE-Specific Rules

**For `AURENA_PAGE_GROUP` / `PAGE_CONFIGURATION`:**
- `IFS-AURENA-001`: Aurena page structure
- `IFS-AURENA-002`: Client metadata standards
- `IFS-AURENA-003`: Page configuration best practices
- `IFS-PAGE-001`: Page naming conventions
- `IFS-PAGE-002`: Page component validation

**For `CUSTOM_FIELD`:**
- `IFS-ATTR-001`: Custom field naming
- `IFS-ATTR-002`: Custom field data type validation
- `IFS-SQL-003`: SQL performance for custom fields
- `IFS-PERF-003`: Custom field performance

**For `CUSTOM_EVENT`:**
- `IFS-EVT-001`: Event naming conventions
- `IFS-EVT-002`: Event action validation
- `IFS-EVT-003`: Event trigger rules

**For `WORKFLOW` / `BPA`:**
- `IFS-WF-001` to `IFS-WF-008`: Workflow-specific rules
- `IFS-PERF-001`: Workflow performance
- `IFS-VAL-001`: Workflow validation

**For `QUICK_REPORT` / `QUERY`:**
- `IFS-SQL-001`: SQL query optimization
- `IFS-SQL-002`: SQL security standards
- `IFS-PERF-002`: Query performance

---

## 🔍 Example Analysis

### Example 1: ACP with Aurena Page Group

**Input XML:**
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

**Detection Result:**
- **Primary Type:** `APPLICATION_CONFIGURATION`
- **Sub-Types:** `AURENA_PAGE_GROUP`
- **Description:** "Application Configuration Package (ACP) | Contains: Aurena Page Group"

**Rules Applied:**
```
✓ Universal rules (XML-001, SEC-001, etc.)
✓ ACP rules (IFS-ACP-001, IFS-ACP-002, IFS-ACP-003)
✓ Aurena rules (IFS-AURENA-001, IFS-AURENA-002, IFS-AURENA-003)
✓ Page rules (IFS-PAGE-001, IFS-PAGE-002)
✓ General validation rules
```

---

### Example 2: Custom Object with Page Configuration

**Input XML:**
```xml
<?xml version="1.0"?>
<CUSTOM_OBJECT>
  <TYPE>PAGE_CONFIGURATION</TYPE>
  <NAME>MyCustomPage</NAME>
</CUSTOM_OBJECT>
```

**Detection Result:**
- **Primary Type:** `CUSTOM_OBJECT`
- **Sub-Types:** `PAGE_CONFIGURATION`
- **Description:** "Custom Object | Type: Page Configuration"

**Rules Applied:**
```
✓ Universal rules (XML-001, SEC-001, etc.)
✓ Custom Object rules (IFS-CO-001, IFS-CO-002, IFS-CO-003)
✓ Page Configuration rules (IFS-PAGE-001, IFS-PAGE-002)
✓ Aurena rules (IFS-AURENA-001, IFS-AURENA-002, IFS-AURENA-003)
✓ Security rules (IFS-SEC-001)
```

---

### Example 3: ACP with Multiple Types

**Input XML:**
```xml
<?xml version="1.0"?>
<APPLICATION_CONFIGURATION>
  <NAME>Multi-Type Package</NAME>
  <ITEMS>
    <ITEMS_ROW>
      <TYPE>CUSTOM_FIELD</TYPE>
    </ITEMS_ROW>
    <ITEMS_ROW>
      <TYPE>CUSTOM_EVENT</TYPE>
    </ITEMS_ROW>
    <ITEMS_ROW>
      <TYPE>WORKFLOW</TYPE>
    </ITEMS_ROW>
  </ITEMS>
</APPLICATION_CONFIGURATION>
```

**Detection Result:**
- **Primary Type:** `APPLICATION_CONFIGURATION`
- **Sub-Types:** `CUSTOM_FIELD`, `CUSTOM_EVENT`, `WORKFLOW`
- **Description:** "Application Configuration Package (ACP) | Contains: Custom Fields, Custom Events, Workflow/BPA"

**Rules Applied:**
```
✓ Universal rules
✓ ACP rules
✓ Custom Field rules (IFS-ATTR-001, IFS-ATTR-002, IFS-SQL-003, IFS-PERF-003)
✓ Custom Event rules (IFS-EVT-001, IFS-EVT-002, IFS-EVT-003)
✓ Workflow rules (IFS-WF-001 through IFS-WF-008)
✓ All related validation, SQL, and performance rules
```

---

## 🎨 User Interface Impact

### Analysis Report Display

When you analyze a file, the report will show:

1. **Configuration Type:**
   ```
   Type: Application Configuration Package (ACP)
   Contains: Aurena Page Group
   ```

2. **Rules Checked:**
   - Only shows rules applicable to this specific configuration
   - Rules are grouped by category
   - Passed/Failed status for each rule

3. **Smart Filtering:**
   - Users won't see irrelevant rules
   - Example: Workflow rules won't show for Page Configuration files
   - Custom Field rules only appear for files with custom fields

---

## 🔧 Configuration

The rule mapping is defined in `config_type_detector.py`:

```python
RULE_APPLICABILITY = {
    # Universal rules
    'XML-001': ['*'],  # Applies to ALL files
    
    # ACP-specific
    'IFS-ACP-001': ['APPLICATION_CONFIGURATION'],
    
    # TYPE-specific
    'IFS-AURENA-001': ['AURENA_PAGE_GROUP', 'PAGE_CONFIGURATION'],
    'IFS-WF-001': ['WORKFLOW'],
    
    # Multiple applicable types
    'IFS-SEC-001': ['APPLICATION_CONFIGURATION', 'CUSTOM_OBJECT'],
}
```

---

## 📊 Benefits

1. **Relevant Analysis:** Only applicable rules are checked
2. **Faster Processing:** Fewer rules = faster analysis
3. **Cleaner Reports:** No irrelevant warnings
4. **Better UX:** Users see only what matters for their file type
5. **Extensible:** Easy to add new types and rules

---

## 🚀 Adding New Rules

To add a new rule for a specific type:

1. **Define the rule** in `knowledge_base/rules/ifs_config_rules.yaml`
2. **Map it to types** in `config_type_detector.py`:

```python
RULE_APPLICABILITY = {
    ...
    'IFS-MYNEW-001': ['CUSTOM_OBJECT', 'PAGE_CONFIGURATION'],
}
```

3. The rule will automatically apply to matching files!

---

## 🧪 Testing

Test files are analyzed and rules are automatically selected:

```python
# Example usage in Python
from ifs_xml_analyzer import IFSConfigurationAnalyzer

analyzer = IFSConfigurationAnalyzer()
result = analyzer.analyze_configuration('test.xml', xml_content)

print(result['config_type'])  # Shows detected type
print(result['config_description'])  # Shows detailed description
print(result['rules_checked'])  # Shows only applicable rules
```

---

## 📝 Summary

✅ **Automatic Detection:** Root element determines primary type  
✅ **TYPE Extraction:** Sub-types extracted from `<TYPE>` elements  
✅ **Smart Filtering:** Only relevant rules are applied  
✅ **Multi-Type Support:** Handles ACPs with multiple item types  
✅ **Extensible:** Easy to add new types and rules  

The system now intelligently adapts to your configuration files!

