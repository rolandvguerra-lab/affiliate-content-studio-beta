"""Creator-ready, fact-conscious affiliate content generation.

The hosted beta uses deterministic Python templates, not an LLM. The prompt
builder documents the same rules for a future model-backed implementation.
"""
from __future__ import annotations

import json
import re
import unicodedata
from typing import Any, Dict, List, Tuple

from pydantic import BaseModel, Field


class ContentPack(BaseModel):
    hooks: List[str] = Field(min_length=3, max_length=5)
    scripts: List[str] = Field(min_length=2, max_length=3)
    shot_list: List[str] = Field(min_length=3, max_length=8)
    captions: List[str] = Field(min_length=2, max_length=3)
    calls_to_action: List[str] = Field(min_length=2, max_length=3)
    hashtags: List[str] = Field(default_factory=list, max_length=12)


STYLES = [
    "Honest Product Review",
    "Problem-Solution",
    "Product Showcase",
    "Feature Breakdown",
    "Budget Finds / Budol Finds",
]
ANGLES = [
    "Honest product overview",
    "Product demonstration",
    "Problem → solution",
    "Comparison",
    "Gift idea",
]
TONES = [
    "Friendly and natural",
    "Practical and informative",
    "Playful but honest",
    "Calm and straightforward",
]

_PROHIBITION_START = re.compile(
    r"^(?:do\s+not|don't|dont|avoid|never|must\s+not|no\b|huwag|wag|iwasan|bawal)\b\s*[:,—-]?\s*",
    re.IGNORECASE,
)
_NO_EXPERIENCE = re.compile(
    r"^(?:no personal experience(?: yet)?|haven't used (?:it|the product)|"
    r"have not used (?:it|the product)|not personally tested)\.?$",
    re.IGNORECASE,
)
_INTERNAL_DIRECTIVE_PATTERNS = [
    r"do not simulate first[- ]hand use",
    r"do not imply unlisted performance",
    r"do not stage an unverified result",
    r"do not add any unlisted specification",
    r"panatilihing malinaw (?:ang )?(?:mga )?labels?",
    r"huwag magkunwaring personal(?: itong)? nagamit",
    r"no personal[- ]use claims muna",
    r"product[- ]information overview ito",
    r"features? lang ang kaya nating i[- ]confirm",
    r"internal (?:rule|instruction|note)",
]


def _lang(language: str, taglish: str, filipino: str, english: str) -> str:
    if language == "Filipino":
        return filipino
    if language == "English":
        return english
    return taglish


def _normalize_for_dedupe(text: str) -> str:
    value = unicodedata.normalize("NFKC", str(text)).casefold()
    value = re.sub(r"[^\w\s]", " ", value)
    return re.sub(r"\s+", " ", value).strip()


def _dedupe_items(items: List[str]) -> List[str]:
    seen = set()
    output = []
    for item in items:
        clean = str(item).strip()
        key = _normalize_for_dedupe(clean)
        if clean and key and key not in seen:
            seen.add(key)
            output.append(clean)
    return output


def deduplicate_text(text: str) -> str:
    """Remove repeated sentences/paragraphs while retaining script labels."""
    paragraphs = re.split(r"\n\s*\n", str(text).strip())
    output_paragraphs: List[str] = []
    seen_paragraphs = set()
    for paragraph in paragraphs:
        label_match = re.match(r"^(OPENING|BODY|CLOSING|PANIMULA|GITNA|PANGWAKAS):\s*", paragraph, re.I)
        label = label_match.group(1).upper() if label_match else ""
        body = paragraph[label_match.end():] if label_match else paragraph
        sentences = re.split(r"(?<=[.!?])\s+", body.strip())
        kept = []
        seen_sentences = set()
        for sentence in sentences:
            sentence = sentence.strip()
            key = _normalize_for_dedupe(sentence)
            if sentence and key and key not in seen_sentences:
                seen_sentences.add(key)
                kept.append(sentence)
        cleaned_body = " ".join(kept)
        if not cleaned_body:
            continue
        rebuilt = f"{label}: {cleaned_body}" if label else cleaned_body
        rebuilt_key = _normalize_for_dedupe(rebuilt)
        if rebuilt_key not in seen_paragraphs:
            seen_paragraphs.add(rebuilt_key)
            output_paragraphs.append(rebuilt)
    return "\n\n".join(output_paragraphs)


def _mid_sentence_feature(feature: str) -> str:
    """Lowercase ordinary feature names in mid-sentence positions, preserving acronyms."""
    value = str(feature).strip()
    if not value:
        return value
    first_word = re.match(r"[A-Za-z][A-Za-z0-9+.-]*", value)
    if first_word and first_word.group().isupper() and len(first_word.group()) >= 2:
        return value
    return value[0].lower() + value[1:]


def _feature_join(features: List[str], language: str = "Taglish", style: int = 0) -> str:
    values = [_mid_sentence_feature(x) for x in features]
    if not values:
        return ""
    if style == 1:
        return " • ".join(values)
    if style == 2:
        return "; ".join(values)
    if len(values) == 1:
        return values[0]
    conjunction = "at" if language in ("Taglish", "Filipino") else "and"
    return ", ".join(values[:-1]) + f", {conjunction} {values[-1]}"


def _split_note_clauses(notes: str) -> List[str]:
    """Split notes on strong separators and before contrastive prohibition clauses."""
    if not notes:
        return []
    text = str(notes).replace("\r", "\n").strip()
    text = re.sub(
        r"\s+but\s+(?=(?:do\s+not|don't|dont|avoid|never|no\b|must\s+not|huwag|wag|bawal)\b)",
        "; ",
        text,
        flags=re.I,
    )
    # Split coordinated caveats when the second clause has its own clear subject
    # and limitation verb; do not split ordinary feature lists such as "straps and handles".
    text = re.sub(
        r",\s+and\s+(?=(?:the|this|these|it|they|larger|smaller|heavy|light)\s+"
        r"[\w-]+\s+(?:can|may|might|will|is|are|feels?|fit|fits|has|have)\b)",
        "; ",
        text,
        flags=re.I,
    )
    parts = re.split(r"[;\n]+|(?<=[.!?])\s+", text)
    return [re.sub(r"\s+", " ", p).strip(" \t-•") for p in parts if p.strip(" \t-•")]


def _clean_restriction_text(text: str) -> str:
    value = text.strip(" .:;,-")
    value = re.sub(
        r"^(?:claim|claiming|claims|say|saying|state|stating|mention|mentioning|promote|promoting)\s+(?:that\s+)?",
        "",
        value,
        flags=re.I,
    )
    return value.strip(" .:;,-")


def classify_creator_notes(notes: str) -> Dict[str, List[str]]:
    """Classify free-form Creator notes as caveats, strict restrictions, or context.

    Supports semicolons/newlines, labelled ``Caveats:`` and ``Claims to avoid:``
    sections, and contrastive phrasing such as ``... but do not claim ...``.
    """
    caveats: List[str] = []
    restrictions: List[str] = []
    context: List[str] = []

    for original in _split_note_clauses(notes):
        clause = original.strip()
        if not clause:
            continue

        restriction_heading = re.match(
            r"^(?:claims?\s+to\s+avoid|things\s+to\s+avoid|prohibited\s+claims?|avoid)\s*:\s*(.+)$",
            clause,
            re.I,
        )
        if restriction_heading:
            value = restriction_heading.group(1).strip()
            value = re.sub(r"^(?:no|avoid|do\s+not|don't)\s+", "", value, flags=re.I)
            value = _clean_restriction_text(value)
            if value:
                restrictions.append(value)
            continue

        caveat_heading = re.match(r"^(?:caveats?|limitations?|product\s+notes?)\s*:\s*(.+)$", clause, re.I)
        if caveat_heading:
            clause = caveat_heading.group(1).strip()

        if _NO_EXPERIENCE.match(clause):
            context.append(clause.rstrip("."))
            restrictions.append("first-hand use or personal experience")
            continue

        match = _PROHIBITION_START.match(clause)
        if match:
            restriction = _clean_restriction_text(clause[match.end():])
            if restriction:
                restrictions.append(restriction)
            continue

        # ``Mention that`` is an instruction to surface the caveat, not copy to echo.
        clause = re.sub(r"^(?:mention|note|disclose)\s+that\s+", "", clause, flags=re.I)
        clause = re.sub(r"^the\s+product\s+(?:has|is|may|can)\s+", "", clause, flags=re.I)
        if clause:
            caveats.append(clause.rstrip(" ."))

    return {
        "caveats": _dedupe_items(caveats),
        "restrictions": _dedupe_items(restrictions),
        "context": _dedupe_items(context),
    }


