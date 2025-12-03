"""
IFS Configuration Standards Knowledge Base

Hybrid system combining:
- Rule Engine: Structured YAML rules
- Vector Database: Semantic search with ChromaDB
- Markdown: Human-readable documentation
"""

try:
    from .knowledge_manager import KnowledgeBaseManager
    from .kb_query import KnowledgeBaseQuery
    __all__ = ['KnowledgeBaseManager', 'KnowledgeBaseQuery']
except (ImportError, OSError) as e:
    # If imports fail (e.g., missing dependencies like ChromaDB or torch/VC++ Redistributable)
    print(f"[WARNING] Knowledge Base imports failed. RAG enrichment will be disabled.")
    if isinstance(e, OSError):
        print("    Note: Some dependencies require Microsoft Visual C++ Redistributable")
    KnowledgeBaseManager = None
    KnowledgeBaseQuery = None
    __all__ = []

__version__ = '1.0.0'

