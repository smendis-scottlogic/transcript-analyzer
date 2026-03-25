import json
import re
import time
 
from google import genai
from google.genai import types
 
from transcript_analyzer.models.snippet import Snippet
from transcript_analyzer.exceptions import GeminiAPIError
from transcript_analyzer.config import Config
 
 
class GeminiService:
    """
    Wraps all Google Gemini API calls.
    """
 
    # Free tier: 10 requests/min — pause between calls to stay safe
    _RATE_LIMIT_PAUSE = 1.0
 
    def __init__(self) -> None:
        config = Config()
        self._model  = config.gemini_model
        self._client = genai.Client()
 
    def extract_keywords(self, user_query: str) -> list[str]:
        """
        Ask Gemini to extract search keywords from a plain-text query.
        Returns a list of keyword strings.
        """
        print("Sending user query to Gemini for finding keywords...")
        raw = self._call(
            system_prompt=(
                "You are a search keyword extractor. "
                "Given a plain-text search query, return a JSON array of the most "
                "useful keywords and short phrases to search for in a video transcript. "
                "Include synonyms, related terms, and common abbreviations. "
                "Return ONLY a raw JSON array of strings — no explanation, no markdown."
            ),
            user_prompt=f"Search query: {user_query}",
        )
        return json.loads(self._clean_json(raw))
        # return ['Bootstrap', 'Bootstrap framework', 'web framework', 'CSS framework', 'frontend framework', 'responsive design', 'HTML', 'CSS', 'JavaScript', 'UI framework', 'UI kit', 'web development', 'front-end development', 'bootstrapping', 'self-funded', 'startup', 'entrepreneurship', 'lean startup', 'boot', 'booting', 'system boot', 'startup process']
 
    def analyse_snippets(self, snippet_batch: dict[str, list[Snippet]], original_query: str) -> list[dict]:
        """
        Send a batch of transcript snippets to Gemini and get back confirmed timestamps.
        Returns a list of dicts with keys: timestamp, seconds, relevance, summary.
        """
        snippet_block = self._format_multi_file_block(snippet_batch)
        
        time.sleep(self._RATE_LIMIT_PAUSE) # To avoid rate limiting

        print("Sending snippets to Gemini for analysis...")

        raw = self._call(
            system_prompt=(
                "You are a video transcript analyst. "
                "Given a user's original search query and snippets from multiple transcript files, "
                "identify the exact timestamp where the topic is discussed. "
                "Return ONLY the top 5 most relevant results across all files. "
                "Rank by relevance to the query — do not just pick the first 5. "
                "Return a JSON array. Each element must have:\n"
                "  - filename: string (the transcript file the match came from)\n"
                "  - timestamp: string (HH:MM:SS)\n"
                "  - seconds: integer (total seconds, e.g. 83 for 00:01:23)\n"
                "  - relevance: 'high' | 'medium' | 'low'\n"
                "  - summary: one sentence describing what is said at that moment\n"
                "Return ONLY a raw JSON array — no explanation, no markdown."
            ),
            user_prompt=(
                f"Original search query: \"{original_query}\"\n\n"
                f"Transcript snippets: \n{snippet_block}"
            )
        )
        return json.loads(self._clean_json(raw))
        # return [{'filename': 'E2E walk through.vtt', 'timestamp': '00:23:09', 'seconds': 1389, 'relevance': 'high', 'summary': 'The speaker discusses an option to include a bootstrap token and mentions unchecking the web session bootstrap.'}, {'filename': 'E2E walk through.vtt', 'timestamp': '00:23:45', 'seconds': 1425, 'relevance': 'high', 'summary': 'The speaker suggests that the web session bootstrap should be unchecked by default, requiring specific user action to select it.'}, {'filename': 'E2E walk through.vtt', 'timestamp': '00:24:12', 'seconds': 1452, 'relevance': 'high', 'summary': 'It is stated that when a bootstrap token is available, the session bootstrap should not be checked.'}, {'filename': 'E2E walk through.vtt', 'timestamp': '00:25:11', 'seconds': 1511, 'relevance': 'high', 'summary': "The speaker explains a problem where the system transitions to an Exchange ID token or bootstrap token, but the 'include bootstrap token' checkbox is not checked."}, {'filename': 'E2E walk through.vtt', 'timestamp': '00:18:33', 'seconds': 1113, 'relevance': 'medium', 'summary': 'The speaker mentions that someone has started doing the bootstrap session, implying work related to it.'}]
    
    # ── Private helpers ────────────────────────────────────────────────────────

    def _call(self, system_prompt: str, user_prompt: str) -> str:
        """Make a single Gemini API call and return the raw text response."""
        try:
            response = self._client.models.generate_content(
                model=self._model,
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    max_output_tokens=2048,
                    temperature=0.2,
                ),
            )
            return response.text.strip()
        except Exception as e:
            raise GeminiAPIError(f"Gemini API call failed: {e}") from e
 
    @staticmethod
    def _clean_json(raw: str) -> str:
        """Strip accidental markdown fences from model output."""
        raw = re.sub(r"^```[a-z]*\n?", "", raw.strip())
        raw = re.sub(r"\n?```$", "", raw)
        return raw.strip()
    
    @staticmethod
    def _format_multi_file_block(all_snippets: dict[str, list[Snippet]]) -> str:
        """Format snippets from all files into a single labelled block."""
        block = ""
        for filename, snippets in all_snippets.items():
            block += f"\n=== File: {filename} ===\n"
            for idx, snippet in enumerate(snippets, 1):
                block += (
                    f"--- Snippet {idx} (around {snippet.match_timestamp}) ---\n"
                    f"{snippet.context}\n"
                )
        return block