def build_generation_prompt(brief: Dict[str, Any]) -> Dict[str, str]:
    """Return the instruction contract for a future LLM backend; cloud remains templates."""
    notes = classify_creator_notes(str(brief.get("creator_notes", "")))
    system = """You are a Filipino affiliate-content writer. Return natural, record-ready creator copy.

FACTS
- Use only the product features and price/promo text supplied by the user.
- Do not invent specifications, performance, results, ratings, discounts, scarcity, certifications, medical benefits, or personal experience.
- Treat every Creator notes restriction as a strict negative constraint across hooks, scripts, shot list, captions, CTAs, hashtags, and exports.
- Surface product caveats naturally in at least one script BODY and one caption.

COPY
- Follow the requested language, content style, content angle, and writing tone.
- Make hooks, scripts, captions, and CTAs standalone and varied; avoid repetitive listing-check openers or sequential transitions.
- Include every verified feature in each of the three script BODY sections, using natural phrasing and normalized casing for ordinary feature names.
- Mention the supplied price/promo in at least one script and one caption only when the field is non-empty. Preserve currency signs and quoted text literally.
- Keep Taglish conversational and record-ready. Do not translate English product specifications into invented meanings.
- Keep disclaimers brief and preserve existing factual-review reminders.

OUTPUT SEPARATION
- Internal grounding rules and prohibited claims are instructions, never user-facing copy.
- Shot-list entries are practical B-roll/filming directions and optional on-screen spec overlays only.
- Return valid structured output; retain OPENING / BODY / CLOSING labels (or Filipino equivalents).
"""
    user = {
        "product_name": brief.get("product_name", ""),
        "category": brief.get("category", ""),
        "verified_features": brief.get("features", []),
        "verified_price_or_promo": brief.get("price", ""),
        "target_buyer": brief.get("audience", ""),
        "language": brief.get("language", "Taglish"),
        "content_style": brief.get("content_style", STYLES[0]),
        "content_angle": brief.get("angle", ANGLES[0]),
        "writing_tone": brief.get("tone", TONES[0]),
        "creator_notes_raw": brief.get("creator_notes", ""),
        "creator_caveats_to_surface": notes["caveats"],
        "creator_restrictions_strict_negative_constraints": notes["restrictions"],
        "creator_context_not_for_echo": notes["context"],
        "required_output_counts": {
            "hooks": 5, "scripts": 3, "shot_list": 5,
            "captions": 3, "calls_to_action": 3, "hashtags_max": 8,
        },
    }
    return {"system": system, "user": json.dumps(user, ensure_ascii=False, indent=2)}


def _strip_internal_directives(text: str) -> str:
    """Remove internal editorial instructions if one enters a creator-facing field."""
    paragraphs = re.split(r"\n\s*\n", str(text).strip())
    kept_paragraphs = []
    for paragraph in paragraphs:
        label = ""
        match = re.match(r"^(OPENING|BODY|CLOSING|PANIMULA|GITNA|PANGWAKAS):\s*", paragraph, re.I)
        if match:
            label = match.group(1).upper() + ": "
            paragraph = paragraph[match.end():]
        sentences = re.split(r"(?<=[.!?])\s+", paragraph.strip())
        kept = []
        for sentence in sentences:
            if any(re.search(pattern, sentence, re.I) for pattern in _INTERNAL_DIRECTIVE_PATTERNS):
                continue
            if re.match(r"^(?:internal instruction|internal rule|do not|don't|never|huwag|wag|iwasan)\b", sentence, re.I):
                continue
            if sentence.strip():
                kept.append(sentence.strip())
        if kept:
            kept_paragraphs.append(label + " ".join(kept))
    return "\n\n".join(kept_paragraphs)


def _surface_caveat(caveat: str, language: str) -> str:
    return _lang(
        language,
        f"Quick heads-up lang: {caveat.rstrip('.')}.",
        f"Paalala lang: {caveat.rstrip('.')}.",
        f"One thing to note: {caveat.rstrip('.')}.",
    )


def _surface_caveats(caveats: List[str], language: str) -> str:
    return " ".join(_surface_caveat(caveat, language) for caveat in caveats if caveat.strip())


def _tone_line(language: str, tone: str, product_name: str, index: int = 0) -> str:
    banks = {
        "Taglish": {
            "Friendly and natural": [
                f"Tingnan mo kung fit sa kailangan mo ang {product_name}.",
                "Ito ang mga detail na puwede mong i-check.",
                "Ikaw ang makakapag-decide kung bagay ito sa hanap mo.",
            ],
            "Practical and informative": [
                "I-compare ang details gamit ang pare-parehong criteria.",
                "Narito ang key information para masuri mo.",
                "Gamitin ang specs bilang reference sa pagpili.",
            ],
            "Playful but honest": [
                "Facts muna bago ma-budol.",
                "Walang dagdag na hype, details lang.",
                "Mas okay ang sure bago mag-add to cart.",
            ],
            "Calm and straightforward": [
                "Ito ang mga detalyeng puwede mong pagbasehan.",
                "Diretso tayo sa impormasyong available.",
                "Piliin ang features na tugma sa kailangan mo.",
            ],
        },
        "Filipino": {
            "Friendly and natural": [
                f"Tingnan kung angkop sa kailangan mo ang {product_name}.",
                "Narito ang mga detalyeng maaari mong suriin.",
                "Ikaw ang makapagpapasya kung bagay ito sa iyo.",
            ],
            "Practical and informative": [
                "Ihambing ang mga detalye gamit ang iisang pamantayan.",
                "Narito ang mahahalagang impormasyong maaari mong suriin.",
                "Gamitin ang mga tampok bilang batayan sa pagpili.",
            ],
            "Playful but honest": [
                "Tingnan muna ang detalye bago bumili.",
                "Walang dagdag na hype, impormasyon lang.",
                "Mas mabuting sigurado bago mag-checkout.",
            ],
            "Calm and straightforward": [
                "Ito ang mga detalyeng maaari mong pagbatayan.",
                "Direkta tayo sa impormasyong ibinigay.",
                "Piliin ang mga tampok na tugma sa kailangan mo.",
            ],
        },
        "English": {
            "Friendly and natural": [
                f"See whether {product_name} fits what you need.",
                "Here are the details you can check.",
                "You can decide whether it suits your needs.",
            ],
            "Practical and informative": [
                "Compare the details using consistent criteria.",
                "Here is the key information to review.",
                "Use the listed features as a reference.",
            ],
            "Playful but honest": [
                "Facts first, cart second.",
                "No extra hype, just the supplied details.",
                "A quick check beats a guess.",
            ],
            "Calm and straightforward": [
                "These are the details you can consider.",
                "Here is the available information.",
                "Choose the features that fit your needs.",
            ],
        },
    }
    language_bank = banks.get(language, banks["Taglish"])
    return language_bank.get(tone, language_bank["Friendly and natural"])[index % 3]


