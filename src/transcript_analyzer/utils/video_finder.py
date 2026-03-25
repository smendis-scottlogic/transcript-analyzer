import json
import os
import re

from transcript_analyzer.models.video import Video
from transcript_analyzer.exceptions import VideoNotFoundError, VideoFileError
from transcript_analyzer.config import Config


class VideoFinder:
    """Loads videos.json and provides lookup by title."""        

    def __init__(self) -> None:
        config = Config()
        self._path = config.videos_json
        self._videos: dict[str, Video] = {}

    def load(self) -> None:
        """Read videos.json and index entries by lowercase title."""
        if not os.path.exists(self._path):
            raise VideoFileError(f"{self._path} not found.")

        with open(self._path, "r", encoding="utf-8") as file:
            raw: list[dict] = json.load(file)

        for entry in raw:
            if entry.get("transcript") and entry.get("link"):
                index:str = self._get_video_index_by_transcript(entry["transcript"])
                video:Video = Video(
                    entry["transcript"],
                    entry["link"]
                )
        self._videos = { index : video }

    def get_matching_video(self, transcript: str) -> Video | None:
        """
        Look up a video by transcript.
        Returns None if not found.
        """
        index:str = self._get_video_index_by_transcript(transcript)
        return self._videos.get(index)

    def _get_video_index_by_transcript(self, name:str) -> str:
        cleaned = re.sub(r"[^a-zA-Z0-9]+", "", name)
        return cleaned.strip().lower()