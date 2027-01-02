import itertools
import json
import re

import pytest

from src.exporting import build_export_json, pack_to_markdown
from src.generator import (
    ContentPack,
    build_generation_prompt,
    classify_creator_notes,
    deduplicate_text,
    generate_content_pack,
)
from src.ui_state import reset_app_state


def sample_brief(**overrides):
    brief = {
        "product_name": "Wireless Bluetooth Earbuds",
        "category": "Tech Accessories",
        "features": ["Bluetooth connectivity", "Charging case included", "Compact design"],
        "price": "",
        "audience": "students and commuters",
        "language": "Taglish",
        "content_style": "Honest Product Review",
        "angle": "Honest product overview",
        "tone": "Friendly and natural",
        "creator_notes": "No personal experience yet. Avoid unsupported claims.",
    }
    brief.update(overrides)
    return brief


def all_visible_copy(pack):
    return " ".join(
        str(item)
        for key in ("hooks", "scripts", "shot_list", "captions", "calls_to_action", "hashtags")
        for item in pack.get(key, [])
    )


def test_required_sections_and_no_model_required():
    pack, source = generate_content_pack(sample_brief())
    ContentPack(**pack)
    assert len(pack["hooks"]) == 5
    assert len(pack["scripts"]) == 3
    assert len(pack["shot_list"]) >= 5
    assert len(pack["captions"]) == 3
    assert len(pack["calls_to_action"]) == 3
    assert "Offline demo" in source


def test_creator_caveat_appears_in_script_body_and_caption_and_bans_stay_hidden():
    brief = sample_brief(
        product_name="Resistance Bands",
        category="Fitness Accessories",
        features=["Heavy resistance band", "Textured grip", "Carry pouch included"],
        creator_notes="Mention that heavy bands feel tight on larger ankles; do not claim muscle-gain timelines or medical rehab benefits",
    )
    pack, _ = generate_content_pack(brief)
    body = re.search(r"BODY:\s*(.*?)(?=\n\nCLOSING:|$)", pack["scripts"][0], re.S).group(1)
    assert "heavy bands feel tight on larger ankles" in body
    assert "heavy bands feel tight on larger ankles" in pack["captions"][0]
    visible = all_visible_copy(pack).casefold()
    assert "muscle-gain timelines" not in visible
    assert "medical rehab benefits" not in visible


def test_creator_notes_classify_compound_caveats_and_labelled_claim_restrictions():
    notes = (
        "Mention that heavy bands feel tight on larger ankles, and the grip can feel rough on bare skin; "
        "do not claim muscle-gain timelines or medical rehab benefits; "
        "Claims to avoid: FDA approval, unverified ANC, or medical cures"
    )
    parsed = classify_creator_notes(notes)
    assert parsed["caveats"] == [
        "heavy bands feel tight on larger ankles",
        "the grip can feel rough on bare skin",
    ]
    assert any("muscle-gain timelines" in item for item in parsed["restrictions"])
    assert any("FDA approval" in item for item in parsed["restrictions"])
    assert any("unverified ANC" in item for item in parsed["restrictions"])
    assert any("medical cures" in item for item in parsed["restrictions"])


def test_creator_notes_are_passed_to_prompt_contract():
    prompt = build_generation_prompt(
        sample_brief(creator_notes="Heavy bands feel tight on larger ankles; do not claim rehab benefits")
    )
    assert "Heavy bands feel tight on larger ankles" in prompt["user"]
    assert "rehab benefits" in prompt["user"]
    assert "strict negative constraint" in prompt["system"]
    assert "price/promo" in prompt["system"].casefold()


def test_scripts_do_not_repeat_the_same_body_sentence_or_block():
    pack, _ = generate_content_pack(sample_brief())
    for script in pack["scripts"]:
        body = re.search(r"BODY:\s*(.*?)(?=\n\nCLOSING:|$)", script, re.S).group(1)
        sentences = re.split(r"(?<=[.!?])\s+", body)
        normalized = [re.sub(r"\W+", " ", s.casefold()).strip() for s in sentences if s.strip()]
        assert len(normalized) == len(set(normalized))


