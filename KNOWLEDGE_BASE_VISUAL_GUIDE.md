# 🎨 Knowledge Base Visual Guide

## 📊 Complete System Diagram

```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃                   USER UPLOADS XML FILE                         ┃
┃                 (e.g., Workflow_OrderApproval.xml)              ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                              │
                              ▼
┌──────────────────────────────────────────────────────────────────┐
│ STEP 1: TYPE DETECTION (config_type_detector.py)                │
│                                                                  │
│  Analyzes XML:                                                   │
│    • Root element: <CUSTOM_OBJECT>                              │
│    • TYPE element: <TYPE>WORKFLOW</TYPE>                        │
│                                                                  │
│  Determines:                                                     │
│    ✓ Primary Type: CUSTOM_OBJECT                                │
│    ✓ Sub-Type: BUSINESS_PROCESS_AUTOMATION                      │
│    ✓ Description: "Business Process Automation (BPA)"           │
└──────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌──────────────────────────────────────────────────────────────────┐
│ STEP 2: RULE MAPPING (rule_mappings.yaml)                       │
│                                                                  │
│  Looks up applicable rules for:                                  │
│    Config Type: BUSINESS_PROCESS_AUTOMATION                      │
│                                                                  │
│  Returns applicable rules:                                       │
│    ✓ IFS-WF-001  (Workflow Process Key - bpa Prefix)           │
│    ✓ IFS-WF-002  (Process Key CamelCase)                       │
│    ✓ IFS-BPA-001 (API Read Task - Selective Attributes)        │
│    ✓ IFS-BPA-002 (API Read Task - Filtering)                   │
│    ✓ IFS-BPA-003 (Loop Complexity)                             │
│    ... and 10 more rules                                        │
└──────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌──────────────────────────────────────────────────────────────────┐
│ STEP 3: LOAD RULE DETAILS (ifs_config_rules.yaml + ChromaDB)     │
│                                                                  │
│  For each applicable rule, load from Knowledge Base:            │
│                                                                  │
│  ┌────────────────────────────────────────────────────────┐    │
│  │ Rule: IFS-WF-001                                       │    │
│  │ Name: Workflow Process Key - bpa Prefix Standard      │    │
│  │ Severity: HIGH                                         │    │
│  │ Description: Process keys must start with 'bpa'...    │    │
│  │ Rationale: Ensures naming consistency...               │    │
│  │ Recommendation: Rename to bpaXxxYyy format...         │    │
│  └────────────────────────────────────────────────────────┘    │
│                                                                  │
│  Source: knowledge_base/rules/ifs_config_rules.yaml              │
└──────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌──────────────────────────────────────────────────────────────────┐
│ STEP 4: DYNAMIC VALIDATION (dynamic_rule_checker.py)            │
│                                                                  │
│  Checks each applicable rule:                                    │
│                                                                  │
│  ┌─ IFS-WF-001: Check Process Key Prefix ─────────────┐        │
│  │   XML: <PROCESS_KEY>OrderApproval</PROCESS_KEY>    │        │
│  │   Expected: Starts with 'bpa'                      │        │
│  │   Result: ❌ FAILED - Missing 'bpa' prefix         │        │
│  └─────────────────────────────────────────────────────┘        │
│                                                                  │
│  ┌─ IFS-WF-002: Check CamelCase Convention ───────────┐        │
│  │   Process Key: OrderApproval                       │        │
│  │   Expected: camelCase (starts lowercase)           │        │
│  │   Result: ❌ FAILED - Starts with uppercase 'O'    │        │
│  └─────────────────────────────────────────────────────┘        │
│                                                                  │
│  ┌─ IFS-BPA-001: Check API Read $select ──────────────┐        │
│  │   Found: <ifsBpaProjectionAction>READ</...>        │        │
│  │   Has $select parameter: Yes                       │        │
│  │   Result: ✅ PASSED                                 │        │
│  └─────────────────────────────────────────────────────┘        │
└──────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌──────────────────────────────────────────────────────────────────┐
│ STEP 5: AGGREGATE RESULTS (ifs_xml_analyzer.py)                 │
│                                                                  │
│  Summary:                                                        │
│    • Total Rules Checked: 15                                    │
│    • Rules Passed: 12 ✅                                        │
│    • Rules Failed: 3 ❌                                         │
│    • Issues Found: 3                                            │
│                                                                  │
│  Issues:                                                         │
│    1. [HIGH] Process key missing 'bpa' prefix                   │
│    2. [HIGH] Process key not in camelCase                       │
│    3. [MEDIUM] Missing $filter in API Read task                 │
└──────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌──────────────────────────────────────────────────────────────────┐
│ STEP 6: DISPLAY REPORT (React Report Component)                 │
│                                                                  │
│  ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓      │
│  ┃ 📊 Overall Analysis Summary                          ┃      │
│  ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫      │
│  ┃ Files: 1  │  Total Issues: 3  │  Compliance: 80%   ┃      │
│  ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛      │
│                                                                  │
│  ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓      │
│  ┃ 📁 Workflow_OrderApproval.xml                       ┃      │
│  ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫      │
│  ┃ Type: Business Process Automation (BPA)             ┃      │
│  ┃                                                      ┃      │
│  ┃ Issues:                                              ┃      │
│  ┃  🔴 [HIGH] Process key missing 'bpa' prefix         ┃      │
│  ┃     💡 Rename to: bpaOrderApproval                  ┃      │
│  ┃                                                      ┃      │
│  ┃  🔴 [HIGH] Process key not in camelCase             ┃      │
│  ┃     💡 Use: bpaOrderApproval (lowercase 'b')        ┃      │
│  ┃                                                      ┃      │
│  ┃  🟡 [MEDIUM] API Read task missing $filter          ┃      │
│  ┃     💡 Add $filter parameter to limit data          ┃      │
│  ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛      │
└──────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Knowledge Base Data Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                    KNOWLEDGE BASE SOURCES                        │
└─────────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┼───────────────┐
              │               │               │
              ▼               ▼               ▼
   ┌───────────────┐  ┌───────────────┐  ┌───────────────┐
   │ YAML Rules    │  │ Rule Mappings │  │ Embeddings DB │
   │ (75+ rules)   │  │ (Type→Rules)  │  │ (AI Search)   │
   └───────────────┘  └───────────────┘  └───────────────┘
              │               │               │
              └───────────────┼───────────────┘
                              ▼
                    ┌──────────────────┐
                    │ Knowledge Manager│
                    │  (Central Brain) │
                    └──────────────────┘
                              │
              ┌───────────────┼───────────────┐
              │               │               │
              ▼               ▼               ▼
     ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
     │ Type Detector│ │ Rule Checker │ │ KB Query API │
     │ (What is it?)│ │ (Validate)   │ │ (Search)     │
     └──────────────┘ └──────────────┘ └──────────────┘
              │               │               │
              └───────────────┼───────────────┘
                              ▼
                    ┌──────────────────┐
                    │  Analyzer Engine │
                    │ (Main Validator) │
                    └──────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │  Report Generator│
                    │  (Display)       │
                    └──────────────────┘
```