def _tone_prefix_variants(language: str, tone: str) -> List[str]:
    banks = {
        "Taglish": {
            "Friendly and natural": ["Tara,", "Silipin natin:", "Ito ang detail:", "Tingin tayo:", "Para sa'yo:"],
            "Practical and informative": ["Key details:", "For comparison:", "Product facts:", "Feature check:", "Reference muna:"],
            "Playful but honest": ["Wait lang—", "Facts muna:", "Budol check:", "No hype:", "Cart check:"],
            "Calm and straightforward": ["Simple look:", "Narito ang details:", "Diretso sa specs:", "Quick overview:", "Bago mag-decide:"],
        },
        "Filipino": {
            "Friendly and natural": ["Tara,", "Silipin natin:", "Narito ang detalye:", "Tingnan natin:", "Para sa iyo:"],
            "Practical and informative": ["Mahahalagang detalye:", "Para sa paghahambing:", "Mga tampok:", "Pagsusuri:", "Bilang sanggunian:"],
            "Playful but honest": ["Sandali—", "Datos muna:", "Tingnan bago bumili:", "Walang hype:", "Suriin muna:"],
            "Calm and straightforward": ["Simpleng pagtingin:", "Narito ang detalye:", "Direkta sa datos:", "Maikling buod:", "Bago magpasya:"],
        },
        "English": {
            "Friendly and natural": ["Let's look:", "A closer look:", "One detail:", "Here is the item:", "For your shortlist:"],
            "Practical and informative": ["Key details:", "For comparison:", "Product facts:", "Feature check:", "As a reference:"],
            "Playful but honest": ["Hold on—", "Facts first:", "Cart check:", "No hype:", "Before checkout:"],
            "Calm and straightforward": ["A simple look:", "Here are the details:", "The listed specs:", "A brief overview:", "Before deciding:"],
        },
    }
    return banks.get(language, banks["Taglish"]).get(tone, banks["Taglish"]["Friendly and natural"])


def _opener(language: str, tone: str, style: str, name: str, category: str, feature: str, idx: int) -> str:
    """Build varied standalone openers; no sequential transition wording."""
    banks = {
        "Taglish": {
            "Honest Product Review": [
                f"Bago ka mag-checkout ng {name}, silipin muna natin ang details.",
                f"Curious ka sa {name}? Ito ang nakalista sa product info.",
                f"Worth i-check ang details ng {name} bago mag-decide.",
                f"Ito ang confirmed features na nasa listing ng {name}.",
                f"Match ba sa needs mo ang {name}? Tingnan natin ang info.",
            ],
            "Problem-Solution": [
                f"May home workout setup ka ba? Tingnan ang details ng {name}.",
                f"Kung {category.lower()} ang hanap mo, puwedeng i-check ang {name}.",
                f"May specific need ka? Tingnan kung relevant ang {feature.lower()}.",
                f"Busy ang schedule? I-review ang listed details ng {name}.",
                f"Check kung pasok sa routine mo ang {name} bago bumili.",
            ],
            "Product Showcase": [
                f"Tara, silipin natin nang malapitan ang {name}.",
                f"Ito ang {name}; focus tayo sa itsura at details nito.",
                f"Close-up time para sa {name} at sa listed features nito.",
                f"Product showcase muna: kilalanin natin ang {name}.",
                f"Ganito ang product tour natin para sa {name}.",
            ],
            "Feature Breakdown": [
                f"I-breakdown natin ang listed features ng {name}.",
                f"Ano ang kasama sa {name}? Tingnan ang bawat feature.",
                f"Feature focus tayo, starting with {feature.lower()}.",
                f"Para madaling ma-compare, isa-isahin natin ang {name}.",
                f"Ito ang details ng {name}, in a quick feature rundown.",
            ],
            "Budget Finds / Budol Finds": [
                f"May nakita kang {name}? Budol check muna tayo.",
                f"Nasa shortlist mo ba ang {name}? Silipin ang details.",
                f"Bago ma-add to cart ang {name}, tingnan muna ang info.",
                f"Product find alert: ito ang listed details ng {name}.",
                f"Worth i-consider ang {name}? Facts muna bago checkout.",
            ],
        },
        "Filipino": {
            "Honest Product Review": [
                f"Bago bumili ng {name}, tingnan muna natin ang mga detalye.",
                f"Curious ka ba sa {name}? Narito ang nakasaad sa listing.",
                f"Suriin muna ang impormasyon tungkol sa {name} bago magpasya.",
                f"Ito ang mga kumpirmadong tampok na nakalista para sa {name}.",
                f"Tingnan kung angkop sa kailangan mo ang {name}.",
            ],
            "Problem-Solution": [
                f"May home workout setup ka ba? Suriin ang detalye ng {name}.",
                f"Kung {category.lower()} ang hanap mo, tingnan ang {name}.",
                f"May partikular kang kailangan? Suriin ang {feature.lower()}.",
                f"Kung abala ang iskedyul mo, tingnan ang impormasyon ng {name}.",
                f"Suriin kung tugma sa routine mo ang {name} bago bumili.",
            ],
            "Product Showcase": [
                f"Tingnan natin nang malapitan ang {name}.",
                f"Ito ang {name}; pagtuunan natin ng pansin ang itsura nito.",
                f"Malapitan nating tingnan ang {name} at ang mga detalye nito.",
                f"Narito ang maikling pagpapakilala sa {name}.",
                f"Ipakita natin ang {name} at ang mga nakalistang tampok nito.",
            ],
            "Feature Breakdown": [
                f"Isa-isahin natin ang mga nakalistang tampok ng {name}.",
                f"Ano ang kasama sa {name}? Suriin natin ang bawat tampok.",
                f"Simulan natin sa tampok na {feature.lower()}.",
                f"Para madaling maikumpara, tingnan natin ang bawat detalye ng {name}.",
                f"Narito ang mabilis na buod ng mga tampok ng {name}.",
            ],
            "Budget Finds / Budol Finds": [
                f"May nakita kang {name}? Suriin muna natin ang detalye.",
                f"Nasa listahan mo ba ang {name}? Tingnan ang impormasyon.",
                f"Bago idagdag sa cart ang {name}, suriin muna ang detalye.",
                f"May bagong product find? Narito ang detalye ng {name}.",
                f"Pag-isipan ang {name} matapos tingnan ang mga nakalistang detalye.",
            ],
        },
        "English": {
            "Honest Product Review": [
                f"Before checkout, take a look at the details for {name}.",
                f"Curious about {name}? Here is what the listing says.",
                f"Review the supplied information for {name} before deciding.",
                f"These are the confirmed features listed for {name}.",
                f"See whether {name} fits what you are looking for.",
            ],
            "Problem-Solution": [
                f"Putting together a home workout setup? Review {name}'s details.",
                f"Looking for {category.lower()}? Take a look at {name}.",
                f"Have a specific need? Check whether {feature.lower()} matters to you.",
                f"Working with a busy schedule? Review the details for {name}.",
                f"See whether {name} fits your routine before buying.",
            ],
            "Product Showcase": [
                f"Let's take a closer look at {name}.",
                f"Here is {name}; the focus is its appearance and listed details.",
                f"A close-up tour of {name} and its listed features.",
                f"Product showcase: meet {name}.",
                f"Here is a quick visual tour of {name}.",
            ],
            "Feature Breakdown": [
                f"Let's break down the listed features of {name}.",
                f"What comes with {name}? Review each listed feature.",
                f"Start with the feature {feature.lower()}.",
                f"Let's review the details of {name} one by one.",
                f"Here is a quick rundown of the listed features of {name}.",
            ],
            "Budget Finds / Budol Finds": [
                f"Found {name}? Let's check the details first.",
                f"Is {name} on your shortlist? Review its details.",
                f"Before adding {name} to your cart, check the information.",
                f"A product find to review: {name}.",
                f"Considering {name}? Start with the supplied details.",
            ],
        },
    }
    language_bank = banks.get(language, banks["Taglish"])
    tone_bank = language_bank.get(style, language_bank["Honest Product Review"])
    result = tone_bank[idx % len(tone_bank)]

    cue = _tone_prefix_variants(language, tone)[idx]
    if tone == "Practical and informative" and idx in (0, 3):
        result = f"{cue} {result[0].lower() + result[1:]}"
    elif tone == "Playful but honest" and idx in (0, 2):
        if idx == 0 and result.startswith("Tara,"):
            result = "Wait lang— " + result[len("Tara,"):].strip()
        else:
            result = f"{cue} {result[0].lower() + result[1:]}"
    elif tone == "Calm and straightforward" and idx == 3:
        result = f"{cue} {result[0].lower() + result[1:]}"
    elif tone == "Friendly and natural" and idx == 0 and not result.startswith("Tara,"):
        result = f"Tara, {result[0].lower() + result[1:]}"
    return result


