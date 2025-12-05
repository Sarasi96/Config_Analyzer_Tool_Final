# 📚 Knowledge Base System Explained

## What is the Knowledge Base?

The Knowledge Base is the **"brain"** of your IFS Configuration Analyzer. It's a sophisticated system that stores all the IFS Cloud configuration rules, standards, and best practices in an intelligent, searchable format.

Think of it as:
- 📖 **A digital rulebook** for IFS configurations
- 🔍 **An intelligent search engine** that understands questions
- 🎯 **A validation engine** that your analyzer uses to check XML files
- 📝 **Auto-generated documentation** for developers

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    KNOWLEDGE BASE SYSTEM                     │
│                    (3-in-1 Hybrid System)                    │
└─────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┼───────────────┐
              │               │               │
              ▼               ▼               ▼
    ┌─────────────┐  ┌─────────────┐  ┌─────────────┐
    │ RULE ENGINE │  │  VECTOR DB  │  │  MARKDOWN   │
    │   (YAML)    │  │  (ChromaDB) │  │   (Docs)    │
    └─────────────┘  └─────────────┘  └─────────────┘
          │                  │                 │
          │                  │                 │
          ▼                  ▼                 ▼
    Structured         Semantic           Human
     Queries            Search          Readable
```

### Three Powerful Components:

### 1. **Rule Engine (YAML)** 📋
- **File:** `knowledge_base/rules/ifs_config_rules.yaml`
- **Purpose:** Structured storage of all IFS rules
- **Contains:** 
  - 75+ rules covering all aspects of IFS configurations
  - Rule ID, severity, description, recommendation
  - Categories, tags, and relationships

### 2. **Vector Database (ChromaDB)** 🔍
- **Directory:** `knowledge_base/embeddings/`
- **Purpose:** AI-powered semantic search
- **Enables:** 
  - Natural language queries ("What's wrong with Execute Online SQL?")
  - Similarity matching
  - Context-aware results

### 3. **Markdown Documentation** 📝
- **Directory:** `knowledge_base/docs/`
- **Purpose:** Human-readable documentation
- **Auto-generated from:** The YAML rules file
- **Includes:** Index, quick reference, best practices

---

## 📊 How It Works

### When You Upload an XML File:

```
1. XML File Uploaded
      ↓
2. Analyzer Detects Configuration Type
   (e.g., "BUSINESS_PROCESS_AUTOMATION")
      ↓
3. Knowledge Base Finds Applicable Rules
   (from rule_mappings.yaml)
      ↓
4. Dynamic Rule Checker Validates
   (checks only relevant rules)
      ↓
5. Results Enriched with KB Data
   (recommendations, alternatives, etc.)
      ↓