---

## 📚 Rule Storage Structure

```
YAML File: ifs_config_rules.yaml
├── Version: 2.1
├── Last Updated: 2025-12-01
└── Rules (75+ total)
    │
    ├── 01. ACP Rules (IFS-ACP-001 to 003)
    │   ├── IFS-ACP-001: ACP Naming Convention
    │   ├── IFS-ACP-002: Initial ACP Versioning
    │   └── IFS-ACP-003: Pre-Production Validation
    │
    ├── 02. Custom Attributes (IFS-ATTR-001 to 002)
    │   ├── IFS-ATTR-001: C_ Prefix Standard
    │   └── IFS-ATTR-002: Documentation Standards
    │
    ├── 03. Custom Events (IFS-EVT-001 to 003)
    │   ├── IFS-EVT-001: C_ Prefix Standard
    │   ├── IFS-EVT-002: Event ID Naming
    │   └── IFS-EVT-003: Description Requirements
    │
    ├── 04. Workflows (IFS-WF-001 to 004)
    │   ├── IFS-WF-001: bpa Prefix Standard
    │   ├── IFS-WF-002: CamelCase Convention
    │   ├── IFS-WF-003: Descriptive Process Keys
    │   └── IFS-WF-004: Process Key = Deployment Name
    │
    ├── 05. BPA Validation (IFS-BPA-001 to 006)
    │   ├── IFS-BPA-001: Selective Attributes ($select)
    │   ├── IFS-BPA-002: Appropriate Filtering ($filter)
    │   ├── IFS-BPA-003: Loop Complexity Control
    │   ├── IFS-BPA-004: Workflow Complexity Assessment
    │   ├── IFS-BPA-005: Cascading Workflow Impact
    │   └── IFS-BPA-006: JavaScript Code Quality
    │
    ├── 06. Migration (IFS-MIG-001 to 004)
    ├── 07. Reports (IFS-REP-001 to 002)
    ├── 08. Lobby (IFS-LOB-001 to 005)
    ├── 09. Performance (IFS-PERF-001 to 003)
    ├── 10. Security (IFS-SEC-001)
    └── 11. Configuration Best Practices (IFS-CFG-001 to 015)
```