def test_no_sequential_openers_or_internal_disclaimers_leak():
    pack, _ = generate_content_pack(sample_brief())
    creator_copy = all_visible_copy(pack).casefold()
    for phrase in ["sunod,", "next,", "no personal-use claims muna", "product-information overview ito", "do not simulate first-hand use"]:
        assert phrase not in creator_copy
    shot_copy = " ".join(pack["shot_list"]).casefold()
    for phrase in ["do not", "huwag", "i-frame", "unverified result"]:
        assert phrase not in shot_copy


def test_shot_list_has_no_i_frame_shorthand_and_has_clear_b_roll_directions():
    pack, _ = generate_content_pack(sample_brief(angle="Product demonstration"))
    shot_copy = " ".join(pack["shot_list"]).casefold()
    assert "i-frame" not in shot_copy
    assert "b-roll" in shot_copy
    assert "close-up" in shot_copy
    assert "on-screen" in shot_copy or "overlay" in shot_copy
    assert any("packaging" in item.casefold() for item in pack["shot_list"])


def test_deduplicate_text_removes_repeated_sentence():
    value = "BODY: Based sa details, listed ang features. Based sa details, listed ang features. Unique closing thought."
    result = deduplicate_text(value)
    assert result.count("Based sa details") == 1
    assert "Unique closing thought" in result


def test_all_verified_features_appear_in_each_script_and_mid_sentence_casing_is_normalized():
    features = [
        "Bluetooth 5.3 wireless connection",
        "Compact charging case with LED indicator",
        "USB-C charging port",
        "Dual microphone support",
    ]
    pack, _ = generate_content_pack(sample_brief(features=features, content_style="Product Showcase"))
    for script in pack["scripts"]:
        lowered = script.casefold()
        for feature in features:
            assert feature.casefold() in lowered
    # Normal title-cased product phrases should be lowercased when embedded mid-sentence.
    combined = " ".join(pack["scripts"])
    assert "bluetooth 5.3 wireless connection" in combined
    assert "compact charging case with LED indicator" in combined
    assert "Compact charging case" not in combined
    # Acronyms remain readable.
    assert "USB-C" in combined


def test_all_styles_and_angles_change_the_output():
    styles = ["Honest Product Review", "Problem-Solution", "Product Showcase", "Feature Breakdown", "Budget Finds / Budol Finds"]
    angles = ["Honest product overview", "Product demonstration", "Problem → solution", "Comparison", "Gift idea"]
    style_packs = [generate_content_pack(sample_brief(content_style=style))[0] for style in styles]
    angle_packs = [generate_content_pack(sample_brief(angle=angle))[0] for angle in angles]
    for section in ["hooks", "scripts", "shot_list", "captions"]:
        assert len({tuple(pack[section]) for pack in style_packs}) == len(styles), section
    for section in ["hooks", "scripts", "shot_list", "captions", "calls_to_action"]:
        assert len({tuple(pack[section]) for pack in angle_packs}) == len(angles), section


def test_tones_change_creator_copy():
    tones = ["Friendly and natural", "Practical and informative", "Playful but honest", "Calm and straightforward"]
    packs = [generate_content_pack(sample_brief(tone=tone))[0] for tone in tones]
    for section in ["hooks", "scripts", "captions", "calls_to_action"]:
        assert len({tuple(pack[section]) for pack in packs}) == len(tones), section


def test_price_is_included_in_script_and_caption_when_supplied_and_omitted_when_blank():
    supplied_price = '₱649 "bundle promo"'
    brief = sample_brief(price=supplied_price)
    pack, _ = generate_content_pack(brief)
    assert supplied_price in " ".join(pack["scripts"])
    assert supplied_price in " ".join(pack["captions"])

    blank_pack, _ = generate_content_pack(sample_brief(price=""))
    blank_text = all_visible_copy(blank_pack)
    assert "₱649" not in blank_text
    assert '"bundle promo"' not in blank_text


