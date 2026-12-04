import re
from pathlib import Path
from llm import run_agent, context
from prompts.agent_prompts import PROTOTYPE_PROMPT

CSS = (Path(__file__).resolve().parent.parent / "design" / "design_system.css").read_text(encoding="utf-8")

THEMES = {
    "sage":   {"bg-sand": "#F7F4EE", "primary-sage": "#4A6B5D", "primary-dark": "#354E43", "accent-teal": "#4E9B97",
               "accent-light": "#E8F2EF", "text-dark": "#1E2923", "text-muted": "#6B7C73", "border-color": "#E2DDD5",
               "page-bg": "#2C3E35", "frame": "#1A2620", "chip": "#EAE6DF"},
    "ocean":  {"bg-sand": "#F2F7FA", "primary-sage": "#2F6690", "primary-dark": "#1F4363", "accent-teal": "#3A9BB5",
               "accent-light": "#E3F1F6", "text-dark": "#14232E", "text-muted": "#62798A", "border-color": "#D8E3EA",
               "page-bg": "#1B2A38", "frame": "#0F1A24", "chip": "#E1EBF0"},
    "sunset": {"bg-sand": "#FBF5F0", "primary-sage": "#C2603A", "primary-dark": "#8F4326", "accent-teal": "#E39B4A",
               "accent-light": "#FBEBDD", "text-dark": "#2B1D16", "text-muted": "#7E6A5F", "border-color": "#EBDDD2",
               "page-bg": "#3A2A22", "frame": "#241812", "chip": "#F1E4D9"},
}
COMMON = {"card-bg": "#FFFFFF", "danger": "#D9534F", "warning": "#F39C12", "success": "#27AE60",
          "radius": "16px", "radius-sm": "10px", "shadow": "0 4px 20px rgba(0,0,0,0.08)",
          "font": "'Inter', sans-serif"}

ICONS = {
    "home": '<path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/>',
    "book": '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>',
    "chart": '<path d="M18 20V10M12 20V4M6 20v-6"/>',
    "user": '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
    "calendar": '<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
    "cart": '<circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/><path d="M1 1h4l2.7 13.4a2 2 0 0 0 2 1.6h9.7a2 2 0 0 0 2-1.6L23 6H6"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="M21 21l-4.3-4.3"/>',
    "heart": '<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8z"/>',
    "bell": '<path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/>',
    "chat": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    "settings": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/>',
}

SHELL = """<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>__TITLE__</title>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
:root { __VARS__ }
__CSS__
</style></head><body>
<div class="phone-container">
<div class="notch-bar"><span>9:41</span><div class="notch"></div><span>100%</span></div>
<div id="toast"><span id="toast-icon"></span><span id="toast-msg"></span></div>
<div class="screen-content">
__SCREENS__
</div>
<div class="bottom-nav" id="app-nav" style="display:none">__NAV__</div>
__MODALS__
</div>
<script>
function showScreen(id){document.querySelectorAll('.view-screen').forEach(function(s){s.classList.remove('active');});var e=document.getElementById(id);if(e)e.classList.add('active');}
function openModal(id){var e=document.getElementById(id);if(e)e.classList.add('active');}
function closeModal(id){var e=document.getElementById(id);if(e)e.classList.remove('active');}
function showNav(on){document.getElementById('app-nav').style.display=on?'flex':'none';}
function showToast(msg,icon){var t=document.getElementById('toast');document.getElementById('toast-msg').innerText=msg;document.getElementById('toast-icon').innerText=icon||'';t.style.display='flex';setTimeout(function(){t.style.display='none';},3500);}
function switchTab(k){document.querySelectorAll('.tab-content').forEach(function(t){t.style.display='none';});document.querySelectorAll('.nav-item').forEach(function(n){n.classList.remove('active');});var t=document.getElementById('tab-'+k),n=document.getElementById('nav-'+k);if(t)t.style.display='block';if(n)n.classList.add('active');}
</script>
<script>
__SCRIPT__
</script>
<script>document.addEventListener('DOMContentLoaded',function(){switchTab('__FIRST__');if(!document.querySelector('.view-screen.active')){var f=document.querySelector('.view-screen');if(f)f.classList.add('active');}});</script>
</body></html>"""


def _parse(text: str) -> dict:
    text = re.sub(r"```[a-zA-Z]*\n?", "", text)
    text = text.replace("**", "")
    marker = re.compile(r"^[ \t#=\-*]*(NAV|SCREENS|MODALS|SCRIPT)[ \t=:\-*]*$", re.M | re.I)
    found = list(marker.finditer(text))
    parts = {"NAV": "", "SCREENS": "", "MODALS": "", "SCRIPT": ""}
    for i, m in enumerate(found):
        end = found[i + 1].start() if i + 1 < len(found) else len(text)
        parts[m.group(1).upper()] = text[m.end():end].strip()
    # remove any leftover marker-style lines such as ===END=== or a lone ===
    stray = re.compile(r"^[ \t]*=+[ \t]*[A-Za-z ]*[ \t]*=*[ \t]*$", re.M)
    for k in parts:
        parts[k] = stray.sub("", parts[k]).strip()
    return parts


def _nav(text: str):
    items = []
    for line in text.splitlines():
        p = [x.strip() for x in line.split("|")]
        if len(p) >= 2 and p[0]:
            items.append((p[0], p[1], ICONS.get(p[2] if len(p) > 2 else "home", ICONS["home"])))
    return items[:5] or [("home", "Home", ICONS["home"])]


def assemble(parts: dict, state: dict) -> str:
    theme = THEMES.get(state.get("theme", "sage"), THEMES["sage"])
    variables = " ".join(f"--{k}: {v};" for k, v in {**COMMON, **theme}.items())
    nav = _nav(parts["NAV"])
    nav_html = "".join(
        f'<button class="nav-item" id="nav-{k}" onclick="switchTab(\'{k}\')">'
        f'<svg viewBox="0 0 24 24">{icon}</svg>{label}</button>' for k, label, icon in nav
    )
    html = SHELL
    for token, value in {
        "__TITLE__": state.get("product_name") or "Prototype", "__VARS__": variables, "__CSS__": CSS,
        "__NAV__": nav_html, "__SCREENS__": parts["SCREENS"], "__MODALS__": parts["MODALS"],
        "__SCRIPT__": parts["SCRIPT"], "__FIRST__": nav[0][0],
    }.items():
        html = html.replace(token, value)
    return html


def prototype_agent(state: dict) -> dict:
    out = run_agent(
        PROTOTYPE_PROMPT,
        "Product context:\n{ctx}\n\nPRD:\n{prd}\n\nUser stories:\n{stories}"
        "\n\nPrevious prototype parts (if any):\n{prev}"
        "\n\nReview findings (if any):\n{review}\n\nFeedback to apply (if any):\n{fb}",
        ctx=context(state), prd=state["prd"], stories=state["stories"],
        prev=state.get("prototype_parts", "None"),
        review=state.get("prototype_review", "None"), fb=state.get("prototype_feedback", "None"),
    )
    parts = _parse(out)
    if not parts["SCREENS"].strip():
        raise ValueError(
            "The model did not return a SCREENS section.\n\nRaw start of output:\n" + out[:600]
        )
    raw = "\n".join(f"==={k}===\n{v}" for k, v in parts.items())
    return {"prototype": assemble(parts, state), "prototype_parts": raw}