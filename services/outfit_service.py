"""Simple rule-based outfit recommendation service."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

from database.models import WardrobeItem

TOP_TYPES = {"shirt", "t-shirt", "tee", "blouse", "sweater", "hoodie", "jacket", "top"}
BOTTOM_TYPES = {"pants", "jeans", "trousers", "skirt", "shorts"}
ONE_PIECE_TYPES = {"dress", "jumpsuit", "romper"}
SHOE_TYPES = {"shoes", "sneakers", "boots", "heels", "sandals", "loafers"}
NEUTRAL_COLORS = {"black", "white", "gray", "grey", "navy", "beige", "brown", "cream", "denim"}


@dataclass(frozen=True)
class OutfitSuggestion:
    title: str
    items: list[WardrobeItem]
    reason: str

    def to_dict(self) -> dict[str, object]:
        return {
            "title": self.title,
            "items": [item.to_dict() for item in self.items],
            "reason": self.reason,
        }


class OutfitService:
    """Generate compatible outfits from stored wardrobe items.

    This MVP uses deterministic rules rather than another model call. The logic
    is deliberately simple and explainable: match on occasion/season/style and
    prefer neutral color pairings.
    """

    def generate_suggestions(
        self,
        items: list[WardrobeItem],
        *,
        occasion: str | None = None,
        season: str | None = None,
        limit: int = 5,
    ) -> list[OutfitSuggestion]:
        if not items:
            return []

        filtered = self._filter_items(items, occasion=occasion, season=season)
        suggestions = self._build_outfits(filtered)
        return suggestions[:limit]

    def _filter_items(
        self,
        items: list[WardrobeItem],
        *,
        occasion: str | None,
        season: str | None,
    ) -> list[WardrobeItem]:
        filtered = items
        if occasion:
            needle = occasion.lower().strip()
            filtered = [item for item in filtered if needle in item.occasion.lower()]
        if season:
            needle = season.lower().strip()
            filtered = [
                item
                for item in filtered
                if needle in item.season.lower() or "all" in item.season.lower()
            ]
        return filtered

    def _build_outfits(self, items: list[WardrobeItem]) -> list[OutfitSuggestion]:
        tops = [item for item in items if item.item_type.lower() in TOP_TYPES]
        bottoms = [item for item in items if item.item_type.lower() in BOTTOM_TYPES]
        one_pieces = [item for item in items if item.item_type.lower() in ONE_PIECE_TYPES]
        shoes = [item for item in items if item.item_type.lower() in SHOE_TYPES]

        suggestions: list[OutfitSuggestion] = []

        for top in tops:
            for bottom in bottoms:
                outfit_items = [top, bottom]
                matching_shoe = self._best_shoe_for(outfit_items, shoes)
                if matching_shoe:
                    outfit_items.append(matching_shoe)
                suggestions.append(self._make_suggestion(outfit_items))

        for one_piece in one_pieces:
            outfit_items = [one_piece]
            matching_shoe = self._best_shoe_for(outfit_items, shoes)
            if matching_shoe:
                outfit_items.append(matching_shoe)
            suggestions.append(self._make_suggestion(outfit_items))

        return sorted(suggestions, key=self._score_suggestion, reverse=True)

    def _best_shoe_for(
        self,
        outfit_items: list[WardrobeItem],
        shoes: list[WardrobeItem],
    ) -> WardrobeItem | None:
        if not shoes:
            return None
        return max(shoes, key=lambda shoe: self._compatibility_score(outfit_items + [shoe]))

    def _make_suggestion(self, items: list[WardrobeItem]) -> OutfitSuggestion:
        item_names = ", ".join(f"{item.primary_color} {item.item_type}" for item in items)
        shared_occasion = self._most_common([item.occasion for item in items])
        shared_style = self._most_common([item.style for item in items])
        return OutfitSuggestion(
            title=f"{shared_style.title()} {shared_occasion.title()} Outfit",
            items=items,
            reason=f"Combines {item_names}; selected for compatible style, occasion, and colors.",
        )

    def _score_suggestion(self, suggestion: OutfitSuggestion) -> int:
        return self._compatibility_score(suggestion.items)

    def _compatibility_score(self, items: list[WardrobeItem]) -> int:
        score = 0
        for left, right in combinations(items, 2):
            if left.occasion.lower() == right.occasion.lower():
                score += 3
            if left.season.lower() == right.season.lower() or "all" in {
                left.season.lower(),
                right.season.lower(),
            }:
                score += 2
            if left.style.lower() == right.style.lower():
                score += 2
            if self._colors_compatible(left.primary_color, right.primary_color):
                score += 1
        return score

    @staticmethod
    def _colors_compatible(left: str, right: str) -> bool:
        left_color = left.lower()
        right_color = right.lower()
        return left_color == right_color or left_color in NEUTRAL_COLORS or right_color in NEUTRAL_COLORS

    @staticmethod
    def _most_common(values: list[str]) -> str:
        if not values:
            return "simple"
        return max(set(values), key=values.count)
