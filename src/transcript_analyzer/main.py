import sys
 
from .exceptions import ConfigError, GeminiAPIError, TranscriptParseError
from transcript_analyzer.services.gemini_service import GeminiService
from transcript_analyzer.services.transcript_parser import TranscriptParser
from transcript_analyzer.services.transcript_searcher import TranscriptSearcher
from transcript_analyzer.utils.video_finder import VideoFinder
from transcript_analyzer.services.search_engine import SearchEngine
from transcript_analyzer.ui.result_printer import ResultPrinter
from transcript_analyzer.utils.url_builder import UrlBuilder
from transcript_analyzer.ui.input_receiver import InputReceiver

def main() -> None:
    input_receiver = InputReceiver()
    result_printer = ResultPrinter()
    orchestrator = SearchEngine()
 
    input_receiver.print_header()

    while True:
        user_query = input_receiver.get_user_input()
        try:
            results = orchestrator.search(user_query)
            result_printer.print_results(user_query, results)
        except Exception as e:
            print(f"\n❌  Error: {e}")


if __name__ == "__main__":
    main()