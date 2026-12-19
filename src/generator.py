"""
LinkedIn Content Generator for Ostrune Digital.
Supports 3 visual & storytelling formats:
  - "deck": 5-slide 4:5 PDF carousel with handwritten margin notes & topic diagrams
  - "quote_card": High-share Dialogue or Future-Reality handwritten Sketch card
  - "single": Single 4:5 before/after field comparison sheet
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


def pick_topic(
    topics: list[dict[str, Any]],
    used_ids: set[str],
    topic_id: str | None = None,
    prefer_quote: bool = False,
) -> dict[str, Any]:
    if topic_id:
        for t in topics:
            if t["id"] == topic_id:
                return t
    remaining = [t for t in topics if t["id"] not in used_ids]
    pool = remaining if remaining else topics
    if prefer_quote:
        quote_pool = [t for t in pool if t.get("quote_variant")]
        if quote_pool:
            return quote_pool[0]
    else:
        non_quote = [t for t in pool if not t.get("quote_variant")]
        if non_quote:
            return non_quote[0]
    return pool[0]


def validate_packet(packet: dict[str, Any], fmt: str) -> tuple[bool, list[str]]:
    errors: list[str] = []
    caption = str(packet.get("post_caption", "")).strip()
    comment = str(packet.get("first_comment", "")).strip()

    if len(caption) < 200 or len(caption) > 1350:
        errors.append(f"post_caption length {len(caption)} outside 200..1350")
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
        + " "
        + json.dumps(packet.get("quote_card", {}))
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
    elif fmt == "quote_card":
        qc = packet.get("quote_card") or {}
        variant = qc.get("variant", "sticky_quote")
        if variant == "dialogue":
            if not qc.get("line_a") or not qc.get("line_b") or not qc.get("punch_note"):
                errors.append("quote_card (dialogue) missing line_a, line_b, or punch_note")
        else:
            if not qc.get("punch_quote") or not qc.get("takeaway"):
                errors.append("quote_card (sticky_quote) missing punch_quote or takeaway")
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
    diagram_type = topic_obj.get("diagram_type", "speed_bars")
    first_comment = f"Full breakdown and examples: {link}"

    if fmt == "quote_card":
        variant = topic_obj.get("quote_variant", "sticky_quote")
        if variant == "dialogue":
            sa = topic_obj.get("speaker_a", "Client")
            la = topic_obj.get("line_a", "Our ads stopped converting. We need new creatives.")
            sb = topic_obj.get("speaker_b", "Reality")
            lb = topic_obj.get("line_b", "Your ad got the clicks. Your 4-second mobile page lost half of them before loading.")
            punch = topic_obj.get("punch_note", "Fix the first mobile screen before buying more clicks.")
            caption = (
                f"{sa}: \"{la}\"\n"
                f"{sb}: \"{lb}\"\n\n"
                f"I hear versions of this conversation almost every week.\n\n"
                f"Teams spend weeks testing hooks, colors, and bids—while never opening their own link on mobile data.\n\n"
                f"Over the next few years, buyers will have less patience, more choices, and AI tools filtering out clunky websites automatically.\n\n"
                f"{punch}\n\n"
                f"Have you ever seen good ads fail just because the landing page slowed them down?\n\n"
                f"#FounderNotes #WebsiteConversion #DigitalTrust #B2BGrowth"
            )
            return {
                "id": topic_obj["id"],
                "format": "quote_card",
                "pillar": pillar,
                "target_audience": audience,
                "diagram_type": diagram_type,
                "post_caption": caption,
                "first_comment": first_comment,
                "quote_card": {
                    "variant": "dialogue",
                    "eyebrow": "REAL FOUNDER DIALOGUE",
                    "speaker_a": sa,
                    "line_a": la,
                    "speaker_b": sb,
                    "line_b": lb,
                    "punch_note": punch,
                    "hand_note": topic_obj.get("hand_note", "seen this happen too many times"),
                },
            }

        pq = topic_obj.get(
            "punch_quote",
            "In 2027, your website is not competing with the company across town. It is competing with a buyer's 3-second patience on mobile.",
        )
        hn = topic_obj.get("hand_note", "clarity + proof beats noise")
        caption = (
            f"{pq}\n\n"
            f"Think about how differently people buy now compared to 3 years ago.\n\n"
            f"{angle}\n\n"
            f"AI made it easy for anyone to publish pretty pages in 10 minutes. Which means real trust, fast loading, and clear honest answers are now the real advantage.\n\n"
            f"If a new buyer lands on your site tonight, what will they remember in 5 seconds?\n\n"
            f"#FutureOfSearch #DigitalTrust #SmallBusinessGrowth #SEOStrategy"
        )
        return {
            "id": topic_obj["id"],
            "format": "quote_card",
            "pillar": pillar,
            "target_audience": audience,
            "diagram_type": diagram_type,
            "post_caption": caption,
            "first_comment": first_comment,
            "quote_card": {
                "variant": "sticky_quote",
                "eyebrow": "REALITY CHECK • 2027",
                "punch_quote": pq,
                "takeaway": angle,
                "hand_note": hn,
            },
        }

    is_seo = any(k in pillar.lower() for k in ("seo", "aeo", "geo", "search"))
    if is_seo:
        opener = "I checked 5 business websites in Google and AI search answers this week."
        vs_bad = ("Keyword-stuffed blog fluff", "Skipped by AI answers")
        vs_good = ("Direct answer + proof", "Cited in AI shortlists")
        hand_note = "AI skips vague claims -> show real proof"
    else:
        opener = "I opened 5 business websites on 4G mobile data this week."
        vs_bad = ("Typical slow setup (4.2s)", "~50% bounce before reading")
        vs_good = ("Clean fast build (0.9s)", "Offer visible immediately")
        hand_note = "half of paid clicks drop off here" if "speed" in pillar.lower() or "conversion" in pillar.lower() else "simple, fast sites win trust early"

    caption = (
        f"{opener}\n\n"
        f"{topic}.\n\n"
        f"{angle}\n\n"
        f"Before starting a huge redesign, check three simple things:\n"
        f"1. Does your main headline appear in under 1 second on mobile data?\n"
        f"2. Can a stranger tell what you do and why to trust you without scrolling?\n"
        f"3. Do Google and AI tools (ChatGPT, Perplexity) get clear answers on your site?\n\n"
        f"When was the last time you tested your own link from a customer's phone?\n\n"
        f"#WebDesign #TechnicalSEO #WebsiteSpeed #FounderNotes"
    )

    if fmt == "deck":
        return {
            "id": topic_obj["id"],
            "format": "deck",
            "pillar": pillar,
            "target_audience": audience,
            "diagram_type": diagram_type,
            "doc_title": topic_obj.get("doc_title", topic[:60]),
            "post_caption": caption,
            "first_comment": first_comment,
            "slides": [
                {
                    "tag": "01 / FIELD NOTE",
                    "title": topic,
                    "subtitle": angle,
                    "hand_note": hand_note,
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
                    "title": "Why busy buyers leave before contacting you",
                    "bad_title": "What pushes buyers away",
                    "bad_points": [
                        "Heavy images and extra scripts stall mobile screens on 4G",
                        "Vague slogans hide what you actually sell and who it fits",
                    ],
                    "good_title": "What builds instant trust",
                    "good_points": [
                        "Light pages show the headline and proof in under 1 second",
                        "Plain wording and one obvious next step sit right at the top",
                    ],
                    "hand_note": "fix screen 1 first!",
                },
                {
                    "tag": "03 / 3-STEP FIX",
                    "title": "Three fixes that work without rebuilding everything",
                    "steps": [
                        {
                            "num": "01",
                            "head": "Trim mobile page weight first",
                            "detail": "Compress giant hero images and hold back heavy tracking scripts.",
                        },
                        {
                            "num": "02",
                            "head": "Lead with plain buyer clarity",
                            "detail": "Say who you help, the problem you solve, and one clear action.",
                        },
                        {
                            "num": "03",
                            "head": "Format answers for Google & AI",
                            "detail": "Add clear Q&A blocks, real outcomes, and clean schema for crawlers.",
                        },
                    ],
                },
                {
                    "tag": "04 / REAL IMPACT",
                    "title": "Fix the page before spending more on ads",
                    "before_metric": {"value": "4.2s" if not is_seo else "Invisible", "label": "Current leak"},
                    "after_metric": {"value": "0.9s" if not is_seo else "AI Cited", "label": "Clean standard"},
                    "hand_note": "same traffic, better outcome",
                    "takeaways": [
                        "More warm visitors actually read your offer instead of hitting Back",
                        "Clean speed and direct answers earn better trust on Google & AI tools",
                    ],
                },
                {
                    "tag": "05 / QUICK SELF-CHECK",
                    "title": "Run these 3 checks on your own site tonight",
                    "checklist": [
                        "Open your homepage on 4G mobile — does it load under 1.5s?",
                        "Ask someone new what you sell after a 5-second glance",
                        "Ask ChatGPT or Google for your service and see who appears",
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
        "diagram_type": diagram_type,
        "post_caption": caption,
        "first_comment": first_comment,
        "single_card": {
            "eyebrow": f"FOR {audience.upper()}",
            "headline": topic,
            "subhead": angle,
            "hand_note": hand_note,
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

    diagram_type = topic_obj.get("diagram_type", "speed_bars")
    quote_variant = topic_obj.get("quote_variant", "sticky_quote")

    if fmt == "deck":
        schema_hint = """
  "slides": [
    {
      "tag": "01 / FIELD NOTE",
      "title": "Crisp 6-10 word hook headline",
      "subtitle": "1 plain human sentence explaining the real cost (max 18 words)",
      "hand_note": "Short 4-6 word handwritten scribble for the diagram margin (no ASCII arrows like <- or ->)",
      "visual_stat": {
        "caption": "Quick Field Snapshot",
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
      "good_points": ["Concrete fix 1 (max 11 words)", "Concrete fix 2 (max 11 words)"],
      "hand_note": "Short 3-5 word handwritten note"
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
      "hand_note": "Short 4-5 word handwritten margin note",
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
    elif fmt == "quote_card":
        if quote_variant == "dialogue":
            schema_hint = f"""
  "quote_card": {{
    "variant": "dialogue",
    "eyebrow": "REAL FOUNDER DIALOGUE",
    "speaker_a": "{topic_obj.get('speaker_a', 'Client')}",
    "line_a": "Short punchy realistic quote (max 16 words)",
    "speaker_b": "{topic_obj.get('speaker_b', 'Reality')}",
    "line_b": "Sharp honest counter-truth (max 20 words)",
    "punch_note": "Short 8-14 word bottom lesson",
    "hand_note": "Short 4-6 word handwritten scribble"
  }}"""
        else:
            schema_hint = """
  "quote_card": {
    "variant": "sticky_quote",
    "eyebrow": "REALITY CHECK • 2027",
    "punch_quote": "Memorable, deeply human 14-26 word truth quote people want to screenshot and share",
    "takeaway": "1 short plain-English supporting sentence (max 18 words)",
    "hand_note": "Short 4-6 word handwritten margin note"
  }"""
    else:
        schema_hint = """
  "single_card": {
    "eyebrow": "FOR <TARGET AUDIENCE IN CAPS>",
    "headline": "Bold 7-10 word plain-English headline",
    "subhead": "1 short concrete sentence (max 18 words)",
    "hand_note": "Short 4-6 word handwritten scribble (no ASCII arrows like <- or ->)",
    "bad_title": "Common Mistake",
    "bad_points": ["Concrete mistake 1 (max 11 words)", "Concrete mistake 2 (max 11 words)", "Concrete mistake 3 (max 11 words)"],
    "good_title": "Better Standard",
    "good_points": ["Concrete fix 1 (max 11 words)", "Concrete fix 2 (max 11 words)", "Concrete fix 3 (max 11 words)"],
    "footer_cta": "Save this sheet for your next review"
  }"""

    seed_context = ""
    if topic_obj.get("punch_quote"):
        seed_context += f"\nSEED QUOTE IDEA (sharpen or keep this spirit): {topic_obj['punch_quote']}"
    if topic_obj.get("line_a") and topic_obj.get("line_b"):
        seed_context += f"\nSEED DIALOGUE: {topic_obj.get('speaker_a','Client')}: '{topic_obj['line_a']}' / {topic_obj.get('speaker_b','Reality')}: '{topic_obj['line_b']}'"

    prompt = f"""You are a real web builder and SEO strategist (founder of Ostrune Digital) writing deeply human, honest LinkedIn posts that make business owners stop scrolling, think, and comment.

TOPIC ID: {topic_obj['id']}
PILLAR: {topic_obj['pillar']}
TARGET AUDIENCE (speak directly to them): {topic_obj['target_audience']}
TOPIC: {topic_obj['topic']}
CORE ANGLE: {topic_obj['core_angle']}{seed_context}
RESOURCE URL (PUT ONLY IN first_comment, NEVER IN post_caption): {topic_obj['link_path']}

STRICT HUMAN VOICE & STORYTELLING RULES:
1. Write like a real person sharing a raw truth over coffee—NOT an AI marketing bot. Use short punchy lines (often 1 sentence per paragraph with whitespace between them) so people actually feel it.
2. For dialogues or future-reality posts, open directly with the real conversation or a sharp human truth about how buyers, mobile attention, and AI search are shifting into 2027. No fluff intro.
3. Keep language universal and plain (8th-grade reading level). Avoid currency symbols unless essential; use concrete relatable details (4G mobile loading seconds, blank screens, 9-field forms, AI shortlist citations).
4. NEVER include promotional agency bio lines ("At Ostrune Digital, we help..."). Let honest observation earn trust.
5. End post_caption with an effortless, real 6-12 word question + 3 to 4 clean hashtags. Length: 280 to 1,000 characters. Plain text only (NO **bold**, NO __underline__, NO http/https URLs in post_caption).
6. BANNED WORDS/PHRASES: elevate, seamless, unleash, next-gen, game-changer, revolutionary, delve, tapestry, unlock, supercharge, streamline, cutting-edge, harness, digital infrastructure, silently killing, every click counts, walking out the door.
7. NEVER mention developer stack names (Next.js, React, Supabase, Tailwind, TypeScript). Keep focus on speed, trust, conversions, Shopify/WordPress/custom websites, mobile apps, SEO, AEO, GEO.
8. Slide 5 cta_line must NEVER say "check the comments".

Return ONLY valid JSON:
{{
  "id": "{topic_obj['id']}",
  "format": "{fmt}",
  "pillar": "{topic_obj['pillar']}",
  "target_audience": "{topic_obj['target_audience']}",
  "diagram_type": "{diagram_type}",
  "doc_title": "{topic_obj.get('doc_title', topic_obj['topic'][:60])}",
  "post_caption": "...",
  "first_comment": "Full breakdown & examples: {topic_obj['link_path']}",{schema_hint}
}}"""

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.72, "responseMimeType": "application/json"},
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
