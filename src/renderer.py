"""
Playwright 4:5 (1080x1350) Sketch Livre Visual & Vector PDF Renderer for LinkedIn.
Embeds bundled Caveat & Patrick Hand handwritten fonts alongside clean Noto Sans,
hand-drawn SVG elements (phone wireframes, AI citation bubbles, masking tape,
pen ovals, curved arrows), 5 distinct deck layouts, and Dialogue / Future-Reality quote cards.
"""

import base64
from functools import lru_cache
import html
import os
from typing import Any

from playwright.sync_api import sync_playwright

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FONTS_DIR = os.path.join(ROOT_DIR, "assets", "fonts")

FONT_STACK = "'Noto Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif"
MONO_STACK = "'JetBrains Mono', 'Fira Code', 'Liberation Mono', monospace"
HAND_DISPLAY = "'Caveat', 'Patrick Hand', cursive"
HAND_NOTE = "'Patrick Hand', 'Caveat', cursive"

SLIDE_ACCENTS = [
    "#9B59B6",  # Purple (Hook)
    "#E74C3C",  # Coral Red (Where it breaks)
    "#3498DB",  # Blue (3-Step Fix)
    "#1ABC9C",  # Teal (Before -> After)
    "#F39C12",  # Amber (Quick Self-Check)
]


@lru_cache(maxsize=1)
def _embedded_font_css() -> str:
    rules: list[str] = []
    caveat_path = os.path.join(FONTS_DIR, "Caveat-Variable.ttf")
    patrick_path = os.path.join(FONTS_DIR, "PatrickHand-Regular.ttf")

    if os.path.exists(caveat_path):
        b64 = base64.b64encode(open(caveat_path, "rb").read()).decode("ascii")
        rules.append(
            f"""
  @font-face {{
    font-family: 'Caveat';
    src: url(data:font/ttf;base64,{b64}) format('truetype');
    font-weight: 400 700;
    font-style: normal;
  }}"""
        )
    if os.path.exists(patrick_path):
        b64 = base64.b64encode(open(patrick_path, "rb").read()).decode("ascii")
        rules.append(
            f"""
  @font-face {{
    font-family: 'Patrick Hand';
    src: url(data:font/ttf;base64,{b64}) format('truetype');
    font-weight: 400;
    font-style: normal;
  }}"""
        )
    return "\n".join(rules)


def _clamp_size(text: str, large: int, medium: int, compact: int) -> int:
    n = len(text or "")
    if n <= 48:
        return large
    if n <= 82:
        return medium
    return compact


