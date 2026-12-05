"""Test Jinja rendering and escaping even when Flask is unavailable offline."""

from copy import deepcopy

from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.config import ROOT
from app.preferences import normalize_preferences
from app.recommendations import cart_preview_url, rank_recommendations


def environment():
    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=select_autoescape(["html"]))
    env.globals["url_for"] = lambda endpoint, filename: "/static/" + filename
    return env


def test_landing_template_renders_csrf_input():
    html = (
        environment()
        .get_template("index.html")
        .render(csrf_token="example-csrf", form_nonce="example-nonce", error=None, form={})
    )
    assert 'name="csrf_token" value="example-csrf"' in html
    assert 'name="form_nonce" value="example-nonce"' in html
    assert 'name="flavor_notes"' in html
    assert 'name="extra_notes"' not in html
    assert "Find three coffees that suit your taste." in html


def test_results_template_three_ranked_cards_and_api_link(catalog):
    prefs = normalize_preferences(
        {"roast_level": "light", "brew_method": "pour-over", "style_preference": "bright"}
    )
    results = rank_recommendations(prefs, catalog)
    html = (
        environment()
        .get_template("results.html")
        .render(
            result={
                "response_id": "example0001",
                "preferences": prefs.public_dict(),
                "recommendations": results,
            },
            add_all_url=cart_preview_url(results),
        )
    )
    assert html.count('class="product-card"') == 3
    assert 'href="/api/recommendations/example0001"' in html
    assert "Sunbeam Citrus" in html
    assert "The coffees and prices come from a sample catalog." in html
    assert html.count('class="score-breakdown"') == 3
    assert "Score breakdown" in html
    assert "Coffee style" in html
    assert "Brewing method" in html
    assert "Ranked by your preferences." in html


def test_product_data_escaped_in_result(catalog):
    prefs = normalize_preferences({"roast_level": "light"})
    results = rank_recommendations(prefs, catalog)
    injection = '<img src=x onerror="alert(1)">'
    hacked = deepcopy(results)
    hacked[0]["title"] = injection
    html = (
        environment()
        .get_template("results.html")
        .render(
            result={
                "response_id": "example0001",
                "preferences": prefs.public_dict(),
                "recommendations": hacked,
            },
            add_all_url=cart_preview_url(hacked),
        )
    )
    assert injection not in html
    assert "&lt;img" in html


def test_decaf_example_scores_and_disclosure(catalog):
    prefs = normalize_preferences(
        {
            "brew_method": "pour-over",
            "roast_level": "light",
            "flavor_notes": ["citrus"],
            "caffeine_level": "decaf",
            "style_preference": "bright",
        }
    )
    results = rank_recommendations(prefs, catalog)
    assert [(p["title"], p["score"]) for p in results] == [
        ("Mistline Decaf", 17),
        ("Evening Decaf", 3),
        ("Midnight Decaf", 3),
    ]
    assert results[0]["score_breakdown"] == {
        "roast_level": 5,
        "brew_method": 4,
        "flavor_notes": 3,
        "caffeine_level": 3,
        "style_preference": 2,
    }
