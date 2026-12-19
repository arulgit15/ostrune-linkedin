"""
LinkedIn Content Generator for Ostrune Digital.
Generates LinkedIn-SEO captions (zero links in body, zero AI cliches) plus either:
  - 5-slide 4:5 multi-image swipe deck ("deck")
  - High-density single comparison/checklist infographic ("single")
"""

import json
import os
import re
from typing import Any

import requests

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TOPICS_PATH = os.path.join(ROOT_DIR, "content", "topics.json")

BANNED_CLICHES = [
    "elevate",
    "seamless",
    "unleash",
    "next-gen",
    "game-changer",
    "revolutionary",
    "delve",
    "tapestry",
    "in today's fast-paced",
    "in today's digital landscape",
]

TECH_JARGON = [
    "next.js",
    "nextjs",
    "supabase",
    "tailwind",
    "typescript",
    "react native",
]


def load_topics() -> list[dict[str, Any]]:
    with open(TOPICS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def pick_topic(topics: list[dict[str, Any]], used_ids: set[str], topic_id: str | None = None) -> dict[str, Any]:
    if topic_id:
        for t in topics:
            if t["id"] == topic_id:
                return t
    remaining = [t for t in topics if t["id"] not in used_ids]
    pool = remaining if remaining else topics
    return pool[0]


def validate_packet(packet: dict[str, Any], fmt: str) -> tuple[bool, list[str]]:
    errors: list[str] = []
    caption = str(packet.get("post_caption", "")).strip()
    comment = str(packet.get("first_comment", "")).strip()

    if len(caption) < 180 or len(caption) > 1800:
        errors.append(f"post_caption length {len(caption)} outside 180..1800")
    if "http://" in caption.lower() or "https://" in caption.lower():
        errors.append("post_caption contains URL (must stay in first_comment only)")
    if "**" in caption or "__" in caption:
        errors.append("post_caption contains markdown bold/underline syntax")

    lower_all = (caption + " " + json.dumps(packet.get("slides", []))).lower()
    for word in BANNED_CLICHES:
        if word in lower_all:
            errors.append(f"banned AI cliche: {word}")
    for tech in TECH_JARGON:
        if tech in lower_all:
            errors.append(f"restricted tech jargon in client pitch: {tech}")

    if "http" not in comment:
        errors.append("first_comment missing reference URL")

    if fmt == "deck":
        slides = packet.get("slides") or []
        if len(slides) != 5:
            errors.append(f"deck requires exactly 5 slides, got {len(slides)}")
        for idx, s in enumerate(slides):
            if not s.get("title") or not s.get("body"):
                errors.append(f"slide {idx + 1} missing title or body")
    else:
        single = packet.get("single_card") or {}
        if not single.get("headline") or len(single.get("bad_points", [])) < 3 or len(single.get("good_points", [])) < 3:
            errors.append("single_card missing headline or 3 bad/good comparison points")

    return len(errors) == 0, errors


def _offline_fallback(topic_obj: dict[str, Any], fmt: str) -> dict[str, Any]:
    topic = topic_obj["topic"]
    angle = topic_obj["core_angle"]
    link = topic_obj["link_path"]
    pillar = topic_obj["pillar"]

    caption = (
        f"{topic}.\n\n"
        f"{angle}\n\n"
        f"Most business owners assume fixing this requires rebuilding everything from scratch.\n\n"
        f"In reality, three focused changes drive almost all of the gain:\n"
        f"1. Simplify the first mobile screen so visitors understand your offer in 3 seconds.\n"
        f"2. Remove slow page bloat so mobile load times stay under 1 second.\n"
        f"3. Add clear answer blocks and structured signals so both Google and AI search tools cite your business.\n\n"
        f"Save this breakdown for your next website or growth review. What is slowing down your inquiries right now?\n\n"
        f"#WebDesign #TechnicalSEO #B2BGrowth #ConversionOptimization"
    )

    first_comment = (
        f"Read the full checklist & examples on Ostrune Digital: {link}"
    )

    if fmt == "deck":
        return {
            "id": topic_obj["id"],
            "format": "deck",
            "pillar": pillar,
            "target_audience": topic_obj["target_audience"],
            "post_caption": caption,
            "first_comment": first_comment,
            "slides": [
                {
                    "tag": "01 / THE REAL BOTTLENECK",
                    "title": topic,
                    "body": angle,
                    "highlight": "Swipe for the 3-step fix",
                },
                {
                    "tag": "02 / WHY MOST SITES LOSE BUYERS",
                    "title": "Slow loading + buried value propositions kill trust early",
                    "body": "When visitors wait 4+ seconds on mobile or cannot tell what you sell immediately, paid clicks and organic traffic bounce back to competitors.",
                    "highlight": "Every extra second costs conversions",
                },
                {
                    "tag": "03 / STEP 1 — CLARITY & SPEED",
                    "title": "Match the platform to the business goal",
                    "body": "Whether on Shopify, WordPress, or a custom web build, strip heavy unused scripts and lead with one specific buyer outcome.",
                    "highlight": "Target < 1.0s mobile load",
                },
                {
                    "tag": "04 / STEP 2 — GOOGLE + AI SEARCH",
                    "title": "Structure pages for SEO, AEO & GEO",
                    "body": "Add direct Q&A sections, verified outcomes, comparison tables, and clean schema so search engines and AI answers recommend you.",
                    "highlight": "Built for Google + AI Overviews",
                },
                {
                    "tag": "05 / SAVE & APPLY",
                    "title": "Audit your own site against these 3 checks this week",
                    "body": "Want us to review your current website speed, search visibility, and conversion gaps? Check the link in the comments.",
                    "highlight": "Save this post for reference",
                },
            ],
        }

    return {
        "id": topic_obj["id"],
        "format": "single",
        "pillar": pillar,
        "target_audience": topic_obj["target_audience"],
        "post_caption": caption,
        "first_comment": first_comment,
        "single_card": {
            "eyebrow": f"{pillar.upper()} • FIELD CHECKLIST",
            "headline": topic,
            "subhead": angle,
            "bad_title": "What Holds Back Growth",
            "bad_points": [
                "Slow 4+ second mobile loading from bloated templates",
                "Generic headlines that sound like every competitor",
                "Missing structured answers for Google & AI search",
            ],
            "good_title": "Ostrune Conversion Standard",
            "good_points": [
                "Sub-second speed on custom builds, Shopify, or WordPress",
                "Clear offer clarity + guided lead intake above the fold",
                "On-Page, Off-Page, AEO & GEO citation architecture",
            ],
            "footer_cta": "Save this sheet • Full guide in first comment",
        },
    }


def _call_gemini(topic_obj: dict[str, Any], fmt: str) -> dict[str, Any] | None:
    api_key = os.environ.get("GOOGLE_API_KEY", "").strip()
    if not api_key:
        return None

    schema_hint = (
        """
  "slides": [
    {"tag": "01 / HOOK", "title": "...", "body": "...", "highlight": "..."},
    {"tag": "02 / PROBLEM", "title": "...", "body": "...", "highlight": "..."},
    {"tag": "03 / FIX PART 1", "title": "...", "body": "...", "highlight": "..."},
    {"tag": "04 / FIX PART 2", "title": "...", "body": "...", "highlight": "..."},
    {"tag": "05 / RECAP & CTA", "title": "...", "body": "...", "highlight": "..."}
  ]"""
        if fmt == "deck"
        else """
  "single_card": {
    "eyebrow": "SHORT CATEGORY TAG",
    "headline": "Bold 7-11 word headline",
    "subhead": "1 concise explanatory sentence",
    "bad_title": "Common Mistake",
    "bad_points": ["point 1", "point 2", "point 3"],
    "good_title": "Better Approach",
    "good_points": ["point 1", "point 2", "point 3"],
    "footer_cta": "Save this sheet • Link in first comment"
  }"""
    )

    prompt = f"""You are the founder of Ostrune Digital writing a high-reach LinkedIn post for business owners, startups, and small creators.

TOPIC ID: {topic_obj['id']}
PILLAR: {topic_obj['pillar']}
TARGET AUDIENCE: {topic_obj['target_audience']}
TOPIC: {topic_obj['topic']}
CORE ANGLE: {topic_obj['core_angle']}
RESOURCE URL (PUT ONLY IN first_comment, NEVER IN post_caption): {topic_obj['link_path']}

STRICT RULES (DEC 2026 LINKEDIN ALGORITHM + BRAND POSITIONING):
1. post_caption MUST be plain text (NO markdown **bold** or __underline__), 350 to 1,100 characters, crisp short paragraphs optimized for dwell time & bookmarks, ending with a genuine question + 3 to 4 clean hashtags.
2. NEVER put any http/https URL inside post_caption. Put {topic_obj['link_path']} inside first_comment only.
3. NEVER mention specific developer frameworks (Next.js, React, Supabase, Tailwind, TypeScript). Keep focus strictly on business outcomes (speed, conversions, Shopify/WordPress/custom websites, mobile apps, On-Page/Off-Page/Technical SEO, AEO, GEO).
4. NEVER use AI clichés: elevate, seamless, unleash, next-gen, game-changer, revolutionary, delve, tapestry.
5. No engagement bait like "Comment PDF" or "Drop YES". Invite real insights and saves.
6. Keep slide text crisp and mobile-readable: slide title <= 11 words, slide body <= 28 words.

Return ONLY valid JSON:
{{
  "id": "{topic_obj['id']}",
  "format": "{fmt}",
  "pillar": "{topic_obj['pillar']}",
  "target_audience": "{topic_obj['target_audience']}",
  "post_caption": "...",
  "first_comment": "Full guide & examples here: {topic_obj['link_path']}",{schema_hint}
}}"""

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.6, "responseMimeType": "application/json"},
    }
    try:
        resp = requests.post(url, json=payload, timeout=30)
        if not resp.ok:
            print(f"[WARN] Gemini HTTP {resp.status_code}: {resp.text[:160]}")
            return None
        raw_text = resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
        raw_text = re.sub(r"^```json\s*|\s*```$", "", raw_text)
        return json.loads(raw_text)
    except Exception as exc:
        print(f"[WARN] Gemini generation error: {exc}")
        return None


def generate_linkedin_packet(topic_obj: dict[str, Any], fmt: str) -> dict[str, Any]:
    for attempt in range(1, 4):
        candidate = _call_gemini(topic_obj, fmt)
        if candidate:
            ok, errs = validate_packet(candidate, fmt)
            if ok:
                print(f"[QA PASS] {topic_obj['id']} ({fmt}) via Gemini (attempt {attempt})")
                return candidate
            print(f"[QA RETRY {attempt}] {errs}")

    print(f"[FALLBACK] Using deterministic Sketch Livre packet for {topic_obj['id']} ({fmt})")
    fallback = _offline_fallback(topic_obj, fmt)
    ok, errs = validate_packet(fallback, fmt)
    if not ok:
        raise RuntimeError(f"Offline fallback QA failure: {errs}")
    return fallback