def _base_css() -> str:
    return f"""
  {_embedded_font_css()}
  @page {{
    size: 1080px 1350px;
    margin: 0;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px;
    background: #FAF8F4;
    color: #2A2A2A;
    font-family: {FONT_STACK};
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .slide-page {{
    width: 1080px;
    height: 1350px;
    overflow: hidden;
    page-break-after: always;
    break-after: page;
  }}
  .slide-page:last-child {{
    page-break-after: auto;
    break-after: auto;
  }}
  .canvas {{
    position: relative;
    width: 1080px;
    height: 1350px;
    padding: 48px 52px;
    display: flex;
    flex-direction: column;
    background:
      radial-gradient(ellipse 60% 45% at 10% 8%, rgba(155, 89, 182, 0.11) 0%, transparent 70%),
      radial-gradient(ellipse 55% 45% at 92% 88%, rgba(52, 152, 219, 0.11) 0%, transparent 70%),
      radial-gradient(ellipse 45% 40% at 88% 12%, rgba(243, 156, 18, 0.09) 0%, transparent 70%),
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
    border-radius: 16px;
    box-shadow: 10px 10px 0px #D6D2CA;
    padding: 44px 48px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    overflow: hidden;
  }}
  .topbar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 18px;
    border-bottom: 2px dashed #D6D2CA;
    flex-shrink: 0;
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
    font-weight: 700;
    color: #6B7280;
    text-transform: uppercase;
    letter-spacing: 0.4px;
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
  .content {{
    flex: 1;
    display: flex;
    flex-direction: column;
    justify-content: space-evenly;
    gap: 18px;
    padding: 18px 0;
  }}
  .tag-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }}
  .tag-badge {{
    display: inline-block;
    font-family: {MONO_STACK};
    font-size: 16px;
    font-weight: 800;
    letter-spacing: 0.7px;
    text-transform: uppercase;
    padding: 8px 16px;
    border-radius: 8px;
    border: 2px dashed #2A2A2A;
    background: #FAF8F4;
  }}
  .persona-pill {{
    font-family: {MONO_STACK};
    font-size: 13.5px;
    font-weight: 700;
    color: #4B5563;
    background: #F3F4F6;
    border: 1.5px solid #D1D5DB;
    padding: 7px 14px;
    border-radius: 999px;
    text-transform: uppercase;
  }}
  .title {{
    font-weight: 800;
    line-height: 1.15;
    letter-spacing: -1px;
    color: #2A2A2A;
    overflow-wrap: break-word;
  }}
  .underline-svg {{
    width: 300px;
    height: 16px;
    margin-top: -8px;
  }}
  .subhead {{
    font-size: 25px;
    font-weight: 500;
    line-height: 1.42;
    color: #4B5563;
  }}
  .hand-scribble {{
    font-family: {HAND_DISPLAY};
    font-size: 32px;
    font-weight: 700;
    line-height: 1.15;
    color: #9B59B6;
    display: inline-flex;
    align-items: center;
    gap: 10px;
    transform: rotate(-1.2deg);
  }}
  .footer {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-top: 18px;
    border-top: 2px dashed #D6D2CA;
    font-family: {MONO_STACK};
    font-size: 16px;
    font-weight: 700;
    color: #5A626A;
    flex-shrink: 0;
  }}

  /* Slide 1: Sketch Snapshot + Diagram */
  .stat-card {{
    position: relative;
    border: 2.5px solid #2A2A2A;
    border-radius: 14px;
    background: #FAF8F4;
    box-shadow: 6px 6px 0px #E5E1D8;
    padding: 24px 28px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
  }}
  .stat-bars {{
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 18px;
  }}
  .stat-caption {{
    font-family: {MONO_STACK};
    font-size: 14px;
    font-weight: 800;
    color: #6B7280;
    text-transform: uppercase;
    letter-spacing: 0.6px;
  }}
  .bar-row {{
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}
  .bar-top {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 10px;
  }}
  .bar-lbl {{ font-size: 20px; font-weight: 800; color: #2A2A2A; }}
  .bar-note {{ font-family: {HAND_NOTE}; font-size: 23px; font-weight: 400; }}
  .bar-track {{
    width: 100%;
    height: 24px;
    border-radius: 8px;
    border: 2px solid #2A2A2A;
    background: #FFFFFF;
    overflow: hidden;
    padding: 3px;
  }}
  .bar-fill-bad {{
    width: 88%;
    height: 100%;
    border-radius: 4px;
    background: repeating-linear-gradient(45deg, #E74C3C, #E74C3C 10px, #EC7063 10px, #EC7063 20px);
  }}
  .bar-fill-good {{
    width: 30%;
    height: 100%;
    border-radius: 4px;
    background: #1ABC9C;
  }}
  .doodle-aside {{
    flex-shrink: 0;
    width: 170px;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 8px;
  }}

  /* Slide 2 & Single: Split Boxes */
  .split-stack {{
    display: flex;
    flex-direction: column;
    gap: 18px;
  }}
  .split-box {{
    padding: 24px 26px;
    border-radius: 12px;
    border: 2.5px solid #2A2A2A;
    display: flex;
    flex-direction: column;
    gap: 13px;
  }}
  .split-bad {{
    background: #FEF6F5;
    box-shadow: 5px 5px 0px #FADBD8;
  }}
  .split-good {{
    background: #F1FBF8;
    box-shadow: 5px 5px 0px #D1F2EB;
  }}
  .box-title {{
    font-family: {MONO_STACK};
    font-size: 16px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }}
  .pt {{
    display: flex;
    align-items: flex-start;
    gap: 14px;
    font-size: 23px;
    font-weight: 600;
    line-height: 1.35;
    color: #2A2A2A;
  }}
  .mark-badge {{
    width: 28px;
    height: 28px;
    border-radius: 8px;
    border: 2px solid #2A2A2A;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 900;
    font-size: 16px;
    flex-shrink: 0;
    margin-top: 2px;
    background: #FFFFFF;
  }}

  /* Slide 3: 3-Step Stack */
  .step-list {{
    display: flex;
    flex-direction: column;
    gap: 16px;
  }}
  .step-card {{
    display: flex;
    align-items: flex-start;
    gap: 18px;
    padding: 20px 24px;
    border-radius: 12px;
    border: 2.5px solid #2A2A2A;
    background: #FAF8F4;
    box-shadow: 5px 5px 0px #E5E1D8;
  }}
  .step-num {{
    width: 52px;
    height: 52px;
    border-radius: 10px;
    border: 2.5px solid #2A2A2A;
    background: #3498DB;
    color: #FFFFFF;
    font-family: {HAND_DISPLAY};
    font-size: 32px;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .step-head {{
    font-size: 24px;
    font-weight: 800;
    color: #2A2A2A;
    margin-bottom: 5px;
    line-height: 1.24;
  }}
  .step-detail {{
    font-size: 20px;
    font-weight: 500;
    color: #4B5563;
    line-height: 1.36;
  }}

  /* Slide 4: Before -> After Metric Diagram */
  .ba-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }}
  .metric-card {{
    position: relative;
    flex: 1;
    padding: 26px 22px;
    border-radius: 14px;
    border: 2.5px solid #2A2A2A;
    text-align: center;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}
  .metric-bad {{
    background: #FEF6F5;
    box-shadow: 6px 6px 0px #FADBD8;
  }}
  .metric-good {{
    background: #F1FBF8;
    box-shadow: 6px 6px 0px #A3E4D7;
  }}
  .metric-kicker {{
    font-family: {MONO_STACK};
    font-size: 14px;
    font-weight: 800;
    text-transform: uppercase;
  }}
  .metric-val {{
    position: relative;
    z-index: 2;
    font-size: 54px;
    font-weight: 800;
    letter-spacing: -1.5px;
    line-height: 1.05;
    color: #2A2A2A;
  }}
  .metric-lbl {{
    font-family: {HAND_NOTE};
    font-size: 26px;
    color: #374151;
  }}
  .takeaway-list {{
    display: flex;
    flex-direction: column;
    gap: 14px;
  }}
  .takeaway-item {{
    padding: 18px 22px;
    border-radius: 12px;
    border: 2px solid #2A2A2A;
    border-left: 8px solid #1ABC9C;
    background: #FAF8F4;
    font-size: 21px;
    font-weight: 600;
    line-height: 1.38;
    color: #2A2A2A;
  }}

  /* Slide 5: Self-Check Closer */
  .check-list {{
    display: flex;
    flex-direction: column;
    gap: 15px;
  }}
  .check-item {{
    display: flex;
    align-items: center;
    gap: 18px;
    padding: 19px 22px;
    border-radius: 12px;
    border: 2px solid #2A2A2A;
    background: #FFFFFF;
    box-shadow: 4px 4px 0px #E5E1D8;
    font-size: 22px;
    font-weight: 600;
    line-height: 1.34;
    color: #2A2A2A;
  }}
  .cta-banner {{
    padding: 22px 26px;
    border-radius: 12px;
    border: 2.5px solid #2A2A2A;
    background: #FEF9E7;
    box-shadow: 6px 6px 0px #F39C12;
    font-size: 21px;
    font-weight: 700;
    line-height: 1.4;
    color: #2A2A2A;
  }}

  /* Quote Card & Dialogue Layouts */
  .sticky-stage {{
    position: relative;
    padding: 46px 40px 38px;
    border-radius: 14px;
    border: 2.5px solid #2A2A2A;
    background: #FEF9E7;
    box-shadow: 8px 8px 0px #F39C12;
    transform: rotate(-0.8deg);
  }}
  .tape-strip {{
    position: absolute;
    top: -16px;
    left: 50%;
    transform: translateX(-50%) rotate(1.5deg);
    width: 170px;
    height: 32px;
    background: rgba(243, 156, 18, 0.35);
    border: 1.5px dashed rgba(42, 42, 42, 0.45);
    border-radius: 4px;
  }}
  .sticky-quote-text {{
    font-family: {HAND_DISPLAY};
    font-size: 56px;
    font-weight: 700;
    line-height: 1.15;
    color: #2A2A2A;
  }}
  .bubble-stack {{
    display: flex;
    flex-direction: column;
    gap: 22px;
  }}
  .bubble {{
    padding: 26px 30px;
    border-radius: 16px;
    border: 2.5px solid #2A2A2A;
    position: relative;
  }}
  .bubble-a {{
    background: #FAF8F4;
    box-shadow: 6px 6px 0px #D6D2CA;
    margin-right: 48px;
  }}
  .bubble-b {{
    background: #F3EAF8;
    box-shadow: 6px 6px 0px #9B59B6;
    margin-left: 48px;
  }}
  .speaker-lbl {{
    font-family: {MONO_STACK};
    font-size: 14px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.7px;
    margin-bottom: 10px;
  }}
  .bubble-txt {{
    font-size: 29px;
    font-weight: 700;
    line-height: 1.32;
    color: #2A2A2A;
  }}
"""


