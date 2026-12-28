"""Deterministic, fact-conscious affiliate content templates.

The hosted beta intentionally uses curated templates rather than a generative AI
model. Language, content style, content angle, and writing tone each influence
multiple output sections.
"""

from typing import List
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


def _lang(language: str, taglish: str, filipino: str, english: str) -> str:
    if language == "Filipino":
        return filipino
    if language == "English":
        return english
    return taglish


def _tone(language: str, tone: str):
    """Return concise language-specific phrases for each writing tone."""
    banks = {
        "Taglish": {
            "Friendly and natural": {"lead": "Tara,", "bridge": "Sunod,", "reaction": "Kung curious ka,", "close": "Kung interested ka,"},
            "Practical and informative": {"lead": "Quick product check:", "bridge": "Next na detalye:", "reaction": "Para malinaw:", "close": "Para makumpleto ang info,"},
            "Playful but honest": {"lead": "Wait lang—facts muna:", "bridge": "Next na silip:", "reaction": "No hype muna:", "close": "Bago ma-budol,"},
            "Calm and straightforward": {"lead": "Simple product check:", "bridge": "Isa pang detalye:", "reaction": "Diretso sa facts:", "close": "Bago magdesisyon,"},
        },
        "Filipino": {
            "Friendly and natural": {"lead": "Tara,", "bridge": "Sunod,", "reaction": "Kung gusto mong malaman,", "close": "Kung interesado ka,"},
            "Practical and informative": {"lead": "Pagsusuri ng produkto:", "bridge": "Susunod na detalye:", "reaction": "Para malinaw:", "close": "Para kumpleto ang impormasyon,"},
            "Playful but honest": {"lead": "Sandali—datos muna:", "bridge": "Silipin naman natin:", "reaction": "Walang hype:", "close": "Bago mag-checkout,"},
            "Calm and straightforward": {"lead": "Simpleng pagsusuri:", "bridge": "Isa pang detalye:", "reaction": "Direkta sa impormasyon:", "close": "Bago magpasya,"},
        },
        "English": {
            "Friendly and natural": {"lead": "Let's take a look:", "bridge": "Next,", "reaction": "If you're curious,", "close": "If this interests you,"},
            "Practical and informative": {"lead": "Product check:", "bridge": "Next detail:", "reaction": "For clarity,", "close": "For complete information,"},
            "Playful but honest": {"lead": "Hold on—facts first:", "bridge": "One more look:", "reaction": "No hype, just facts:", "close": "Before checkout,"},
            "Calm and straightforward": {"lead": "A simple product check:", "bridge": "One more detail:", "reaction": "To keep it clear,", "close": "Before deciding,"},
        },
    }
    lang_bank = banks.get(language, banks["Taglish"])
    return lang_bank.get(tone, lang_bank["Friendly and natural"])


