"""
Playwright 4:5 (1080x1350) Sketch Livre Visual Renderer for LinkedIn.
Produces crisp mobile-first multi-image swipe slides or single comparison cards
matching Ostrune's Warm Paper / Lavender / Amber / Teal editorial brand aesthetic.
"""

import html
import os
from typing import Any

from playwright.sync_api import sync_playwright

FONT_STACK = "'Noto Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"
MONO_STACK = "'JetBrains Mono', 'Fira Code', 'Liberation Mono', monospace"

SLIDE_ACCENTS = [
    "#9B59B6",  # Purple (Hook)
    "#E74C3C",  # Coral Red (Bottleneck)
    "#3498DB",  # Blue (Step 1)
    "#1ABC9C",  # Teal (Step 2)
    "#F39C12",  # Amber (CTA / Recap)
]


def _clamp_size(text: str, large: int, medium: int, compact: int) -> int:
    n = len(text or "")
    if n <= 52:
        return large
    if n <= 95:
        return medium
    return compact


def _base_head_styles() -> str:
    return f"""
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    height: 1350px;
    overflow: hidden;
    background: #FAF8F4;
    color: #2A2A2A;
    font-family: {FONT_STACK};
  }}
  .canvas {{
    position: relative;
    width: 1080px;
    height: 1350px;
    padding: 58px 62px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    background:
      radial-gradient(ellipse 60% 45% at 10% 8%, rgba(155, 89, 182, 0.11) 0%, transparent 70%),
      radial-gradient(ellipse 55% 45% at 92% 88%, rgba(52, 152, 219, 0.11) 0%, transparent 70%),
      radial-gradient(ellipse 45% 40% at 88% 12%, rgba(243, 156, 18, 0.08) 0%, transparent 70%),
      #FAF8F4;
  }}
  .dots {{
    position: absolute;
    inset: 0;
    background-image:
      linear-gradient(to right, rgba(155, 89, 182, 0.045) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(155, 89, 182, 0.045) 1px, transparent 1px),
      radial-gradient(rgba(127, 140, 141, 0.25) 1.3px, transparent 1.3px);
    background-size: 120px 120px, 120px 120px, 24px 24px;
    pointer-events: none;
  }}
  .frame {{
    position: relative;
    z-index: 2;
    width: 100%;
    height: 100%;
    background: #FFFFFF;
    border: 2.5px solid #2A2A2A;
    border-radius: 14px;
    box-shadow: 10px 10px 0px #D6D2CA;
    padding: 52px 54px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    overflow: hidden;
  }}
  .topbar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 24px;
    border-bottom: 2px dashed #D6D2CA;
  }}
  .brand {{
    display: flex;
    align-items: center;
    gap: 14px;
  }}
  .logo-box {{
    width: 44px;
    height: 44px;
    border-radius: 10px;
    border: 2px solid #2A2A2A;
    box-shadow: 3px 3px 0px #F39C12;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #FFFFFF;
  }}
  .brand-name {{
    font-size: 24px;
    font-weight: 800;
    color: #2A2A2A;
    letter-spacing: -0.4px;
  }}
  .brand-sub {{
    font-family: {MONO_STACK};
    font-size: 13px;
    font-weight: 600;
    color: #7F8C8D;
    text-transform: uppercase;
  }}
  .pill {{
    font-family: {MONO_STACK};
    font-size: 16px;
    font-weight: 800;
    padding: 9px 18px;
    border-radius: 8px;
    border: 2px solid #2A2A2A;
    background: #FAF8F4;
    color: #2A2A2A;
  }}
  .footer {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 24px;
    border-top: 2px dashed #D6D2CA;
    font-family: {MONO_STACK};
    font-size: 16px;
    font-weight: 700;
    color: #5A626A;
  }}
"""


def _logo_svg() -> str:
    return """
    <svg width="28" height="28" viewBox="0 0 24 24" fill="none">
      <circle cx="12" cy="12" r="7.2" stroke="#2A2A2A" stroke-width="2.8" />
      <path d="M4.5 18.8 Q10.5 9.2 19.5 5.2" stroke="#F39C12" stroke-width="2.4" stroke-linecap="round" />
    </svg>"""


