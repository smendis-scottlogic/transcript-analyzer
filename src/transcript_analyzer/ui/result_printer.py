from transcript_analyzer.models.search_result import SearchResult


class ResultPrinter:
    """Formats and prints search results to stdout."""

    _RELEVANCE_ICON = {"high": "🟢", "medium": "🟡", "low": "🔴"}

    def print_results(self, query: str, all_results: dict[str, list[SearchResult]]) -> None:
        print(f"\n{'═' * 65}")
        print("  RESULTS")
        print(f"{'═' * 65}")
        print(f"  Query: \"{query}\"")
        print()

        any_found = False

        for filename, results in all_results.items():
            if not results:
                print(f"  📹  {filename}\n       No relevant matches found.\n")
                continue

            any_found = True
            print(f"  📹  {filename}  —  {len(results)} match(es)\n")

            for r in results:
                icon = self._RELEVANCE_ICON.get(r.relevance, "⚪")
                print(f"     {icon}  [{r.timestamp}]  {r.summary}")
                print(f"     🎬  Jump to video → {r.urls}")
                print()

        if not any_found:
            print("  No matches found across any transcript files.")

        print("═" * 65)

                