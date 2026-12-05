"""Traceable and deterministic coffee scoring with strict caffeine eligibility."""

from __future__ import annotations

from typing import Any
from urllib.parse import quote

from .preferences import Preferences

ALGORITHM_VERSION = "weighted-v2"
WEIGHTS = {
    "roast_level": 5,
    "brew_method": 4,
    "caffeine_level": 3,
    "milk_preference": 2,
    "flavor_note": 3,
    "style_preference": 2,
}


def score_product(product: dict[str, Any], prefs: Preferences) -> tuple[int, dict[str, int], list[str]]:
    traits = product["traits"]
    breakdown: dict[str, int] = {}
    reasons: list[str] = []
    for key in ("roast_level", "brew_method", "caffeine_level", "milk_preference"):
        choice = getattr(prefs, key)
        if choice and choice in traits[key]:
            breakdown[key] = WEIGHTS[key]
            explanations = {
                "roast_level": f"your {choice} roast preference",
                "brew_method": f"your {choice} brewing method",
                "caffeine_level": f"your {choice} caffeine preference",
                "milk_preference": f"your {choice} milk preference",
            }
            reasons.append(explanations[key])
    matches = sorted(set(prefs.flavor_notes).intersection(traits["flavor_notes"]))
    if matches:
        breakdown["flavor_notes"] = len(matches) * WEIGHTS["flavor_note"]
        reasons.append("flavors you enjoy: " + ", ".join(matches))
    # This is an explicit survey choice, NOT sentiment inferred from private notes.
    if prefs.style_preference and product["style"] == prefs.style_preference:
        breakdown["style_preference"] = WEIGHTS["style_preference"]
        reasons.append(f"your chosen {prefs.style_preference} coffee style")
    return sum(breakdown.values()), breakdown, reasons


def _join_words(items: list[str]) -> str:
    if len(items) <= 2:
        return " and ".join(items)
    return ", ".join(items[:-1]) + ", and " + items[-1]


def _describe_match(product: dict[str, Any], prefs: Preferences, breakdown: dict[str, int]) -> str:
    """Describe only the structured preferences that contributed to the score."""
    if not breakdown:
        return "An alternative to explore, though none of your selected preferences match."

    adjectives = []
    if "style_preference" in breakdown:
        adjectives.append(prefs.style_preference)
    if "roast_level" in breakdown:
        adjectives.append(f"{prefs.roast_level}-roast")
    noun = "coffee"
    if "caffeine_level" in breakdown:
        if prefs.caffeine_level == "decaf":
            noun = "decaf"
        elif prefs.caffeine_level == "high-caffeine":
            adjectives.append("high-caffeine")
    description = "A " + (", ".join(adjectives) + " " if adjectives else "") + noun

    details = []
    if "flavor_notes" in breakdown:
        notes = sorted(set(prefs.flavor_notes).intersection(product["traits"]["flavor_notes"]))
        details.append(_join_words(notes) + " notes")
    if "caffeine_level" in breakdown and prefs.caffeine_level == "regular":
        details.append("regular caffeine")
    if details:
        description += " with " + _join_words(details)

    uses = []
    if "brew_method" in breakdown:
        uses.append(
            {
                "pour-over": "pour-over brewing",
                "drip": "drip brewing",
                "espresso": "making espresso",
                "french press": "French press brewing",
                "cold brew": "making cold brew",
                "more than one": "multiple brewing methods",
            }[prefs.brew_method]
        )
    if "milk_preference" in breakdown:
        uses.append(
            {
                "black": "drinking black",
                "dairy": "serving with dairy milk",
                "non-dairy": "serving with non-dairy milk",
                "other": "your preferred way of serving coffee",
            }[prefs.milk_preference]
        )
    if uses:
        description += (", suited to " if adjectives or details or noun == "decaf" else " suited to ")
        description += _join_words(uses)
    return description + "."


def cart_preview_url(products: list[dict[str, Any]], *, store_base: str = "https://shop.example") -> str:
    """Illustrative Shopify cart permalink, not a working store integration."""
    variant_items = ",".join(f"{p['variant_id']}:1" for p in products)
    return f"{store_base}/cart/{variant_items}?storefront=true"


def product_preview_url(product: dict[str, Any], *, store_base: str = "https://shop.example") -> str:
    return f"{store_base}/products/{quote(product['handle'], safe='')}"


def rank_recommendations(prefs: Preferences, catalog: list[dict[str, Any]]) -> list[dict[str, Any]]:
    evaluated = []
    for product in catalog:
        if not product["active"]:
            continue
        # A caffeine choice is a compatibility requirement, not a small ranking bonus.
        if prefs.caffeine_level and prefs.caffeine_level not in product["traits"]["caffeine_level"]:
            continue
        score, breakdown, reasons = score_product(product, prefs)
        evaluated.append((score, product["title"].casefold(), product["key"], product, breakdown, reasons))
    if len(evaluated) < 3:
        raise ValueError("At least three caffeine-compatible active products are required.")
    evaluated.sort(key=lambda entry: (-entry[0], entry[1], entry[2]))
    selected = []
    for position, (score, _, _, product, breakdown, _reasons) in enumerate(evaluated[:3], 1):
        description = _describe_match(product, prefs, breakdown)
        selected.append(
            {
                "rank": position,
                "product_key": product["key"],
                "title": product["title"],
                "handle": product["handle"],
                "price": product["price"],
                "variant_id": product["variant_id"],
                "palette": product["palette"],
                "style": product["style"],
                "score": score,
                "match_quality": "matched" if score else "exploratory",
                "score_breakdown": breakdown,
                "why": description,
                "cart_preview_url": cart_preview_url([product]),
                "product_preview_url": product_preview_url(product),
            }
        )
    return selected
