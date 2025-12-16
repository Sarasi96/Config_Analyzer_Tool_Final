"""
IFS Configuration Standards Knowledge Base

Rule Engine system:
- Rule Engine: Structured YAML rules
- Keyword Search: Text-based rule matching
- Markdown: Human-readable documentation
"""

try:
    from .knowledge_manager import KnowledgeBaseManager
    from .kb_query import KnowledgeBaseQuery
    __all__ = ['KnowledgeBaseManager', 'KnowledgeBaseQuery']
except (ImportError, OSError) as e:
    print(f"[WARNING] Knowledge Base imports failed: {e}")
    KnowledgeBaseManager = None
    KnowledgeBaseQuery = None
    __all__ = []

__version__ = '1.0.0'