def _unique_hooks(brief: Dict[str, Any], features: List[str]) -> List[str]:
    name = brief["product_name"]
    category = brief.get("category") or "product"
    style = brief.get("content_style", STYLES[0])
    angle = brief.get("angle", ANGLES[0])
    tone = brief.get("tone", TONES[0])
    language = brief.get("language", "Taglish")
    generated = [_opener(language, tone, style, name, category, features[i % len(features)], i) for i in range(5)]
    angle_hooks = {
        "Product demonstration": _lang(language,
            f"Gusto mo ng closer look sa {name}? Focus tayo sa actual product details.",
            f"Gusto mo bang makita nang malapitan ang {name}? Tingnan ang mga detalye nito.",
            f"Want a closer look at {name}? Focus on the actual product details."),
        "Problem → solution": _lang(language,
            f"May routine ka ba na kailangang pag-isipan? Tingnan kung fit sa needs mo ang {name}.",
            f"May routine ka bang pinag-iisipan? Suriin kung angkop sa kailangan mo ang {name}.",
            f"Reviewing your routine? See whether {name} fits what you need."),
        "Comparison": _lang(language,
            f"Nagko-compare ka ng {category.lower()}? Isama ang {name} sa same checklist.",
            f"Naghahambing ka ba ng {category.lower()}? Isama ang {name} sa parehong checklist.",
            f"Comparing {category.lower()}? Add {name} to the same checklist."),
        "Gift idea": _lang(language,
            f"May hinahanap kang gift idea? Tingnan kung bagay sa recipient ang {name}.",
            f"Naghahanap ka ba ng regalo? Tingnan kung angkop sa tatanggap ang {name}.",
            f"Looking for a gift idea? Consider whether {name} suits the recipient."),
    }
    if angle in angle_hooks:
        generated[-1] = angle_hooks[angle]
    return _dedupe_items(generated)


def _script_opening(language: str, style: str, angle: str, tone: str, name: str, variant: int) -> str:
    """Create standalone spoken openings that do not copy the hook list."""
    banks = {
        "Taglish": {
            "Friendly and natural": [
                f"Tara, quick tour tayo sa product details ng {name}.",
                f"Unahin natin ang mga confirmed features ng {name}.",
                f"Para mas madaling mag-compare, silipin natin ang details ng {name}.",
            ],
            "Practical and informative": [
                f"Narito ang product details ng {name} na puwede mong i-check.",
                f"Ihiwalay natin ang bawat listed feature ng {name}.",
                f"Gamitin natin ang supplied details ng {name} bilang checklist.",
            ],
            "Playful but honest": [
                f"Wait lang—facts muna tayo tungkol sa {name}.",
                f"No hype muna; silipin natin ang details ng {name}.",
                f"Bago ma-budol, kilalanin muna natin ang listed features ng {name}.",
            ],
            "Calm and straightforward": [
                f"Simple product overview ito ng {name}.",
                f"Diretso tayo sa mga detalye ng {name}.",
                f"Narito ang maikling breakdown ng {name}.",
            ],
        },
        "Filipino": {
            "Friendly and natural": [
                f"Tara, tingnan natin nang mas malapitan ang mga detalye ng {name}.",
                f"Unahin natin ang mga kumpirmadong tampok ng {name}.",
                f"Para mas madaling maikumpara, suriin natin ang detalye ng {name}.",
            ],
            "Practical and informative": [
                f"Narito ang mga detalye ng {name} na maaari mong suriin.",
                f"Isa-isahin natin ang mga nakalistang tampok ng {name}.",
                f"Gamitin natin ang impormasyong ibinigay tungkol sa {name} bilang checklist.",
            ],
            "Playful but honest": [
                f"Sandali—datos muna tayo tungkol sa {name}.",
                f"Walang dagdag na hype; tingnan natin ang detalye ng {name}.",
                f"Bago bumili, kilalanin muna natin ang mga nakalistang tampok ng {name}.",
            ],
            "Calm and straightforward": [
                f"Ito ang simpleng pagpapakilala sa {name}.",
                f"Direkta tayo sa mga detalye ng {name}.",
                f"Narito ang maikling paglalahad tungkol sa {name}.",
            ],
        },
        "English": {
            "Friendly and natural": [
                f"Let's take a quick tour of the product details for {name}.",
                f"Let's start with the confirmed features of {name}.",
                f"For an easier comparison, let's look through the details of {name}.",
            ],
            "Practical and informative": [
                f"Here are the product details for {name} to review.",
                f"Let's go through the listed features of {name} one by one.",
                f"Use the supplied details for {name} as a comparison checklist.",
            ],
            "Playful but honest": [
                f"Hold on—facts first for {name}.",
                f"No extra hype; let's look at the details for {name}.",
                f"Before checkout, let's review the listed features of {name}.",
            ],
            "Calm and straightforward": [
                f"Here is a simple overview of {name}.",
                f"Let's go straight to the details of {name}.",
                f"Here is a brief breakdown of {name}.",
            ],
        },
    }
    language_bank = banks.get(language, banks["Taglish"])
    tone_bank = language_bank.get(tone, language_bank["Friendly and natural"])
    opening = tone_bank[variant % len(tone_bank)]
    if angle == "Comparison" and variant == 1:
        return _lang(language,
            f"Para fair ang comparison, tingnan natin ang listed details ng {name}.",
            f"Para patas ang paghahambing, suriin natin ang mga detalye ng {name}.",
            f"For a fair comparison, let's review the listed details of {name}.")
    if angle == "Product demonstration" and variant == 2:
        return _lang(language,
            f"Focus tayo sa actual product at sa details na puwedeng makita sa {name}.",
            f"Pagtuunan natin ng pansin ang aktuwal na produkto at mga detalyeng nakikita rito.",
            f"Let's focus on the actual product and the details visible for {name}.")
    return opening


