# Validation Rules

**Rules in this category:** 2

---

## IFS-VAL-002: Custom Utility Package Dependencies

**Severity:** Critical

**Description:** Custom Utility Packages must not depend on Configuration objects including 
Custom Attributes, Custom Enumerations, Custom Entities, or Custom Events.


**Recommendation:** Remove dependencies on Configuration objects from Utility Packages. 
Use Workflows for data manipulation or Extend on the Outside/Inside for proper customizations.


**Tags:** utility_packages, layering, critical, customization

**Related Rules:** IFS-ST-002, IFS-VAL-003, IFS-BP-002

---

## IFS-VAL-003: Custom View Dependencies

**Severity:** Critical

**Description:** Custom Views must not include or depend on Custom Attributes or Custom Entities.


**Recommendation:** Use Query Designer instead of Custom Views that depend on Custom Attributes 
or Custom Entities. Query Designer exists in the Configuration layer.


**Tags:** views, layering, critical, query_designer

**Related Rules:** IFS-ST-002, IFS-VAL-002, IFS-BP-002

---
