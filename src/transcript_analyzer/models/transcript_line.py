from dataclasses import dataclass
 
@dataclass
class TranscriptLine:
    timestamp: str
    seconds: int
    text: str