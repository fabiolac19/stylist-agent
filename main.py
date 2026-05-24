"""CLI entrypoint for the stylist-agent MVP."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="AI personal stylist MVP")
    subparsers = parser.add_subparsers(dest="command", required=True)

    analyze = subparsers.add_parser("analyze", help="Analyze a clothing image with Gemini Vision")
    analyze.add_argument("image_path", help="Path to a local clothing image")
    analyze.add_argument("--save", action="store_true", help="Save the analyzed item to SQLite")

    subparsers.add_parser("wardrobe", help="View saved wardrobe items")

    outfits = subparsers.add_parser("outfits", help="Generate outfit recommendations")
    outfits.add_argument("--occasion", help="Filter by occasion, e.g. casual or work")
    outfits.add_argument("--season", help="Filter by season, e.g. summer or winter")
    outfits.add_argument("--limit", type=int, default=5, help="Maximum suggestions to return")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        from database.db import init_db

        init_db()

        if args.command == "analyze":
            return handle_analyze(args.image_path, save=args.save)
        if args.command == "wardrobe":
            return handle_wardrobe()
        if args.command == "outfits":
            return handle_outfits(args.occasion, args.season, args.limit)
    except ModuleNotFoundError as exc:
        print(
            f"Missing Python dependency: {exc.name}. Run `pip install -r requirements.txt`.",
            file=sys.stderr,
        )
        return 1
    except KeyError as exc:
        print(f"Missing metadata field: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"Unexpected error: {exc}", file=sys.stderr)
        return 1

    parser.print_help()
    return 1


def handle_analyze(image_path: str, *, save: bool) -> int:
    from agents.stylist_agent import StylistAgent
    from services.gemini_service import GeminiServiceError

    agent = StylistAgent()
    path = Path(image_path)
    try:
        metadata = agent.analyze_image(path)
    except GeminiServiceError as exc:
        print(f"Gemini error: {exc}", file=sys.stderr)
        return 1

    print_json(metadata)

    if save:
        saved = agent.save_item(metadata, image_path=path)
        print("\nSaved item:")
        print_json(saved)

    return 0


def handle_wardrobe() -> int:
    from agents.stylist_agent import StylistAgent

    agent = StylistAgent()
    print_json(agent.get_wardrobe())
    return 0


def handle_outfits(occasion: str | None, season: str | None, limit: int) -> int:
    from agents.stylist_agent import StylistAgent

    agent = StylistAgent()
    suggestions = agent.recommend_outfits(occasion=occasion, season=season, limit=limit)
    print_json([suggestion.to_dict() for suggestion in suggestions])
    return 0


def print_json(payload: object) -> None:
    print(json.dumps(payload, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    raise SystemExit(main())