6. Report Generated
```

### Example Flow:

**Scenario:** You upload a Workflow XML file

1. **Detection:**
   ```python
   config_type = "BUSINESS_PROCESS_AUTOMATION"
   sub_type = "WORKFLOW"
   ```

2. **Rule Mapping:**
   ```yaml
   # From rule_mappings.yaml
   BUSINESS_PROCESS_AUTOMATION:
     applicable_rules:
       - IFS-WF-001  # Workflow Process Key - bpa Prefix
       - IFS-WF-002  # Process Key CamelCase Convention
       - IFS-BPA-001 # API Read Task - Selective Attributes
       - IFS-BPA-002 # API Read Task - Appropriate Filtering
       # ... and more
   ```

3. **Rule Loading:**
   ```python
   # From ifs_config_rules.yaml
   rule = {
     "id": "IFS-WF-001",
     "name": "Workflow Process Key - bpa Prefix Standard",
     "severity": "high",
     "description": "Process keys must start with 'bpa'",
     "recommendation": "Rename to follow bpaXxxYyy convention"
   }
   ```

4. **Validation:**
   ```python
   # Checks if PROCESS_KEY starts with 'bpa'
   if not process_key.startswith('bpa'):
       issue_found()
   ```

5. **Result:**
   ```json
   {
     "type": "Naming Convention",
     "severity": "high",
     "description": "Process Key must start with 'bpa'",
     "suggestion": "Use bpa prefix followed by camelCase",
     "rule_id": "IFS-WF-001"
   }
   ```

---

## 📁 File Structure

```
knowledge_base/
├── rules/                          # THE SOURCE OF TRUTH
│   ├── ifs_config_rules.yaml        # 75+ IFS rules (Main database)
│   └── rule_mappings.yaml         # Maps config types to rules
│
├── embeddings/                     # AI Search Index (Generated)
│   └── chroma.sqlite3             # Vector database for semantic search
│
├── docs/                           # Documentation (Auto-generated)
│   ├── index.md                   # Main index
│   ├── naming_conventions.md      # Category docs
│   ├── best_practices.md
│   ├── deprecated_features.md
│   ├── security_standards.md
│   ├── validation_rules.md
│   ├── structure_requirements.md
│   ├── layering_principles.md
│   ├── severity_guide.md
│   └── quick_reference.md
│
├── knowledge_manager.py            # Core engine
├── kb_query.py                    # Query interface
└── __init__.py                    # Package exports
```

---

## 🎯 Key Features

### 1. Intelligent Rule Selection

Instead of checking **all rules** for **every file**, the system:
- ✅ Detects the configuration type
- ✅ Finds only the relevant rules
- ✅ Checks only what matters

**Example:**
- **Workflow XML** → Checks 15 workflow-specific rules
- **Custom Field XML** → Checks 8 custom field rules
- **ACP XML** → Checks 25 package-level rules

### 2. Rule Categories

```yaml
Categories (11 total):
├── configuration_packages (ACP rules)
├── custom_attributes (Custom fields)
├── custom_events (Event rules)
├── workflows (BPA/Workflow rules)
├── data_migration (Migration jobs)
├── reports (Quick Reports)
├── lobby_elements (Dashboards/Widgets)
├── projections (API/OData)
├── performance (SQL, efficiency)
├── security (Security standards)
└── configuration_best_practices (General)
```

### 3. Severity Levels

```yaml
⚠️  CRITICAL   - Must fix before production
🔴  HIGH       - Should fix before deployment
🟡  MEDIUM     - Should address soon
🔵  LOW        - Nice to have
ℹ️   INFO       - Educational/Guidance
```

### 4. Rule Structure

Each rule in the YAML contains:

```yaml
- id: IFS-WF-001                    # Unique ID
  code: WF-001                       # Short code
  name: "Workflow Process Key..."    # Display name
  category: workflows                # Category
  severity: high                     # Severity level
  
  description: |                     # What the rule is
    Detailed description...
  
  rationale: |                       # WHY the rule exists
    Business/technical reasons...
  
  recommendation: |                  # WHAT to do
    How to fix/implement...
  
  tags: [workflow, naming, bpa]      # Searchable tags
  related_rules: [IFS-WF-002, ...]   # Related rules
  created_date: "2025-11-28"
```

---

## 🔍 How Semantic Search Works

### Example: "What should I use instead of Execute Online SQL?"

```
1. Your Question (Natural Language)
   "What should I use instead of Execute Online SQL?"
      ↓
2. AI Embedding (Convert to Vector)
   [0.23, -0.45, 0.67, ... 384 dimensions]
      ↓
3. Vector Search (Find Similar Rules)
   Compare with all rule embeddings
      ↓
4. Top Results (Ranked by Relevance)
   - IFS-VAL-001 (Score: 0.92) ← Execute Online SQL Deprecated
   - IFS-BPA-001 (Score: 0.78) ← Use BPA Workflows instead
   - IFS-CFG-010 (Score: 0.65) ← Anti-patterns
      ↓
5. Display Results with Full Details
```

### Fallback: Keyword Search

If ChromaDB is not available, the system uses **keyword matching**:
```python
# Count keyword matches
keywords = ["execute", "online", "sql"]
scores = count_matches_in_rules()
return sorted_by_score()
```

---

## 💻 How to Use the Knowledge Base

### In Your Python Code:

```python
from knowledge_base import KnowledgeBaseQuery

# Initialize
kb = KnowledgeBaseQuery()

# 1. Find a specific rule
rule = kb.find_rule("IFS-WF-001")
print(rule['description'])

# 2. Ask natural language questions
results = kb.ask("How should I name custom fields?")
for result in results:
    print(f"- {result['id']}: {result['name']}")

# 3. Get critical rules
critical = kb.get_must_fix_rules()
print(f"Found {len(critical)} critical rules")

# 4. Search by category
workflow_rules = kb.get_workflow_rules()

# 5. Enrich an issue with KB data
issue = {
    'type': 'Naming Convention',
    'description': 'Custom field missing C_ prefix'
}
enriched = kb.enrich_issue(issue)
# Now has: rationale, recommendation, alternatives
```

### From the Command Line:

```bash
# Interactive query mode
cd knowledge_base
python kb_query.py interactive