---

## 🎯 Configuration Type → Rules Mapping

```
┌────────────────────────────────────────────────────────────────┐
│ CONFIGURATION TYPE: BUSINESS_PROCESS_AUTOMATION (Workflow)     │
└────────────────────────────────────────────────────────────────┘
                              │
                   Applicable Rules:
                              │
              ┌───────────────┼───────────────┐
              │               │               │
              ▼               ▼               ▼
   ┌────────────────┐ ┌────────────────┐ ┌────────────────┐
   │ Workflow Rules │ │ BPA Validation │ │ Performance    │
   │  (4 rules)     │ │  (6 rules)     │ │  (1 rule)      │
   ├────────────────┤ ├────────────────┤ ├────────────────┤
   │ IFS-WF-001     │ │ IFS-BPA-001    │ │ IFS-PERF-001   │
   │ IFS-WF-002     │ │ IFS-BPA-002    │ └────────────────┘
   │ IFS-WF-003     │ │ IFS-BPA-003    │
   │ IFS-WF-004     │ │ IFS-BPA-004    │         │
   └────────────────┘ │ IFS-BPA-005    │         │
              │       │ IFS-BPA-006    │         │
              │       └────────────────┘         │
              │                │                 │
              └────────────────┼─────────────────┘
                              │
                              ▼
              ┌───────────────────────────────┐
              │ Also Apply General Rules:     │
              │  • IFS-CFG-007 (Impact)      │
              │  • IFS-CFG-008 (Docs)        │
              │  • IFS-CFG-010 (Anti-pattern)│
              │  • IFS-CFG-012 (Testing)     │
              │  • IFS-SEC-001 (Security)    │
              │  • XML-* (All XML checks)    │
              └───────────────────────────────┘
                              │
                              ▼
                  Total: ~15 applicable rules
```

---

## 🔍 Search Methods Comparison