def test_price_currency_and_quotes_round_trip_cleanly_in_json_export():
    from src.exporting import build_export_json

    price = '₱649 "bundle promo"'
    brief = sample_brief(price=price)
    pack, source = generate_content_pack(brief)
    exported = build_export_json(brief, pack, source)
    parsed = json.loads(exported)
    assert parsed["brief"]["price"] == price
    assert price in parsed["content_pack"]["scripts"][2]


def test_forbidden_claims_are_absent_from_every_section_and_export():
    brief = sample_brief(
        product_name="Resistance Band Set",
        features=["Latex resistance bands", "Door anchor included", "Carry pouch included"],
        price='₱649 "promo"',
        creator_notes=(
            "Mention that heavy bands may feel tight on larger ankles; "
            "do not claim muscle-gain timelines or medical rehab benefits; "
            "Claims to avoid: FDA approval, unverified ANC, or medical cures"
        ),
    )
    pack, source = generate_content_pack(brief)
    visible = all_visible_copy(pack).casefold()
    for forbidden in ["muscle-gain timelines", "medical rehab benefits", "fda approval", "unverified anc", "medical cures"]:
        assert forbidden not in visible
    assert not re.search(r"\bANC\b", visible, re.I)
    assert "heavy bands may feel tight on larger ankles" in visible

    json_export = build_export_json(brief, pack, source)
    markdown_export = pack_to_markdown(pack)
    combined_export = (json_export + "\n" + markdown_export).casefold()
    for forbidden in ["muscle-gain timelines", "medical rehab benefits", "fda approval", "unverified anc", "medical cures"]:
        assert forbidden not in combined_export
    # Raw Creator notes contain internal restrictions and therefore must not be exported.
    assert "creator_notes" not in json.loads(json_export)["brief"]


def test_missing_required_product_name_and_features_raise_clear_errors():
    with pytest.raises(ValueError, match="Product name is required"):
        generate_content_pack(sample_brief(product_name="  "))
    with pytest.raises(ValueError, match="At least one verified product feature is required"):
        generate_content_pack(sample_brief(features=[]))
    with pytest.raises(ValueError, match="At least one verified product feature is required"):
        generate_content_pack(sample_brief(features="  \n  "))


def test_full_reset_clears_all_form_notes_and_generated_widget_state():
    state = {
        "product_name": "Resistance Bands",
        "category": "Fitness",
        "features": "Latex bands",
        "price": "₱649",
        "audience": "Beginners",
        "language": "Taglish",
        "content_style": "Product Showcase",
        "angle": "Product demonstration",
        "tone": "Playful but honest",
        "creator_notes": "Avoid medical claims",
        "last_pack": {"hooks": ["sample"]},
        "last_source": "offline",
        "last_brief": {"creator_notes": "private restriction"},
        "generation_id": 4,
        "hook_4_0": "hook",
        "script_4_0": "script",
        "caption_4_0": "caption",
        "cta_4_0": "cta",
        "shots_4": "shot list",
        "hashtags_4": "#test",
        "unrelated_setting": "preserve me",
    }
    reset_app_state(state)
    assert state == {"unrelated_setting": "preserve me"}


def test_300_language_style_angle_tone_combinations_generate_valid_packs():
    languages = ["Taglish", "Filipino", "English"]
    styles = ["Honest Product Review", "Problem-Solution", "Product Showcase", "Feature Breakdown", "Budget Finds / Budol Finds"]
    angles = ["Honest product overview", "Product demonstration", "Problem → solution", "Comparison", "Gift idea"]
    tones = ["Friendly and natural", "Practical and informative", "Playful but honest", "Calm and straightforward"]
    for language, style, angle, tone in itertools.product(languages, styles, angles, tones):
        pack, _ = generate_content_pack(sample_brief(language=language, content_style=style, angle=angle, tone=tone))
        ContentPack(**pack)
        assert len(pack["hooks"]) == 5
        assert len(pack["scripts"]) == 3
        assert all("i-frame" not in shot.casefold() for shot in pack["shot_list"])