# Available commands:
> ask What are BPA best practices?
> rule IFS-WF-001
> critical
> category workflows
> summary
> quit
```

---

## 📖 Current Rule Statistics

### By Category:
| Category | Rules | Description |
|----------|-------|-------------|
| **ACP** | 3 | Application Configuration Packages |
| **Custom Attributes** | 2 | Custom fields/attributes |
| **Custom Events** | 3 | Custom event configurations |
| **Workflows/BPA** | 10 | Workflow and automation rules |
| **Migration** | 4 | Data migration jobs |
| **Reports** | 2 | Quick Reports |
| **Lobby** | 5 | Dashboards and widgets |
| **Projections** | 5 | API/OData configurations |
| **Performance** | 3 | SQL and efficiency |
| **Security** | 1 | Security standards |
| **Configuration** | 15 | Best practices |
| **Total** | **75+** | **All rules** |

### By Severity:
```
⚠️  Critical: 12 rules  - Must fix before production
🔴 High: 18 rules       - Should fix before deployment
🟡 Medium: 22 rules     - Should address soon
🔵 Low: 8 rules         - Nice to have
ℹ️  Info: 15 rules      - Educational guidance
```

---

## 🔄 How Rules Are Applied (Detailed)

### Step 1: Configuration Type Detection
**File:** `config_type_detector.py`

```python
def detect_configuration_type(xml_tree, content):
    # Check root element
    root_tag = xml_tree.tag
    
    if root_tag == 'APPLICATION_CONFIGURATION':
        return 'APPLICATION_CONFIGURATION'
    
    elif root_tag == 'CUSTOM_OBJECT':
        # Look inside for TYPE
        type_elem = xml_tree.find('.//TYPE')
        if type_elem.text == 'WORKFLOW':
            return 'BUSINESS_PROCESS_AUTOMATION'
        elif type_elem.text == 'CUSTOM_FIELD':
            return 'CUSTOM_FIELD'
    
    # ... and so on
```

### Step 2: Rule Mapping Lookup
**File:** `rule_mappings.yaml`

```yaml
BUSINESS_PROCESS_AUTOMATION:
  applicable_rules:
    - IFS-WF-001
    - IFS-WF-002
    - IFS-BPA-001
    # ... more rules
```

### Step 3: Dynamic Rule Checking
**File:** `dynamic_rule_checker.py`

```python
def check_rules_by_type(xml_tree, applicable_rule_ids):
    for rule_id in applicable_rule_ids:
        if rule_id == "IFS-WF-001":
            check_process_key_prefix(xml_tree)
        elif rule_id == "IFS-BPA-001":
            check_selective_attributes(xml_tree)
        # ... and so on
```

### Step 4: Result Aggregation
**File:** `ifs_xml_analyzer.py`

```python
# Combine all issues
issues = universal_checks + type_specific_checks

# Generate summary
summary = {
    'total_issues': len(issues),
    'high_severity': count_by_severity('high'),
    'rules_checked': rules_checked_list
}
```

---

## 🔧 Maintaining the Knowledge Base

### Adding a New Rule

**1. Edit the YAML file:**

```yaml
# knowledge_base/rules/ifs_config_rules.yaml

- id: IFS-NEW-001
  code: NEW-001
  category: new_category
  name: "My New Rule"
  severity: medium
  description: |
    What the rule checks...
  rationale: |
    Why this rule exists...
  recommendation: |
    How to fix...
  tags: [tag1, tag2]
```

**2. Map it to configuration types:**

```yaml
# knowledge_base/rules/rule_mappings.yaml

BUSINESS_PROCESS_AUTOMATION:
  applicable_rules:
    - IFS-WF-001
    - IFS-NEW-001  # Add here
```

**3. Implement the check:**

```python
# dynamic_rule_checker.py

elif rule_id == "IFS-NEW-001":
    # Implement your check logic
    element = xml_tree.find('.//MY_ELEMENT')
    if element is None:
        issues.append({
            "type": "Missing Element",
            "severity": "medium",
            "description": "MY_ELEMENT is missing"
        })
```

**4. Reindex and regenerate:**

```python
kb = KnowledgeBaseManager()
kb.reindex_vector_db()         # Update AI search
kb.generate_markdown_docs()     # Update docs
```

---

## 🎯 Real-World Usage Example

### Scenario: Analyzing a Workflow XML

```python
# 1. Upload Workflow XML
file = "CustomerOrderApproval_Workflow.xml"

# 2. Type Detection
config_type = detect_configuration_type(xml_tree, content)
# Result: "BUSINESS_PROCESS_AUTOMATION"

# 3. Find Applicable Rules
applicable_rules = get_applicable_rules(config_type)
# Returns: [IFS-WF-001, IFS-WF-002, IFS-BPA-001, ...]