```
┌─────────────────────────────────────────────────────────────────┐
│                      SEARCH METHODS                              │
└─────────────────────────────────────────────────────────────────┘

Method 1: EXACT LOOKUP (Fastest - <1ms)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Input:  kb.get_rule("IFS-WF-001")
Process: Dictionary lookup → rules_by_id["IFS-WF-001"]
Output: Single rule object
Use: When you know exact rule ID


Method 2: CATEGORY FILTER (Fast - <5ms)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Input:  kb.get_rules_by_category("workflows")
Process: Indexed lookup → rules_by_category["workflows"]
Output: List of rules in category
Use: Browse by category


Method 3: SEMANTIC SEARCH (Smart - 50-200ms)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Input:  kb.search("What's wrong with Execute Online SQL?")
Process: 
  1. Convert question to vector [0.23, -0.45, ...]
  2. Search ChromaDB for similar vectors
  3. Rank by cosine similarity
  4. Return top N matches
Output: Ranked list of relevant rules
Use: Natural language questions


Method 4: KEYWORD SEARCH (Fallback - 5-10ms)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Input:  "Execute Online SQL"
Process:
  1. Extract keywords: ["execute", "online", "sql"]
  2. Count matches in each rule's text
  3. Sort by match count
Output: Rules sorted by keyword frequency
Use: When ChromaDB unavailable
```

---

## 🏗️ Component Responsibilities

```
┌────────────────────────────────────────────────────────────────┐
│ Component: knowledge_manager.py (Core Engine)                  │
├────────────────────────────────────────────────────────────────┤
│ Responsibilities:                                              │
│  ✓ Load YAML rules                                            │
│  ✓ Initialize ChromaDB (vector database)                      │
│  ✓ Index rules by ID, category, severity                      │
│  ✓ Provide search methods                                     │
│  ✓ Generate markdown documentation                            │
│  ✓ Manage vector embeddings                                   │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│ Component: kb_query.py (Query Interface)                       │
├────────────────────────────────────────────────────────────────┤
│ Responsibilities:                                              │
│  ✓ Provide high-level query methods                           │
│  ✓ Ask natural language questions                             │
│  ✓ Find rules for issues                                      │
│  ✓ Get rules by severity/priority                             │
│  ✓ Enrich issues with KB data                                 │
│  ✓ Find alternatives for deprecated features                  │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│ Component: config_type_detector.py (Type Detection)            │
├────────────────────────────────────────────────────────────────┤
│ Responsibilities:                                              │
│  ✓ Analyze XML structure                                      │
│  ✓ Detect configuration type                                  │
│  ✓ Extract sub-types                                          │
│  ✓ Lookup applicable rules from mappings                      │
│  ✓ Generate configuration description                         │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│ Component: dynamic_rule_checker.py (Validation)                │
├────────────────────────────────────────────────────────────────┤
│ Responsibilities:                                              │
│  ✓ Load rule definitions from KB                              │
│  ✓ Iterate through applicable rules                           │
│  ✓ Execute validation checks                                  │
│  ✓ Collect issues                                             │
│  ✓ Track rule status (passed/failed/not_applicable)           │
│  ✓ Return issues and rules_checked                            │
└────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────┐
│ Component: ifs_xml_analyzer.py (Main Analyzer)                 │
├────────────────────────────────────────────────────────────────┤
│ Responsibilities:                                              │
│  ✓ Orchestrate analysis workflow                              │
│  ✓ Parse XML files                                            │
│  ✓ Call type detection                                        │
│  ✓ Call dynamic rule checker                                  │
│  ✓ Aggregate results                                          │
│  ✓ Generate summary statistics                                │
│  ✓ Return complete analysis                                   │
└────────────────────────────────────────────────────────────────┘
```

---

## 📖 Rule Detail Structure

