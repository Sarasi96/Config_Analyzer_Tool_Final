"""
LLM-Based Configuration Validator
Uses Azure OpenAI to validate IFS configurations against YAML rules with parallel processing
"""

import os
import json
import yaml
import asyncio
import xml.etree.ElementTree as ET
from typing import Dict, List, Any, Tuple, Optional
from concurrent.futures import ThreadPoolExecutor
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Try to import OpenAI
OPENAI_AVAILABLE = False
try:
    from openai import AzureOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    print("WARNING: OpenAI library not installed. LLM features will be disabled.")
    print("Install with: pip install openai")


class LLMIntegration:
    """
    Minimal LLM integration for Azure OpenAI
    Provides client initialization and status checking
    """
    
    def __init__(self):
        """Initialize LLM integration with Azure OpenAI credentials from .env"""
        self.client = None
        self.deployment_name = None
        self.enabled = False
        
        if not OPENAI_AVAILABLE:
            print("[WARNING] LLM integration disabled (OpenAI library not available)")
            return
        
        # Load Azure OpenAI credentials from environment
        self.endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
        self.api_key = os.getenv('AZURE_OPENAI_API_KEY')
        self.deployment_name = os.getenv('AZURE_OPENAI_DEPLOYMENT_NAME')
        
        # Check if all required variables are set
        if not all([self.endpoint, self.api_key, self.deployment_name]):
            missing = []
            if not self.endpoint:
                missing.append('AZURE_OPENAI_ENDPOINT')
            if not self.api_key:
                missing.append('AZURE_OPENAI_API_KEY')
            if not self.deployment_name:
                missing.append('AZURE_OPENAI_DEPLOYMENT_NAME')
            
            print(f"[WARNING] LLM integration disabled. Missing environment variables: {', '.join(missing)}")
            print("Please set these in your .env file")
            return
        
        try:
            # Initialize Azure OpenAI client
            self.client = AzureOpenAI(
                azure_endpoint=self.endpoint,
                api_key=self.api_key,
                api_version="2024-02-15-preview"
            )
            self.enabled = True
            print("[OK] LLM integration enabled (Azure OpenAI)")
        except Exception as e:
            print(f"[ERROR] Failed to initialize Azure OpenAI client: {e}")
            self.enabled = False
    
    def is_enabled(self) -> bool:
        """Check if LLM integration is available"""
        return self.enabled


# Singleton instance
_llm_instance: Optional[LLMIntegration] = None


def get_llm_integration() -> LLMIntegration:
    """Get or create LLM integration instance"""
    global _llm_instance
    if _llm_instance is None:
        _llm_instance = LLMIntegration()
    return _llm_instance

# Configuration
MAX_XML_SIZE = 100000  # ~100KB - send full XML if smaller
GROUP_SIZE = 5  # Rules per LLM call
MAX_PARALLEL_CALLS = 5  # Don't exceed Azure rate limits

# LLM Validation Prompt Template
VALIDATION_PROMPT = """Your task is to analyze an IFS XML configuration using the rules defined in the supplied YAML knowledge base.

1. First, determine the configuration type by understanding the XML content.
2. Select only the rules from the YAML that are relevant to this configuration type.
   - Relevance must be decided based on meaning and context, not exact matching.
3. Evaluate the XML against the selected rules and identify which rules fail.
4. For every failed rule, you must identify and include:
   - The exact XML element, tag name, or path where the violation occurs (e.g., "<NAME>", "<PROCESS_KEY>", "Custom Field Name attribute")
   - The specific value or content that violates the rule
   - Why the rule failed
   - What the correct or recommended configuration should be
   - How the user can fix it
5. Return the output in a structured format with:
   - configuration_type,
   - list of checked_rules,
   - list of failed_rules with location information,
   - recommendations for each failed rule.
6. Do not hallucinate new rules. Use only rules provided in the YAML.
7. Be consistent and deterministic in your reasoning.

XML Configuration:
{xml_content}

Rules to check:
{rules_yaml}

Return results as a valid JSON object with this exact structure:
{{
  "configuration_type": "type name",
  "detected_sub_types": ["subtype1", "subtype2"],
  "checked_rules": [
    {{"rule_id": "IFS-XX-001", "rule_name": "Rule Name", "status": "passed or failed"}}
  ],
  "failed_rules": [
    {{"rule_id": "IFS-XX-001", "severity": "high", "description": "...", "location": "Exact XML element/tag where issue found", "current_value": "...", "recommendation": "..."}}
  ],
  "summary": {{"total_rules_checked": 0, "failed": 0, "passed": 0}}
}}
"""


