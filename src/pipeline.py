"""
Ostrune Digital LinkedIn Automation Pipeline.
Generates 4:5 Sketch Livre PDF carousels, handwritten Dialogue/Quote cards,
or comparison cheat sheets and publishes via the official LinkedIn REST API.
"""

import argparse
from datetime import datetime, timedelta, timezone
import json
import os
import sys

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(SRC_DIR, ".."))
STATE_PATH = os.path.join(ROOT_DIR, "state", "posted_history.json")
OUTPUT_DIR = os.path.join(ROOT_DIR, "output")

if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from generator import generate_linkedin_packet, load_topics, pick_topic  # noqa: E402
from linkedin_publisher import publish_linkedin_post  # noqa: E402
from renderer import render_linkedin_images  # noqa: E402


def load_history() -> list[dict]:
    if not os.path.exists(STATE_PATH):
        return []
    try:
        with open(STATE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def save_history(history: list[dict]) -> None:
    os.makedirs(os.path.dirname(STATE_PATH), exist_ok=True)
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)


def main() -> None:
    parser = argparse.ArgumentParser(description="Ostrune Official LinkedIn Publisher")
    parser.add_argument(
        "--format",
        choices=["auto", "deck", "quote_card", "single"],
        default="auto",
    )
    parser.add_argument("--topic-id", default=None, help="Optional explicit topic ID")
    parser.add_argument("--dry-run", action="store_true", help="Render locally without posting to LinkedIn")
    args = parser.parse_args()

    auto_publish = os.environ.get("AUTO_PUBLISH", "false").lower() == "true"
    is_dry = args.dry_run or not auto_publish

    ist_now = datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)
    history = load_history()
    used_ids = {row.get("id", "") for row in history if row.get("status") == "published"}

    if args.format == "auto":
        # 4x weekly cadence: deck -> quote_card -> deck -> single
        cycle = ["deck", "quote_card", "deck", "single"]
        fmt = cycle[len(history) % 4]
    else:
        fmt = args.format

    topics = load_topics()
    topic_obj = pick_topic(
        topics,
        used_ids,
        topic_id=args.topic_id,
        prefer_quote=(fmt == "quote_card"),
    )
    print(f"=== OSTRUNE LINKEDIN PIPELINE | Topic={topic_obj['id']} | Format={fmt} | DryRun={is_dry} ===")

    packet = generate_linkedin_packet(topic_obj, fmt)

    slug = f"{ist_now.date()}_{topic_obj['id']}_{fmt}"
    render_dir = os.path.join(OUTPUT_DIR, slug)
    image_paths, pdf_path = render_linkedin_images(packet, render_dir)
    print(f"[RENDERED] {len(image_paths)} PNG(s)" + (f" + PDF ({pdf_path})" if pdf_path else "") + f" in {render_dir}")

    caption_preview = packet["post_caption"].replace("\n", " ")[:110]
    print(f"[CAPTION PREVIEW] {caption_preview}...")

    if is_dry:
        print("[DRY-RUN COMPLETE] Skipped LinkedIn API post (AUTO_PUBLISH != 'true' or --dry-run set).")
        return

    res = publish_linkedin_post(
        image_paths=image_paths,
        caption=packet["post_caption"],
        first_comment=packet["first_comment"],
        pdf_path=pdf_path,
        doc_title=packet.get("doc_title") or topic_obj.get("doc_title") or topic_obj["topic"][:70],
    )

    history.append({
        "date": str(ist_now.date()),
        "id": topic_obj["id"],
        "format": fmt,
        "media_mode": res.get("media_mode", ""),
        "status": "published",
        "post_urn": res.get("post_urn", ""),
        "comment_status": res.get("comment_status", ""),
    })
    save_history(history)
    print(f"[DONE] Published {topic_obj['id']} -> {res.get('post_urn')}")


if __name__ == "__main__":
    main()
