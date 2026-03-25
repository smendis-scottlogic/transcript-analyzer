from dataclasses import dataclass, field

@dataclass
class SearchResult:
    timestamp: str
    seconds: int
    relevance: str          # "high" | "medium" | "low"
    summary: str
    urls: dict[str, str] = field(default_factory=dict)