def _style_copy(language: str, style: str, name: str, category: str, audience: str, features: list):
    f1 = features[0]
    f2 = features[1] if len(features) > 1 else f1
    feature_line = ", ".join(features[:4])
    banks = {
        "Taglish": {
            "Honest Product Review": {
                "hooks": [
                    f"Bago ka mag-checkout ng {name}, silipin muna natin ang listed details.",
                    f"Product information muna tayo: ito ang nakasaad para sa {name}.",
                    f"Ano ang confirmed sa listing ng {name}? I-check natin isa-isa.",
                    f"No personal-use claims muna—facts lang tungkol sa {name}.",
                    f"I-compare ang listed features ng {name} sa actual needs mo.",
                ],
                "body": f"Based sa details na inilagay mo, listed ang {feature_line}. Product-information overview ito, hindi personal review o guarantee ng performance.",
                "caption": f"Honest product check: {name}. Listed features lang muna—{feature_line}. I-verify ang full details sa listing.",
                "shot": "Show the product and the matching listing details; keep the information factual and readable.",
            },
            "Problem-Solution": {
                "hooks": [
                    f"Student or commuter ka ba na naghahanap ng {category.lower()}? Check natin ang {name}.",
                    f"Kung priority mo ang {f1.lower()}, tingnan muna kung listed ito sa {name}.",
                    f"Bago pumili ng {category.lower()}, i-match muna ang features sa needs mo.",
                    f"May specific need ka? Start tayo sa verified details ng {name}.",
                    f"Hindi lahat ng product bagay sa lahat—check natin kung relevant sa'yo ang {name}.",
                ],
                "body": f"Kung kabilang ka sa {audience.lower()}, isipin kung relevant sa'yo ang {f1.lower()}. Nakalista rin ang {f2.lower()}. Features lang ang kaya nating i-confirm; ikaw ang mag-assess kung tugma ito sa needs mo.",
                "caption": f"Need check muna: {name}. Listed ang {feature_line}. Tingnan kung aligned ang features sa needs mo—walang assumed results.",
                "shot": "Open with a relatable everyday context, then show the specific listed feature connected to that need. Do not stage an unverified result.",
            },
            "Product Showcase": {
                "hooks": [
                    f"Quick showcase ng {name}—product muna ang focus natin.",
                    f"Ito ang {name}. Silipin natin ang itsura at listed features nito.",
                    f"Close-up muna tayo sa {name}, then check ang product details.",
                    f"Let's take a closer look sa {name}, one feature at a time.",
                    f"Kung curious ka sa {name}, samahan mo akong i-check ang details.",
                ],
                "body": f"Ipakita muna nang malinaw ang {name}. Then i-highlight ang listed details: {feature_line}. Visual showcase ito ng item at ng information na provided—hindi demo ng unverified performance.",
                "caption": f"Product showcase: silipin ang {name}. Close-up ng item plus these listed features: {feature_line}.",
                "shot": "Use a clean hero shot, a slow product close-up, and separate readable feature labels. Keep each shot focused on one visual detail.",
            },
            "Feature Breakdown": {
                "hooks": [
                    f"Tatlong listed features ng {name}—isa-isahin natin.",
                    f"Ano ang features ng {name}? Quick breakdown tayo, one by one.",
                    f"Unahin natin ang {f1}, then tingnan ang next details.",
                    f"Hindi specs overload—simple feature check lang para sa {name}.",
                    f"Let's break down ang listed features ng {name}, one at a time.",
                ],
                "body": f"Feature one: {f1}. Feature two: {f2}. Next, {features[2] if len(features) > 2 else f1}. Iyan ang mga nakalistang details. I-explain ang bawat isa gamit lang ang confirmed information.",
                "caption": f"Feature breakdown ng {name}: 1) {f1}; 2) {f2}; 3) {features[2] if len(features) > 2 else f1}. Details muna bago checkout.",
                "shot": "Give each supplied feature its own close-up or accurate listing card; show one feature per shot and keep its label on screen.",
            },
            "Budget Finds / Budol Finds": {
                "hooks": [
                    f"May nakita kang {name}? Budol check muna—facts bago checkout.",
                    f"Nasa cart mo na ba ang {name}? Silipin muna natin ang listed details.",
                    f"Bago ma-budol, alamin muna kung ano ang included sa {name}.",
                    f"Product find of the day? Check muna natin ang details ng {name}.",
                    f"Casual budol check tayo, pero verified details lang tungkol sa {name}.",
                ],
                "body": f"Budol-check ang style natin, pero facts pa rin. Nakalista sa product info ang {feature_line}. Hindi natin tatawaging mura, sulit, o discounted kung walang verified price comparison.",
                "caption": f"Budol check muna: {name}. Listed details: {feature_line}. Check ang current price at seller info bago mag-decide.",
                "shot": "Use a casual product-find reveal, then show the listed features and current listing price only if the user supplied a verified price.",
            },
        },
        "Filipino": {
            "Honest Product Review": {
                "hooks": [f"Bago bumili ng {name}, tingnan muna natin ang mga nakalistang detalye nito.", f"Narito ang impormasyong ibinigay tungkol sa {name}.", f"Ano ang nakasaad sa listahan ng {name}? Suriin natin isa-isa.", f"Mga kumpirmadong detalye muna tungkol sa {name}, hindi personal na pagsusuri.", f"Ihambing ang mga nakalistang tampok ng {name} sa iyong pangangailangan."],
                "body": f"Ayon sa impormasyong inilagay mo, nakalista ang {feature_line}. Buod ito ng product information, hindi pahayag ng personal na paggamit o garantiya ng performance.",
                "caption": f"Pagsusuri sa detalye: {name}. Mga nakalistang tampok lamang: {feature_line}. Beripikahin ang buong impormasyon sa listing.",
                "shot": "Ipakita ang produkto at ang katumbas na detalye sa listing; panatilihing malinaw at makatotohanan ang impormasyon.",
            },
            "Problem-Solution": {
                "hooks": [f"Naghahanap ka ba ng {category.lower()}? Suriin natin kung tugma sa kailangan mo ang {name}.", f"Kung mahalaga sa iyo ang {f1.lower()}, tingnan kung nakalista ito sa {name}.", f"Bago pumili ng {category.lower()}, ihambing muna ang mga tampok sa iyong pangangailangan.", f"May partikular kang kailangan? Magsimula tayo sa mga detalye ng {name}.", f"Hindi lahat ng produkto ay para sa lahat—suriin muna ang {name}."],
                "body": f"Kung kabilang ka sa {audience.lower()}, isipin kung mahalaga sa iyo ang {f1.lower()}. Nakalista rin ang {f2.lower()}. Ikaw ang magpapasya kung ang mga tampok na ito ay angkop sa iyong pangangailangan.",
                "caption": f"Suriin muna ang pangangailangan mo: {name}. Nakalista ang {feature_line}. Tingnan kung angkop ang mga tampok—huwag magpalagay ng resulta.",
                "shot": "Magsimula sa karaniwang sitwasyon, pagkatapos ay ipakita ang nakalistang tampok na may kaugnayan dito. Huwag magpakita ng hindi beripikadong resulta.",
            },
            "Product Showcase": {
                "hooks": [f"Silipin natin ang {name} at ang mga nakalistang tampok nito.", f"Ito ang {name}. Tingnan natin nang malinaw ang produkto at mga detalye.", f"Malapitan muna nating tingnan ang {name}, saka ang mga nakalistang tampok.", f"Narito ang mabilis na pagpapakilala sa {name}.", f"Kung nais mong malaman ang tungkol sa {name}, magsimula tayo sa itsura at detalye nito."],
                "body": f"Ipakita muna nang malinaw ang {name}. Pagkatapos, isa-isahing ipakita ang mga nakalistang detalye: {feature_line}. Pagpapakita ito ng produkto at ng impormasyong ibinigay, hindi ng hindi beripikadong performance.",
                "caption": f"Pagpapakilala sa {name}. Ipakita nang malapitan ang produkto at ang mga nakalistang tampok: {feature_line}.",
                "shot": "Gumamit ng malinaw na pangunahing kuha, malapitan na kuha ng produkto, at magkakahiwalay na label ng mga tampok.",
            },
            "Feature Breakdown": {
                "hooks": [f"Tatlong nakalistang tampok ng {name}—isa-isahin natin.", f"Ano ang mga tampok ng {name}? Narito ang maikling paghahati-hati.", f"Unahin natin ang {f1}, kasunod ang iba pang detalye.", f"Isa-isahin natin sa simpleng paraan ang mga tampok ng {name}.", f"Narito ang mga nakalistang tampok ng {name}, paisa-isa."],
                "body": f"Unang tampok: {f1}. Ikalawa: {f2}. Ikatlo: {features[2] if len(features) > 2 else f1}. Ipakaliwanag ang bawat isa gamit lamang ang impormasyong kumpirmado.",
                "caption": f"Mga tampok ng {name}: 1) {f1}; 2) {f2}; 3) {features[2] if len(features) > 2 else f1}. Suriin ang buong detalye bago bumili.",
                "shot": "Bigyan ng sariling close-up o malinaw na listing card ang bawat tampok; isang tampok bawat kuha.",
            },
            "Budget Finds / Budol Finds": {
                "hooks": [f"May nakita kang {name}? Suriin muna natin ang detalye bago bumili.", f"Nasa cart mo na ba ang {name}? Tingnan muna ang mga nakalistang detalye.", f"Bago mag-checkout, alamin muna natin kung ano ang kasama sa {name}.", f"May bagong produktong nakita? Narito ang dapat suriin tungkol sa {name}.", f"Tingnan muna natin ang impormasyon tungkol sa {name} bago magpasya."],
                "body": f"Kaswal na product check ang approach natin, pero manatili tayo sa facts. Nakalista ang {feature_line}. Huwag sabihing mura o sulit kung walang beripikadong paghahambing ng presyo.",
                "caption": f"Product check muna: {name}. Mga nakalistang detalye: {feature_line}. Suriin ang kasalukuyang presyo at seller bago magpasya.",
                "shot": "Gumamit ng kaswal na product reveal, pagkatapos ay ipakita ang mga tampok at ang aktuwal na presyo sa listing kung na-verify ito.",
            },
        },
        "English": {
            "Honest Product Review": {
                "hooks": [f"Before buying {name}, let's review its listed details.", f"Here is the product information supplied for {name}.", f"What does the listing actually say about {name}? Let's check.", f"Confirmed details first—not a personal-use review of {name}.", f"Compare the listed features of {name} with your needs."],
                "body": f"The information you entered lists {feature_line}. This is a product-information summary, not a claim of personal use or a performance guarantee.",
                "caption": f"Honest product check: {name}. Listed features only: {feature_line}. Verify the complete details on the listing.",
                "shot": "Show the product and the matching listing details; keep the information factual and readable.",
            },
            "Problem-Solution": {
                "hooks": [f"Looking for {category.lower()}? Let's see whether {name} fits your needs.", f"If {f1.lower()} matters to you, check whether {name} lists it.", f"Before choosing {category.lower()}, compare the listed features with your needs.", f"Have a specific need? Start with the verified details of {name}.", f"Not every product fits everyone—review {name} before deciding."],
                "body": f"If you are part of the {audience.lower()} audience, consider whether {f1.lower()} matters to you. {f2} is also listed. Decide whether these details fit your needs; do not assume a result.",
                "caption": f"Need check: {name}. Listed features: {feature_line}. Decide whether they match your needs without assuming a result.",
                "shot": "Open with a relatable everyday context, then show the specific listed feature connected to that need. Do not stage an unverified result.",
            },
            "Product Showcase": {
                "hooks": [f"Let's take a closer look at {name} and its listed features.", f"Here is {name}. Let's show the item and its product details.", f"Start with a product close-up, then review the details of {name}.", f"A quick visual introduction to {name}.", f"Curious about {name}? Let's focus on the item and its listed features."],
                "body": f"Show {name} clearly first. Then highlight the listed details one by one: {feature_line}. This is a visual showcase of the item and supplied information, not an unsupported performance demonstration.",
                "caption": f"Product showcase: take a closer look at {name}. Show the item and these listed features: {feature_line}.",
                "shot": "Use a clean hero shot, a slow product close-up, and separate readable feature labels. Keep each shot focused on one visual detail.",
            },
            "Feature Breakdown": {
                "hooks": [f"Three listed features of {name}—let's break them down.", f"What features are listed for {name}? Here is a quick breakdown.", f"Start with {f1}, then review the next details.", f"Let's explain the listed features of {name} one at a time.", f"Here are the supplied features of {name}, in order."],
                "body": f"First listed feature: {f1}. Second: {f2}. Third: {features[2] if len(features) > 2 else f1}. Explain each item using only the supplied information.",
                "caption": f"Feature breakdown for {name}: 1) {f1}; 2) {f2}; 3) {features[2] if len(features) > 2 else f1}. Review the full listing before buying.",
                "shot": "Give each supplied feature its own close-up or accurate listing card; show one feature per shot and keep its label on screen.",
            },
            "Budget Finds / Budol Finds": {
                "hooks": [f"Found {name}? Check the details before adding it to your cart.", f"Considering {name}? Start with the listed features.", f"Before checkout, see what is actually listed for {name}.", f"A new product find? Review the facts about {name} first.", f"A casual product check for {name}—details before decisions."],
                "body": f"Use a casual product-find approach, but stay with the facts. The listing information supplied includes {feature_line}. Do not call it cheap or a bargain without verified price comparisons.",
                "caption": f"Product check before checkout: {name}. Listed details: {feature_line}. Verify the current price and seller information.",
                "shot": "Use a casual product-find reveal, then show the listed features and current listing price only if the user supplied a verified price.",
            },
        },
    }
    lang_bank = banks.get(language, banks["Taglish"])
    return lang_bank.get(style, lang_bank["Honest Product Review"])