def _build_deck_slide_html(packet: dict[str, Any], slide_idx: int) -> str:
    slides = packet["slides"]
    slide = slides[slide_idx]
    accent = SLIDE_ACCENTS[slide_idx % len(SLIDE_ACCENTS)]

    tag = html.escape(str(slide.get("tag", f"0{slide_idx + 1}")))
    title = html.escape(str(slide.get("title", "")))
    body = html.escape(str(slide.get("body", "")))
    highlight = html.escape(str(slide.get("highlight", "")))
    pillar = html.escape(str(packet.get("pillar", "Growth Note")))

    title_fs = _clamp_size(slide.get("title", ""), 56, 48, 40)
    body_fs = _clamp_size(slide.get("body", ""), 32, 28, 25)

    dots_html = "".join(
        f'<span style="width:{"38px" if i == slide_idx else "12px"};height:10px;border-radius:99px;background:{accent if i == slide_idx else "#D6D2CA"};display:inline-block;"></span>'
        for i in range(len(slides))
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  {_base_head_styles()}
  .content {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 32px;
    padding: 20px 0;
  }}
  .tag-badge {{
    align-self: flex-start;
    font-family: {MONO_STACK};
    font-size: 18px;
    font-weight: 800;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    padding: 10px 20px;
    border-radius: 8px;
    border: 2px dashed {accent};
    color: {accent};
    background: #FAF8F4;
  }}
  .title {{
    font-size: {title_fs}px;
    font-weight: 800;
    line-height: 1.16;
    letter-spacing: -1px;
    color: #2A2A2A;
    overflow-wrap: break-word;
  }}
  .underline-svg {{
    width: 340px;
    height: 18px;
    margin-top: -12px;
  }}
  .body {{
    font-size: {body_fs}px;
    font-weight: 500;
    line-height: 1.48;
    color: #4B5563;
    overflow-wrap: break-word;
  }}
  .highlight-box {{
    margin-top: 8px;
    padding: 22px 26px;
    border-radius: 10px;
    border: 2px solid #2A2A2A;
    border-left: 8px solid {accent};
    background: #FAF8F4;
    font-family: {MONO_STACK};
    font-size: 21px;
    font-weight: 800;
    color: #2A2A2A;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="dots"></div>
    <div class="frame">
      <div class="topbar">
        <div class="brand">
          <div class="logo-box">{_logo_svg()}</div>
          <div>
            <div class="brand-name">Ostrune Digital</div>
            <div class="brand-sub">{pillar}</div>
          </div>
        </div>
        <div class="pill">0{slide_idx + 1} / 0{len(slides)}</div>
      </div>

      <div class="content">
        <div class="tag-badge">{tag}</div>
        <div class="title">{title}</div>
        <svg class="underline-svg" viewBox="0 0 340 18" fill="none">
          <path d="M4 12 Q160 3 336 11" stroke="{accent}" stroke-width="5" stroke-linecap="round" />
        </svg>
        <div class="body">{body}</div>
        <div class="highlight-box">{highlight}</div>
      </div>

      <div class="footer">
        <div style="display:flex;gap:8px;align-items:center;">{dots_html}</div>
        <span>ostrune.netlify.app</span>
      </div>
    </div>
  </div>
</body>
</html>"""


def _build_single_card_html(packet: dict[str, Any]) -> str:
    card = packet["single_card"]
    eyebrow = html.escape(str(card.get("eyebrow", "GROWTH CHECKLIST")))
    headline = html.escape(str(card.get("headline", "")))
    subhead = html.escape(str(card.get("subhead", "")))
    bad_title = html.escape(str(card.get("bad_title", "Common Mistake")))
    good_title = html.escape(str(card.get("good_title", "Better Standard")))
    footer_cta = html.escape(str(card.get("footer_cta", "Save for later")))

    bad_items = "".join(
        f'<div class="pt bad-pt"><span class="mark bad-m">✕</span><span>{html.escape(str(p))}</span></div>'
        for p in (card.get("bad_points") or [])[:3]
    )
    good_items = "".join(
        f'<div class="pt good-pt"><span class="mark good-m">✓</span><span>{html.escape(str(p))}</span></div>'
        for p in (card.get("good_points") or [])[:3]
    )

    h_fs = _clamp_size(card.get("headline", ""), 46, 40, 35)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  {_base_head_styles()}
  .content {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 24px;
    padding: 12px 0;
  }}
  .eyebrow {{
    align-self: flex-start;
    font-family: {MONO_STACK};
    font-size: 16px;
    font-weight: 800;
    padding: 8px 16px;
    border-radius: 8px;
    border: 2px dashed #9B59B6;
    color: #9B59B6;
    background: #F3EAF8;
  }}
  .headline {{
    font-size: {h_fs}px;
    font-weight: 800;
    line-height: 1.16;
    letter-spacing: -0.8px;
    color: #2A2A2A;
  }}
  .subhead {{
    font-size: 24px;
    font-weight: 500;
    line-height: 1.4;
    color: #4B5563;
  }}
  .cols {{
    display: flex;
    flex-direction: column;
    gap: 18px;
  }}
  .box {{
    padding: 22px 24px;
    border-radius: 10px;
    border: 2px solid #2A2A2A;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }}
  .bad-box {{ background: #FEF6F5; border-color: #E74C3C; }}
  .good-box {{ background: #F2FBF8; border-color: #1ABC9C; }}
  .box-title {{
    font-family: {MONO_STACK};
    font-size: 17px;
    font-weight: 800;
    text-transform: uppercase;
  }}
  .pt {{
    display: flex;
    align-items: flex-start;
    gap: 12px;
    font-size: 21px;
    font-weight: 600;
    line-height: 1.32;
    color: #2A2A2A;
  }}
  .mark {{ font-weight: 900; font-size: 21px; flex-shrink: 0; }}
  .bad-m {{ color: #E74C3C; }}
  .good-m {{ color: #1ABC9C; }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="dots"></div>
    <div class="frame">
      <div class="topbar">
        <div class="brand">
          <div class="logo-box">{_logo_svg()}</div>
          <div>
            <div class="brand-name">Ostrune Digital</div>
            <div class="brand-sub">Field Comparison Sheet</div>
          </div>
        </div>
        <div class="pill">CHECKLIST</div>
      </div>

      <div class="content">
        <div class="eyebrow">{eyebrow}</div>
        <div class="headline">{headline}</div>
        <div class="subhead">{subhead}</div>
        <div class="cols">
          <div class="box bad-box">
            <div class="box-title" style="color:#E74C3C;">{bad_title}</div>
            {bad_items}
          </div>
          <div class="box good-box">
            <div class="box-title" style="color:#1ABC9C;">{good_title}</div>
            {good_items}
          </div>
        </div>
      </div>

      <div class="footer">
        <span>{footer_cta}</span>
        <span>ostrune.netlify.app</span>
      </div>
    </div>
  </div>
</body>
</html>"""


def render_linkedin_images(packet: dict[str, Any], out_dir: str) -> list[str]:
    os.makedirs(out_dir, exist_ok=True)
    fmt = packet.get("format", "deck")
    image_paths: list[str] = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        if fmt == "deck":
            for idx in range(len(packet["slides"])):
                html_str = _build_deck_slide_html(packet, idx)
                page.set_content(html_str, wait_until="load")
                path = os.path.join(out_dir, f"slide_{idx + 1}.png")
                page.screenshot(path=path)
                image_paths.append(path)
        else:
            html_str = _build_single_card_html(packet)
            page.set_content(html_str, wait_until="load")
            path = os.path.join(out_dir, "infographic.png")
            page.screenshot(path=path)
            image_paths.append(path)
        browser.close()

    return image_paths
