import json
import urllib.request
import urllib.error
from pydantic import BaseModel, Field, ValidationError
from typing import List


class ContentPack(BaseModel):
    hooks: List[str] = Field(min_length=3, max_length=5)
    scripts: List[str] = Field(min_length=2, max_length=3)
    shot_list: List[str] = Field(min_length=3, max_length=8)
    captions: List[str] = Field(min_length=2, max_length=3)
    calls_to_action: List[str] = Field(min_length=2, max_length=3)
    hashtags: List[str] = Field(default_factory=list, max_length=12)


STYLE_GUIDES = {
    "Honest Product Review": "balanced overview; distinguish listed facts from personal experience; mention that the viewer should check the listing",
    "Problem-Solution": "open with a relatable situation, then connect only a supplied feature to that situation without promising a result",
    "Product Showcase": "visual-first presentation; introduce the item, show its supplied features, and close with a neutral listing reminder",
    "Feature Breakdown": "explain one verified feature at a time in plain language; do not add technical details",
    "Budget Finds / Budol Finds": "casual discovery tone; do not call it cheap, sulit, discounted, or a bargain unless verified price/value evidence was supplied",
}


def _offline_pack(brief):
    name = brief["product_name"].strip()
    category = brief.get("category") or "product"
    features = brief["features"]
    audience = brief.get("audience") or "mga naghahanap ng ganitong product"
    language = brief.get("language", "Taglish")
    style = brief.get("content_style", "Honest Product Review")
    angle = brief.get("angle", "Honest product overview")
    tone = brief.get("tone", "Friendly and natural")
    f1 = features[0]
    f2 = features[1] if len(features) > 1 else features[0]
    f3 = features[2] if len(features) > 2 else features[-1]
    feature_line = ", ".join(features[:4])

    if language == "Filipino":
        hooks = [
            f"Bago ka bumili ng {name}, tingnan muna natin ang mga nakalistang feature nito.",
            f"Ano nga ba ang kasama sa {name}? Isa-isahin natin ang product details.",
            f"Kung naghahanap ka ng {category.lower()}, narito ang mabilis na product check para sa iyo.",
            f"May ilang detalye tungkol sa {name} na magandang malaman bago mag-checkout.",
            f"Tingnan natin kung tugma sa kailangan mo ang mga feature ng {name}.",
        ]
        scripts = [
            f"PANIMULA: Bago ka mag-checkout, silipin muna natin ang {name}.\n\nGITNA: Ayon sa impormasyong ibinigay, mayroon itong {f1.lower()} at {f2.lower()}. Mayroon ding {f3.lower()}. Ito ang mga nakalistang feature—ikaw pa rin ang magpapasya kung angkop ang mga ito sa pangangailangan mo.\n\nPANGWAKAS: Tingnan ang buong detalye, presyo, at seller information sa mismong listing bago bumili.",
            f"PANIMULA: Quick product check tayo para sa {name}.\n\nGITNA: Unang feature: {f1}. Pangalawa: {f2}. At pangatlo: {f3}. Iyan ang mga detalyeng puwede mong ikumpara sa iba pang options.\n\nPANGWAKAS: I-save ang video para mabalikan mo habang nagko-compare.",
            f"PANIMULA: Para sa mga naghahanap ng {category.lower()}, silipin natin ang {name}.\n\nGITNA: Ang product information na ibinigay ay naglilista ng {feature_line}. Wala pa tayong personal-use feedback, kaya facts muna ang pag-uusapan natin.\n\nPANGWAKAS: Basahin ang reviews at kumpletong specifications sa listing bago magdesisyon.",
        ]
        captions = [
            f"Product check: {name}. Mga nakalistang feature: {feature_line}. Tingnan ang buong specifications at latest details sa listing bago bumili.",
            f"Facts muna bago checkout. Narito ang ilang detalye tungkol sa {name}: {feature_line}.",
            f"Nagko-compare ka ng {category.lower()}? I-save ang post na ito at tingnan ang full product details.",
        ]
        ctas = [
            "Buksan ang product listing para makita ang buong specifications at latest price.",
            "I-save ito para mabalikan habang ikinukumpara ang ibang options.",
            "Basahin muna ang recent buyer reviews at seller details bago mag-checkout.",
        ]
    elif language == "Taglish":
        hooks = [
            f"Bago ka mag-checkout ng {name}, quick product check muna tayo.",
            f"Curious ka sa {name}? Let's go through the actual features, one by one.",
            f"Naghahanap ka ng {category.lower()}? Here's what the product listing says.",
            f"Hindi puro hype—tingnan muna natin kung ano talaga ang included sa {name}.",
            f"Before adding {name} to your cart, check these product details first.",
        ]
        scripts = [
            f"OPENING: Bago ka mag-checkout, silipin muna natin ang {name}.\n\nBODY: Based sa product details na provided, meron itong {f1.lower()} at {f2.lower()}. Listed din ang {f3.lower()}. These are the stated features, so compare them with what you actually need.\n\nCLOSING: Check the full specs, latest price, and seller details sa actual listing bago bumili.",
            f"OPENING: Quick feature breakdown tayo for {name}.\n\nBODY: First, {f1}. Second, {f2}. And third, {f3}. Iyan ang details na puwede mong i-compare with other products. Hindi ito personal-use review—product information muna tayo.\n\nCLOSING: Save this video habang nagre-research ka, then check the complete listing.",
            f"OPENING: If you're looking for {category.lower()}, take a look at {name}.\n\nBODY: The supplied product information lists {feature_line}. Check kung relevant ang bawat feature sa needs mo, especially kung {audience.lower()}.\n\nCLOSING: Read the latest buyer reviews and verify the details before checkout.",
        ]
        captions = [
            f"Quick product check: {name} 👀 Listed features: {feature_line}. Check the actual listing for complete specs and updated details.",
            f"Product details muna bago budol. Here's what is listed for {name}: {feature_line}.",
            f"Comparing {category.lower()}? Save this post and check the full specs, price, and seller information.",
        ]
        ctas = [
            "Check the product link for the complete specs and latest price.",
            "Save this for your next product comparison.",
            "Read recent buyer reviews and verify the seller details before checkout.",
        ]
    else:
        hooks = [
            f"Before you buy {name}, let's check the listed product features.",
            f"What is included with {name}? Here is a quick product breakdown.",
            f"Looking for {category.lower()}? Start by checking these details.",
            f"Skip the hype for a moment and look at the actual features of {name}.",
            f"Here are a few details to review before adding {name} to your cart.",
        ]
        scripts = [
            f"OPENING: Before you check out, let's take a closer look at {name}.\n\nBODY: The supplied product information lists {f1.lower()} and {f2.lower()}. It also lists {f3.lower()}. These are listed features, not a claim about real-world performance.\n\nCLOSING: Review the full specifications, current price, and seller information on the listing before buying.",
            f"OPENING: Here is a quick feature breakdown of {name}.\n\nBODY: First, {f1}. Next, {f2}. Finally, {f3}. Compare these details with your needs and other available options.\n\nCLOSING: Save this video and check the complete product listing when you are ready.",
            f"OPENING: If you are considering {category.lower()}, here is a quick look at {name}.\n\nBODY: The information provided lists {feature_line}. This is a product-information overview, not a personal-use review.\n\nCLOSING: Read recent buyer reviews and verify the latest listing details before purchasing.",
        ]
        captions = [
            f"A quick look at {name}: {feature_line}. Check the listing for complete specifications and updated details.",
            f"Product details first. Review the listed features of {name} before making a decision.",
            f"Comparing {category.lower()}? Save this post and check the full product information.",
        ]
        ctas = [
            "View the listing for complete specifications and the current price.",
            "Save this post while comparing your options.",
            "Review recent buyer feedback and seller information before purchasing.",
        ]

    # Style-specific opening adjustments keep the templates useful without inventing product claims.
    if style == "Problem-Solution":
        hooks[0] = (f"May hinahanap kang {category.lower()} na pasok sa needs mo?" if language != "English" else f"Looking for {category.lower()} that fits your needs?")
    elif style == "Product Showcase":
        hooks[0] = (f"Let's take a closer look sa {name}." if language == "Taglish" else (f"Silipin natin ang {name}." if language == "Filipino" else f"Take a closer look at {name}.") )
    elif style == "Feature Breakdown":
        hooks[0] = (f"Tatlong listed features ng {name}, isa-isahin natin." if language == "Filipino" else (f"Three listed features of {name}—let's break them down." if language == "English" else f"Three listed features ng {name}—isa-isahin natin."))
    elif style == "Budget Finds / Budol Finds":
        hooks[0] = (f"May nakita kang {name}? Check muna natin ang details bago ma-budol." if language != "English" else f"Found {name}? Check the details before you add it to your cart.")

    shot_list = [
        f"0–3 sec | Opening shot: show {name} clearly. Add on-screen text: '{hooks[0]}'.",
        f"3–7 sec | Feature close-up: show the product or listing detail for '{f1}'. Keep the label readable.",
        f"7–11 sec | Second feature: show '{f2}' using a real product shot or an accurate screen capture of the listing.",
        f"11–15 sec | Third feature: show '{f3}'. Add a short on-screen label; do not demonstrate a function you cannot verify.",
        "Final 2–3 sec | Show the product/listing and a neutral CTA: 'Check the full details before buying.'",
    ]
    tags = ["#affiliatefinds", "#productcheck", "#budolfinds", "#productdetails", "#tiktokaffiliate"]
    return ContentPack(hooks=hooks[:5], scripts=scripts[:3], shot_list=shot_list, captions=captions[:3], calls_to_action=ctas[:3], hashtags=tags).model_dump()