def _style_body(language: str, style: str, name: str, audience: str, features: List[str], tone: str) -> str:
    feature_summary = _feature_join(features, language, 0)
    tone_line = _tone_line(language, tone, name, 0)
    templates = {
        "Honest Product Review": _lang(language,
            f"Sa listing ng {name}, nakalista ang {feature_summary}. {tone_line}",
            f"Ayon sa listing ng {name}, nakasaad ang {feature_summary}. {tone_line}",
            f"The listing for {name} includes {feature_summary}. {tone_line}"),
        "Problem-Solution": _lang(language,
            f"Kung {audience.lower()} ka, tingnan kung tugma sa needs mo ang mga listed features ng {name}: {feature_summary}. {tone_line}",
            f"Kung kabilang ka sa {audience.lower()}, suriin kung angkop sa kailangan mo ang mga tampok ng {name}: {feature_summary}. {tone_line}",
            f"If you are a {audience.lower()}, consider whether the listed features of {name} fit your needs: {feature_summary}. {tone_line}"),
        "Product Showcase": _lang(language,
            f"Ito ang {name}. Sa product details, nakalista ang {feature_summary}. {tone_line}",
            f"Ito ang {name}. Sa product details, nakasaad ang {feature_summary}. {tone_line}",
            f"Here is {name}. Its product details list {feature_summary}. {tone_line}"),
        "Feature Breakdown": _lang(language,
            f"Isa-isahin natin ang features ng {name}: {feature_summary}. {tone_line}",
            f"Isa-isahin natin ang mga tampok ng {name}: {feature_summary}. {tone_line}",
            f"Let's break down the listed features of {name}: {feature_summary}. {tone_line}"),
        "Budget Finds / Budol Finds": _lang(language,
            f"Bago mag-add to cart, tingnan kung ano ang kasama sa {name}: {feature_summary}. {tone_line}",
            f"Bago bumili, tingnan kung ano ang kasama sa {name}: {feature_summary}. {tone_line}",
            f"Before adding {name} to your cart, review what is included: {feature_summary}. {tone_line}"),
    }
    return templates.get(style, templates["Honest Product Review"])


def _angle_body(language: str, angle: str, name: str, category: str, audience: str, features: List[str], tone: str) -> str:
    """Provide a spoken narrative lead-in; feature facts are added once separately."""
    templates = {
        "Honest product overview": _lang(language,
            f"Quick overview ito ng {name}, para makita mo ang information bago mag-decide.",
            f"Maikling pagpapakilala ito sa {name} para makita mo ang impormasyon bago magpasya.",
            f"This is a concise overview of {name} to help you review the information before deciding."),
        "Product demonstration": _lang(language,
            f"Sa video, focus tayo sa actual item at sa mga bahaging makikita sa product photos ng {name}.",
            f"Sa video, pagtuunan natin ng pansin ang aktuwal na produkto at ang mga detalyeng makikita sa mga larawan nito.",
            f"In the video, focus on the actual item and the details visible in its product photos."),
        "Problem → solution": _lang(language,
            f"Kung {audience.lower()} ka, i-check kung relevant sa routine at setup mo ang mga detalyeng ito.",
            f"Kung kabilang ka sa {audience.lower()}, suriin kung may kaugnayan sa iyong routine at setup ang mga detalyeng ito.",
            f"If you are a {audience.lower()}, consider whether these details are relevant to your routine and setup."),
        "Comparison": _lang(language,
            f"Para fair ang comparison, gamitin ang parehong checklist kapag tinitingnan ang ibang {category.lower()}.",
            f"Para patas ang paghahambing, gamitin ang parehong checklist sa iba pang {category.lower()}.",
            f"For a fair comparison, use the same checklist when reviewing other {category.lower()} options."),
        "Gift idea": _lang(language,
            f"Kung gift option ang iniisip mo para sa {audience.lower()}, i-match ang details sa preferences ng recipient.",
            f"Kung regalo ito para sa {audience.lower()}, itugma ang mga detalye sa gusto at pangangailangan ng tatanggap.",
            f"If you are considering this as a gift for {audience.lower()}, match the details to the recipient's preferences."),
    }
    return templates.get(angle, templates["Honest product overview"])


def _angle_shot(language: str, angle: str, features: List[str]) -> str:
    """Return angle-specific camera/B-roll direction without duplicating spec callouts."""
    templates = {
        "Product demonstration": _lang(language,
            "B-roll close-up ng visible product parts; use a smooth pan across the item.",
            "B-roll na malapitan sa mga bahaging nakikita sa produkto; dahan-dahang i-pan ang camera.",
            "B-roll close-up of visible product parts; use a smooth pan across the item."),
        "Problem → solution": _lang(language,
            "Lifestyle B-roll ng setup na relatable sa target buyer; cut back to the product hero shot.",
            "Lifestyle B-roll ng setup na relatable sa target buyer; balik sa hero shot ng produkto.",
            "Lifestyle B-roll of a setup relevant to the target buyer; cut back to the product hero shot."),
        "Comparison": _lang(language,
            "Side-by-side checklist card na may parehong layout para sa bawat option.",
            "Magkatabing checklist card na pareho ang layout para sa bawat pagpipilian.",
            "Side-by-side checklist cards using the same layout for each option."),
        "Gift idea": _lang(language,
            "Gift-style product layout; packaging callout kung available sa actual item.",
            "Gift-style na ayos ng produkto; packaging callout kung available sa aktuwal na item.",
            "Gift-style product layout; add a packaging callout if available with the item."),
        "Honest product overview": _lang(language,
            "Product listing close-up na naka-focus sa supplied information card.",
            "Malapitan na kuha ng product listing na nakatuon sa information card.",
            "Product-listing close-up focused on the supplied information card."),
    }
    return templates.get(angle, templates["Honest product overview"])


def _closing(language: str, angle: str, tone: str, name: str, variant: int = 0) -> str:
    banks = {
        "Taglish": {
            "Honest product overview": [
                f"I-check ang full listing ng {name} bago mag-decide.",
                "I-save mo ito para mabalikan habang nagko-compare.",
                "Tingnan ang current price at seller details sa listing.",
            ],
            "Product demonstration": [
                f"Balikan ang product photos ng {name} para makita ang details.",
                "I-save ang clip kung gusto mong balikan ang product info.",
                "Buksan ang listing para makita ang complete details.",
            ],
            "Problem → solution": [
                "I-match ang details sa needs mo bago mag-decide.",
                "Tingnan kung fit ito sa routine at setup mo.",
                "Ikaw ang mag-assess kung tugma ito sa hanap mo.",
            ],
            "Comparison": [
                "I-compare ang same details sa ibang options bago pumili.",
                "Gamitin ang same criteria para fair ang comparison.",
                "I-check ang full specs ng bawat option bago mag-decide.",
            ],
            "Gift idea": [
                "I-check kung bagay sa recipient ang product details.",
                "Isipin ang preferences ng recipient bago bumili.",
                "Tingnan ang complete details bago magpasya.",
            ],
        },
        "Filipino": {
            "Honest product overview": [
                f"Tingnan ang buong listing ng {name} bago magpasya.",
                "I-save ito para mabalikan habang naghahambing.",
                "Suriin ang kasalukuyang presyo at impormasyon ng seller.",
            ],
            "Product demonstration": [
                "Balikan ang mga larawan ng produkto upang makita ang detalye.",
                "I-save ang video kung nais mong balikan ang impormasyon.",
                "Buksan ang listing para makita ang kumpletong detalye.",
            ],
            "Problem → solution": [
                "Itugma ang mga detalye sa kailangan mo bago magpasya.",
                "Tingnan kung angkop ito sa iyong routine at setup.",
                "Ikaw ang magpapasya kung tugma ito sa hinahanap mo.",
            ],
            "Comparison": [
                "Ihambing ang parehong detalye sa iba pang pagpipilian.",
                "Gumamit ng parehong pamantayan para patas ang paghahambing.",
                "Suriin ang kumpletong detalye ng bawat pagpipilian.",
            ],
            "Gift idea": [
                "Suriin kung angkop sa tatanggap ang mga detalye ng produkto.",
                "Isaalang-alang ang gusto ng tatanggap bago bumili.",
                "Tingnan ang kumpletong impormasyon bago magpasya.",
            ],
        },
        "English": {
            "Honest product overview": [
                f"Review the full listing for {name} before deciding.",
                "Save this so you can compare it with other options.",
                "Check the current price and seller details on the listing.",
            ],
            "Product demonstration": [
                "Review the product photos for a closer look at the details.",
                "Save the clip if you want to revisit the product information.",
                "Open the listing to review the complete details.",
            ],
            "Problem → solution": [
                "Compare the details with your needs before deciding.",
                "See whether it fits your routine and setup.",
                "You can decide whether it matches what you are looking for.",
            ],
            "Comparison": [
                "Compare the same details across other options before choosing.",
                "Use consistent criteria for a fair comparison.",
                "Review the full specifications for each option.",
            ],
            "Gift idea": [
                "Check whether the product details suit the recipient.",
                "Consider the recipient's preferences before buying.",
                "Review the complete information before deciding.",
            ],
        },
    }
    language_bank = banks.get(language, banks["Taglish"])
    options = language_bank.get(angle, language_bank["Honest product overview"])
    line = options[variant % len(options)]
    if tone == "Playful but honest":
        return _lang(language,
            line + " Facts muna bago ma-budol!",
            line + " Suriin muna ang detalye!",
            line + " Facts first, then decide!")
    if tone == "Practical and informative":
        return _lang(language,
            line + " Gamitin ang details bilang reference.",
            line + " Gamitin ang mga detalye bilang sanggunian.",
            line + " Use the details as your reference.")
    if tone == "Calm and straightforward":
        return line
    return line


