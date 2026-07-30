"""
Knowledge ingestion pipeline for academic papers and domain documentation.
Fetches, parses, and scores content from various sources for knowledge base.
"""

import hashlib
import json
import logging
import re
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

try:
    import requests
except ImportError:
    requests = None

try:
    import feedparser
except ImportError:
    feedparser = None

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ingestor")


class SourceType(Enum):
    """Types of knowledge sources."""
    ARXIV = "arxiv"
    SEMANTIC_SCHOLAR = "semantic_scholar"
    RSS = "rss"
    DOCUMENTATION = "documentation"
    MANUAL = "manual"


@dataclass
class KnowledgeEntry:
    """Single knowledge entry with metadata."""
    title: str
    authors: List[str]
    year: int
    venue: str
    doi_or_url: str
    abstract: str
    published_date: Optional[datetime] = None
    citation_count: int = 0
    source_type: SourceType = SourceType.MANUAL
    relevance_score: float = 0.0
    tags: List[str] = None

    def __post_init__(self):
        if self.tags is None:
            self.tags = []

    def compute_hash(self) -> str:
        """Compute SHA256 hash for deduplication."""
        identifier = self.doi_or_url.strip().lower()
        return hashlib.sha256(identifier.encode()).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "title": self.title,
            "authors": self.authors,
            "year": self.year,
            "venue": self.venue,
            "doi_or_url": self.doi_or_url,
            "abstract": self.abstract,
            "published_date": self.published_date.isoformat() if self.published_date else None,
            "citation_count": self.citation_count,
            "source_type": self.source_type.value,
            "relevance_score": self.relevance_score,
            "tags": self.tags
        }


class BaseIngestor(ABC):
    """Abstract base for knowledge ingestors."""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.max_results = config.get("max_results_per_source", 10)
        self.timeout = config.get("timeout_seconds", 30)

    @abstractmethod
    def fetch(self, keywords: List[str]) -> List[KnowledgeEntry]:
        """Fetch knowledge entries for given keywords."""
        pass

    def _make_request(self, url: str, params: Dict = None) -> Optional[Any]:
        """Make HTTP request with error handling."""
        if requests is None:
            logger.error("requests module not available")
            return None

        try:
            response = requests.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            return response
        except Exception as e:
            logger.error(f"Request failed for {url}: {e}")
            return None


class ArXivIngestor(BaseIngestor):
    """Ingestor for ArXiv papers."""

    def fetch(self, keywords: List[str]) -> List[KnowledgeEntry]:
        """Fetch from ArXiv API."""
        base_url = "https://export.arxiv.org/api/query"

        # Build query
        categories = self.config.get("arxiv_categories", [])
        if categories:
            cat_query = " OR ".join(f"cat:{c}" for c in categories)
            kw_query = " OR ".join(f'"{k}"' for k in keywords[:5])
            query = f"({cat_query}) AND ({kw_query})"
        else:
            query = " OR ".join(f'"{k}"' for k in keywords[:5])

        params = {
            "search_query": query,
            "sortBy": "submittedDate",
            "sortOrder": "descending",
            "max_results": self.max_results
        }

        response = self._make_request(base_url, params)
        if not response:
            return []

        return self._parse_arxiv_response(response)

    def _parse_arxiv_response(self, response) -> List[KnowledgeEntry]:
        """Parse ArXiv XML response."""
        import xml.etree.ElementTree as ET

        entries = []
        try:
            root = ET.fromstring(response.content)
            ns = {"atom": "http://www.w3.org/2005/Atom"}

            for entry in root.findall("atom:entry", ns):
                title_elem = entry.find("atom:title", ns)
                id_elem = entry.find("atom:id", ns)
                summary_elem = entry.find("atom:summary", ns)
                published_elem = entry.find("atom:published", ns)

                if not all([title_elem, id_elem]):
                    continue

                title = title_elem.text.strip().replace("\n", " ") if title_elem.text else ""
                url = id_elem.text.strip() if id_elem.text else ""
                abstract = summary_elem.text.strip()[:500] if summary_elem and summary_elem.text else ""

                # Parse published date
                published = None
                if published_elem is not None and published_elem.text:
                    try:
                        from dateutil import parser as date_parser
                        published = date_parser.parse(published_elem.text).replace(tzinfo=None)
                    except Exception:
                        pass

                # Extract authors
                authors = []
                for author in entry.findall("atom:author", ns):
                    name_elem = author.find("atom:name", ns)
                    if name_elem is not None and name_elem.text:
                        authors.append(name_elem.text)

                entries.append(KnowledgeEntry(
                    title=title,
                    authors=authors[:3],  # Limit to 3 authors
                    year=published.year if published else datetime.now().year,
                    venue="ArXiv",
                    doi_or_url=url,
                    abstract=abstract,
                    published_date=published,
                    citation_count=0,
                    source_type=SourceType.ARXIV
                ))

        except Exception as e:
            logger.error(f"Error parsing ArXiv response: {e}")

        return entries


