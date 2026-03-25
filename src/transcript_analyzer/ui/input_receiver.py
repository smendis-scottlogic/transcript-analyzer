import sys
from transcript_analyzer.config import Config

class InputReceiver:
    def __init__(self):
        config = Config()
        self.transcripts_dir = config.transcripts_dir
        self.videos_json = config.videos_json

    def print_header(self):
        print("\nTranscript Keyword Searcher")
        print("─" * 40)
        print(f"Transcripts : {self.transcripts_dir}")
        print(f"Videos file : {self.videos_json}")

    def get_user_input(self):
        print()
        user_query:str = input("What are you looking for? (Submit empty query to exit) → ").strip()
        if not user_query:
            print("No query entered. Exiting.")
            sys.exit(0)
        return user_query