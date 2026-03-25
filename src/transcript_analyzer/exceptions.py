class TranscriptParseError(Exception):
    """Raised when a transcript file cannot be parsed."""
    pass


class GeminiAPIError(Exception):
    """Raised when a Gemini API call fails."""
    pass


class VideoNotFoundError(Exception):
    """Raised when no matching video is found in videos.json."""
    pass

class VideoFileError(Exception):
    """Raised when videos.json file is missing."""
    pass


class ConfigError(Exception):
    """Raised when required configuration is missing."""
    pass

class TranscriptsNotFoundError(Exception):
    """Raised when transcripts files not found"""
    pass