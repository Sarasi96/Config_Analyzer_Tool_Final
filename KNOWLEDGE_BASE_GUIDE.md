# 📚 Knowledge Base & Rules Guide

## Overview

The IFS Configuration Analyzer uses a YAML-based knowledge base with **47 rules** for validating IFS Cloud configurations using LLM-based intelligent validation.

---

## 🗂️ File Structure

```
knowledge_base/
├── rules/
│   └── ifs_config_rules.yaml    # Main rules database (47 rules)
├── knowledge_manager.py         # KB management system
├── kb_query.py                  # Query interface
└── docs/                        # Auto-generated documentation
```

---

## 📝 Rules File

### Location
`knowledge_base/rules/ifs_config_rules.yaml`

### Structure

```yaml
rules:
  - id: IFS-ACP-001              # Unique identifier
    code: ACP-001                # Short code
    name: "ACP Naming..."        # Display name
    category: configuration_packages
    severity: critical           # critical/high/medium/low/info
    
    description: |               # What the rule is
      Detailed description...
    
    rationale: |                 # Why it matters
      Business justification...
    
    recommendation: |            # How to fix
      Actionable guidance...
    
    tags: [acp, naming]          # Searchable tags
    related_rules: [IFS-ACP-002] # Related rules
    created_date: "2025-11-28"
```

---

## 📋 Rule Categories

1. **Application Configuration Packages (ACP)** - 3 rules
   - Naming conventions, versioning, validation

2. **Custom Attributes/Fields** - 2 rules
   - Naming, documentation requirements

3. **Custom Events** - 3 rules
   - Naming, ID format, descriptions

4. **Lobby Elements** - 5 rules
   - Naming, SQL optimization, OData compliance

5. **Quick Reports** - 2 rules
   - Title standards, change history

6. **Workflows** - 4 rules
   - Process key naming, deployment names

7. **Workflow Validation (BPA)** - 6 rules
   - API usage, loops, complexity, cascading

8. **Performance** - 3 rules
   - SQL validation, report optimization, attributes

9. **Configuration Best Practices** - 15 rules
   - Testing, version control, deployment, impact analysis

---

## 🔍 How Rules Are Used

### LLM-Based Intelligent Validation
```
Upload XML → LLM Validator → Semantic Rule Filter → Parallel Validation → Results
```

Example:
```python
# File: workflow_config.xml
LLM Analyzes: CUSTOM_OBJECT with TYPE='WORKFLOW'
LLM Selects: IFS-WF-001, IFS-WF-002, IFS-BPA-001, ...
LLM Validates: Against selected rules in parallel
LLM Returns: Detailed issues with recommendations
```

### How It Works
1. **LLM analyzes XML** to understand configuration type and context
2. **Semantic filtering** pre-selects ~20-25 relevant rules from 47 total
3. **Parallel validation** splits rules into groups and validates simultaneously
4. **Intelligent recommendations** LLM generates context-aware fix suggestions

---

## ✏️ Adding New Rules

### Step 1: Edit YAML

```yaml
# knowledge_base/rules/ifs_config_rules.yaml

rules:
  # Add your new rule
  - id: IFS-NEW-001
    code: NEW-001
    name: "Your Rule Name"
    category: your_category
    severity: high
    description: "What this rule checks..."
    rationale: "Why it matters..."
    recommendation: "How to fix..."
    tags: [tag1, tag2]
```

**That's it!** The LLM will automatically:
- Detect when this rule applies based on XML content
- Validate configurations against it
- Generate detailed recommendations

No code changes needed - just add the rule to YAML.

---

## 🔎 Querying Rules

### Programmatic Access

```python
from knowledge_base import KnowledgeBaseQuery

kb = KnowledgeBaseQuery()

# Find specific rule
rule = kb.find_rule("IFS-WF-001")

# Get rules by category
workflow_rules = kb.kb.get_rules_by_category("workflows")

# Get critical rules
critical = kb.get_must_fix_rules()

# Semantic search (if ChromaDB available)
results = kb.ask("What are workflow naming conventions?")
```

### CLI Interface

```bash
python knowledge_base/kb_query.py interactive
```

Commands:
- `ask <question>` - Natural language search
- `rule <id>` - Get specific rule details
- `critical` - Show critical rules
- `category <name>` - Show rules in category
- `summary` - Show statistics

---

## 📊 LLM-Based Rule Selection

The LLM intelligently selects rules based on XML content:

### Semantic Understanding
- Analyzes XML structure and content
- Understands configuration type and context
- Selects relevant rules automatically
- No hardcoded mappings needed

### Pre-filtering
- Semantic search (ChromaDB) or keyword matching
- Reduces 47 rules to ~20-25 relevant rules
- Faster validation (~10-15 seconds vs 30 seconds)

### Parallel Validation
- Splits rules into groups of 5
- Validates all groups simultaneously
- Aggregates results intelligently

---

## 🎯 Severity Levels

| Severity | Symbol | Priority | Action |
|----------|--------|----------|--------|
| **Critical** | 🔴 | 1 | Must fix before deployment |
| **High** | 🟠 | 2 | Fix before production |
| **Medium** | 🟡 | 3 | Fix soon, impacts quality |
| **Low** | 🔵 | 4 | Fix when convenient |
| **Info** | ℹ️ | 5 | FYI, best practices |

See `SEVERITY_LEVELS_EXPLAINED.md` for details.

---

## 🔄 Updating Rules

### Modify Existing Rule

1. Edit `knowledge_base/rules/ifs_config_rules.yaml`
2. Update description, recommendation, or severity
3. Save file
4. **LLM automatically uses updated rules** - no code changes needed!

---

## 💡 Best Practices

### Rule Writing:
1. ✅ Use clear, descriptive names
2. ✅ Include rationale (why it matters)
3. ✅ Provide actionable recommendations
4. ✅ Add relevant tags for searchability
5. ✅ Link related rules

### Rule Maintenance:
1. ✅ Update rules as IFS Cloud evolves
2. ✅ Document changes in commit messages
3. ✅ Test with real-world XML files
4. ✅ Review and consolidate similar rules

---

## 🔧 Troubleshooting

### Rules Not Loading

```bash
# Check YAML syntax
python -c "import yaml; yaml.safe_load(open('knowledge_base/rules/ifs_config_rules.yaml'))"
```

### LLM Not Selecting Rule

The LLM uses semantic understanding to select rules. If a rule isn't being selected:

1. **Make description more specific** - Help LLM understand when rule applies
2. **Add relevant keywords** - Include terms that appear in target XMLs
3. **Test with sample XML** - Verify LLM can detect the pattern
4. **Check rule category** - Ensure category matches configuration type

---

## 🎯 Summary

The knowledge base is:
- ✅ **Centralized** - Single YAML file for all rules
- ✅ **LLM-powered** - Intelligent rule selection and validation
- ✅ **No code needed** - Add rules to YAML, LLM handles the rest
- ✅ **Context-aware** - LLM understands meaning, not just keywords
- ✅ **Fast** - Parallel processing reduces validation time
- ✅ **Maintainable** - Clear structure and organization

**Main File:** `knowledge_base/rules/ifs_config_rules.yaml`

Add your rules there and the LLM will automatically validate them! 🚀

