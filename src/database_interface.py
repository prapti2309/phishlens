"""Abstract database interface for PhishLens (SQLite local & PostgreSQL cloud)."""

from abc import ABC, abstractmethod
from typing import Any, List, Optional

from src.schemas import AnalysisResponse


class DatabaseInterface(ABC):
    """Contract for PhishLens analysis persistence backends."""

    @abstractmethod
    def init_db(self) -> None:
        """Initialise database schema if needed."""

    @abstractmethod
    def save_analysis(self, analysis: AnalysisResponse, user_id: Optional[str] = None) -> int:
        """Persist an analysis record and return its ID."""

    @abstractmethod
    def get_history(
        self,
        classification_filter: Optional[str] = None,
        search_query: Optional[str] = None,
        limit: int = 200,
        user_id: Optional[str] = None,
    ) -> List[dict[str, Any]]:
        """Retrieve saved analyses ordered by most recent first."""

    @abstractmethod
    def get_analysis_by_id(
        self, record_id: int, user_id: Optional[str] = None
    ) -> Optional[dict[str, Any]]:
        """Fetch a single saved analysis by ID (scoped to user_id when provided)."""

    @abstractmethod
    def delete_analysis(self, record_id: int, user_id: Optional[str] = None) -> bool:
        """Delete a single analysis record by ID."""

    @abstractmethod
    def clear_history(self, user_id: Optional[str] = None) -> int:
        """Delete all saved analyses (scoped to user_id when provided)."""