def _style_script_alt(language: str, style: str) -> str:
    banks = {
        "Taglish": {
            "Honest Product Review": "Ihiwalay ang listed facts sa assumptions. Kung hindi mo pa personally nagagamit ang item, huwag magbigay ng personal verdict.",
            "Problem-Solution": "Ipakita ang situation, banggitin ang relevant listed feature, at hayaang viewer ang mag-assess kung fit ito sa kanya.",
            "Product Showcase": "Keep the camera on the actual item; let the close-up shots and feature labels support the presentation.",
            "Feature Breakdown": "One feature at a time tayo. Pause after each detail para madaling sundan ng viewers.",
            "Budget Finds / Budol Finds": "Casual ang delivery, pero facts pa rin. Huwag gumamit ng fake sale, cheap, o sulit claims.",
        },
        "Filipino": {
            "Honest Product Review": "Ihiwalay ang nakalistang datos sa palagay. Kung hindi mo pa nagagamit ang item, huwag magbigay ng personal na hatol.",
            "Problem-Solution": "Ipakita ang sitwasyon, banggitin ang kaugnay na tampok, at hayaang magpasya ang manonood kung angkop ito.",
            "Product Showcase": "Ituon ang camera sa aktuwal na produkto; suportahan ang pagpapakita gamit ang malinaw na kuha at label.",
            "Feature Breakdown": "Isang tampok sa bawat pagkakataon. Huminto sandali pagkatapos ng bawat detalye para madaling sundan.",
            "Budget Finds / Budol Finds": "Kaswal ang paraan ng pagsasalita, pero manatili sa datos. Huwag mag-imbento ng sale o diskuwento.",
        },
        "English": {
            "Honest Product Review": "Separate listed facts from assumptions. If you have not used the item, do not give a first-hand verdict.",
            "Problem-Solution": "Show the situation, mention the relevant listed feature, and let viewers decide whether it fits their needs.",
            "Product Showcase": "Keep the camera on the actual item; use clear close-ups and labels to support the presentation.",
            "Feature Breakdown": "Cover one feature at a time. Pause after each detail so viewers can follow along.",
            "Budget Finds / Budol Finds": "Keep the delivery casual but factual. Do not invent sale, discount, or bargain claims.",
        },
    }
    return banks.get(language, banks["Taglish"]).get(style, banks["Taglish"]["Honest Product Review"])

