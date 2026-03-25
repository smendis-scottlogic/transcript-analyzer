from dataclasses import dataclass

@dataclass
class Snippet:
    match_timestamp: str
    match_seconds: int
    matched_keywords: list[str]
    context: str