from src.generator import generate_content_pack

def sample_brief():
    return {
        "product_name": "Wireless Earbuds",
        "category": "Tech",
        "features": ["Bluetooth connectivity", "Charging case included", "Compact design"],
        "price": "",
        "audience": "commuters",
        "language": "Taglish",
        "angle": "Honest product overview",
        "tone": "Friendly and natural",
        "creator_notes": ""
    }

def test_offline_pack_has_required_sections():
    pack, source = generate_content_pack(sample_brief())
    assert len(pack["hooks"]) >= 3
    assert len(pack["scripts"]) >= 2
    assert len(pack["shot_list"]) >= 3
    assert len(pack["captions"]) >= 2
    assert len(pack["calls_to_action"]) >= 2
    assert "Offline demo" in source

def test_offline_pack_uses_supplied_product():
    pack, _ = generate_content_pack(sample_brief())
    assert any("Wireless Earbuds" in hook for hook in pack["hooks"])
    assert any("Bluetooth connectivity" in script for script in pack["scripts"])

def test_offline_taglish_is_naturally_mixed_and_structured():
    brief = sample_brief()
    brief["language"] = "Taglish"
    pack, _ = generate_content_pack(brief)
    assert "Bago ka" in pack["hooks"][0]
    assert "OPENING:" in pack["scripts"][0]
    assert "BODY:" in pack["scripts"][0]
    assert "CLOSING:" in pack["scripts"][0]


def test_content_style_changes_hook_and_shot_list_is_actionable():
    brief = sample_brief()
    brief["content_style"] = "Feature Breakdown"
    pack, _ = generate_content_pack(brief)
    assert "isa-isahin" in pack["hooks"][0]
    assert "0–3 sec" in pack["shot_list"][0]
    assert "close-up" in pack["shot_list"][1]


def test_filipino_output_uses_filipino_phrasing():
    brief = sample_brief()
    brief["language"] = "Filipino"
    pack, _ = generate_content_pack(brief)
    assert "Bago ka bumili" in pack["hooks"][0]
    assert "PANIMULA:" in pack["scripts"][0]