def _angle_copy(language: str, angle: str, name: str, category: str, audience: str, features: list):
    f1 = features[0]
    f2 = features[1] if len(features) > 1 else f1
    f3 = features[2] if len(features) > 2 else f1
    if angle == "Product demonstration":
        return _lang(language,
            f"Sa footage, ipakita ang {name} at ang visible details ng {f1} at {f2}. Kung hindi nakikita ang function, gumamit ng accurate listing close-up instead.",
            f"Sa video, ipakita ang {name} at ang nakikitang detalye ng {f1} at {f2}. Kung hindi nakikita ang isang function, ipakita na lamang ang tumpak na detalye sa listing.",
            f"Show {name} and the visible details for {f1} and {f2}. If a function is not genuinely demonstrated, show an accurate listing close-up instead."), _lang(language,
            "Actual footage or an accurate listing capture lang ang gamitin; huwag mag-stage ng unverified result.",
            "Gumamit lamang ng aktuwal na kuha o tumpak na larawan mula sa listing; huwag magpakita ng hindi beripikadong resulta.",
            "Use actual footage or an accurate listing capture; do not stage an unverified result."), _lang(language,
            "I-check ang product video at listing para makita ang actual details.",
            "Tingnan ang aktuwal na produkto at ang mga detalye sa listing.",
            "Watch the product demonstration and check the listing details.")
    if angle == "Problem → solution":
        return _lang(language,
            f"Kung {audience.lower()} ka, isipin kung relevant sa'yo ang {f1.lower()}. May {f2.lower()} din sa listed features. I-assess kung tugma ito sa needs mo; hindi ito guarantee ng result.",
            f"Kung kabilang ka sa {audience.lower()}, isipin kung mahalaga sa iyo ang {f1.lower()}. Nakalista rin ang {f2.lower()}. Ikaw ang magpasya kung tugma ito sa iyong pangangailangan.",
            f"For {audience.lower()}, consider whether {f1.lower()} is relevant. {f2} is also listed. Decide whether these details fit your needs; they do not guarantee an outcome."), _lang(language,
            "Ipakita ang relatable na situation, then i-highlight ang feature na may connection sa need.",
            "Ipakita ang karaniwang sitwasyon, pagkatapos ay bigyang-diin ang tampok na may kaugnayan sa pangangailangan.",
            "Show a relatable situation, then highlight the feature connected to that need."), _lang(language,
            "I-compare kung tugma sa needs mo ang listed features.",
            "Ihambing kung tugma sa pangangailangan mo ang mga nakalistang tampok.",
            "Compare the listed features with your specific needs.")
    if angle == "Comparison":
        return _lang(language,
            f"I-compare ang {name} sa ibang {category.lower()} gamit ang parehong criteria. Start sa {f1}, then {f2} at {f3}; huwag maglagay ng competitor details na hindi mo na-verify.",
            f"Ihambing ang {name} sa ibang {category.lower()} gamit ang parehong pamantayan. Suriin ang {f1}, {f2}, at {f3}; huwag magdagdag ng datos na hindi beripikado.",
            f"Compare {name} with other {category.lower()} using the same criteria: {f1}, {f2}, and {f3}. Do not add competitor details you have not verified."), _lang(language,
            "Gumamit ng side-by-side checklist at leave blank ang competitor values hanggang ma-verify.",
            "Gumamit ng magkatabing checklist at huwag maglagay ng datos ng ibang produkto hangga't hindi ito beripikado.",
            "Use a side-by-side checklist and leave competitor values blank until verified."), _lang(language,
            "I-compare ang parehong features sa ibang options bago pumili.",
            "Ihambing ang parehong tampok sa iba pang pagpipilian bago pumili.",
            "Compare the same features across your options before choosing.")
    if angle == "Gift idea":
        return _lang(language,
            f"Kung naghahanap ka ng gift para sa {audience.lower()}, tingnan kung ang {f1.lower()} at {f2.lower()} ay relevant sa recipient. I-check ang preference nila bago magdesisyon.",
            f"Kung naghahanap ka ng regalo para sa {audience.lower()}, suriin kung ang {f1.lower()} at {f2.lower()} ay angkop sa tatanggap. Isaalang-alang ang gusto at pangangailangan niya.",
            f"If you are choosing a gift for {audience.lower()}, consider whether {f1.lower()} and {f2.lower()} fit the recipient's preferences and needs."), _lang(language,
            "Ipakita ang product nang maayos at lagyan ng labels ang mga feature na maaaring tingnan ng recipient.",
            "Ipakita nang maayos ang produkto at lagyan ng label ang mga tampok na maaaring suriin ng tatanggap.",
            "Present the product clearly and label the features the recipient may want to consider."), _lang(language,
            "Tingnan kung ang product details ay bagay sa recipient bago bumili.",
            "Suriin kung angkop sa tatanggap ang mga detalye ng produkto bago bumili.",
            "Check whether the listed details suit the recipient before buying.")
    return _lang(language,
        f"Batay sa details na nilagay mo, listed ang {', '.join(features[:4])}. Product info ito, hindi personal-use feedback.",
        f"Ayon sa impormasyong inilagay mo, nakalista ang {', '.join(features[:4])}. Buod ito ng detalye, hindi personal na feedback.",
        "This is a summary of the information you entered; check the actual listing for updates."), _lang(language,
        "Ipakita ang product at ang complete listing details; panatilihing malinaw ang labels.",
        "Ipakita ang produkto at kumpletong detalye sa listing; panatilihing malinaw ang mga label.",
        "Show the product and the complete listing details; keep labels clear."), _lang(language,
        "I-check ang full specs, price, at seller details sa actual listing.",
        "Tingnan ang buong detalye, presyo, at impormasyon ng nagbebenta sa mismong listing.",
        "Check the full specifications, price, and seller details on the actual listing.")


