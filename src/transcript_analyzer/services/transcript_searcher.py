from transcript_analyzer.models.transcript_line import TranscriptLine
from transcript_analyzer.models.snippet import Snippet
from transcript_analyzer.config import Config

class TranscriptSearcher:
    """
    Performs fast local keyword search across parsed transcript lines.
    """
 
    def __init__(self) -> None:
        config = Config()
        self._context_line_count = config.snippet_line_count # number of lines to capture before and after matching key word
 
    def find_snippets(self, lines: list[TranscriptLine], keywords: list[str]) -> list[Snippet]:
        """
        Search transcript lines for any of the given keywords (case-insensitive).
        Returns a list of Snippets, each with surrounding context lines.
        Optimized by skipping overlaps.
        """
        snippets  : list[Snippet] = []
        seen_indexes : set[int] = set()
 
        for i, line in enumerate(lines):
            matched_kw = self._get_matched_keywords(line.text, keywords)
 
            # Skip if no keyword found in the line
            if not matched_kw:
                continue
 
            snippet_start = max(0, i - self._context_line_count)
            snippet_end   = min(len(lines), i + self._context_line_count + 1)
 
            # Skip if already included
            if self._has_line_with_keyword_already_captured(
                seen_indexes, 
                snippet_start, 
                snippet_end):
                continue
            
            seen_indexes.update(range(snippet_start, snippet_end));
 
            context_text = self._get_formatted_context(lines, snippet_start, snippet_end)
 
            snippets.append(Snippet(
                match_timestamp=line.timestamp,
                match_seconds=line.seconds,
                matched_keywords=matched_kw,
                context=context_text,
            ))
 
        return snippets
    
    def _get_matched_keywords(self, text:str, keyword_list:list[str]) -> list[str]:
        text_lower = text.lower()
        matched_keywords:list[str] = []
        for keyword in keyword_list:
            keyword_lower = keyword.lower()
            if keyword_lower in text_lower:
                matched_keywords.append(keyword_lower)
        return matched_keywords
    
    def _has_line_with_keyword_already_captured(self, captured_line_set: set[int], start:int, end:int):
        for index in range(start, end):
            if index in captured_line_set:
                return True
        return False
    
    def _get_formatted_context(self, lines, start, end):
        context_lines:list[str] = []
        for line in lines[start: end]:
            context_lines.append(f"[{line.timestamp}] {line.text}")
        return "\n".join(context_lines)