class SemanticScholarIngestor(BaseIngestor):
    """Ingestor for Semantic Scholar API."""

    def fetch(self, keywords: List[str]) -> List[KnowledgeEntry]:
        """Fetch from Semantic Scholar API."""
        base_url = "https://api.semanticscholar.org/graph/v1/paper/search"

        params = {
            "query": " ".join(keywords[:4]),
            "fields": "title,authors,year,venue,externalIds,abstract,citationCount",
            "limit": self.max_results
        }

        response = self._make_request(base_url, params)
        if not response:
            return []

        try:
            data = response.json()
        except Exception as e:
            logger.error(f"Error parsing JSON: {e}")
            return []

        return self._parse_semantic_scholar_response(data)

    def _parse_semantic_scholar_response(self, data: Dict) -> List[KnowledgeEntry]:
        """Parse Semantic Scholar response."""
        entries = []

        for paper in data.get("data", []):
            title = paper.get("title", "")
            if not title:
                continue

            year = paper.get("year") or datetime.now().year
            external_ids = paper.get("externalIds", {})

            # Determine DOI or URL
            doi = external_ids.get("DOI", "")
            if not doi and "ArXiv" in external_ids:
                doi = f"https://arxiv.org/abs/{external_ids['ArXiv']}"
            if not doi and "paperId" in paper:
                doi = f"https://www.semanticscholar.org/paper/{paper['paperId']}"

            entries.append(KnowledgeEntry(
                title=title,
                authors=[a.get("name", "") for a in paper.get("authors", [])[:3]],
                year=year,
                venue=paper.get("venue", "Unknown"),
                doi_or_url=doi,
                abstract=(paper.get("abstract", "") or "")[:500],
                citation_count=paper.get("citationCount", 0),
                source_type=SourceType.SEMANTIC_SCHOLAR
            ))

        return entries


class DocumentationIngestor(BaseIngestor):
    """Ingestor for official documentation."""

    def fetch(self, keywords: List[str]) -> List[KnowledgeEntry]:
        """Fetch from documentation sources."""
        # For now, return manual entries
        # Could be extended to scrape official docs
        return []

    def add_manual_entry(
        self,
        title: str,
        url: str,
        description: str,
        source: str
    ) -> KnowledgeEntry:
        """Add a manual documentation entry."""
        return KnowledgeEntry(
            title=title,
            authors=["Documentation Team"],
            year=datetime.now().year,
            venue=source,
            doi_or_url=url,
            abstract=description[:500],
            published_date=datetime.now(),
            citation_count=0,
            source_type=SourceType.DOCUMENTATION
        )


class KnowledgeIngester:
    """Main knowledge ingestion orchestrator."""

    def __init__(self, config_path: Optional[Path] = None):
        self.config = self._load_config(config_path)
        self.ingestors: Dict[SourceType, BaseIngestor] = {}
        self._initialize_ingestors()

    def _load_config(self, config_path: Optional[Path]) -> Dict[str, Any]:
        """Load configuration from file or use defaults."""
        default_config = {
            "max_results_per_source": 10,
            "timeout_seconds": 30,
            "arxiv_categories": [],
            "max_new_entries_per_run": 20,
            "keywords": [
                "game editor performance",
                "unity optimization",
                "unreal engine performance",
                "asset pipeline",
                "profiling"
            ]
        }

        if config_path and config_path.exists():
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
            except Exception as e:
                logger.warning(f"Error loading config: {e}")

        return default_config

    def _initialize_ingestors(self) -> None:
        """Initialize all ingestors."""
        if requests:
            self.ingestors[SourceType.ARXIV] = ArXivIngestor(self.config)
            self.ingestors[SourceType.SEMANTIC_SCHOLAR] = SemanticScholarIngestor(self.config)
        self.ingestors[SourceType.DOCUMENTATION] = DocumentationIngestor(self.config)

    def fetch_all(self, keywords: Optional[List[str]] = None) -> List[KnowledgeEntry]:
        """Fetch from all available sources."""
        if keywords is None:
            keywords = self.config.get("keywords", [])

        all_entries = []
        for source_type, ingestor in self.ingestors.items():
            logger.info(f"Fetching from {source_type.value}...")
            try:
                entries = ingestor.fetch(keywords)
                all_entries.extend(entries)
                logger.info(f"Fetched {len(entries)} entries from {source_type.value}")
            except Exception as e:
                logger.error(f"Error fetching from {source_type.value}: {e}")

        return all_entries

    def score_entries(self, entries: List[KnowledgeEntry]) -> List[KnowledgeEntry]:
        """Score entries by relevance."""
        keywords = self.config.get("keywords", [])
        now = datetime.now(timezone.utc).replace(tzinfo=None)

        for entry in entries:
            recency = 0.0
            if entry.published_date:
                days_old = (now - entry.published_date.replace(tzinfo=None)).days
                recency = max(0.0, 1.0 - days_old / 730.0)  # 2-year half-life

            # Keyword relevance
            text = f"{entry.title} {entry.abstract}".lower()
            keyword_hits = sum(1 for kw in keywords if kw.lower() in text)
            relevance = min(keyword_hits / max(len(keywords), 1), 1.0)

            # Citation score
            cit_score = min(math.log1p(entry.citation_count) / math.log1p(1000), 1.0)

            # Composite score
            entry.relevance_score = round(
                (recency * 0.4 + relevance * 0.4 + cit_score * 0.2) * 10,
                2
            )

        return sorted(entries, key=lambda e: e.relevance_score, reverse=True)

    def filter_duplicates(
        self,
        entries: List[KnowledgeEntry],
        existing_hashes: set
    ) -> List[KnowledgeEntry]:
        """Filter out entries that already exist."""
        new_entries = []
        for entry in entries:
            entry_hash = entry.compute_hash()
            if entry_hash not in existing_hashes:
                new_entries.append(entry)
                existing_hashes.add(entry_hash)

        return new_entries


def main():
    """Main entry point for testing."""
    project_root = Path(__file__).parent.parent.parent
    config_path = project_root / "tools" / "knowledge_config.json"

    ingester = KnowledgeIngester(config_path)
    entries = ingester.fetch_all()
    scored = ingester.score_entries(entries)

    print(f"Fetched {len(scored)} entries")
    for entry in scored[:5]:
        print(f"  - {entry.title} (score: {entry.relevance_score})")


if __name__ == "__main__":
    import math
    main()