def _price_line(price: str, language: str) -> str:
    """Use the supplied price/promo verbatim; never infer or reformat the amount."""
    value = str(price).strip()
    if not value:
        return ""
    return _lang(
        language,
        f"Price check: {value} — i-confirm pa rin sa listing bago mag-checkout.",
        f"Presyo o promo na inilagay: {value}. Tiyaking updated pa rin sa listing bago bumili.",
        f"The supplied price/promo is {value}; confirm it is still current in the listing.",
    )


def _feature_sentence(features: List[str], language: str, variant: int = 0) -> str:
    joined = _feature_join(features, language, variant)
    if variant == 1:
        return _lang(language,
            f"Naka-list din ang mga detail na ito: {joined}.",
            f"Nakalista rin ang mga detalyeng ito: {joined}.",
            f"The listing also includes these details: {joined}." )
    if variant == 2:
        return _lang(language,
            f"Quick recap ng included features: {joined}.",
            f"Maikling buod ng mga tampok: {joined}.",
            f"Quick recap of the listed features: {joined}." )
    return _lang(language,
        f"Listed features: {joined}.",
        f"Mga nakalistang tampok: {joined}.",
        f"Listed features: {joined}.")


def _tone_caption(language: str, tone: str, line: str, index: int) -> str:
    cue = _tone_prefix_variants(language, tone)[index % 5]
    return f"{cue} {line[0].lower() + line[1:]}" if line else line


def _build_shot_list(language: str, style: str, angle: str, hooks: List[str], features: List[str]) -> List[str]:
    """Create practical, timestamped B-roll directions with supplied labels only."""
    hero = _lang(language,
        f"0–3 sec — Hero shot ng produkto; on-screen hook: '{hooks[0]}'.",
        f"0–3 sec — Malinaw na hero shot ng produkto; ilagay sa screen: '{hooks[0]}'.",
        f"0–3 sec — Clear product hero shot; on-screen hook: '{hooks[0]}'.")

    if style == "Product Showcase":
        style_shot = _lang(language,
            "Slow pan sa product body at packaging callout kung available; on-screen label: product details.",
            "Dahan-dahang kuha sa produkto at packaging callout kung available; label sa screen: product details.",
            "Slow pan across the product body, with a packaging callout if available.")
    elif style == "Problem-Solution":
        style_shot = _lang(language,
            "Lifestyle B-roll ng setup na relatable sa target buyer; on-screen text: target-buyer context.",
            "Lifestyle B-roll ng sitwasyong relatable sa target buyer; text sa screen: target-buyer context.",
            "Lifestyle B-roll showing a setup relevant to the target buyer.")
    elif style == "Feature Breakdown":
        style_shot = _lang(language,
            "Sequence ng detail shots, isang feature label kada frame; on-screen spec overlay.",
            "Sequence ng malapitan na kuha, isang label kada frame; spec overlay sa screen.",
            "A sequence of detail shots, with one feature label per frame.")
    elif style == "Budget Finds / Budol Finds":
        style_shot = _lang(language,
            "Casual product reveal sa clean background; on-screen price card kung may supplied price.",
            "Kaswal na product reveal sa malinis na background; price card sa screen kung may ibinigay na presyo.",
            "Casual product reveal on a clean background; add a price card only when supplied.")
    else:
        style_shot = _lang(language,
            "Close-up ng product finish at packaging callout kung available; on-screen label: product details.",
            "Malapitan na kuha ng finish ng produkto at packaging callout kung available; label sa screen: product details.",
            "Close-up of the product finish, with a packaging callout if available.")

    angle_shot = _angle_shot(language, angle, features)
    second = _lang(language,
        f"3–6 sec — {style_shot} {angle_shot}",
        f"3–6 sec — {style_shot} {angle_shot}",
        f"3–6 sec — {style_shot} {angle_shot}")
    shots = [hero, second]

    for index, feature in enumerate(features[:5]):
        start = 6 + index * 3
        end = start + 3
        normalized = _mid_sentence_feature(feature)
        shots.append(_lang(language,
            f"{start}–{end} sec — Product B-roll/close-up habang ipinapakita ang supplied feature label na '{normalized}'; on-screen spec overlay: '{normalized}'.",
            f"{start}–{end} sec — Product B-roll o malapitan na kuha; ilagay ang supplied feature label na '{normalized}' sa screen.",
            f"{start}–{end} sec — Product B-roll/close-up with the supplied feature label '{normalized}' as an on-screen spec overlay."))

    shots.append(_lang(language,
        "Final 2–3 sec — Product hero shot; on-screen text: 'Check the full listing'.",
        "Huling 2–3 sec — Hero shot ng produkto; ilagay sa screen: 'Tingnan ang buong listing'.",
        "Final 2–3 sec — Product hero shot; on-screen text: 'Review the full listing'."))
    return _dedupe_items([_strip_internal_directives(x) for x in shots])[:8]


def _prohibited_terms(notes: Dict[str, List[str]]) -> List[str]:
    terms: List[str] = []
    for restriction in notes.get("restrictions", []):
        cleaned = _clean_restriction_text(restriction)
        pieces = re.split(r"\s+(?:or|and)\s+|\s*,\s*|\s*/\s*", cleaned, flags=re.I)
        for piece in pieces:
            term = piece.strip(" .;:,-")
            if not term:
                continue
            terms.append(term)
            # Qualifiers such as 'unverified ANC' mean the core claim (ANC) is prohibited too.
            core = re.sub(r"^(?:unverified|unsupported|false|misleading|unsubstantiated|unproven)\s+", "", term, flags=re.I)
            if core and core.casefold() != term.casefold():
                terms.append(core)
            # Simple plural/singular variant coverage for common claim phrases.
            words = term.split()
            if words and words[-1].casefold().endswith("s") and len(words[-1]) > 3:
                singular = " ".join(words[:-1] + [words[-1][:-1]])
                terms.append(singular)
            if term.casefold().endswith("approval"):
                terms.append(term[:-8] + "approved")
    return _dedupe_items([x for x in terms if len(_normalize_for_dedupe(x)) >= 3])


