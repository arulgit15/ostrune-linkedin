"""
LinkedIn Content Generator for Ostrune Digital.
Generates humanized, plain-English founder field-note captions (zero URLs in body,
zero AI buzzwords) plus rich multi-layout slide data for:
  - 5-slide 4:5 PDF carousel ("deck") with 5 distinct slide structures
  - Single 4:5 comparison cheat sheet ("single")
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
    "unlock",
    "supercharge",
    "streamline",
    "cutting-edge",
    "harness",
    "digital infrastructure",
    "silently killing",
    "every click counts",
    "every click actually counts",
    "walking out the door",
    "in today's fast-paced",
    "in today's digital landscape",
    "at ostrune digital, we help",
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

    if len(caption) < 220 or len(caption) > 1250:
        errors.append(f"post_caption length {len(caption)} outside 220..1250")
    if "http://" in caption.lower() or "https://" in caption.lower():
        errors.append("post_caption contains URL (keep links out of body)")
    if "**" in caption or "__" in caption:
        errors.append("post_caption contains markdown bold/underline syntax")

    lower_all = (
        caption
        + " "
        + json.dumps(packet.get("slides", []))
        + " "
        + json.dumps(packet.get("single_card", {}))
    ).lower()
    for word in BANNED_CLICHES:
        if word in lower_all:
            errors.append(f"banned AI/agency cliche: {word}")
    for tech in TECH_JARGON:
        if tech in lower_all:
            errors.append(f"restricted tech jargon in client pitch: {tech}")

    if "http" not in comment:
        errors.append("first_comment missing reference URL")

    if fmt == "deck":
        slides = packet.get("slides") or []
        if len(slides) != 5:
            errors.append(f"deck requires exactly 5 slides, got {len(slides)}")
        else:
            s1, s2, s3, s4, s5 = slides
            if not s1.get("title") or not s1.get("subtitle") or not s1.get("visual_stat"):
                errors.append("slide 1 (hook) missing title, subtitle, or visual_stat")
            if not s2.get("title") or len(s2.get("bad_points", [])) < 2 or len(s2.get("good_points", [])) < 2:
                errors.append("slide 2 (split) missing title or 2 bad/good points")
            if not s3.get("title") or len(s3.get("steps", [])) < 3:
                errors.append("slide 3 (steps) missing title or 3 numbered steps")
            if not s4.get("title") or not s4.get("before_metric") or not s4.get("after_metric") or len(s4.get("takeaways", [])) < 2:
                errors.append("slide 4 (proof) missing title, metrics, or 2 takeaways")
            if not s5.get("title") or len(s5.get("checklist", [])) < 3 or not s5.get("cta_line"):
                errors.append("slide 5 (closer) missing title, 3 checklist items, or cta_line")
    else:
        single = packet.get("single_card") or {}
        if (
            not single.get("headline")
            or len(single.get("bad_points", [])) < 3
            or len(single.get("good_points", [])) < 3
        ):
            errors.append("single_card missing headline or 3 bad/good comparison points")

    return len(errors) == 0, errors


def _offline_fallback(topic_obj: dict[str, Any], fmt: str) -> dict[str, Any]:
    topic = topic_obj["topic"]
    angle = topic_obj["core_angle"]
    link = topic_obj["link_path"]
    pillar = topic_obj["pillar"]
    audience = topic_obj["target_audience"]

    if "seo" in pillar.lower() or "aeo" in pillar.lower() or "geo" in pillar.lower():
        opener = "I checked 5 business websites in Google and AI search answers this week."
        vs_bad = ("Traditional blog fluff", "Skipped by AI answers")
        vs_good = ("Direct answer + schema", "Cited in search & AI")
    else:
        opener = "I checked 5 business websites on 4G mobile data this week."
        vs_bad = ("Typical slow setup (4.2s)", "~50% bounce before reading")
        vs_good = ("Clean fast build (0.9s)", "Full offer visible fast")

    caption = (
        f"{opener}\n\n"
        f"{topic}.\n\n"
        f"{angle}\n\n"
        f"Before rewriting everything from scratch, check three things:\n"
        f"1. Does your main headline load in under 1 second on mobile?\n"
        f"2. Can a first-time buyer tell what you sell without scrolling?\n"
        f"3. Do Google and AI tools (ChatGPT, Perplexity) get direct answers on the page?\n\n"
        f"When did you last test your own site from a buyer's phone?\n\n"
        f"#WebDesign #TechnicalSEO #WebsiteSpeed #B2BGrowth"
    )

    first_comment = f"Full breakdown and examples: {link}"

    if fmt == "deck":
        return {
            "id": topic_obj["id"],
            "format": "deck",
            "pillar": pillar,
            "target_audience": audience,
            "doc_title": topic_obj.get("doc_title", topic[:60]),
            "post_caption": caption,
            "first_comment": first_comment,
            "slides": [
                {
                    "tag": "01 / FIELD NOTE",
                    "title": topic,
                    "subtitle": angle,
                    "visual_stat": {
                        "caption": "Quick Field Snapshot",
                        "bad_label": vs_bad[0],
                        "bad_note": vs_bad[1],
                        "good_label": vs_good[0],
                        "good_note": vs_good[1],
                    },
                },
                {
                    "tag": "02 / WHERE LEADS LEAK",
                    "title": "Why busy visitors leave before contacting you",
                    "bad_title": "What pushes buyers away",
                    "bad_points": [
                        "Heavy 5 MB images and unused scripts stall mobile screens",
                        "Vague slogans hide what you do and who it is for",
                    ],
                    "good_title": "What keeps them reading",
                    "good_points": [
                        "Lightweight pages load the main offer in under 1 second",
                        "Clear headline + direct next step sit right at the top",
                    ],
                },
                {
                    "tag": "03 / 3-STEP FIX",
                    "title": "Three fixes that move conversions without a full rebuild",
                    "steps": [
                        {
                            "num": "01",
                            "head": "Cut mobile page weight first",
                            "detail": "Compress oversized hero graphics and defer non-critical third-party scripts.",
                        },
                        {
                            "num": "02",
                            "head": "Make the first screen crystal clear",
                            "detail": "State who you help, the problem you solve, and one clear action button.",
                        },
                        {
                            "num": "03",
                            "head": "Structure answers for Google & AI",
                            "detail": "Add direct Q&A blocks, verified proof, and clean schema for search engines.",
                        },
                    ],
                },
                {
                    "tag": "04 / REAL IMPACT",
                    "title": "Fix the page before spending more on ads",
                    "before_metric": {"value": "4.2s", "label": "Bloated mobile load"},
                    "after_metric": {"value": "0.9s", "label": "Clean speed upgrade"},
                    "takeaways": [
                        "More paid visitors actually read your offer instead of hitting Back",
                        "Faster pages and clean answers earn better rankings on Google & AI search",
                    ],
                },
                {
                    "tag": "05 / QUICK SELF-CHECK",
                    "title": "Run these 3 checks on your own site today",
                    "checklist": [
                        "Open your homepage on 4G mobile — does it load under 1.5s?",
                        "Ask a customer what you sell after a 5-second glance",
                        "Search your service in ChatGPT or Google to see if you appear",
                    ],
                    "cta_line": "Save this guide • Visit ostrune.netlify.app or DM me 'AUDIT' for a quick human look.",
                },
            ],
        }

    return {
        "id": topic_obj["id"],
        "format": "single",
        "pillar": pillar,
        "target_audience": audience,
        "post_caption": caption,
        "first_comment": first_comment,
        "single_card": {
            "eyebrow": f"FOR {audience.upper()}",
            "headline": topic,
            "subhead": angle,
            "bad_title": "What Leaks Leads Today",
            "bad_points": [
                "4+ second mobile loading from heavy assets and script bloat",
                "Generic headline that sounds identical to every competitor",
                "Buried answers that Google and AI assistants skip past",
            ],
            "good_title": "Clean Growth Standard",
            "good_points": [
                "Under 1 second mobile load on Shopify, WordPress, or custom builds",
                "Clear buyer outcome and guided intake right on screen one",
                "On-Page, Off-Page, AEO & GEO signals built cleanly together",
            ],
            "footer_cta": "Save this sheet for your next review",
        },
    }


def _call_gemini(topic_obj: dict[str, Any], fmt: str) -> dict[str, Any] | None:
    api_key = os.environ.get("GOOGLE_API_KEY", "").strip()
    if not api_key:
        return None

    schema_hint = (
        """
  "slides": [
    {
      "tag": "01 / FIELD NOTE",
      "title": "Crisp 6-10 word hook headline",
      "subtitle": "1 plain human sentence explaining the real cost (max 18 words)",
      "visual_stat": {
        "bad_label": "Short slow/bad label (e.g. '4.2s mobile load')",
        "bad_note": "Short consequence (max 5 words)",
        "good_label": "Short fixed label (e.g. '0.9s clean load')",
        "good_note": "Short win (max 5 words)"
      }
    },
    {
      "tag": "02 / WHERE IT BREAKS",
      "title": "Short heading (max 9 words)",
      "bad_title": "What slows growth",
      "bad_points": ["Concrete mistake 1 (max 11 words)", "Concrete mistake 2 (max 11 words)"],
      "good_title": "What works better",
      "good_points": ["Concrete fix 1 (max 11 words)", "Concrete fix 2 (max 11 words)"]
    },
    {
      "tag": "03 / 3 PRACTICAL FIXES",
      "title": "Short heading (max 9 words)",
      "steps": [
        {"num": "01", "head": "Short step title (max 6 words)", "detail": "Plain concrete action (max 15 words)"},
        {"num": "02", "head": "Short step title (max 6 words)", "detail": "Plain concrete action (max 15 words)"},
        {"num": "03", "head": "Short step title (max 6 words)", "detail": "Plain concrete action (max 15 words)"}
      ]
    },
    {
      "tag": "04 / BEFORE & AFTER",
      "title": "Short heading (max 9 words)",
      "before_metric": {"value": "Short stat like '4.2s' or 'Page 3'", "label": "3-4 word label"},
      "after_metric": {"value": "Short target like '0.9s' or 'Cited #1'", "label": "3-4 word label"},
      "takeaways": ["Concrete outcome 1 (max 13 words)", "Concrete outcome 2 (max 13 words)"]
    },
    {
      "tag": "05 / QUICK SELF-CHECK",
      "title": "Short closing takeaway (max 9 words)",
      "checklist": [
        "Yes/no self-check question 1 (max 11 words)",
        "Yes/no self-check question 2 (max 11 words)",
        "Yes/no self-check question 3 (max 11 words)"
      ],
      "cta_line": "Save this guide • Visit ostrune.netlify.app or DM me 'AUDIT' for a quick review."
    }
  ]"""
        if fmt == "deck"
        else """
  "single_card": {
    "eyebrow": "FOR <TARGET AUDIENCE IN CAPS>",
    "headline": "Bold 7-10 word plain-English headline",
    "subhead": "1 short concrete sentence (max 18 words)",
    "bad_title": "Common Mistake",
    "bad_points": ["Concrete mistake 1 (max 11 words)", "Concrete mistake 2 (max 11 words)", "Concrete mistake 3 (max 11 words)"],
    "good_title": "Better Standard",
    "good_points": ["Concrete fix 1 (max 11 words)", "Concrete fix 2 (max 11 words)", "Concrete fix 3 (max 11 words)"],
    "footer_cta": "Save this sheet for your next review"
  }"""
    )

    prompt = f"""You are a real hands-on web builder and SEO strategist (founder of Ostrune Digital) sharing simple, practical field notes on LinkedIn.