def load_rules_from_yaml(rules_file='knowledge_base/rules/ifs_config_rules.yaml') -> List[Dict[str, Any]]:
    """Load all rules from YAML file"""
    try:
        with open(rules_file, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
            return data.get('rules', [])
    except Exception as e:
        print(f"[ERROR] Failed to load rules from {rules_file}: {e}")
        return []


def extract_key_elements(xml_tree: ET.Element) -> str:
    """Extract key elements from XML for keyword search"""
    key_elements = []
    
    # Get root element
    key_elements.append(f"Root: {xml_tree.tag}")
    
    # Get important child elements (limited to avoid large text)
    important_tags = ['TYPE', 'NAME', 'PROCESS_KEY', 'DEPLOY_NAME', 'CUSTOM_FIELD', 
                      'CUSTOM_EVENT', 'WORKFLOW', 'BPA_DIAGRAM', 'QUICK_REPORT']
    
    for tag in important_tags:
        elem = xml_tree.find(f'.//{tag}')
        if elem is not None and elem.text:
            key_elements.append(f"{tag}: {elem.text[:100]}")  # Limit text length
    
    return " | ".join(key_elements)


def create_xml_summary(xml_tree: ET.Element) -> str:
    """Create a summary of XML structure for large files"""
    summary = {
        'root_element': xml_tree.tag,
        'key_elements': {},
        'structure_info': {}
    }
    
    # Extract key elements
    important_tags = ['TYPE', 'NAME', 'PROCESS_KEY', 'DEPLOY_NAME', 'VERSION']
    for tag in important_tags:
        elem = xml_tree.find(f'.//{tag}')
        if elem is not None and elem.text:
            summary['key_elements'][tag] = elem.text.strip()
    
    # Count element types
    element_counts = {}
    for elem in xml_tree.iter():
        tag = elem.tag
        element_counts[tag] = element_counts.get(tag, 0) + 1
    
    summary['structure_info'] = {
        'total_elements': sum(element_counts.values()),
        'unique_tags': len(element_counts),
        'top_elements': dict(sorted(element_counts.items(), key=lambda x: x[1], reverse=True)[:10])
    }
    
    return json.dumps(summary, indent=2)


def prepare_xml_for_llm(xml_tree: ET.Element, content: str) -> str:
    """Format XML for LLM - full content or summary based on size"""
    if len(content) < MAX_XML_SIZE:
        return content
    else:
        print(f"[INFO] XML too large ({len(content)} bytes), creating summary")
        return create_xml_summary(xml_tree)


def filter_relevant_rules(xml_content: str, all_rules: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Filter rules using keyword matching"""
    print("[INFO] Using keyword-based rule filtering")
    return keyword_filter_rules(xml_content, all_rules)


def keyword_filter_rules(xml_content: str, all_rules: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Fallback keyword-based rule filtering"""
    xml_lower = xml_content.lower()
    relevant_rules = []
    
    # Keyword mapping for rule categories
    keywords = {
        'workflow': ['IFS-WF-', 'IFS-BPA-'],
        'custom_field': ['IFS-ATTR-'],
        'custom_event': ['IFS-EVT-'],
        'acp': ['IFS-ACP-'],
        'report': ['IFS-REP-'],
        'lobby': ['IFS-LOB-'],
        'aurena': ['IFS-AURENA-', 'IFS-PAGE-'],
        'sql': ['IFS-SQL-'],
        'performance': ['IFS-PERF-'],
    }
    
    # Detect relevant categories
    relevant_categories = []
    if any(kw in xml_lower for kw in ['workflow', 'bpa', 'process_key']):
        relevant_categories.extend(keywords['workflow'])
    if 'application_configuration' in xml_lower:
        relevant_categories.extend(keywords['acp'])
    if any(kw in xml_lower for kw in ['custom_field', 'customfield']):
        relevant_categories.extend(keywords['custom_field'])
    if any(kw in xml_lower for kw in ['custom_event', 'customevent']):
        relevant_categories.extend(keywords['custom_event'])
    if 'select' in xml_lower or 'sql' in xml_lower:
        relevant_categories.extend(keywords['sql'])
    
    # If no specific categories detected, return all rules
    if not relevant_categories:
        return all_rules[:30]  # Limit to avoid overwhelming LLM
    
    # Filter rules by relevant categories
    for rule in all_rules:
        rule_id = rule.get('id', '')
        if any(rule_id.startswith(cat) for cat in relevant_categories):
            relevant_rules.append(rule)
    
    # Add general best practice rules
    for rule in all_rules:
        rule_id = rule.get('id', '')
        if rule_id.startswith('IFS-CFG-') and rule not in relevant_rules:
            relevant_rules.append(rule)
    
    print(f"[INFO] Keyword filtering selected {len(relevant_rules)} rules")
    return relevant_rules[:30]  # Limit to 30 rules max


def split_rules_into_groups(rules: List[Dict[str, Any]], group_size: int = GROUP_SIZE) -> List[List[Dict[str, Any]]]:
    """Split rules into groups for parallel processing"""
    groups = []
    for i in range(0, len(rules), group_size):
        groups.append(rules[i:i + group_size])
    return groups


def build_validation_prompt(xml_content: str, rules: List[Dict[str, Any]]) -> str:
    """Build the validation prompt for LLM"""
    # Convert rules to YAML format
    rules_yaml = yaml.dump({'rules': rules}, default_flow_style=False)
    
    return VALIDATION_PROMPT.format(
        xml_content=xml_content,
        rules_yaml=rules_yaml
    )


def parse_llm_response(response_text: str) -> Dict[str, Any]:
    """Parse LLM response JSON"""
    try:
        # Try to extract JSON from response
        response_text = response_text.strip()
        
        # Remove markdown code blocks if present
        if response_text.startswith('```'):
            lines = response_text.split('\n')
            response_text = '\n'.join(lines[1:-1])
        
        result = json.loads(response_text)
        return result
    except json.JSONDecodeError as e:
        print(f"[ERROR] Failed to parse LLM response as JSON: {e}")
        print(f"Response text: {response_text[:500]}")
        return {
            'error': 'Failed to parse LLM response',
            'configuration_type': 'Unknown',
            'checked_rules': [],
            'failed_rules': [],
            'summary': {'total_rules_checked': 0, 'failed': 0, 'passed': 0}
        }


async def validate_rule_group_async(xml_content: str, rules: List[Dict[str, Any]], group_index: int) -> Dict[str, Any]:
    """Validate a group of rules asynchronously"""
    print(f"[INFO] Validating rule group {group_index + 1} ({len(rules)} rules)")
    
    llm = get_llm_integration()
    
    if not llm.is_enabled():
        return {
            'error': 'LLM not available',
            'group_index': group_index,
            'checked_rules': [],
            'failed_rules': []
        }
    
    try:
        prompt = build_validation_prompt(xml_content, rules)
        
        # Call LLM (synchronous call in async context)
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: llm.client.chat.completions.create(
                model=llm.deployment_name,
                messages=[
                    {"role": "system", "content": "You are an IFS Cloud configuration expert. Validate configurations against provided rules and return results as JSON."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=2000,
                temperature=0.3,  # Lower temperature for more consistent results
                response_format={"type": "json_object"}
            )
        )
        
        result_text = response.choices[0].message.content.strip()
        result = parse_llm_response(result_text)
        result['group_index'] = group_index
        
        return result
        
    except Exception as e:
        print(f"[ERROR] LLM validation failed for group {group_index + 1}: {e}")
        return {
            'error': str(e),
            'group_index': group_index,
            'checked_rules': [],
            'failed_rules': []
        }


async def validate_rules_parallel(xml_content: str, rule_groups: List[List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
    """Execute parallel LLM validations"""
    print(f"[INFO] Starting parallel validation of {len(rule_groups)} rule groups")
    
    tasks = []
    for idx, group in enumerate(rule_groups):
        task = validate_rule_group_async(xml_content, group, idx)
        tasks.append(task)
    
    # Execute all LLM calls in parallel
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    # Filter out exceptions
    valid_results = []
    for result in results:
        if isinstance(result, Exception):
            print(f"[ERROR] Task failed with exception: {result}")
        else:
            valid_results.append(result)
    
    return valid_results


def aggregate_results(parallel_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Combine results from parallel LLM calls"""
    print(f"[INFO] Aggregating results from {len(parallel_results)} groups")
    
    aggregated = {
        'configuration_type': 'Unknown',
        'detected_sub_types': [],
        'checked_rules': [],
        'failed_rules': [],
        'summary': {
            'total_rules_checked': 0,
            'failed': 0,
            'passed': 0
        }
    }
    
    # Aggregate from all results
    for result in parallel_results:
        if 'error' in result:
            continue
        
        # Use configuration type from first result
        if aggregated['configuration_type'] == 'Unknown' and 'configuration_type' in result:
            aggregated['configuration_type'] = result['configuration_type']
        
        # Merge sub types
        if 'detected_sub_types' in result:
            for sub_type in result['detected_sub_types']:
                if sub_type not in aggregated['detected_sub_types']:
                    aggregated['detected_sub_types'].append(sub_type)
        
        # Merge checked rules
        if 'checked_rules' in result:
            aggregated['checked_rules'].extend(result['checked_rules'])
        
        # Merge failed rules
        if 'failed_rules' in result:
            aggregated['failed_rules'].extend(result['failed_rules'])
    
    # Calculate summary
    aggregated['summary']['total_rules_checked'] = len(aggregated['checked_rules'])
    aggregated['summary']['failed'] = len(aggregated['failed_rules'])
    aggregated['summary']['passed'] = aggregated['summary']['total_rules_checked'] - aggregated['summary']['failed']
    
    return aggregated


def validate_with_llm(xml_content: str, xml_tree: ET.Element, rules_yaml_path: str = 'knowledge_base/rules/ifs_config_rules.yaml') -> Dict[str, Any]:
    """
    Main entry point for LLM-based validation
    
    Args:
        xml_content: Raw XML string
        xml_tree: Parsed XML tree
        rules_yaml_path: Path to rules YAML file
    
    Returns:
        Validation result dictionary
    """
    print("[INFO] Starting LLM-based validation")
    
    # Load all rules
    all_rules = load_rules_from_yaml(rules_yaml_path)
    if not all_rules:
        return {
            'error': 'No rules loaded',
            'configuration_type': 'Unknown',
            'checked_rules': [],
            'failed_rules': [],
            'summary': {'total_rules_checked': 0, 'failed': 0, 'passed': 0}
        }
    
    print(f"[INFO] Loaded {len(all_rules)} rules from YAML")
    
    # Prepare XML for LLM
    xml_for_llm = prepare_xml_for_llm(xml_tree, xml_content)
    
    # Filter relevant rules
    relevant_rules = filter_relevant_rules(xml_for_llm, all_rules)
    print(f"[INFO] Filtered to {len(relevant_rules)} relevant rules")
    
    # Split into groups for parallel processing
    rule_groups = split_rules_into_groups(relevant_rules, GROUP_SIZE)
    print(f"[INFO] Split into {len(rule_groups)} groups for parallel processing")
    
    # Validate in parallel
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        parallel_results = loop.run_until_complete(validate_rules_parallel(xml_for_llm, rule_groups))
        loop.close()
    except Exception as e:
        print(f"[ERROR] Parallel validation failed: {e}")
        return {
            'error': str(e),
            'configuration_type': 'Unknown',
            'checked_rules': [],
            'failed_rules': [],
            'summary': {'total_rules_checked': 0, 'failed': 0, 'passed': 0}
        }
    
    # Aggregate results
    result = aggregate_results(parallel_results)
    
    print(f"[INFO] Validation complete: {result['summary']['failed']} failures out of {result['summary']['total_rules_checked']} rules")
    
    return result


# For testing
if __name__ == "__main__":
    print("LLM Validator - Test Mode")
    print("=" * 60)
    
    # Test with a simple XML
    test_xml = """
    <CUSTOM_OBJECT>
        <NAME>TestWorkflow</NAME>
        <TYPE>WORKFLOW</TYPE>
        <PROCESS_KEY>customer_approval</PROCESS_KEY>
    </CUSTOM_OBJECT>
    """
    
    xml_tree = ET.fromstring(test_xml)
    result = validate_with_llm(test_xml, xml_tree)
    
    print("\nValidation Result:")
    print(json.dumps(result, indent=2))

