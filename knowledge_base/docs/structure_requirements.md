# Structure Requirements

**Rules in this category:** 2

---

## IFS-ST-001: Configuration Items in ACP

**Severity:** Medium

**Description:** All configuration items should be placed into an Application Configuration 
Package (ACP) for proper organization.


**Recommendation:** Put all configuration items into an ACP. This provides organization and 
helps track all customizations.


**Tags:** acp, organization, structure

**Related Rules:** IFS-NM-001, IFS-BP-003, IFS-SEC-001

---

## IFS-ST-002: Layering Separation

**Severity:** Critical

**Description:** Clear separation between Customization layer and Configuration layer must 
be maintained. Customizations must not depend on Configuration objects.


**Recommendation:** Do not build Customizations on top of Configurations. Customizations must 
not use Custom Attributes, Custom Enumerations, Custom Entities, or Custom Events.
Note: Building Configurations on top of Customizations is acceptable.


**Tags:** layering, architecture, critical

**Related Rules:** IFS-VAL-002, IFS-VAL-003

---
