import itertools
import re

from src.generator import (
    ContentPack,
    build_generation_prompt,
    classify_creator_notes,
    deduplicate_text,
    generate_content_pack,
)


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
    note = "Heavy bands feel tight on larger ankles; do not claim muscle-gain timelines or medical rehab benefits"
    brief = sample_brief(
        product_name="Resistance Bands",
        category="Fitness Accessories",
        features=["Heavy resistance band", "Textured grip", "Carry pouch included"],
        creator_notes=note,
    )
    pack, _ = generate_content_pack(brief)
    first_script = pack["scripts"][0]
    body = re.search(r"BODY:\s*(.*?)(?=\n\nCLOSING:|$)", first_script, re.S).group(1)
    assert "Heavy bands feel tight on larger ankles" in body
    assert "Heavy bands feel tight on larger ankles" in pack["captions"][0]
    visible = " ".join(sum((pack[k] for k in ["hooks", "scripts", "shot_list", "captions", "calls_to_action"]), [])).lower()
    assert "muscle-gain timelines" not in visible
    assert "medical rehab benefits" not in visible


def test_creator_notes_are_classified_and_passed_to_prompt():
    notes = classify_creator_notes(
        "Heavy bands feel tight on larger ankles; do not claim muscle-gain timelines or medical rehab benefits"
    )
    assert notes["caveats"] == ["Heavy bands feel tight on larger ankles"]
    assert notes["restrictions"] == ["muscle-gain timelines or medical rehab benefits"]
    prompt = build_generation_prompt(sample_brief(creator_notes="Heavy bands feel tight on larger ankles; do not claim rehab benefits"))
    assert "Heavy bands feel tight on larger ankles" in prompt["user"]
    assert "rehab benefits" in prompt["user"]
    assert "strict negative constraint" in prompt["system"]


def test_scripts_do_not_repeat_the_same_body_sentence_or_block():
    pack, _ = generate_content_pack(sample_brief())
    for script in pack["scripts"]:
        body = re.search(r"BODY:\s*(.*?)(?=\n\nCLOSING:|$)", script, re.S).group(1)
        sentences = re.split(r"(?<=[.!?])\s+", body)
        normalized = [re.sub(r"\W+", " ", s.casefold()).strip() for s in sentences if s.strip()]
        assert len(normalized) == len(set(normalized))


def test_no_sequential_openers_or_stiff_internal_disclaimers_leak():
    pack, _ = generate_content_pack(sample_brief())
    creator_copy = " ".join(
        str(item)
        for key in ["hooks", "scripts", "captions", "calls_to_action"]
        for item in pack[key]
    ).casefold()
    for phrase in ["sunod,", "next,", "no personal-use claims muna", "product-information overview ito", "do not simulate first-hand use"]:
        assert phrase not in creator_copy
    shot_copy = " ".join(pack["shot_list"]).casefold()
    for phrase in ["do not", "huwag", "panatilihing malinaw", "unverified result"]:
        assert phrase not in shot_copy


def test_shot_list_is_actionable_and_not_a_compliance_lecture():
    pack, _ = generate_content_pack(sample_brief())
    assert any("close-up" in s.lower() or "hero shot" in s.lower() for s in pack["shot_list"])
    assert all("on-screen" in s.lower() or "kuha" in s.lower() or "show" in s.lower() or "i-frame" in s.lower() for s in pack["shot_list"])


def test_deduplicate_text_removes_repeated_sentence():
    value = "BODY: Based sa details, listed ang features. Based sa details, listed ang features. Unique closing thought."
    result = deduplicate_text(value)
    assert result.count("Based sa details") == 1
    assert "Unique closing thought" in result


def test_all_styles_and_angles_change_the_output():
    styles = ["Honest Product Review", "Problem-Solution", "Product Showcase", "Feature Breakdown", "Budget Finds / Budol Finds"]
    angles = ["Honest product overview", "Product demonstration", "Problem → solution", "Comparison", "Gift idea"]
    style_packs = [generate_content_pack(sample_brief(content_style=s))[0] for s in styles]
    angle_packs = [generate_content_pack(sample_brief(angle=a))[0] for a in angles]
    for section in ["hooks", "scripts", "shot_list", "captions"]:
        assert len({tuple(p[section]) for p in style_packs}) == len(styles), section
    for section in ["hooks", "scripts", "shot_list", "captions", "calls_to_action"]:
        assert len({tuple(p[section]) for p in angle_packs}) == len(angles), section


def test_tones_change_creator_copy():
    tones = ["Friendly and natural", "Practical and informative", "Playful but honest", "Calm and straightforward"]
    packs = [generate_content_pack(sample_brief(tone=t))[0] for t in tones]
    for section in ["hooks", "scripts", "captions", "calls_to_action"]:
        assert len({tuple(p[section]) for p in packs}) == len(tones), section


def test_fact_grounding_and_price_policy():
    pack, _ = generate_content_pack(sample_brief())
    full_text = " ".join(sum((pack[k] for k in ["hooks", "scripts", "shot_list", "captions", "calls_to_action"]), [])).lower()
    assert "bluetooth 5.0" not in full_text
    assert "battery life" not in full_text
    assert "noise cancellation" not in full_text
    assert "₱" not in full_text


def test_product_price_is_only_used_when_supplied():
    brief = sample_brief(price="₱399 verified today")
    pack, _ = generate_content_pack(brief)
    assert pack["hooks"]
    brief["price"] = ""
    pack_without_price, _ = generate_content_pack(brief)
    assert "₱399" not in " ".join(pack_without_price["captions"])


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

def test_all_creator_caveats_are_surfaced_and_restrictions_are_not_echoed():
    brief = sample_brief(
        product_name="Resistance Bands",
        features=["Heavy resistance band", "Textured grip", "Carry pouch included"],
        creator_notes=(
            "Heavy bands feel tight on larger ankles; the grip can feel rough on bare skin; "
            "do not claim muscle-gain timelines or medical rehab benefits"
        ),
    )
    pack, _ = generate_content_pack(brief)
    body = re.search(r"BODY:\s*(.*?)(?=\n\nCLOSING:|$)", pack["scripts"][0], re.S).group(1)
    for caveat in ["Heavy bands feel tight on larger ankles", "the grip can feel rough on bare skin"]:
        assert caveat in body
        assert caveat in pack["captions"][0]
    visible = " ".join(sum((pack[k] for k in ["hooks", "scripts", "shot_list", "captions", "calls_to_action"]), [])).lower()
    assert "muscle-gain timelines" not in visible
    assert "medical rehab benefits" not in visible


def test_all_300_language_style_angle_tone_combinations_pass_validation():
    import itertools
    from src.generator import ContentPack

    languages = ["Taglish", "Filipino", "English"]
    styles = ["Honest Product Review", "Problem-Solution", "Product Showcase", "Feature Breakdown", "Budget Finds / Budol Finds"]
    angles = ["Honest product overview", "Product demonstration", "Problem → solution", "Comparison", "Gift idea"]
    tones = ["Friendly and natural", "Practical and informative", "Playful but honest", "Calm and straightforward"]
    for language, style, angle, tone in itertools.product(languages, styles, angles, tones):
        pack, _ = generate_content_pack(sample_brief(language=language, content_style=style, angle=angle, tone=tone))
        ContentPack(**pack)
        assert len(pack["hooks"]) == 5
        assert len(pack["scripts"]) == 3
        combined = " ".join(sum((pack[k] for k in ["hooks", "scripts", "captions", "calls_to_action"]), [])).casefold()
        assert "sunod," not in combined
        assert "do not simulate first-hand use" not in combined


