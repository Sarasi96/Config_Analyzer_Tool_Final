"""
Knowledge Base Query Interface
Provides a simple interface for querying the IFS standards knowledge base
"""

from .knowledge_manager import KnowledgeBaseManager
from typing import List, Dict, Any, Optional
import sys


class KnowledgeBaseQuery:
    """
    High-level query interface for the knowledge base.
    Provides convenient methods for common query patterns.
    """
    
    def __init__(self, kb_manager: Optional[KnowledgeBaseManager] = None):
        """
        Initialize query interface.
        
        Args:
            kb_manager: Optional existing KnowledgeBaseManager instance
        """
        self.kb = kb_manager or KnowledgeBaseManager()
    
    # ============================================================
    # RULE LOOKUP
    # ============================================================
    
    def find_rule(self, rule_id: str) -> Optional[Dict[str, Any]]:
        """
        Find a specific rule by ID.
        
        Example:
            rule = query.find_rule("IFS-NM-001")
        """
        return self.kb.get_rule(rule_id)
    
    def find_rules_for_issue(self, issue_type: str) -> List[Dict[str, Any]]:
        """
        Find rules related to a specific issue type.
        
        Example:
            rules = query.find_rules_for_issue("Execute Online SQL")
        """
        return self.kb.search(issue_type, n_results=10)
    
    # ============================================================
    # VALIDATION HELPERS
    # ============================================================
    
    def get_validation_rules(self) -> List[Dict[str, Any]]:
        """Get all validation rules."""
        return self.kb.get_rules_by_category('validation_rules')
    
    def get_deprecated_feature_rules(self) -> List[Dict[str, Any]]:
        """Get all rules about deprecated features."""
        return self.kb.get_rules_by_category('deprecated_features')
    
    def get_layering_rules(self) -> List[Dict[str, Any]]:
        """Get all rules about layering principles."""
        return self.kb.get_rules_by_category('layering_principles')
    
    # ============================================================
    # SEVERITY-BASED QUERIES
    # ============================================================
    
    def get_must_fix_rules(self) -> List[Dict[str, Any]]:
        """Get critical and high severity rules that must be fixed."""
        return self.kb.get_critical_rules()
    
    def get_rules_by_priority(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        Get rules organized by priority/severity.
        
        Returns:
            Dictionary with severity levels as keys and rule lists as values
        """
        return {
            'critical': self.kb.get_rules_by_severity('critical'),
            'high': self.kb.get_rules_by_severity('high'),
            'medium': self.kb.get_rules_by_severity('medium'),
            'low': self.kb.get_rules_by_severity('low'),
            'info': self.kb.get_rules_by_severity('info')
        }
    
    # ============================================================
    # SEMANTIC SEARCH
    # ============================================================
    
    def ask(self, question: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """
        Ask a natural language question.
        
        Examples:
            results = query.ask("How do I handle custom attributes?")
            results = query.ask("What are the naming conventions?")
            results = query.ask("Why is Execute Online SQL deprecated?")
        """
        return self.kb.search(question, n_results=n_results)
    
    def find_alternatives(self, deprecated_feature: str) -> List[Dict[str, Any]]:
        """
        Find alternatives for a deprecated feature.
        
        Example:
            alternatives = query.find_alternatives("Execute Online SQL")
        """
        results = self.kb.search(f"{deprecated_feature} alternatives replacement", n_results=3)
        return results
    
    # ============================================================
    # RECOMMENDATIONS
    # ============================================================
    
    def get_recommendation_for_pattern(self, pattern: str) -> Optional[Dict[str, Any]]:
        """
        Get recommendation for a specific pattern found in code.
        
        Example:
            rec = query.get_recommendation_for_pattern("ExecuteOnlineSQL")
        """
        results = self.kb.search(pattern, n_results=1)
        return results[0] if results else None
    
    def get_best_practices_for(self, topic: str) -> List[Dict[str, Any]]:
        """
        Get best practices for a specific topic.
        
        Example:
            practices = query.get_best_practices_for("ACP organization")
        """
        # First try to find in best_practices category
        bp_rules = self.kb.get_rules_by_category('best_practices')
        
        # Then do semantic search
        search_results = self.kb.search(topic, n_results=5)
        
        # Combine and deduplicate
        all_rules = {rule['id']: rule for rule in bp_rules + search_results}
        return list(all_rules.values())
    
    # ============================================================
    # ANALYZER INTEGRATION
    # ============================================================
    
    def get_rule_for_validation(self, validation_method: str) -> Optional[Dict[str, Any]]:
        """
        Get rule by validation method name.
        Used by analyzer to link validation to rules.
        
        Example:
            rule = query.get_rule_for_validation("check_execute_online_sql")
        """
        for rule in self.kb.rules:
            if rule.get('validation_method') == validation_method:
                return rule
        return None
    
    def enrich_issue(self, issue: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enrich an analyzer issue with rule information.
        
        Args:
            issue: Issue dictionary from analyzer
        
        Returns:
            Enhanced issue with rule details
        """
        # Try to find matching rule
        rule = None
        
        # Try by rule ID if present
        if 'rule_id' in issue:
            rule = self.kb.get_rule(issue['rule_id'])
        
        # Try by issue type/description
        if not rule and 'type' in issue:
            results = self.kb.search(issue['type'], n_results=1)
            rule = results[0] if results else None
        
        # Enrich issue
        if rule:
            issue['rule'] = rule
            issue['rule_id'] = rule['id']
            issue['rule_name'] = rule.get('name', '')
            issue['rationale'] = rule.get('rationale', '')
            issue['recommendation'] = rule.get('recommendation', '')
            issue['related_rules'] = rule.get('related_rules', [])
            
            # Add alternatives if this is about deprecated features
            if 'alternatives' in rule:
                issue['alternatives'] = rule['alternatives']
        
        return issue
    
    # ============================================================
    # STATISTICS & SUMMARY
    # ============================================================
    
    def get_summary(self) -> Dict[str, Any]:
        """Get knowledge base summary."""
        stats = self.kb.get_statistics()
        
        return {
            'total_rules': stats['total_rules'],
            'categories': stats['categories'],
            'critical_rules_count': len(self.kb.get_critical_rules()),
            'vector_search_enabled': stats['vector_db_enabled'],
            'category_breakdown': stats['category_breakdown'],
            'severity_breakdown': stats['severity_breakdown']
        }
    
    def print_summary(self):
        """Print a formatted summary of the knowledge base."""
        summary = self.get_summary()
        
        print("=" * 60)
        print("IFS Configuration Standards Knowledge Base")
        print("=" * 60)
        print(f"\nTotal Rules: {summary['total_rules']}")
        print(f"Categories: {summary['categories']}")
        print(f"Critical Rules: {summary['critical_rules_count']}")
        print(f"Vector Search: {'Enabled [OK]' if summary['vector_search_enabled'] else 'Disabled [X]'}")
        
        print("\n[STATS] Category Breakdown:")
        for cat, count in summary['category_breakdown'].items():
            cat_name = cat.replace('_', ' ').title()
            print(f"  {cat_name}: {count}")
        
        print("\n[WARNING] Severity Breakdown:")
        for sev, count in summary['severity_breakdown'].items():
            if count > 0:
                print(f"  {sev.title()}: {count}")


# ============================================================
# COMMAND LINE INTERFACE
# ============================================================

def interactive_mode():
    """Interactive CLI for querying the knowledge base."""
    query = KnowledgeBaseQuery()
    
    print("\n" + "=" * 60)
    print("IFS Standards Knowledge Base - Interactive Query")
    print("=" * 60)
    print("\nCommands:")
    print("  ask <question>     - Ask a natural language question")
    print("  rule <id>          - Get details of a specific rule")
    print("  critical           - Show critical rules")
    print("  category <name>    - Show rules in category")
    print("  summary            - Show knowledge base summary")
    print("  quit               - Exit")
    print("=" * 60 + "\n")
    
    while True:
        try:
            user_input = input("\n> ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("Goodbye!")
                break
            
            parts = user_input.split(maxsplit=1)
            command = parts[0].lower()
            args = parts[1] if len(parts) > 1 else ""
            
            if command == "ask":
                if not args:
                    print("Usage: ask <question>")
                    continue
                results = query.ask(args)
                print(f"\n[INFO] Found {len(results)} results:")
                for i, rule in enumerate(results, 1):
                    score = rule.get('_relevance_score', 0)
                    print(f"\n{i}. {rule['id']}: {rule['name']}")
                    print(f"   Severity: {rule.get('severity', 'N/A').title()}")
                    print(f"   Relevance: {score:.2f}")
                    print(f"   {rule.get('description', '')[:150]}...")
            
            elif command == "rule":
                if not args:
                    print("Usage: rule <id>")
                    continue
                rule = query.find_rule(args.upper())
                if rule:
                    print(f"\n{rule['id']}: {rule['name']}")
                    print(f"Category: {rule.get('category', 'N/A')}")
                    print(f"Severity: {rule.get('severity', 'N/A').title()}")
                    print(f"\nDescription:\n{rule.get('description', '')}")
                    print(f"\nRecommendation:\n{rule.get('recommendation', '')}")
                    if 'tags' in rule:
                        print(f"\nTags: {', '.join(rule['tags'])}")
                else:
                    print(f"Rule '{args}' not found")
            
            elif command == "critical":
                rules = query.get_must_fix_rules()
                print(f"\n[WARNING] {len(rules)} Critical/High Severity Rules:")
                for rule in rules:
                    print(f"  - {rule['id']}: {rule['name']} [{rule.get('severity', 'N/A')}]")
            
            elif command == "category":
                if not args:
                    print("Available categories:")
                    for cat in query.kb.get_all_categories():
                        print(f"  - {cat}")
                    continue
                rules = query.kb.get_rules_by_category(args)
                print(f"\n[INFO] {len(rules)} rules in '{args}':")
                for rule in rules:
                    print(f"  - {rule['id']}: {rule['name']}")
            
            elif command == "summary":
                query.print_summary()
            
            else:
                print(f"Unknown command: {command}")
                print("Type 'help' for available commands")
        
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "interactive":
        interactive_mode()
    else:
        # Quick demo
        query = KnowledgeBaseQuery()
        query.print_summary()
        
        print("\n" + "=" * 60)
        print("Example Queries:")
        print("=" * 60)
        
        print("\n1. Find alternatives to Execute Online SQL:")
        results = query.find_alternatives("Execute Online SQL")
        for rule in results[:2]:
            print(f"   - {rule['id']}: {rule['name']}")
        
        print("\n2. Get critical rules:")
        critical = query.get_must_fix_rules()
        for rule in critical[:3]:
            print(f"   - {rule['id']}: {rule['name']}")
        
        print("\n\nRun with 'interactive' argument for interactive mode:")
        print("  python kb_query.py interactive")