def _tone_edit(text: str, language: str, tone: str, phrases: dict) -> str:
    """Apply selected tone visibly without adding factual product claims."""
    # Prefix changes are deliberately short so the output still reads naturally.
    if tone == "Friendly and natural":
        prefix = _lang(language, "Tara, ", "Tara, ", "Let's ")
    elif tone == "Practical and informative":
        prefix = _lang(language, "Quick detail: ", "Mahalagang detalye: ", "Key detail: ")
    elif tone == "Playful but honest":
        prefix = _lang(language, "Wait lang, ", "Sandali, ", "Quick pause: ")
    else:
        prefix = _lang(language, "Simple lang: ", "Sa madaling sabi: ", "Simply put: ")
    # Avoid excessive repeated prefixes; this function is used on selected lines.
    return prefix + text[0].lower() + text[1:] if text else text


def _offline_pack(brief: dict) -> dict:
    name = str(brief.get("product_name", "")).strip()
    if not name:
        raise ValueError("Product name is required.")
    features = [str(x).strip() for x in brief.get("features", []) if str(x).strip()]
    if not features:
        raise ValueError("At least one verified product feature is required.")

    category = str(brief.get("category") or "product").strip()
    audience = str(brief.get("audience") or "mga naghahanap ng ganitong product").strip()
    language = brief.get("language", "Taglish")
    style = brief.get("content_style", "Honest Product Review")
    angle = brief.get("angle", "Honest product overview")
    tone = brief.get("tone", "Friendly and natural")

    phrases = _tone(language, tone)
    style_data = _style_copy(language, style, name, category, audience, features)
    angle_body, angle_visual, angle_cta = _angle_copy(language, angle, name, category, audience, features)

    def tone_prefix(text: str, phrase: str) -> str:
        """Add a short tone cue without duplicating punctuation."""
        text = text.strip()
        if not text:
            return phrase
        return f"{phrase} {text[0].lower() + text[1:]}"

    style_hooks = style_data["hooks"]
    angle_hook = {
        "Product demonstration": _lang(language,
            f"Gusto mo makita ang actual details ng {name}? Ipakita natin ang listed features.",
            f"Tingnan natin ang aktuwal na detalye ng {name} at ang mga nakalistang tampok.",
            f"Want to see the actual details of {name}? Let's show its listed features."),
        "Problem → solution": _lang(language,
            f"May specific need ka ba? Check kung relevant sa'yo ang {features[0].lower()} sa {name}.",
            f"May partikular ka bang kailangan? Suriin kung mahalaga sa iyo ang {features[0].lower()} sa {name}.",
            f"Have a specific need? Check whether {features[0].lower()} matters to you in {name}."),
        "Comparison": _lang(language,
            f"Nagko-compare ka ng {category.lower()}? Isama ang {name} sa feature checklist.",
            f"Naghahambing ka ba ng {category.lower()}? Isama ang {name} sa checklist ng mga tampok.",
            f"Comparing {category.lower()}? Add {name} to your feature checklist."),
        "Gift idea": _lang(language,
            f"Looking for a gift? Check kung relevant sa recipient ang listed features ng {name}.",
            f"Naghahanap ng regalo? Suriin kung angkop sa tatanggap ang mga tampok ng {name}.",
            f"Looking for a gift? Check whether {name}'s listed features suit the recipient."),
    }.get(angle)

    hooks = [
        tone_prefix(style_hooks[0], phrases["lead"]),
        tone_prefix(style_hooks[1], phrases["bridge"]),
        tone_prefix(style_hooks[2], phrases["reaction"]),
        style_hooks[3],
        tone_prefix(angle_hook, phrases["close"]) if angle_hook else style_hooks[4],
    ]

    opening_label, body_label, closing_label = (
        ("PANIMULA", "GITNA", "PANGWAKAS") if language == "Filipino"
        else ("OPENING", "BODY", "CLOSING")
    )
    f1 = features[0]
    f2 = features[1] if len(features) > 1 else f1
    f3 = features[2] if len(features) > 2 else f1
    feature_sequence = _lang(language,
        f"Listed features: {f1}; {f2}; at {f3}.",
        f"Mga nakalistang tampok: {f1}; {f2}; at {f3}.",
        f"Listed features: {f1}; {f2}; and {f3}.")
    style_alt = _style_script_alt(language, style)
    tone_close_text = _lang(language,
        "i-check ang complete listing bago mag-checkout.",
        "tingnan ang kumpletong listing bago bumili.",
        "review the complete listing before checkout.")

    scripts = [
        f"{opening_label}: {hooks[0]}\n\n{body_label}: {style_data['body']} {angle_body}\n\n{closing_label}: {tone_prefix(angle_cta, phrases['close'])}",
        f"{opening_label}: {hooks[1]}\n\n{body_label}: {angle_visual} {feature_sequence}\n\n{closing_label}: {tone_prefix(tone_close_text, phrases['bridge'])}",
        f"{opening_label}: {hooks[2]}\n\n{body_label}: {style_alt} {angle_body}\n\n{closing_label}: {tone_prefix(tone_close_text, phrases['reaction'])}",
    ]

    captions = [
        f"{tone_prefix(style_data['caption'], phrases['lead'])} {angle_cta}",
        f"{tone_prefix(angle_body, phrases['bridge'])} {name}.",
        f"{tone_prefix(feature_sequence, phrases['reaction'])} {angle_cta}",
    ]

    shot_list = [
        f"0–3 sec | {style_data['shot']} Add opening text: '{hooks[0]}'.",
        f"3–7 sec | {angle_visual} Feature to show: '{f1}'.",
        f"7–11 sec | Show the next verified detail: '{f2}'. Use an actual product shot or accurate listing capture.",
        f"11–15 sec | Show '{f3}' with a readable on-screen label; do not imply unlisted performance.",
        f"Final 2–3 sec | {angle_cta} {phrases['close']}",
    ]
    if style == "Feature Breakdown":
        shot_list[1] = f"3–7 sec | Feature 1 close-up: '{f1}'. Add this exact label on screen."
        shot_list[2] = f"7–11 sec | Feature 2 close-up: '{f2}'. Keep the label visible long enough to read."
        shot_list[3] = f"11–15 sec | Feature 3 close-up: '{f3}'. Do not add any unlisted specification."
    elif style == "Product Showcase":
        shot_list[1] = "3–7 sec | Slow close-up of the actual product; keep the full item in frame."
        shot_list[2] = f"7–11 sec | Detail shot or accurate listing card for '{f1}' and '{f2}'."
    elif style == "Problem-Solution":
        shot_list[1] = "3–7 sec | Show a relatable context for the target audience; do not claim the product solves a problem by itself."
        shot_list[2] = f"7–11 sec | Highlight the relevant listed feature '{f1}' and explain it neutrally."
    elif style == "Budget Finds / Budol Finds":
        shot_list[1] = "3–7 sec | Casual product reveal. Do not add a fake sale badge or an unverified price claim."

    angle_instruction = {
        "Honest product overview": _lang(language,
            "Show a neutral product view and the supplied details; do not simulate first-hand use.",
            "Ipakita ang produkto at ang ibinigay na detalye; huwag magkunwaring personal itong nagamit.",
            "Show a neutral product view and the supplied details; do not simulate first-hand use."),
        "Product demonstration": _lang(language,
            "Actual footage or accurate listing capture lang; huwag mag-stage ng unverified result.",
            "Aktuwal na kuha o tumpak na listing capture lamang; huwag magpakita ng hindi beripikadong resulta.",
            "Use actual footage or an accurate listing capture; do not stage an unverified result."),
        "Problem → solution": _lang(language,
            "Show a relatable context, then the listed feature connected to that need; no result promises.",
            "Ipakita ang karaniwang sitwasyon, saka ang tampok na may kaugnayan dito; huwag mangako ng resulta.",
            "Show a relatable context, then the listed feature connected to that need; do not promise a result."),
        "Comparison": _lang(language,
            "Use a side-by-side checklist; leave competitor values blank until independently verified.",
            "Gumamit ng magkatabing checklist; huwag punan ang detalye ng ibang produkto hangga't hindi beripikado.",
            "Use a side-by-side checklist; leave competitor values blank until independently verified."),
        "Gift idea": _lang(language,
            "Show the item neatly and label features a recipient may want to consider.",
            "Ipakita nang maayos ang produkto at lagyan ng label ang mga tampok na maaaring isaalang-alang ng tatanggap.",
            "Show the item clearly and label features the recipient may want to consider."),
    }.get(angle, "Show the product and supplied information clearly.")
    shot_list[4] = f"Final 2–3 sec | {angle_instruction} {tone_prefix(angle_cta, phrases['close'])}"

    ctas = [
        tone_prefix(angle_cta, phrases["close"]),
        tone_prefix(_lang(language,
            "i-save ito habang nagko-compare ka ng options.",
            "i-save ito habang naghahambing ng mga pagpipilian.",
            "save this while comparing your options."), phrases["bridge"]),
        tone_prefix(_lang(language,
            "basahin ang recent buyer reviews at i-verify ang seller details bago mag-checkout.",
            "basahin ang mga review at beripikahin ang impormasyon ng seller bago bumili.",
            "read recent buyer reviews and verify seller details before checkout."), phrases["reaction"]),
    ]

    tags = ["#affiliatefinds", "#productcheck", "#productdetails", "#tiktokaffiliate"]
    style_tag = {
        "Honest Product Review": "#honestproductcheck",
        "Problem-Solution": "#productforaneed",
        "Product Showcase": "#productshowcase",
        "Feature Breakdown": "#featurebreakdown",
        "Budget Finds / Budol Finds": "#budolcheck",
    }.get(style)
    if style_tag:
        tags.append(style_tag)

    result = ContentPack(
        hooks=hooks,
        scripts=scripts,
        shot_list=shot_list,
        captions=captions,
        calls_to_action=ctas,
        hashtags=tags,
    ).model_dump()
    return result

def generate_content_pack(brief: dict, use_ollama: bool = False, model: str = "qwen2.5:3b"):
    """Generate template-based output for the hosted beta.

    Ollama is intentionally disabled in the hosted beta build because the local
    service on a user's computer is not reachable from Streamlit Community Cloud.
    """
    return _offline_pack(brief), "Offline demo templates (no AI model/API)"