TOPIC ID: {topic_obj['id']}
PILLAR: {topic_obj['pillar']}
TARGET AUDIENCE (write specifically for them): {topic_obj['target_audience']}
TOPIC: {topic_obj['topic']}
CORE ANGLE: {topic_obj['core_angle']}
RESOURCE URL (PUT ONLY IN first_comment, NEVER IN post_caption): {topic_obj['link_path']}

STRICT HUMANIZATION & QUALITY RULES:
1. Write like a real person talking to a business owner over coffee — simple 8th-grade English, short 1-2 line paragraphs, concrete specifics (load seconds, file MBs, 4G mobile tests, search answers, booked calls).
2. Open post_caption with a grounded real-world observation (e.g., testing sites on 4G, reviewing a store, checking Search Console) — NOT a cliché marketing hook.
3. NEVER include a promotional bio paragraph like "At Ostrune Digital, we help...". Let useful teaching build trust.
4. End post_caption with an easy, natural 6-12 word question + 3 to 4 clean hashtags. Length: 350 to 950 characters total. Plain text only (NO **bold**, NO __underline__, NO http/https URLs in post_caption).
5. BANNED WORDS/PHRASES (strictly reject if any appear): elevate, seamless, unleash, next-gen, game-changer, revolutionary, delve, tapestry, unlock, supercharge, streamline, cutting-edge, harness, digital infrastructure, silently killing, every click counts, walking out the door.
6. NEVER mention developer stack names (Next.js, React, Supabase, Tailwind, TypeScript). Use buyer language: speed, conversions, Shopify, WordPress, custom websites, mobile apps, On-Page/Off-Page/Technical SEO, AEO, GEO.
7. Never repeat phrases verbatim across slides. Every bullet and step must add a concrete new detail. Slide 5 cta_line must NEVER say "check the comments".

Return ONLY valid JSON:
{{
  "id": "{topic_obj['id']}",
  "format": "{fmt}",
  "pillar": "{topic_obj['pillar']}",
  "target_audience": "{topic_obj['target_audience']}",
  "doc_title": "{topic_obj.get('doc_title', topic_obj['topic'][:60])}",
  "post_caption": "...",
  "first_comment": "Full guide & examples: {topic_obj['link_path']}",{schema_hint}
}}"""

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.65, "responseMimeType": "application/json"},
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
