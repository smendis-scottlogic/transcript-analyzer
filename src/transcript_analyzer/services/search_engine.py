import os

from transcript_analyzer.config import Config
from transcript_analyzer.models.snippet import Snippet
from transcript_analyzer.models.video import Video
from transcript_analyzer.models.search_result import SearchResult
from transcript_analyzer.models.transcript_line import TranscriptLine
from transcript_analyzer.services.gemini_service import GeminiService
from transcript_analyzer.services.transcript_parser import TranscriptParser
from transcript_analyzer.services.transcript_searcher import TranscriptSearcher
from transcript_analyzer.utils.video_finder import VideoFinder
from transcript_analyzer.utils.url_builder import UrlBuilder
from transcript_analyzer.utils.time_utils import timestamp_to_seconds
from transcript_analyzer.exceptions import TranscriptParseError, GeminiAPIError, TranscriptsNotFoundError


class SearchEngine:
    """
    Coordinates the full search flow across all transcript files:
      1. Extract keywords from the user query (Gemini)
      2. For each transcript file:
           a. Parse into structured lines
           b. Search locally for keyword matches
           c. Send snippets to Gemini for timestamp confirmation
           d. Attach jumpable video URLs to each result
    """

    def __init__(self)-> None:
        config = Config()

        self._transcripts_dir     = config.transcripts_dir
        self._max_snippets_count  = config.max_snippets_count
        self._gemini_service      = GeminiService()
        self._transcript_parser   = TranscriptParser()
        self._transcript_searcher = TranscriptSearcher()
        self._url_builder         = UrlBuilder()
        self._video_filder    = VideoFinder()
        self._video_filder.load()

    def search(self, user_query: str) -> dict[str, list[SearchResult]]:
        """
        Run the full search pipeline for the given query.
        Returns a dict mapping filename → list of SearchResult.
        """
        keywords = self._get_keywords(user_query)
        files = self._get_transcript_files()


        all_snippets: dict[str, list[Snippet]] = {}
        for filename in files:
            snippets = self._get_all_sinppets(filename, keywords)
            if snippets:
                all_snippets[filename] = snippets
        
        all_results:list[dict] = []
        batches = self._split_snippets_into_batches(all_snippets)
        for batch in batches:
            results = self._analyze_batch(user_query, batch)
            if not results:
                continue
            all_results.extend(results)

        return self._format_search_results(all_results)

    # ── Private ────────────────────────────────────────────────────────────────
    def _get_keywords(self, user_query:str) ->list[str]:
        print(f"\n🔍  Extracting keywords for: '{user_query}'")
        keywords = self._gemini_service.extract_keywords(user_query)
        print(f"   Keywords: {keywords}")
        return keywords

    def _get_transcript_files(self) -> list[str]:
        if not os.path.isdir(self._transcripts_dir):
            return []
        
        supported_ext:tuple = self._transcript_parser.get_supported_extensions()
        files = os.listdir(self._transcripts_dir)

        supported_files: list[str] = []
        for file in files:
            if file.lower().endswith(supported_ext):
                supported_files.append(file)
        
        print(f"\n📂  Found {len(supported_files)} viable transcript file(s)")
        return supported_files

    def _get_all_sinppets(
        self,
        transcript: str,
        keywords: list[str]
    ) -> list[Snippet]:
        print(f"Processing {transcript}...")

        lines = self._get_all_lines(transcript)
        print(f"   Parsed {len(lines)} lines")

        snippets = self._transcript_searcher.find_snippets(lines, keywords)
        print(f"   Found {len(snippets)} matching snippet(s)")
        return snippets
               
    def _analyze_batch(
            self, 
            user_query:str, 
            batch:dict[str, list[Snippet]]
        ) -> list[dict]:
        try:
            results = self._gemini_service.analyse_snippets(batch, user_query)
        except GeminiAPIError as e:
            print(f"   ❌  Gemini error: {e}")
            return []
        return results

    def _split_snippets_into_batches(
        self,
        all_snippets: dict[str, list[Snippet]],
    ) -> list[dict[str, list[Snippet]]]:
        batches: list[dict[str, list[Snippet]]] = []
        current_batch: dict[str, list[Snippet]] = {}
        current_count = 0

        for filename, snippets in all_snippets.items():
            for snippet in snippets:
                if current_count >= self._max_snippets_count:
                    batches.append(current_batch)
                    current_batch = {}
                    current_count = 0
                current_batch.setdefault(filename, []).append(snippet)
                current_count += 1

        if current_batch:
            batches.append(current_batch)

        return batches

    def _get_video_file(self, transcript)->Video:
        video = self._video_filder.get_matching_video(transcript)
        if video:
            print(f"   🎬  Found match in videos.json for : \"{transcript}\"")
        else:
            print(f"   ⚠️   No matchs in videos.json for \"{transcript}\"")
        return video
    
    def _get_all_lines(self, transcript)->list[TranscriptLine]:
        try:
            filepath = os.path.join(self._transcripts_dir, transcript)
            lines = self._transcript_parser.parse(filepath)
            if not lines:
                print(f"   ⚠️   No lines found for \"{transcript}\"")
            return lines
        except TranscriptParseError as e:
            print(f"   ❌  Parse error: {e}")
            return []

    def _format_search_results(self, all_results:list[dict])->dict[str,list[SearchResult]]:
        search_results = {}
        for result in all_results:
            filename = result.get("filename")
            video = self._video_filder.get_matching_video(filename)
            secs = int(result.get("seconds") or timestamp_to_seconds(result.get("timestamp", "00:00:00")))
            urls = self._url_builder.get_urls(video, secs) if video else {}

            search_results.setdefault(filename, []).append(
                SearchResult(
                    timestamp=result.get("timestamp", "00:00:00"),
                    seconds=secs,
                    relevance=result.get("relevance", "low"),
                    summary=result.get("summary", ""),
                    urls=urls,
                )
            )        
        return search_results
    
    @staticmethod
    def _format_snippet_block(snippets: list[Snippet]) -> str:
        block = ""
        for idx, s in enumerate(snippets, 1):
            block += (
                f"\n--- Snippet {idx} (around {s.match_timestamp}) ---\n"
                f"{s.context}\n"
            )
        return block