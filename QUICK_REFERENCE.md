# 🎯 Quick Reference: Configuration Type Detection & Rule Selection

## Overview

**Your tool automatically:**
1. Identifies configuration type from XML
2. Finds applicable rules
3. Checks only relevant rules

---

## Supported Configuration Types

| Root Element | TYPE Element | Result | Rules Applied |
|---|---|---|---|
| `<APPLICATION_CONFIGURATION>` | `AURENA_PAGE_GROUP` | ACP + Aurena | ACP + Aurena + Page rules |
| `<APPLICATION_CONFIGURATION>` | `WORKFLOW` | ACP + Workflow | ACP + Workflow + BPA rules |
| `<APPLICATION_CONFIGURATION>` | `CUSTOM_FIELD` | ACP + Custom Field | ACP + Custom Field rules |
| `<APPLICATION_CONFIGURATION>` | `CUSTOM_EVENT` | ACP + Custom Event | ACP + Custom Event rules |
| `<APPLICATION_CONFIGURATION>` | `QUICK_REPORT` | ACP + Report | ACP + Report + SQL rules |
| `<CUSTOM_OBJECT>` | `WORKFLOW` | Custom Object + Workflow | CO + Workflow + BPA rules |
| `<CUSTOM_OBJECT>` | `PAGE_CONFIGURATION` | Custom Object + Page | CO + Page + Aurena rules |
| `<CUSTOM_OBJECT>` | `CUSTOM_FIELD` | Custom Object + Field | CO + Custom Field rules |

---

## Rule Categories

### Universal (Always Checked)
- `XML-001`: XML Structure
- `SEC-001`: Security Check

### ACP-Specific
- `IFS-ACP-001`, `IFS-ACP-002`, `IFS-ACP-003`
- `IFS-NM-001`

### Custom Object-Specific
- `IFS-CO-001`, `IFS-CO-002`, `IFS-CO-003`

### Workflow/BPA Rules
- `IFS-WF-001` to `IFS-WF-004`: Naming & Structure
- `IFS-BPA-001` to `IFS-BPA-006`: BPA Validation

### Page/Aurena Rules
- `IFS-AURENA-001` to `IFS-AURENA-003`
- `IFS-PAGE-001`, `IFS-PAGE-002`

### Custom Field Rules
- `IFS-ATTR-001`, `IFS-ATTR-002`
- `IFS-SQL-003`, `IFS-PERF-003`

### Custom Event Rules
- `IFS-EVT-001`, `IFS-EVT-002`, `IFS-EVT-003`

---

## Quick Test

### Upload This Workflow:
```xml
<CUSTOM_OBJECT>
  <TYPE>WORKFLOW</TYPE>
  <WORKFLOW>
    <PROCESS_KEY>CTestWorkflow</PROCESS_KEY>
  </WORKFLOW>
</CUSTOM_OBJECT>
```

### Expected Detection:
```
Type: Custom Object | Type: Workflow/BPA
Rules: 17 workflow-specific rules
Issues: Missing 'bpa' prefix
```

### Upload This ACP:
```xml
<APPLICATION_CONFIGURATION>
  <ITEMS>
    <ITEMS_ROW>
      <TYPE>AURENA_PAGE_GROUP</TYPE>
    </ITEMS_ROW>
  </ITEMS>
</APPLICATION_CONFIGURATION>
```

### Expected Detection:
```
Type: ACP | Contains: Aurena Page Group
Rules: ACP + Aurena + Page rules
```

---

## Files to Check

| File | Purpose |
|---|---|
| `config_type_detector.py` | Type detection logic |
| `ifs_xml_analyzer.py` | Analysis orchestration |
| `HOW_IT_WORKS.md` | Detailed explanation |
| `WORKFLOW_ANALYSIS_EXAMPLE.md` | Real workflow example |

---

## Key Points

✅ Automatic detection - no manual configuration  
✅ Smart rule filtering - only relevant rules  
✅ Clean reports - no clutter  
✅ Extensible - easy to add new types  

**It works exactly as requested!** 🎉