def _term_occurs(text: str, term: str) -> bool:
    """Match a prohibited phrase as complete normalized words, including hashtags."""
    normalized_term = _normalize_for_dedupe(term)
    if not normalized_term:
        return False

    raw_text = unicodedata.normalize("NFKC", str(text))
    normalized_text = _normalize_for_dedupe(raw_text)
    if f" {normalized_term} " in f" {normalized_text} ":
        return True

    # Hashtags and camel-cased labels may concatenate words (e.g. #unverifiedANC,
    #FDAapproved). Split lower-to-uppercase and acronym-to-word boundaries first.
    split_text = re.sub(r"([a-z0-9])([A-Z]{2,})", r"\1 \2", raw_text)
    split_text = re.sub(r"([A-Z]{2,})([a-z])", r"\1 \2", split_text)
    normalized_split = _normalize_for_dedupe(split_text)
    if f" {normalized_term} " in f" {normalized_split} ":
        return True

    compact_text = re.sub(r"[^a-z0-9]+", "", raw_text.casefold())
    compact_term = re.sub(r"[^a-z0-9]+", "", unicodedata.normalize("NFKC", term).casefold())
    if len(compact_term) >= 4 and compact_term in compact_text:
        return True
    return False


def _find_restriction_violations(text: str, notes: Dict[str, List[str]]) -> List[str]:
    return [term for term in _prohibited_terms(notes) if _term_occurs(text, term)]


def _strip_restricted_text(text: str, notes: Dict[str, List[str]]) -> str:
    """Remove complete creator-facing sentences/clauses containing a prohibited claim."""
    terms = _prohibited_terms(notes)
    if not terms:
        return deduplicate_text(text)

    output_paragraphs: List[str] = []
    for paragraph in re.split(r"\n\s*\n", str(text).strip()):
        label = ""
        match = re.match(r"^(OPENING|BODY|CLOSING|PANIMULA|GITNA|PANGWAKAS):\s*", paragraph, re.I)
        if match:
            label = match.group(1).upper() + ": "
            paragraph = paragraph[match.end():]
        # Keep semicolons as separators between safe clauses (feature lists, shot
        # directions) instead of silently flattening them into run-on text.
        clauses = re.split(r"(?<=[.!?])\s+|(?<=;)\s*", paragraph.strip())
        safe_clauses = [
            clause.strip()
            for clause in clauses
            if clause.strip() and not any(_term_occurs(clause, term) for term in terms)
        ]
        if safe_clauses:
            output_paragraphs.append(label + " ".join(safe_clauses))
    return deduplicate_text("\n\n".join(output_paragraphs))


def sanitize_creator_pack(pack: Dict[str, Any], creator_notes: str = "") -> Dict[str, Any]:
    """Sanitize an existing pack before display or export, using Creator notes restrictions."""
    notes = classify_creator_notes(creator_notes)
    sanitized = dict(pack)
    for key in ("hooks", "scripts", "shot_list", "captions", "calls_to_action", "hashtags"):
        cleaned = []
        for item in sanitized.get(key, []):
            value = _strip_internal_directives(str(item))
            value = _strip_restricted_text(value, notes)
            if value:
                cleaned.append(value)
        sanitized[key] = _dedupe_items(cleaned)

    visible_text = " ".join(
        str(item)
        for key in ("hooks", "scripts", "shot_list", "captions", "calls_to_action", "hashtags")
        for item in sanitized.get(key, [])
    )
    violations = _find_restriction_violations(visible_text, notes)
    if violations:
        raise ValueError("Could not safely remove prohibited Creator notes claims: " + ", ".join(violations))
    return sanitized


def _apply_postprocessing(pack: Dict[str, Any], brief: Dict[str, Any], notes: Dict[str, List[str]]) -> Dict[str, Any]:
    """Sanitize every visible section, surface caveats, then enforce negative constraints."""
    for key in ("hooks", "scripts", "shot_list", "captions", "calls_to_action", "hashtags"):
        cleaned = []
        for item in pack.get(key, []):
            value = deduplicate_text(_strip_internal_directives(str(item)))
            if value:
                cleaned.append(value)
        pack[key] = _dedupe_items(cleaned)

    caveats = notes.get("caveats", [])
    if caveats and pack.get("scripts"):
        language = brief.get("language", "Taglish")
        body_label = "GITNA" if language == "Filipino" else "BODY"
        caveat_copy = _surface_caveats(caveats, language)
        script = pack["scripts"][0]
        paragraphs = script.split("\n\n")
        for index, paragraph in enumerate(paragraphs):
            prefix = f"{body_label}:"
            if paragraph.upper().startswith(prefix.upper()):
                body = paragraph[len(prefix):].strip()
                if _normalize_for_dedupe(caveat_copy) not in _normalize_for_dedupe(body):
                    paragraphs[index] = f"{prefix} {deduplicate_text(body + ' ' + caveat_copy)}"
                break
        pack["scripts"][0] = "\n\n".join(paragraphs)
        if pack.get("captions"):
            caption = pack["captions"][0]
            if _normalize_for_dedupe(caveat_copy) not in _normalize_for_dedupe(caption):
                pack["captions"][0] = deduplicate_text(caption + " " + caveat_copy)

    # Strip any prohibited sentence from every creator-facing section. The final
    # validation below is a fail-closed guard in case a pattern is missed.
    pack = sanitize_creator_pack(pack, str(brief.get("creator_notes", "")))
    visible_items = [
        str(item)
        for key in ("hooks", "scripts", "shot_list", "captions", "calls_to_action", "hashtags")
        for item in pack.get(key, [])
    ]
    violations = _find_restriction_violations(" ".join(visible_items), notes)
    if violations:
        raise ValueError("Generated copy conflicts with a Creator notes restriction: " + ", ".join(violations))
    return pack


def _cta_save_line(language: str, tone: str) -> str:
    choices = {
        "Taglish": {
            "Friendly and natural": "I-save mo ito para mabalikan habang nagko-compare ka.",
            "Practical and informative": "I-save ang details para may reference ka sa comparison.",
            "Playful but honest": "Save mo muna para may balikan ka bago mag-checkout.",
            "Calm and straightforward": "I-save ito bilang reference habang nagpapasya.",
        },
        "Filipino": {
            "Friendly and natural": "I-save ito para mabalikan habang naghahambing ka.",
            "Practical and informative": "I-save ang mga detalye bilang sanggunian sa paghahambing.",
            "Playful but honest": "I-save muna para may balikan bago bumili.",
            "Calm and straightforward": "Itago ito bilang sanggunian habang nagpapasya.",
        },
        "English": {
            "Friendly and natural": "Save this so you can revisit it while comparing options.",
            "Practical and informative": "Save these details as a reference for comparison.",
            "Playful but honest": "Save this so you can check it again before checkout.",
            "Calm and straightforward": "Keep this as a reference while you consider the options.",
        },
    }
    return choices.get(language, choices["Taglish"]).get(tone, choices["Taglish"]["Friendly and natural"])


