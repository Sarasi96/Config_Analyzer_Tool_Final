"""
Knowledge Base Manager - Rule Engine System
Manages IFS Configuration Standards using YAML-based rules

This module provides:
1. Rule Engine: Load and query structured rules from YAML
2. Keyword Search: Text-based rule matching
3. Markdown: Human-readable documentation
"""

import os
import yaml
import json
from typing import List, Dict, Any, Optional
from pathlib import Path
import hashlib


class KnowledgeBaseManager:
    """
    Manages the knowledge base system for IFS Configuration Standards.
    
    Features:
    - Load structured rules from YAML files (Rule Engine)
    - Keyword search for rule matching
    - Query by rule ID, category, severity, tags
    - Natural language search (keyword-based)
    - Markdown documentation generation
    """
    
    def __init__(self, 
                 rules_dir: str = "knowledge_base/rules",
                 docs_dir: str = "knowledge_base/docs"):
        """
        Initialize the Knowledge Base Manager.
        
        Args:
            rules_dir: Directory containing YAML rule files
            docs_dir: Directory for markdown documentation
        """
        self.rules_dir = Path(rules_dir)
        self.docs_dir = Path(docs_dir)
        
        # Ensure directories exist
        self.rules_dir.mkdir(parents=True, exist_ok=True)
        self.docs_dir.mkdir(parents=True, exist_ok=True)
        
        # Storage for loaded rules
        self.rules: List[Dict[str, Any]] = []
        self.rules_by_id: Dict[str, Dict[str, Any]] = {}
        self.rules_by_category: Dict[str, List[Dict[str, Any]]] = {}
        self.severity_levels: Dict[str, Any] = {}
        self.metadata: Dict[str, Any] = {}
        
        # Initialize
        self._load_rules()
    
    def _load_rules(self):
        """Load all YAML rule files from the rules directory."""
        yaml_files = list(self.rules_dir.glob("*.yaml")) + list(self.rules_dir.glob("*.yml"))
        
        if not yaml_files:
            print(f"WARNING: No YAML files found in {self.rules_dir}")
            return
        
        for yaml_file in yaml_files:
            try:
                with open(yaml_file, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                    
                    if not data:
                        continue
                    
                    # Load rules
                    if 'rules' in data:
                        for rule in data['rules']:
                            self.rules.append(rule)
                            self.rules_by_id[rule['id']] = rule
                            
                            # Index by category
                            category = rule.get('category', 'uncategorized')
                            if category not in self.rules_by_category:
                                self.rules_by_category[category] = []
                            self.rules_by_category[category].append(rule)
                    
                    # Load severity levels
                    if 'severity_levels' in data:
                        self.severity_levels = data['severity_levels']
                    
                    # Load metadata
                    if 'metadata' in data:
                        self.metadata = data['metadata']
                    
                    print(f"[OK] Loaded {len(data.get('rules', []))} rules from {yaml_file.name}")
                    
            except Exception as e:
                print(f"ERROR loading {yaml_file}: {e}")
        
        print(f"\n[INFO] Total rules loaded: {len(self.rules)}")
        print(f"[INFO] Categories: {len(self.rules_by_category)}")
    
    def _rule_to_text(self, rule: Dict[str, Any]) -> str:
        """Convert rule to searchable text with enhanced context."""
        parts = [
            f"Rule {rule['id']}: {rule.get('name', '')}",
            f"Category: {rule.get('category', '')}",
            f"Severity: {rule.get('severity', '')}",
            f"Description: {rule.get('description', '')}",
            f"Recommendation: {rule.get('recommendation', '')}",
            f"Rationale: {rule.get('rationale', '')}",
        ]
        
        # Add applicability context
        if 'applies_to' in rule:
            applies = rule['applies_to']
            if 'xml_types' in applies and applies['xml_types']:
                parts.append(f"Applies to XML types: {', '.join(applies['xml_types'])}")
            if 'configurations' in applies and applies['configurations']:
                parts.append(f"Applies to configurations: {', '.join(applies['configurations'])}")
            if 'elements' in applies and applies['elements']:
                parts.append(f"Applies to elements: {', '.join(applies['elements'])}")
        
        if 'does_not_apply_to' in rule:
            does_not = rule['does_not_apply_to']
            if 'xml_types' in does_not and does_not['xml_types']:
                parts.append(f"Does not apply to: {', '.join(does_not['xml_types'])}")
        
        # Add impact analysis
        if 'impact' in rule:
            impact = rule['impact']
            impact_desc = []
            if impact.get('performance'):
                impact_desc.append(f"Performance: {impact['performance']}")
            if impact.get('user_experience'):
                impact_desc.append(f"User Experience: {impact['user_experience']}")
            if impact.get('data_integrity'):
                impact_desc.append(f"Data Integrity: {impact['data_integrity']}")
            if impact_desc:
                parts.append(f"Impact - {', '.join(impact_desc)}")
        
        # Add semantic tags
        if 'semantic_tags' in rule and rule['semantic_tags']:
            parts.append(f"Semantic tags: {', '.join(rule['semantic_tags'])}")
        
        # Add tags
        if 'tags' in rule and rule['tags']:
            parts.append(f"Tags: {', '.join(rule['tags'])}")
        
        # Add related rules
        if 'related_rules' in rule and rule['related_rules']:
            parts.append(f"Related: {', '.join(rule['related_rules'])}")
        
        return "\n".join(parts)
    
    # ============================================================
    # QUERY METHODS - Rule Engine
    # ============================================================
    
    def get_rule(self, rule_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific rule by ID."""
        return self.rules_by_id.get(rule_id)
    
    def get_rules_by_category(self, category: str) -> List[Dict[str, Any]]:
        """Get all rules in a category."""
        return self.rules_by_category.get(category, [])
    
    def get_rules_by_severity(self, severity: str) -> List[Dict[str, Any]]:
        """Get all rules with specified severity."""
        return [rule for rule in self.rules if rule.get('severity') == severity]
    
    def get_rules_by_tag(self, tag: str) -> List[Dict[str, Any]]:
        """Get all rules with specified tag."""
        return [rule for rule in self.rules 
                if tag in rule.get('tags', [])]
    
    def get_critical_rules(self) -> List[Dict[str, Any]]:
        """Get all critical/high severity rules."""
        return [rule for rule in self.rules 
                if rule.get('severity') in ['critical', 'high']]
    
    def get_all_categories(self) -> List[str]:
        """Get list of all categories."""
        return list(self.rules_by_category.keys())
    
    def get_all_rules(self) -> List[Dict[str, Any]]:
        """Get all rules."""
        return self.rules
    
    # ============================================================
    # KEYWORD SEARCH
    # ============================================================
    
    def search(self, query: str, n_results: int = 5, 
               filter_category: Optional[str] = None,
               filter_severity: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Keyword search using natural language query.
        
        Args:
            query: Natural language query
            n_results: Number of results to return
            filter_category: Optional category filter
            filter_severity: Optional severity filter
        
        Returns:
            List of matching rules with relevance scores
        """
        # Apply filters if specified
        rules_to_search = self.rules
        if filter_category:
            rules_to_search = [r for r in rules_to_search if r.get('category') == filter_category]
        if filter_severity:
            rules_to_search = [r for r in rules_to_search if r.get('severity') == filter_severity]
        
        # Perform keyword search on filtered rules
        query_lower = query.lower()
        matches = []
        
        for rule in rules_to_search:
            score = 0
            rule_text = self._rule_to_text(rule).lower()
            
            # Simple keyword matching
            for word in query_lower.split():
                if len(word) > 2:  # Skip very short words
                    score += rule_text.count(word)
            
            if score > 0:
                match = rule.copy()
                match['_relevance_score'] = score
                matches.append(match)
        
        # Sort by score
        matches.sort(key=lambda x: x['_relevance_score'], reverse=True)
        return matches[:n_results]
    
    def _keyword_search(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Keyword search for rule matching."""
        query_lower = query.lower()
        matches = []
        
        for rule in self.rules:
            score = 0
            rule_text = self._rule_to_text(rule).lower()
            
            # Simple keyword matching
            for word in query_lower.split():
                if len(word) > 2:  # Skip very short words
                    score += rule_text.count(word)
            
            if score > 0:
                match = rule.copy()
                match['_relevance_score'] = score
                matches.append(match)
        
        # Sort by score
        matches.sort(key=lambda x: x['_relevance_score'], reverse=True)
        return matches[:n_results]
    
    # ============================================================
    # MARKDOWN GENERATION
    # ============================================================
    
    def generate_markdown_docs(self):
        """Generate comprehensive markdown documentation."""
        # Generate main index
        self._generate_index()
        
        # Generate category pages
        for category in self.get_all_categories():
            self._generate_category_page(category)
        
        # Generate severity guide
        self._generate_severity_guide()
        
        # Generate quick reference
        self._generate_quick_reference()
        
        print(f"\n[OK] Generated markdown documentation in {self.docs_dir}")
    
    def _generate_index(self):
        """Generate main index page."""
        md = ["# IFS Configuration Standards - Knowledge Base\n"]
        md.append(f"**Total Rules:** {len(self.rules)}\n")
        md.append(f"**Version:** {self.metadata.get('version', 'N/A')}\n")
        md.append("---\n")
        
        md.append("## Categories\n")
        for category in sorted(self.get_all_categories()):
            rules_count = len(self.rules_by_category[category])
            category_name = category.replace('_', ' ').title()
            md.append(f"- [{category_name}]({category}.md) ({rules_count} rules)")
        
        md.append("\n## Severity Levels\n")
        for sev_name, sev_info in self.severity_levels.items():
            symbol = sev_info.get('symbol', '')
            desc = sev_info.get('description', '')
            md.append(f"- **{symbol} {sev_name.title()}**: {desc}")
        
        md.append("\n## Quick Links\n")
        md.append("- [Severity Guide](severity_guide.md)")
        md.append("- [Quick Reference](quick_reference.md)")
        md.append("- [Critical Rules](critical_rules.md)")
        
        with open(self.docs_dir / "index.md", 'w', encoding='utf-8') as f:
            f.write('\n'.join(md))
    
    def _generate_category_page(self, category: str):
        """Generate page for a specific category."""
        rules = self.rules_by_category[category]
        category_name = category.replace('_', ' ').title()
        
        md = [f"# {category_name}\n"]
        md.append(f"**Rules in this category:** {len(rules)}\n")
        md.append("---\n")
        
        for rule in sorted(rules, key=lambda r: r['id']):
            md.append(f"## {rule['id']}: {rule['name']}\n")
            md.append(f"**Severity:** {rule.get('severity', 'N/A').title()}\n")
            md.append(f"**Description:** {rule.get('description', '')}\n")
            md.append(f"**Recommendation:** {rule.get('recommendation', '')}\n")
            
            if 'tags' in rule:
                md.append(f"**Tags:** {', '.join(rule['tags'])}\n")
            
            if 'related_rules' in rule:
                md.append(f"**Related Rules:** {', '.join(rule['related_rules'])}\n")
            
            md.append("---\n")
        
        filename = f"{category}.md"
        with open(self.docs_dir / filename, 'w', encoding='utf-8') as f:
            f.write('\n'.join(md))
    
    def _generate_severity_guide(self):
        """Generate severity level guide."""
        md = ["# Severity Levels Guide\n"]
        
        for sev_name, sev_info in self.severity_levels.items():
            md.append(f"## {sev_info.get('symbol', '')} {sev_name.title()}\n")
            md.append(f"**Priority:** {sev_info.get('priority', 'N/A')}")
            md.append(f"**Action Required:** {sev_info.get('action', '')}")
            md.append(f"**Description:** {sev_info.get('description', '')}\n")
            
            # List rules with this severity
            rules = self.get_rules_by_severity(sev_name)
            if rules:
                md.append(f"**Rules ({len(rules)}):**")
                for rule in rules:
                    md.append(f"- {rule['id']}: {rule['name']}")
            md.append("")
        
        with open(self.docs_dir / "severity_guide.md", 'w', encoding='utf-8') as f:
            f.write('\n'.join(md))
    
    def _generate_quick_reference(self):
        """Generate quick reference table."""
        md = ["# Quick Reference\n"]
        md.append("| Rule ID | Name | Severity | Category |")
        md.append("|---------|------|----------|----------|")
        
        for rule in sorted(self.rules, key=lambda r: r['id']):
            rule_id = rule['id']
            name = rule.get('name', '')
            severity = rule.get('severity', '').title()
            category = rule.get('category', '').replace('_', ' ').title()
            md.append(f"| {rule_id} | {name} | {severity} | {category} |")
        
        with open(self.docs_dir / "quick_reference.md", 'w', encoding='utf-8') as f:
            f.write('\n'.join(md))
    
    # ============================================================
    # UTILITY METHODS
    # ============================================================
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get knowledge base statistics."""
        return {
            'total_rules': len(self.rules),
            'categories': len(self.rules_by_category),
            'category_breakdown': {cat: len(rules) for cat, rules in self.rules_by_category.items()},
            'severity_breakdown': {
                sev: len(self.get_rules_by_severity(sev)) 
                for sev in self.severity_levels.keys()
            }
        }
    
    def export_rules_json(self, output_file: str):
        """Export all rules to JSON file."""
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump({
                'rules': self.rules,
                'severity_levels': self.severity_levels,
                'metadata': self.metadata
            }, f, indent=2)
        print(f"[OK] Exported rules to {output_file}")


# ============================================================
# CLI / Testing Interface
# ============================================================

def main():
    """CLI interface for testing the knowledge base."""
    print("=" * 60)
    print("IFS Configuration Standards - Knowledge Base Manager")
    print("=" * 60)
    
    # Initialize
    kb = KnowledgeBaseManager()
    
    # Show statistics
    print("\n[STATS] Statistics:")
    stats = kb.get_statistics()
    for key, value in stats.items():
        if isinstance(value, dict):
            print(f"  {key}:")
            for k, v in value.items():
                print(f"    {k}: {v}")
        else:
            print(f"  {key}: {value}")
    
    # Generate docs
    print("\n[INFO] Generating markdown documentation...")
    kb.generate_markdown_docs()
    
    # Example queries
    print("\n[INFO] Example Searches:")
    
    print("\n1. Search: 'deprecated SQL'")
    results = kb.search("deprecated SQL", n_results=3)
    for i, rule in enumerate(results, 1):
        print(f"   {i}. {rule['id']}: {rule['name']} (relevance: {rule.get('_relevance_score', 0):.2f})")
    
    print("\n2. Critical Rules:")
    critical = kb.get_critical_rules()
    for rule in critical[:3]:
        print(f"   - {rule['id']}: {rule['name']}")
    
    print("\n3. Rules by category 'best_practices':")
    bp_rules = kb.get_rules_by_category('best_practices')
    for rule in bp_rules[:3]:
        print(f"   - {rule['id']}: {rule['name']}")
    
    print("\n[OK] Knowledge Base ready!")


if __name__ == "__main__":
    main()

