"""Intelligence package (LangGraph + Gemini).

Live (non-demo) mode requires GOOGLE_API_KEY and the LangGraph workflow
implementation. When credentials are missing, the demo heuristic engine in
app.services.intelligence_service is used instead.
"""

from app.core.config import settings
from app.intelligence.graph import build_graph, get_compiled_graph, run_graph

GEMINI_AVAILABLE = bool(settings.gemini_api_key)

__all__ = [
    "GEMINI_AVAILABLE",
    "build_graph",
    "get_compiled_graph",
    "run_graph",
]
