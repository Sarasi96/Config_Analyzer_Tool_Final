# Best Practices

**Rules in this category:** 4

---

## IFS-BP-001: Use Workflows for Advanced Requirements

**Severity:** Info

**Description:** Use BPA Workflows to solve advanced requirements instead of Execute Online SQL.


**Recommendation:** Consider using Workflows for data enrichment, validation, and user interaction.


**Tags:** workflows, best_practice, automation

**Related Rules:** IFS-VAL-001, IFS-BP-004

---

## IFS-BP-002: Use Query Designer for Data Sources

**Severity:** Info

**Description:** Use IFS Cloud Query Designer for development of new data sources instead 
of Custom Utility Packages or Views.


**Recommendation:** Use Query Designer for Page Configurations, Lobbies, and Integrations.


**Tags:** query_designer, best_practice, data_sources

**Related Rules:** IFS-VAL-002, IFS-VAL-003

---

## IFS-BP-003: ACP Organization Strategy

**Severity:** Info

**Description:** Organize ACPs per block of functionality during development, consider 
consolidating when stable.


**Recommendation:** Create an ACP per block of functionality during development (e.g., custom 
fields and events linked together). Consider consolidating into fewer, larger 
ACPs once stable, though this requires coordination.


**Tags:** acp, organization, project_management

**Related Rules:** IFS-NM-001, IFS-ST-001

---

## IFS-BP-004: Phase Out Legacy Patterns

**Severity:** Medium

**Description:** Phase out Execute Online SQL and Custom Utility Packages dependent on 
configurations during or after upgrade to IFS Cloud.


**Recommendation:** For upgrading customers: analyze and replace Execute Online SQL and dependent 
Custom Utility Packages with Workflows, Extend on the Outside, or Extend on the Inside.


**Tags:** migration, legacy, upgrade, modernization

**Related Rules:** IFS-VAL-001, IFS-VAL-002, IFS-BP-001

---
