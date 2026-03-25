import os
import re
from transcript_analyzer.exceptions import TranscriptParseError
from transcript_analyzer.models.transcript_line import TranscriptLine
from transcript_analyzer.utils.time_utils import timestamp_to_seconds

class TranscriptParser:
    """
    Parses transcript files (.vtt, .srt, .txt) into a list of TranscriptLine
    objects, each carrying a timestamp, seconds offset, and spoken text.
    """

    _supported_ext:tuple = (".txt", ".srt", ".vtt")
 
    def parse(self, filepath: str) -> list[TranscriptLine]:
        """Parse a transcript file and return structured lines."""
        if not os.path.exists(filepath):
            raise TranscriptParseError(f"File not found: {filepath}")
 
        ext = os.path.splitext(filepath)[1].lower()
 
        if ext not in self._supported_ext:
            raise TranscriptParseError(
                f"Unsupported file type '{ext}'. "
                f"Supported: {', '.join(self._supported_ext)}"
            )
 
        with open(filepath, "r", encoding="utf-8") as f:
            raw = f.readlines()
 
        match ext:
            case ".srt" | ".vtt":
                return self._parse_srt_vtt(raw)
            case _:
                return self._parse_plain_txt(raw)
    
    def get_supported_extensions(self) -> tuple:
        return self._supported_ext
 
    # ── Private helpers ────────────────────────────────────────────────────────
   
    def _parse_srt_vtt(self, raw: list[str]) -> list[TranscriptLine]:
        lines = []
        i = 0
 
        while i < len(raw):
            line = raw[i].strip()
            ts_match = re.match(r"(\d{1,2}:\d{2}:\d{2})[,.]?\d*\s*-->", line)
 
            if ts_match:
                timestamp = ts_match.group(1)
                seconds   = timestamp_to_seconds(timestamp)
                text_parts = []
                i += 1
 
                while i < len(raw) and raw[i].strip():
                    # Strip VTT cue tags e.g. <00:00:01.000><c>word</c>
                    clean = re.sub(r"<[^>]+>", "", raw[i].strip())
                    if clean:
                        text_parts.append(clean)
                    i += 1
 
                text = " ".join(text_parts)
                if text:
                    lines.append(TranscriptLine(
                        timestamp=timestamp,
                        seconds=seconds,
                        text=text,
                    ))
 
            i += 1
 
        return lines
    
    def _parse_plain_txt(self, raw: list[str]) -> list[TranscriptLine]:
        lines = []
 
        for raw_line in raw:
            raw_line = raw_line.strip()
            if not raw_line:
                continue
 
            match = re.match(r"[\[\(]?(\d{1,2}:\d{2}:\d{2})[\]\)]?\s+(.*)", raw_line)
            if match:
                timestamp = match.group(1)
                text      = match.group(2).strip()
                seconds   = self._timestamp_to_seconds(timestamp)
                lines.append(TranscriptLine(
                    timestamp=timestamp,
                    seconds=seconds,
                    text=text,
                ))
            elif lines:
                # Continuation line — append to previous entry
                lines[-1].text += " " + raw_line
    