def _logo_svg() -> str:
    return """
    <svg width="28" height="28" viewBox="0 0 24 24" fill="none">
      <circle cx="12" cy="12" r="7.2" stroke="#2A2A2A" stroke-width="2.8" />
      <path d="M4.5 18.8 Q10.5 9.2 19.5 5.2" stroke="#F39C12" stroke-width="2.4" stroke-linecap="round" />
    </svg>"""


def _topic_doodle_svg(diagram_type: str) -> str:
    if diagram_type == "ai_search":
        return """
        <svg width="154" height="148" viewBox="0 0 154 148" fill="none">
          <rect x="8" y="10" width="138" height="36" rx="10" fill="#FFFFFF" stroke="#2A2A2A" stroke-width="2.5"/>
          <circle cx="28" cy="28" r="7" stroke="#9B59B6" stroke-width="2.5"/>
          <path d="M33 33 L39 39" stroke="#9B59B6" stroke-width="2.5" stroke-linecap="round"/>
          <path d="M48 28 H126" stroke="#D1D5DB" stroke-width="4" stroke-linecap="round"/>
          <rect x="8" y="58" width="138" height="80" rx="12" fill="#F1FBF8" stroke="#2A2A2A" stroke-width="2.5"/>
          <path d="M24 78 H118" stroke="#1ABC9C" stroke-width="5" stroke-linecap="round"/>
          <path d="M24 96 H98" stroke="#9CA3AF" stroke-width="4" stroke-linecap="round"/>
          <rect x="22" y="108" width="90" height="18" rx="6" fill="#FFFFFF" stroke="#1ABC9C" stroke-width="2"/>
          <path d="M120 116 L126 122 L138 109" stroke="#1ABC9C" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>"""
    return """
    <svg width="138" height="154" viewBox="0 0 138 154" fill="none">
      <rect x="18" y="6" width="102" height="142" rx="18" fill="#FFFFFF" stroke="#2A2A2A" stroke-width="2.8"/>
      <path d="M54 18 H84" stroke="#2A2A2A" stroke-width="3" stroke-linecap="round"/>
      <rect x="30" y="30" width="78" height="44" rx="8" fill="#F1FBF8" stroke="#1ABC9C" stroke-width="2"/>
      <path d="M40 46 H92" stroke="#2A2A2A" stroke-width="4" stroke-linecap="round"/>
      <path d="M40 58 H76" stroke="#9CA3AF" stroke-width="3.5" stroke-linecap="round"/>
      <rect x="30" y="84" width="78" height="24" rx="7" fill="#FEF9E7" stroke="#F39C12" stroke-width="2"/>
      <path d="M48 96 H90" stroke="#2A2A2A" stroke-width="3.5" stroke-linecap="round"/>
      <circle cx="69" cy="128" r="7" stroke="#2A2A2A" stroke-width="2"/>
    </svg>"""