```
┌────────────────────────────────────────────────────────────────┐
│ RULE: IFS-WF-001                                               │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│ ID: IFS-WF-001                                                │
│ Code: WF-001                                                  │
│ Name: Workflow Process Key - bpa Prefix Standard             │
│                                                                │
│ ┌──────────────────────────────────────────────────────────┐  │
│ │ CLASSIFICATION                                           │  │
│ ├──────────────────────────────────────────────────────────┤  │
│ │ Category: workflows                                      │  │
│ │ Severity: HIGH                                           │  │
│ │ Tags: [workflow, naming, bpa, standard]                 │  │
│ └──────────────────────────────────────────────────────────┘  │
│                                                                │
│ ┌──────────────────────────────────────────────────────────┐  │
│ │ WHAT (Description)                                       │  │
│ ├──────────────────────────────────────────────────────────┤  │
│ │ All BPA/Workflow process keys in IFS Cloud must start  │  │
│ │ with the 'bpa' prefix followed by descriptive camelCase│  │
│ │ names (e.g., bpaCustomerOrderApproval). This is the    │  │
│ │ standardized naming convention for all workflows.       │  │
│ └──────────────────────────────────────────────────────────┘  │
│                                                                │
│ ┌──────────────────────────────────────────────────────────┐  │
│ │ WHY (Rationale)                                          │  │
│ ├──────────────────────────────────────────────────────────┤  │
│ │ The 'bpa' prefix clearly identifies workflows as        │  │
│ │ Business Process Automation, distinguishes them from    │  │
│ │ other configuration types, ensures consistency, and     │  │
│ │ prevents naming conflicts with IFS standard processes.  │  │
│ └──────────────────────────────────────────────────────────┘  │
│                                                                │
│ ┌──────────────────────────────────────────────────────────┐  │
│ │ HOW TO FIX (Recommendation)                              │  │
│ ├──────────────────────────────────────────────────────────┤  │
│ │ Rename the process key to start with 'bpa' followed by │  │
│ │ a descriptive name in camelCase format.                 │  │
│ │                                                          │  │
│ │ Examples:                                                │  │
│ │  • CustomerOrderApproval → bpaCustomerOrderApproval    │  │
│ │  • InvoiceApproval → bpaInvoiceApproval                │  │
│ │  • PurchaseRequisition → bpaPurchaseRequisition        │  │
│ └──────────────────────────────────────────────────────────┘  │
│                                                                │
│ ┌──────────────────────────────────────────────────────────┐  │
│ │ RELATED                                                  │  │
│ ├──────────────────────────────────────────────────────────┤  │
│ │ Related Rules:                                           │  │
│ │  • IFS-WF-002 (CamelCase Convention)                    │  │
│ │  • IFS-WF-003 (Descriptive Process Key Names)           │  │
│ │  • IFS-WF-004 (Process Key = Deployment Name)           │  │
│ └──────────────────────────────────────────────────────────┘  │
│                                                                │
│ Created: 2025-11-28                                           │
└────────────────────────────────────────────────────────────────┘
```

---

## 🎓 Quick Reference Card

```
╔══════════════════════════════════════════════════════════════╗
║             KNOWLEDGE BASE QUICK REFERENCE                   ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║ 📁 Files:                                                    ║
║   • ifs_config_rules.yaml       → All rules (75+)            ║
║   • rule_mappings.yaml        → Config type → Rules        ║
║   • knowledge_manager.py      → Core engine                ║
║   • kb_query.py               → Query interface            ║
║                                                              ║
║ 🔍 Common Queries:                                          ║
║   • kb.find_rule("IFS-WF-001")          → Get specific rule║
║   • kb.ask("naming conventions")         → Semantic search ║
║   • kb.get_must_fix_rules()              → Critical rules  ║
║   • kb.get_workflow_rules()              → By category     ║
║                                                              ║
║ 📊 Statistics:                                              ║
║   • Total Rules: 75+                                        ║
║   • Categories: 11                                          ║
║   • Critical Rules: 12                                      ║
║   • High Severity: 18                                       ║
║                                                              ║
║ ⚡ Performance:                                              ║
║   • Exact lookup: < 1ms                                     ║
║   • Category filter: < 5ms                                  ║
║   • Semantic search: 50-200ms                               ║
║                                                              ║
║ 🎯 Main Use Cases:                                          ║
║   1. Detect configuration type                              ║
║   2. Find applicable rules                                  ║
║   3. Validate XML against rules                             ║
║   4. Enrich issues with recommendations                     ║
║   5. Search for standards/best practices                    ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
```

---

**Visual guides to help you understand the Knowledge Base system!** 🎨✨