def _offline_pack(brief: Dict[str, Any]) -> Dict[str, Any]:
    name = str(brief.get("product_name", "")).strip()
    if not name:
        raise ValueError("Product name is required.")
    raw_features = brief.get("features", [])
    if isinstance(raw_features, str):
        raw_features = raw_features.splitlines()
    features = _dedupe_items([str(x).strip() for x in raw_features if str(x).strip()])
    if not features:
        raise ValueError("At least one verified product feature is required.")

    category = str(brief.get("category") or "product").strip()
    audience = str(brief.get("audience") or "mga naghahanap ng ganitong product").strip()
    language = str(brief.get("language", "Taglish"))
    style = str(brief.get("content_style", STYLES[0]))
    angle = str(brief.get("angle", ANGLES[0]))
    tone = str(brief.get("tone", TONES[0]))
    price = str(brief.get("price", "")).strip()
    creator_notes = str(brief.get("creator_notes", ""))
    notes = classify_creator_notes(creator_notes)

    # If the user marks a supplied feature as prohibited/unverified, do not
    # silently treat it as an approved fact or generate copy around it.
    feature_conflicts = _find_restriction_violations(" ".join(features), notes)
    if feature_conflicts:
        raise ValueError(
            "A supplied verified product feature conflicts with Creator notes restrictions: "
            + ", ".join(feature_conflicts)
            + ". Remove that feature or revise the notes before generating."
        )

    hooks = _unique_hooks({**brief, "product_name": name}, features)
    while len(hooks) < 5:
        hooks = _dedupe_items(hooks + [
            _lang(language,
                f"May details ang {name} na puwede mong i-compare sa needs mo.",
                f"May mga detalye ang {name} na maaari mong ihambing sa kailangan mo.",
                f"There are details about {name} that you can compare with your needs."),
            f"{name}: {_feature_sentence(features, language, 1)}",
        ])
    hooks = hooks[:5]

    # Three distinct script structures. Each BODY contains every verified feature.
    script_1_body = _style_body(language, style, name, audience, features, tone)
    script_2_body = _angle_body(language, angle, name, category, audience, features, tone)
    script_2_body += " " + _feature_sentence(features, language, 1)
    script_3_body = _lang(language,
        f"Kung gusto mong makita ang complete set ng details, narito ang quick recap. {_feature_sentence(features, language, 2)}",
        f"Para makita ang kabuuang detalye, narito ang maikling buod. {_feature_sentence(features, language, 2)}",
        f"For a full recap of the supplied details, here is the feature summary. {_feature_sentence(features, language, 2)}")
    price_copy = _price_line(price, language)
    if price_copy:
        script_3_body += " " + price_copy

    label_open, label_body, label_close = (
        ("PANIMULA", "GITNA", "PANGWAKAS") if language == "Filipino"
        else ("OPENING", "BODY", "CLOSING")
    )
    scripts = [
        f"{label_open}: {_script_opening(language, style, angle, tone, name, 0)}\n\n{label_body}: {script_1_body}\n\n{label_close}: {_closing(language, angle, tone, name, 0)}",
        f"{label_open}: {_script_opening(language, style, angle, tone, name, 1)}\n\n{label_body}: {script_2_body}\n\n{label_close}: {_closing(language, angle, tone, name, 1)}",
        f"{label_open}: {_script_opening(language, style, angle, tone, name, 2)}\n\n{label_body}: {script_3_body}\n\n{label_close}: {_closing(language, angle, tone, name, 2)}",
    ]

    feature_summary = _feature_join(features, language, 0)
    style_caption = {
        "Honest Product Review": _lang(language,
            f"Honest product check para sa {name}: {feature_summary}.",
            f"Pagsusuri sa detalye ng {name}: {feature_summary}.",
            f"Honest product information for {name}: {feature_summary}."),
        "Problem-Solution": _lang(language,
            f"Para sa {audience.lower()}, tingnan kung tugma sa needs mo ang {name}: {feature_summary}.",
            f"Para sa {audience.lower()}, suriin kung angkop sa kailangan mo ang {name}: {feature_summary}.",
            f"For {audience.lower()}, consider whether {name} fits your needs: {feature_summary}."),
        "Product Showcase": _lang(language,
            f"Closer look sa {name}: {feature_summary}.",
            f"Malapitan na pagtingin sa {name}: {feature_summary}.",
            f"A closer look at {name}: {feature_summary}."),
        "Feature Breakdown": _lang(language,
            f"Feature rundown ng {name}: {feature_summary}.",
            f"Paglalatag ng mga tampok ng {name}: {feature_summary}.",
            f"Feature rundown for {name}: {feature_summary}."),
        "Budget Finds / Budol Finds": _lang(language,
            f"Bago ma-add to cart ang {name}, ito ang listed details: {feature_summary}.",
            f"Bago idagdag sa cart ang {name}, tingnan ang detalye: {feature_summary}.",
            f"Before adding {name} to your cart, review these listed details: {feature_summary}."),
    }.get(style, f"{name}: {feature_summary}.")

    angle_caption = {
        "Honest product overview": _lang(language,
            f"I-check ang full details ng {name} bago mag-decide.",
            f"Suriin ang buong detalye ng {name} bago magpasya.",
            f"Review the full details for {name} before deciding."),
        "Product demonstration": _lang(language,
            f"Silipin ang actual product photos ng {name} para sa closer look.",
            f"Tingnan ang mga larawan ng {name} para sa mas malapit na pagtingin.",
            f"Review the product photos of {name} for a closer look."),
        "Problem → solution": _lang(language,
            f"I-match ang listed details ng {name} sa routine at setup mo.",
            f"Itugma ang mga detalye ng {name} sa iyong routine at setup.",
            f"Compare the listed details of {name} with your routine and setup."),
        "Comparison": _lang(language,
            f"Same criteria ang gamitin kapag kino-compare ang {name} sa ibang options.",
            f"Gumamit ng parehong pamantayan kapag inihahambing ang {name} sa ibang pagpipilian.",
            f"Use the same criteria when comparing {name} with other options."),
        "Gift idea": _lang(language,
            f"Isipin kung bagay sa recipient ang {name} at ang mga nakalistang detalye.",
            f"Suriin kung angkop sa tatanggap ang {name} at ang mga nakalistang detalye.",
            f"Consider whether {name} and its listed details suit the recipient."),
    }.get(angle, _closing(language, angle, tone, name, 1))

    captions = [
        style_caption,
        angle_caption + (" " + price_copy if price_copy else ""),
        _lang(language,
            f"I-save ang details ng {name} para may reference ka habang nagko-compare.",
            f"I-save ang mga detalye ng {name} bilang sanggunian sa paghahambing.",
            f"Save the details for {name} as a reference while comparing options."),
    ]
    captions = [_tone_caption(language, tone, caption, i) for i, caption in enumerate(captions)]

    calls_to_action = [
        _closing(language, angle, tone, name, 0),
        _cta_save_line(language, tone),
        _closing(language, angle, tone, name, 2),
    ]

    shot_list = _build_shot_list(language, style, angle, hooks, features)
    hashtags = ["#affiliatefinds", "#productcheck", "#productdetails", "#tiktokaffiliate"]
    style_tag = {
        "Honest Product Review": "#honestproductcheck",
        "Problem-Solution": "#productforaneed",
        "Product Showcase": "#productshowcase",
        "Feature Breakdown": "#featurebreakdown",
        "Budget Finds / Budol Finds": "#budolcheck",
    }.get(style)
    if style_tag:
        hashtags.append(style_tag)

    pack = {
        "hooks": hooks,
        "scripts": scripts,
        "shot_list": shot_list,
        "captions": captions,
        "calls_to_action": calls_to_action,
        "hashtags": hashtags,
    }
    pack = _apply_postprocessing(pack, brief, notes)
    return ContentPack(**pack).model_dump()


def generate_content_pack(brief: Dict[str, Any], use_ollama: bool = False, model: str = "qwen2.5:3b") -> Tuple[Dict[str, Any], str]:
    """Generate the hosted template pack. Ollama is not used in the cloud beta."""
    return _offline_pack(brief), "Offline demo templates (no AI model/API)"