def _hand_callout(text: str, color: str = "#9B59B6") -> str:
    if not text:
        return ""
    return f"""
    <div class="hand-scribble" style="color:{color};">
      <svg width="34" height="24" viewBox="0 0 34 24" fill="none">
        <path d="M4 18 Q15 4 29 10" stroke="{color}" stroke-width="2.8" stroke-linecap="round"/>
        <path d="M23 5 L30 10 L23 15" stroke="{color}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
      <span>{html.escape(text)}</span>
    </div>"""


def _slide_shell(
    packet: dict[str, Any],
    slide_idx: int,
    total_slides: int,
    accent: str,
    inner_html: str,
    right_footer: str = "ostrune.netlify.app",
) -> str:
    pillar = html.escape(str(packet.get("pillar", "Growth Note")))
    dots_html = "".join(
        f'<span style="width:{"38px" if i == slide_idx else "12px"};height:10px;border-radius:99px;background:{accent if i == slide_idx else "#D6D2CA"};display:inline-block;"></span>'
        for i in range(total_slides)
    )
    return f"""
<div class="slide-page">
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
        <div class="pill">0{slide_idx + 1} / 0{total_slides}</div>
      </div>

      <div class="content">
        {inner_html}
      </div>

      <div class="footer">
        <div style="display:flex;gap:8px;align-items:center;">{dots_html}</div>
        <span>{html.escape(right_footer)}</span>
      </div>
    </div>
  </div>
</div>"""


