"""Application orchestration for the stylist MVP."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from database.db import get_db_session
from services.outfit_service import OutfitService, OutfitSuggestion
from tools.wardrobe_tools import create_wardrobe_item, list_wardrobe_items

if TYPE_CHECKING:
    from services.gemini_service import GeminiClothingService


class StylistAgent:
    """Coordinates Gemini analysis, wardrobe persistence, and recommendations."""

    def __init__(
        self,
        gemini_service: GeminiClothingService | None = None,
        outfit_service: OutfitService | None = None,
    ) -> None:
        self.gemini_service = gemini_service
        self.outfit_service = outfit_service or OutfitService()

    def analyze_image(self, image_path: str | Path) -> dict[str, str]:
        from services.gemini_service import GeminiClothingService

        service = self.gemini_service or GeminiClothingService()
        return service.analyze_clothing_image(image_path)

    def save_item(self, metadata: dict[str, str], image_path: str | Path | None = None) -> dict[str, object]:
        with get_db_session() as session:
            item = create_wardrobe_item(
                session,
                item_type=metadata["item_type"],
                primary_color=metadata["primary_color"],
                style=metadata["style"],
                occasion=metadata["occasion"],
                season=metadata["season"],
                image_path=str(image_path) if image_path else None,
            )
            return item.to_dict()

    def get_wardrobe(self) -> list[dict[str, object]]:
        with get_db_session() as session:
            return [item.to_dict() for item in list_wardrobe_items(session)]

    def recommend_outfits(
        self,
        *,
        occasion: str | None = None,
        season: str | None = None,
        limit: int = 5,
    ) -> list[OutfitSuggestion]:
        with get_db_session() as session:
            items = list_wardrobe_items(session)
            return self.outfit_service.generate_suggestions(
                items,
                occasion=occasion,
                season=season,
                limit=limit,
            )