# 4. Load Rule Details from KB
for rule_id in applicable_rules:
    rule = kb.find_rule(rule_id)
    # rule = {
    #   'id': 'IFS-WF-001',
    #   'name': 'Workflow Process Key...',
    #   'description': '...',
    #   'recommendation': '...'
    # }

# 5. Check Each Rule
check_rules_by_type(xml_tree, applicable_rules)
# Validates: Process key, camelCase, API usage, loops, etc.

# 6. Generate Report
report = {
    'filename': file,
    'config_type': 'Business Process Automation',
    'rules_checked': 15,
    'rules_passed': 12,
    'rules_failed': 3,
    'issues': [
        {
            'rule_id': 'IFS-WF-001',
            'severity': 'high',
            'description': 'Process key missing bpa prefix',
            'recommendation': 'Rename to bpaCustomerOrderApproval'
        }
    ]
}
```

---

## 📚 Integration with Your Analyzer

The Knowledge Base integrates at **3 key points**:

### 1. **Rule Selection** (Before Validation)
```python
# config_type_detector.py
config_type, sub_types = detect_configuration_type(xml)
applicable_rules = get_applicable_rules(config_type)
```

### 2. **Validation** (During Analysis)
```python
# dynamic_rule_checker.py
issues, rules_checked = check_rules_by_type(
    xml_tree, 
    applicable_rules
)
```

### 3. **Enrichment** (After Validation)
```python
# ifs_xml_analyzer.py
for issue in issues:
    rule_details = kb.find_rule(issue['rule_id'])
    issue.update({
        'rationale': rule_details['rationale'],
        'recommendation': rule_details['recommendation']
    })
```

---

## 🔍 Search Examples

### Example 1: Find Naming Convention Rules

```python
results = kb.ask("What are the naming conventions?")

# Returns:
[
    {
        'id': 'IFS-ATTR-001',
        'name': 'Custom Field Naming - C_ Prefix',
        'relevance': 0.89
    },
    {
        'id': 'IFS-EVT-001',
        'name': 'Custom Event Naming - C_ Prefix',
        'relevance': 0.85
    },
    {
        'id': 'IFS-WF-001',
        'name': 'Workflow Process Key - bpa Prefix',
        'relevance': 0.78
    }
]
```

### Example 2: Find Alternatives

```python
results = kb.find_alternatives("Execute Online SQL")

# Returns:
{
    'deprecated': 'Execute Online SQL',
    'reason': 'Not scalable, performance issues',
    'alternatives': [
        {
            'name': 'BPA Workflows',
            'description': 'Use IFS Cloud BPA for automation',
            'use_cases': ['Data updates', 'Business logic']
        },
        {
            'name': 'Custom Events',
            'description': 'Event-driven updates',
            'use_cases': ['Triggered updates', 'Validations']
        }
    ]
}
```

### Example 3: Get Critical Rules

```python
critical = kb.get_must_fix_rules()

# Returns:
[
    {
        'id': 'IFS-ACP-003',
        'name': 'Pre-Production ACP Validation',
        'severity': 'critical'
    },
    {
        'id': 'IFS-VAL-001',
        'name': 'Execute Online SQL Deprecated',
        'severity': 'critical'
    },
    # ... more critical rules
]
```

---

## 🎓 Summary

### What the Knowledge Base Does:

✅ **Stores** all IFS configuration rules and standards  
✅ **Organizes** rules by category, severity, and type  
✅ **Maps** rules to configuration types intelligently  
✅ **Searches** semantically using AI (or keywords as fallback)  
✅ **Provides** recommendations and alternatives  
✅ **Generates** documentation automatically  
✅ **Enriches** analyzer results with context  

### Why It's Powerful:

🚀 **Intelligent:** Only checks relevant rules  
🚀 **Scalable:** Easy to add new rules  
🚀 **Searchable:** Natural language queries  
🚀 **Maintainable:** Single source of truth (YAML)  
🚀 **Documented:** Auto-generates markdown docs  
🚀 **Flexible:** Works with or without AI search  

### Key Files to Remember:

```
📁 knowledge_base/
  📄 rules/ifs_config_rules.yaml       ← All rules (Source of Truth)
  📄 rules/rule_mappings.yaml        ← Config type → Rules mapping
  📄 knowledge_manager.py             ← Core engine
  📄 kb_query.py                      ← Query interface
```

---

**The Knowledge Base is the foundation that makes your analyzer intelligent, accurate, and maintainable!** 🎯