def _build_deck_slide_inner(packet: dict[str, Any], slide_idx: int) -> str:
    slide = packet["slides"][slide_idx]
    accent = SLIDE_ACCENTS[slide_idx % len(SLIDE_ACCENTS)]
    audience = html.escape(str(packet.get("target_audience", "Founders")))
    diagram_type = str(packet.get("diagram_type", "phone_wireframe"))
    tag = html.escape(str(slide.get("tag", f"0{slide_idx + 1}")))
    title = html.escape(str(slide.get("title", "")))
    title_fs = _clamp_size(slide.get("title", ""), 50, 42, 37)

    header_block = f"""
    <div>
      <div class="tag-row" style="margin-bottom:18px;">
        <span class="tag-badge" style="border-color:{accent};color:{accent};">{tag}</span>
        <span class="persona-pill">For {audience}</span>
      </div>
      <div class="title" style="font-size:{title_fs}px;">{title}</div>
      <svg class="underline-svg" viewBox="0 0 300 16" fill="none">
        <path d="M4 11 Q145 3 296 10" stroke="{accent}" stroke-width="5" stroke-linecap="round" />
      </svg>
    </div>"""

    if slide_idx == 0:
        subtitle = html.escape(str(slide.get("subtitle", "")))
        vs = slide.get("visual_stat") or {}
        bad_lbl = html.escape(str(vs.get("bad_label", "Slow mobile experience")))
        bad_note = html.escape(str(vs.get("bad_note", "Visitors drop off")))
        good_lbl = html.escape(str(vs.get("good_label", "Clean fast experience")))
        good_note = html.escape(str(vs.get("good_note", "Clear offer converts")))
        hand_note = str(slide.get("hand_note", ""))
        return f"""
        {header_block}
        <div class="subhead">{subtitle}</div>
        {_hand_callout(hand_note, accent)}
        <div class="stat-card">
          <div class="stat-bars">
            <div class="stat-caption">{html.escape(str(vs.get("caption", "Quick Field Snapshot")))}</div>
            <div class="bar-row">
              <div class="bar-top">
                <span class="bar-lbl">{bad_lbl}</span>
                <span class="bar-note" style="color:#E74C3C;">{bad_note}</span>
              </div>
              <div class="bar-track"><div class="bar-fill-bad"></div></div>
            </div>
            <div class="bar-row">
              <div class="bar-top">
                <span class="bar-lbl">{good_lbl}</span>
                <span class="bar-note" style="color:#1ABC9C;">{good_note}</span>
              </div>
              <div class="bar-track"><div class="bar-fill-good"></div></div>
            </div>
          </div>
          <div class="doodle-aside">
            {_topic_doodle_svg(diagram_type)}
          </div>
        </div>"""

    if slide_idx == 1:
        bad_t = html.escape(str(slide.get("bad_title", "What slows growth")))
        good_t = html.escape(str(slide.get("good_title", "What works better")))
        bad_pts = "".join(
            f'<div class="pt"><span class="mark-badge" style="color:#E74C3C;">✕</span><span>{html.escape(str(p))}</span></div>'
            for p in (slide.get("bad_points") or [])[:2]
        )
        good_pts = "".join(
            f'<div class="pt"><span class="mark-badge" style="color:#1ABC9C;">✓</span><span>{html.escape(str(p))}</span></div>'
            for p in (slide.get("good_points") or [])[:2]
        )
        return f"""
        {header_block}
        <div class="split-stack">
          <div class="split-box split-bad">
            <div class="box-title" style="color:#E74C3C;">{bad_t}</div>
            {bad_pts}
          </div>
          <div class="split-box split-good">
            <div class="box-title" style="color:#1ABC9C;">{good_t}</div>
            {good_pts}
          </div>
        </div>
        {_hand_callout(str(slide.get("hand_note", "")), accent)}"""

    if slide_idx == 2:
        steps_html = "".join(
            f"""
            <div class="step-card">
              <div class="step-num">{html.escape(str(st.get("num", f"0{i+1}")))}</div>
              <div>
                <div class="step-head">{html.escape(str(st.get("head", "")))}</div>
                <div class="step-detail">{html.escape(str(st.get("detail", "")))}</div>
              </div>
            </div>"""
            for i, st in enumerate((slide.get("steps") or [])[:3])
        )
        return f"""
        {header_block}
        <div class="step-list">{steps_html}</div>"""

    if slide_idx == 3:
        bm = slide.get("before_metric") or {}
        am = slide.get("after_metric") or {}
        takeaways = "".join(
            f'<div class="takeaway-item">{html.escape(str(t))}</div>'
            for t in (slide.get("takeaways") or [])[:2]
        )
        return f"""
        {header_block}
        <div class="ba-row">
          <div class="metric-card metric-bad">
            <div class="metric-kicker" style="color:#E74C3C;">Before</div>
            <div class="metric-val">{html.escape(str(bm.get("value", "Slow")))}</div>
            <div class="metric-lbl">{html.escape(str(bm.get("label", "Current bottleneck")))}</div>
          </div>
          <svg width="56" height="40" viewBox="0 0 56 40" fill="none" style="flex-shrink:0;">
            <path d="M4 22 Q28 10 48 20" stroke="#2A2A2A" stroke-width="4" stroke-linecap="round"/>
            <path d="M39 11 L50 20 L39 29" stroke="#2A2A2A" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          <div class="metric-card metric-good">
            <div class="metric-kicker" style="color:#1ABC9C;">After</div>
            <div class="metric-val">{html.escape(str(am.get("value", "Fast")))}</div>
            <div class="metric-lbl">{html.escape(str(am.get("label", "Clean outcome")))}</div>
          </div>
        </div>
        {_hand_callout(str(slide.get("hand_note", "")), "#1ABC9C")}
        <div class="takeaway-list">{takeaways}</div>"""

    checks = "".join(
        f"""
        <div class="check-item">
          <svg width="30" height="30" viewBox="0 0 28 28" fill="none" style="flex-shrink:0;">
            <rect x="2.5" y="2.5" width="23" height="23" rx="6" fill="#FEF9E7" stroke="#2A2A2A" stroke-width="2.5"/>
            <path d="M8 14.5 L12.5 19 L20 9.5" stroke="#F39C12" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          <span>{html.escape(str(c))}</span>
        </div>"""
        for c in (slide.get("checklist") or [])[:3]
    )
    cta_line = html.escape(str(slide.get("cta_line", "Save this checklist • ostrune.netlify.app")))
    return f"""
    {header_block}
    <div class="check-list">{checks}</div>
    <div class="cta-banner">{cta_line}</div>"""