def _ollama_generate(brief, model):
    language_rules = {
        "Taglish": "Write natural Filipino Taglish as spoken by a Filipino creator. Use Filipino sentence structure with familiar English product terms. Do not write fully in English. Avoid awkward literal translations and forced slang.",
        "Filipino": "Write in natural, conversational Filipino. Keep commonly used product/technical terms in English when that sounds more natural.",
        "English": "Write in clear, natural conversational English.",
    }
    prompt = f"""You are a careful short-form affiliate content assistant for creators in the Philippines.
LANGUAGE: {brief['language']}. {language_rules.get(brief['language'], language_rules['Taglish'])}
CONTENT STYLE: {brief.get('content_style', 'Honest Product Review')} — {STYLE_GUIDES.get(brief.get('content_style', 'Honest Product Review'), '')}
ANGLE: {brief['angle']}. VOICE: {brief['tone']}.

FACTUAL ACCURACY:
- Use only facts explicitly supplied below.
- Never invent specifications, performance, personal experience, ratings, discounts, scarcity, health claims, or results.
- Do not call the product best, must-have, cheap, sulit, or worth it as an established fact.
- Do not imply a listed feature proves an unlisted result.
- If personal experience is not supplied, clearly make this a product-information overview, not a personal review.

Create 5 hooks, 3 spoken scripts with opening/body/closing (about 15–30 seconds), 5 specific shot instructions with timestamps, 3 captions, 3 CTAs, and up to 8 relevant hashtags. Scripts must sound natural when read aloud.
Return ONLY valid JSON with keys hooks, scripts, shot_list, captions, calls_to_action, hashtags.

Product: {brief['product_name']}
Category: {brief.get('category','')}
Verified features: {json.dumps(brief['features'], ensure_ascii=False)}
Price/promo supplied by user: {brief.get('price','')}
Target buyer: {brief.get('audience','')}
Creator notes: {brief.get('creator_notes','')}
"""
    data = json.dumps({"model": model, "prompt": prompt, "stream": False, "format": "json"}).encode()
    req = urllib.request.Request("http://localhost:11434/api/generate", data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=240) as response:
            result = json.loads(response.read().decode())
    except urllib.error.URLError as exc:
        raise RuntimeError("Could not reach Ollama at http://localhost:11434. Start Ollama and pull the selected model, or switch to Offline demo.") from exc
    raw = result.get("response", "")
    try:
        parsed = json.loads(raw)
        validated = ContentPack.model_validate(parsed).model_dump()
        return validated
    except (json.JSONDecodeError, ValidationError) as exc:
        raise RuntimeError(f"The model returned invalid content structure. Try again or use another model. Details: {exc}") from exc


def check_ollama():
    try:
        with urllib.request.urlopen("http://localhost:11434/api/tags", timeout=3) as response:
            return json.loads(response.read().decode())
    except Exception:
        return None


def generate_content_pack(brief, use_ollama=False, model="qwen2.5:3b"):
    if use_ollama:
        return _ollama_generate(brief, model), f"Local Ollama model: {model}"
    return _offline_pack(brief), "Offline demo templates (no AI model/API)"
