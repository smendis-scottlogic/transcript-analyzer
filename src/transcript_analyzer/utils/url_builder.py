import re
from urllib.parse import urlparse, parse_qs, unquote, quote, urlunparse

from transcript_analyzer.models.video import Video


class UrlBuilder:
    """Builds jumpable timestamped URLs for different video platforms."""

    def get_urls(self, video: Video, seconds: int) -> dict[str, str]:
        """
        Return a dict of labelled jumpable URLs for the given video at the
        given position in seconds.

        Supports: Microsoft Teams, SharePoint, YouTube, and generic URLs.
        """
        link = video.link

        if "teams.microsoft.com" in link:
            return self._teams_urls(link, seconds)
        elif "youtube.com" in link or "youtu.be" in link:
            return self._youtube_url(link, seconds)
        elif "sharepoint.com" in link:
            return self._sharepoint_url(link, seconds)
        else:
            return self._generic_url(link, seconds)

    # ── Platform-specific builders ─────────────────────────────────────────────

    def _teams_urls(self, link: str, seconds: int) -> dict[str, str]:
        # Extract the real SharePoint .mp4 from the fileUrl query param
        parsed = urlparse(link)
        params = parse_qs(parsed.query)
        file_url = params.get("fileUrl", [None])[0]

        if file_url:
            file_url = unquote(file_url)
            file_url = re.sub(r"\?.*$", "", file_url)  # strip ?web=1 etc.
            passed_new = urlparse(file_url)
            passed_new = passed_new._replace(path=quote(passed_new.path))
            file_url = urlunparse(passed_new)
            return f"{file_url}#t={seconds}"
        else:
            sep = "&" if "?" in link else "?"
            return f"{link}{sep}st={seconds}"

    def _youtube_url(self, link: str, seconds: int) -> dict[str, str]:
        sep = "&" if "?" in link else "?"
        return f"{link}{sep}t={seconds}"

    def _sharepoint_url(self, link: str, seconds: int) -> dict[str, str]:
        base = re.sub(r"#.*$", "", link)
        return f"{base}#t={seconds}"

    def _generic_url(self, link: str, seconds: int) -> dict[str, str]:
        base = re.sub(r"#.*$", "", link)
        return f"{base}#t={seconds}"