def _wrap_document(body_html: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>{_base_css()}</style>
</head>
<body>
{body_html}
</body>
</html>"""


def _build_quote_card_html(packet: dict[str, Any]) -> str:
    qc = packet["quote_card"]
    variant = qc.get("variant", "sticky_quote")
    eyebrow = html.escape(str(qc.get("eyebrow", "FOUNDER NOTE")))
    audience = html.escape(str(packet.get("target_audience", "Founders")))
    pillar = html.escape(str(packet.get("pillar", "Founder Reality")))
    hand_note = str(qc.get("hand_note", ""))

    if variant == "dialogue":
        sa = html.escape(str(qc.get("speaker_a", "Client")))
        la = html.escape(str(qc.get("line_a", "")))
        sb = html.escape(str(qc.get("speaker_b", "Reality")))
        lb = html.escape(str(qc.get("line_b", "")))
        punch = html.escape(str(qc.get("punch_note", "")))

        body = f"""
        <div class="tag-row">
          <span class="tag-badge" style="border-color:#E74C3C;color:#E74C3C;">{eyebrow}</span>
          <span class="persona-pill">For {audience}</span>
        </div>
        <div class="bubble-stack">
          <div class="bubble bubble-a">
            <div class="speaker-lbl" style="color:#6B7280;">{sa}</div>
            <div class="bubble-txt">“{la}”</div>
          </div>
          <div class="bubble bubble-b">
            <div class="speaker-lbl" style="color:#9B59B6;">{sb}</div>
            <div class="bubble-txt">“{lb}”</div>
          </div>
        </div>
        {_hand_callout(hand_note, "#E74C3C")}
        <div class="cta-banner" style="font-size:23px;">{punch}</div>"""
    else:
        pq = html.escape(str(qc.get("punch_quote", "")))
        takeaway = html.escape(str(qc.get("takeaway", "")))
        q_fs = 54 if len(pq) <= 125 else 46

        body = f"""
        <div class="tag-row">
          <span class="tag-badge" style="border-color:#9B59B6;color:#9B59B6;">{eyebrow}</span>
          <span class="persona-pill">For {audience}</span>
        </div>
        <div class="sticky-stage">
          <div class="tape-strip"></div>
          <div class="sticky-quote-text" style="font-size:{q_fs}px;">“{pq}”</div>
        </div>
        {_hand_callout(hand_note, "#9B59B6")}
        <div class="takeaway-item" style="border-left-color:#F39C12;font-size:23px;">{takeaway}</div>"""

    card_page = f"""
<div class="slide-page">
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
        <div class="pill">FIELD NOTE</div>
      </div>

      <div class="content" style="gap:20px;padding:16px 0;">
        {body}
      </div>

      <div class="footer">
        <span>Save or share if this feels familiar</span>
        <span>ostrune.netlify.app</span>
      </div>
    </div>
  </div>
</div>"""
    return _wrap_document(card_page)


def _build_single_card_html(packet: dict[str, Any]) -> str:
    card = packet["single_card"]
    eyebrow = html.escape(str(card.get("eyebrow", "FIELD CHECKLIST")))
    headline = html.escape(str(card.get("headline", "")))
    subhead = html.escape(str(card.get("subhead", "")))
    hand_note = str(card.get("hand_note", ""))
    bad_title = html.escape(str(card.get("bad_title", "Common Mistake")))
    good_title = html.escape(str(card.get("good_title", "Better Standard")))
    footer_cta = html.escape(str(card.get("footer_cta", "Save this sheet for your next review")))

    bad_items = "".join(
        f'<div class="pt" style="font-size:20.5px;"><span class="mark-badge" style="color:#E74C3C;width:26px;height:26px;font-size:15px;">✕</span><span>{html.escape(str(p))}</span></div>'
        for p in (card.get("bad_points") or [])[:3]
    )
    good_items = "".join(
        f'<div class="pt" style="font-size:20.5px;"><span class="mark-badge" style="color:#1ABC9C;width:26px;height:26px;font-size:15px;">✓</span><span>{html.escape(str(p))}</span></div>'
        for p in (card.get("good_points") or [])[:3]
    )
    h_fs = _clamp_size(card.get("headline", ""), 44, 38, 34)
    pillar = html.escape(str(packet.get("pillar", "Field Cheat Sheet")))

    inner = f"""
    <div>
      <div class="tag-row" style="margin-bottom:14px;">
        <span class="tag-badge" style="border-color:#9B59B6;color:#9B59B6;background:#F3EAF8;">{eyebrow}</span>
        <span class="persona-pill">{pillar}</span>
      </div>
      <div class="title" style="font-size:{h_fs}px;margin-bottom:12px;">{headline}</div>
      <div class="subhead" style="font-size:22px;">{subhead}</div>
    </div>
    {_hand_callout(hand_note, "#9B59B6")}
    <div class="split-stack" style="gap:14px;">
      <div class="split-box split-bad" style="padding:18px 22px;gap:10px;">
        <div class="box-title" style="color:#E74C3C;">{bad_title}</div>
        {bad_items}
      </div>
      <div class="split-box split-good" style="padding:18px 22px;gap:10px;">
        <div class="box-title" style="color:#1ABC9C;">{good_title}</div>
        {good_items}
      </div>
    </div>"""

    single_page = f"""
<div class="slide-page">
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

      <div class="content" style="gap:14px;padding:12px 0;">
        {inner}
      </div>

      <div class="footer">
        <span>{footer_cta}</span>
        <span>ostrune.netlify.app</span>
      </div>
    </div>
  </div>
</div>"""
    return _wrap_document(single_page)


def render_linkedin_images(packet: dict[str, Any], out_dir: str) -> tuple[list[str], str | None]:
    """
    Renders PNG slides/cards and, for 'deck', exports a multi-page vector PDF ('carousel.pdf')
    for native swipeable LinkedIn Document posts.
    """
    os.makedirs(out_dir, exist_ok=True)
    fmt = packet.get("format", "deck")
    image_paths: list[str] = []
    pdf_path: str | None = None

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)

        if fmt == "deck":
            slides = packet["slides"]
            all_pages_html: list[str] = []
            for idx in range(len(slides)):
                accent = SLIDE_ACCENTS[idx % len(SLIDE_ACCENTS)]
                right_footer = "Swipe ->  |  ostrune.netlify.app" if idx == 0 else "ostrune.netlify.app"
                inner = _build_deck_slide_inner(packet, idx)
                slide_block = _slide_shell(
                    packet, idx, len(slides), accent, inner, right_footer=right_footer
                )
                all_pages_html.append(slide_block)

                page.set_content(_wrap_document(slide_block), wait_until="load")
                img_path = os.path.join(out_dir, f"slide_{idx + 1}.png")
                page.screenshot(path=img_path)
                image_paths.append(img_path)

            pdf_path = os.path.join(out_dir, "carousel.pdf")
            page.set_content(_wrap_document("\n".join(all_pages_html)), wait_until="load")
            page.pdf(
                path=pdf_path,
                width="1080px",
                height="1350px",
                print_background=True,
                margin={"top": "0px", "right": "0px", "bottom": "0px", "left": "0px"},
            )
        elif fmt == "quote_card":
            html_str = _build_quote_card_html(packet)
            page.set_content(html_str, wait_until="load")
            img_path = os.path.join(out_dir, "quote_card.png")
            page.screenshot(path=img_path)
            image_paths.append(img_path)
        else:
            html_str = _build_single_card_html(packet)
            page.set_content(html_str, wait_until="load")
            img_path = os.path.join(out_dir, "infographic.png")
            page.screenshot(path=img_path)
            image_paths.append(img_path)

        browser.close()

    return image_paths, pdf_path
