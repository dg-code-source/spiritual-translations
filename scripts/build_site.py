#!/usr/bin/env python3
"""Static GitHub Pages generator for spiritual-translations.

Zero external dependencies (Python stdlib only).
Reads translations/**, generates clean, ASCII-safe static HTML pages in _site/.
"""
import hashlib
import html
import json
import os
import re
import shutil
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TR_DIR = ROOT / "translations"
ASSETS_SRC = ROOT / "site_assets"
VIDEO_LINKS_PATH = ROOT / "data" / "video_links.json"
AUDIO_LINKS_PATH = ROOT / "data" / "audio_links.json"
OUT = ROOT / "_site"
REPO_BLOB_BASE = "https://github.com/dg-code-source/spiritual-translations/blob/main"
SITE_TITLE = "Spiritual Translations"

LANG_LABELS = {
    "hindi": "Hindi",
    "english": "English",
    "bilingual": "Bilingual",
    "hindi_simple": "Simple Hindi",
    "hinglish": "Hinglish",
}

def slugify(text: str, fallback: str = "item") -> str:
    s = text.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    if not s:
        h = hashlib.sha1(text.encode("utf-8")).hexdigest()[:8]
        return f"{fallback}-{h}"
    # If original contained non-ASCII characters (e.g., Devanagari), append short hash for uniqueness
    if any(ord(c) > 127 for c in text):
        h = hashlib.sha1(text.encode("utf-8")).hexdigest()[:5]
        s = f"{s[:36]}-{h}"
    return s[:56].strip("-")

def humanize_dir(name: str) -> str:
    cleaned = re.sub(r"^\d{2}_", "", name)
    cleaned = cleaned.replace("_", " ").strip()
    return cleaned

def parse_frontmatter(raw: str) -> tuple[dict, str]:
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    meta = {}
    body = raw
    if raw.startswith("---\n"):
        end = raw.find("\n---\n", 4)
        if end != -1:
            fm = raw[4:end]
            body = raw[end + 5:].strip()
            for line in fm.splitlines():
                m = re.match(r'^([A-Za-z0-9_\-]+):\s*(.*)$', line)
                if m:
                    k = m.group(1).strip()
                    v = m.group(2).strip().strip('"').strip("'")
                    meta[k] = v
    return meta, body

def md_inline(text: str) -> str:
    """Escape and format inline Markdown."""
    # Protect inline code spans first
    codes = []
    def save_code(m):
        idx = len(codes)
        codes.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00CODE{idx}\x00"
    text = re.sub(r"`([^`]+)`", save_code, text)
    # Escape HTML
    text = html.escape(text)
    # Footnote refs [^fn1]
    text = re.sub(r"\[\^([^\]]+)\]", lambda m: f'<sup><a href="#fn-{html.escape(m.group(1))}">[{html.escape(m.group(1))}]</a></sup>', text)
    # Links [label](url)
    def link_repl(m):
        label = m.group(1)
        url = html.unescape(m.group(2)).strip()
        if url.startswith(("http://", "https://", "mailto:", "#")):
            return f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener">{label}</a>'
        return label
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link_repl, text)
    # Bold + italic
    text = re.sub(r"\*\*\*([^*]+)\*\*\*", r"<strong><em>\1</em></strong>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\w)\*([^*\n]+)\*(?!\w)", r"<em>\1</em>", text)
    text = re.sub(r"(?<!\w)_([^_\n]+)_(?!\w)", r"<em>\1</em>", text)
    # Restore code spans
    for i, c in enumerate(codes):
        text = text.replace(f"\x00CODE{i}\x00", c)
    return text

def md_to_html(md: str, pane_prefix: str = "s") -> tuple[str, list[tuple[int, str, str]]]:
    """Convert Markdown to clean HTML, returning (html, toc_entries)."""
    # Strip trailing boilerplate link back to ./english.md
    md = re.sub(r"\n+---\s*\n+###\s*मूल अंग्रेज़ी उपदेश.*$", "", md, flags=re.S)
    lines = md.splitlines()
    out = []
    toc = []
    i = 0
    n = len(lines)
    h_idx = 0

    def is_table_sep(s: str) -> bool:
        s = s.strip()
        return bool(re.match(r"^\|?[\s:\-]+\|[\s:\-|]*$", s)) and "-" in s

    def split_row(s: str) -> list[str]:
        s = s.strip()
        if s.startswith("|"): s = s[1:]
        if s.endswith("|"): s = s[:-1]
        return [c.strip() for c in s.split("|")]

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        if stripped.startswith("```"):
            i += 1
            buf = []
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(html.escape(lines[i]))
                i += 1
            if i < n: i += 1
            out.append("<pre><code>" + "\n".join(buf) + "</code></pre>")
            continue

        # Horizontal rule
        if re.match(r"^(?:---+|\*\*\*+|___+)$", stripped):
            out.append("<hr>")
            i += 1
            continue

        # Heading
        hm = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if hm:
            lvl = len(hm.group(1))
            raw_h = hm.group(2).strip()
            h_idx += 1
            hid = f"{pane_prefix}-h-{h_idx}"
            out.append(f'<h{lvl} id="{hid}">{md_inline(raw_h)}</h{lvl}>')
            if lvl in (2, 3):
                plain = re.sub(r"\*+|_+|`+", "", raw_h)
                toc.append((lvl, hid, plain[:90]))
            i += 1
            continue

        # Footnote definition [^fn1]: ...
        fnm = re.match(r"^\[\^([^\]]+)\]:\s*(.+)$", stripped)
        if fnm:
            fid = html.escape(fnm.group(1))
            out.append(f'<p id="fn-{fid}" class="footnote"><strong>[{fid}]</strong> {md_inline(fnm.group(2))}</p>')
            i += 1
            continue

        # Blockquote / GitHub Alert
        if stripped.startswith(">"):
            bq = []
            while i < n and lines[i].strip().startswith(">"):
                bq.append(re.sub(r"^>\s?", "", lines[i].strip()))
                i += 1
            cls = ""
            if bq and bq[0].startswith("[!WARNING]"):
                cls = ' class="alert-warning"'
                bq[0] = bq[0].replace("[!WARNING]", "").strip()
            elif bq and bq[0].startswith("[!NOTE]"):
                bq[0] = bq[0].replace("[!NOTE]", "").strip()
            inner = "<br>".join(md_inline(x) for x in bq if x)
            out.append(f"<blockquote{cls}>{inner}</blockquote>")
            continue

        # GFM Table
        if "|" in line and i + 1 < n and is_table_sep(lines[i + 1]):
            headers = split_row(line)
            i += 2
            rows = []
            while i < n and "|" in lines[i] and lines[i].strip():
                rows.append(split_row(lines[i]))
                i += 1
            thtml = ['<div class="table-wrap"><table><thead><tr>']
            for h in headers:
                thtml.append(f"<th>{md_inline(h)}</th>")
            thtml.append("</tr></thead><tbody>")
            for r in rows:
                thtml.append("<tr>")
                for c in r:
                    thtml.append(f"<td>{md_inline(c)}</td>")
                thtml.append("</tr>")
            thtml.append("</tbody></table></div>")
            out.append("".join(thtml))
            continue

        # Unordered list
        if re.match(r"^[-*+]\s+", stripped):
            items = []
            while i < n and re.match(r"^\s*[-*+]\s+", lines[i]):
                items.append(re.sub(r"^\s*[-*+]\s+", "", lines[i]).strip())
                i += 1
            out.append("<ul>" + "".join(f"<li>{md_inline(it)}</li>" for it in items) + "</ul>")
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", stripped):
            items = []
            while i < n and re.match(r"^\s*\d+\.\s+", lines[i]):
                items.append(re.sub(r"^\s*\d+\.\s+", "", lines[i]).strip())
                i += 1
            out.append("<ol>" + "".join(f"<li>{md_inline(it)}</li>" for it in items) + "</ol>")
            continue

        # Paragraph
        pbuf = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or nxt.startswith(("#", ">", "```"))
                or re.match(r"^(?:---+|\*\*\*+|___+)$", nxt)
                or re.match(r"^[-*+]\s+", nxt)
                or re.match(r"^\d+\.\s+", nxt)
                or ("|" in lines[i] and i + 1 < n and is_table_sep(lines[i + 1]))
            ):
                break
            pbuf.append(nxt)
            i += 1
        out.append("<p>" + md_inline(" ".join(pbuf)) + "</p>")

    return "\n".join(out), toc

def github_blob_url(rel_path: str) -> str:
    quoted = "/".join(urllib.parse.quote(p) for p in rel_path.replace("\\", "/").split("/"))
    return f"{REPO_BLOB_BASE}/{quoted}"

def status_badge(status: str, ttype: str) -> tuple[str, str]:
    st = (status or "").lower()
    tt = (ttype or "").lower()
    if "partial" in st or "partial" in tt:
        return "badge-warn", "Partial"
    if "summary" in tt:
        return "badge-info", "Summary"
    if "condensed" in tt:
        return "badge-info", "Condensed"
    return "badge-ok", "Complete"

def page_shell(title: str, rel_root: str, body_html: str, is_reader: bool = False) -> str:
    fonts = (
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Lora:ital,wght@0,400;0,600;1,400&family=Noto+Sans+Devanagari:wght@400;500;600&display=swap" rel="stylesheet">'
    )
    font_controls = (
        '<button class="btn" data-font-delta="-0.08" title="Smaller text">A−</button>'
        '<button class="btn" data-font-delta="0.08" title="Larger text">A+</button>'
    ) if is_reader else ""
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · {SITE_TITLE}</title>
{fonts}
<link rel="stylesheet" href="{rel_root}assets/styles.css">
</head>
<body>
<div class="progress-bar"></div>
<header class="topbar">
  <div class="topbar-inner">
    <a class="brand" href="{rel_root}index.html">
      <span class="brand-mark">ॐ</span>
      <span>{SITE_TITLE}</span>
    </a>
    <div class="controls">
      {font_controls}
      <button class="btn" data-set-theme="light">Light</button>
      <button class="btn" data-set-theme="sepia">Sepia</button>
      <button class="btn" data-set-theme="dark">Dark</button>
      <a class="btn" href="https://dg-code-source.github.io/">All Libraries</a>
      <a class="btn" href="https://github.com/dg-code-source/spiritual-translations" target="_blank" rel="noopener">GitHub</a>
    </div>
  </div>
</header>
{body_html}
<footer class="site-footer">
  <p>Built automatically from <a href="https://github.com/dg-code-source/spiritual-translations/tree/main/translations" target="_blank" rel="noopener"><code>dg-code-source/spiritual-translations</code></a> · Keyboard shortcuts: <code>/</code> search, <code>[</code> / <code>]</code> prev/next talk.</p>
</footer>
<button class="btn back-top" type="button" aria-label="Back to top">↑ Top</button>
<script src="{rel_root}assets/app.js"></script>
</body>
</html>
"""

def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)
    (OUT / "t").mkdir(parents=True)
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    shutil.copy2(ASSETS_SRC / "styles.css", OUT / "assets" / "styles.css")
    shutil.copy2(ASSETS_SRC / "app.js", OUT / "assets" / "app.js")

    collections_data = []
    all_talks = []
    total_words = 0
    video_links = {}
    if VIDEO_LINKS_PATH.exists():
        video_links = json.loads(VIDEO_LINKS_PATH.read_text(encoding="utf-8"))
    audio_links = {}
    if AUDIO_LINKS_PATH.exists():
        audio_links = json.loads(AUDIO_LINKS_PATH.read_text(encoding="utf-8"))
    linked_talks_count = 0
    audio_talks_count = 0

    for coll_dir in sorted(p for p in TR_DIR.iterdir() if p.is_dir()):
        coll_slug = slugify(coll_dir.name)
        coll_name = humanize_dir(coll_dir.name)
        talks_in_coll = []

        for dp, dns, fns in sorted(os.walk(coll_dir)):
            mds = sorted([f for f in fns if f.endswith(".md") and f != "COMPLETENESS.md"])
            if not mds:
                continue
            dp_path = Path(dp)
            rel_inside = dp_path.relative_to(coll_dir)
            parts = rel_inside.parts
            if len(parts) > 1:
                book_name = humanize_dir(parts[0])
                talk_folder = parts[-1]
            else:
                book_name = ""
                talk_folder = parts[0]

            talk_slug = "/".join([coll_slug] + [slugify(x, "talk") for x in parts])
            langs = {}
            primary_meta = {}
            hi_title = ""
            talk_words = 0

            # Read in stable preferred order
            order = ["hindi", "hindi_simple", "hinglish", "bilingual", "english"]
            for m in sorted(mds, key=lambda x: order.index(x[:-3]) if x[:-3] in order else 99):
                key = m[:-3]
                fp = dp_path / m
                raw = fp.read_text(encoding="utf-8")
                meta, body = parse_frontmatter(raw)
                # Remove duplicated top H1 if it matches title cleanly? Keep inside prose for natural look
                wc = len(body.split())
                talk_words += wc
                total_words += wc
                langs[key] = {
                    "key": key,
                    "label": LANG_LABELS.get(key, key.replace("_", " ").title()),
                    "meta": meta,
                    "body": body,
                    "words": wc,
                    "rel_path": str(fp.relative_to(ROOT)).replace("\\", "/"),
                    "is_en": key == "english",
                }
                if key != "english" and not primary_meta:
                    primary_meta = meta
                if meta.get("hindi_title") and not hi_title:
                    hi_title = meta["hindi_title"]

            if not primary_meta:
                primary_meta = next(iter(langs.values()))["meta"]

            title = primary_meta.get("title") or humanize_dir(talk_folder)
            teacher = primary_meta.get("teacher") or coll_name
            status = primary_meta.get("status", "complete")
            ttype = primary_meta.get("translation_type", "full")
            badge_cls, badge_lbl = status_badge(status, ttype)
            read_min = max(1, round(max(v["words"] for v in langs.values()) / 190))

            vids = video_links.get(talk_slug, [])
            auds = audio_links.get(talk_slug, [])
            if vids:
                linked_talks_count += 1
            if auds:
                audio_talks_count += 1
            talk = {
                "id": talk_slug,
                "url": f"t/{talk_slug}/index.html",
                "title": title,
                "hindi_title": hi_title,
                "teacher": teacher,
                "collection_slug": coll_slug,
                "collection_name": coll_name,
                "book": book_name,
                "lang_keys": list(langs.keys()),
                "words": talk_words,
                "read_min": read_min,
                "status": status,
                "translation_type": ttype,
                "badge_cls": badge_cls,
                "badge_lbl": badge_lbl,
                "videos": vids,
                "audios": auds,
                "_langs": langs,
            }
            talks_in_coll.append(talk)
            all_talks.append(talk)

        if talks_in_coll:
            collections_data.append({
                "slug": coll_slug,
                "name": coll_name,
                "count": len(talks_in_coll),
                "words": sum(t["words"] for t in talks_in_coll),
                "talks": talks_in_coll,
            })

    # Render each talk page
    for idx, talk in enumerate(all_talks):
        prev_t = all_talks[idx - 1] if idx > 0 else None
        next_t = all_talks[idx + 1] if idx + 1 < len(all_talks) else None
        out_dir = OUT / "t" / Path(talk["id"])
        out_dir.mkdir(parents=True, exist_ok=True)
        depth = len(talk["id"].split("/")) + 1  # t/<id>/index.html -> ../ back to root
        rel_root = "../" * depth

        langs = talk["_langs"]
        lang_btns = []
        for k, ld in langs.items():
            lang_btns.append(f'<button class="btn" data-lang-mode="{k}">{html.escape(ld["label"])}</button>')
        if "english" in langs and len(langs) >= 2:
            lang_btns.append('<button class="btn" data-lang-mode="split">Side-by-Side</button>')

        panes_html = []
        toc_entries = []
        for k, ld in langs.items():
            rendered, toc = md_to_html(ld["body"], pane_prefix=k)
            if not toc_entries and toc:
                toc_entries = toc
            css_lang = "lang-en" if ld["is_en"] else "lang-hi"
            gh_url = github_blob_url(ld["rel_path"])
            panes_html.append(
                f'<article class="pane" data-pane="{k}">'
                f'<div class="pane-label"><span>{html.escape(ld["label"])} · {ld["words"]:,} words</span>'
                f'<a href="{html.escape(gh_url, quote=True)}" target="_blank" rel="noopener">View source</a></div>'
                f'<div class="prose {css_lang}">{rendered}</div>'
                f'</article>'
            )

        toc_html = ""
        if len(toc_entries) >= 3:
            items = "".join(
                f'<li style="margin-left:{(lvl-2)*1}rem"><a href="#{hid}">{html.escape(lbl)}</a></li>'
                for lvl, hid, lbl in toc_entries[:40]
            )
            toc_html = f'<details class="toc-box"><summary>Contents ({len(toc_entries)} sections)</summary><ul>{items}</ul></details>'

        bc = f'<a href="{rel_root}index.html">Library</a> / {html.escape(talk["collection_name"])}'
        if talk["book"]:
            bc += f' / {html.escape(talk["book"])}'

        nav_prev = (
            f'<a class="prev" href="{rel_root}{prev_t["url"]}"><small>← Previous</small><span>{html.escape(prev_t["title"])}</span></a>'
            if prev_t else "<div></div>"
        )
        nav_next = (
            f'<a class="next" href="{rel_root}{next_t["url"]}"><small>Next →</small><span>{html.escape(next_t["title"])}</span></a>'
            if next_t else "<div></div>"
        )

        hi_sub = f'<p class="hi-sub">{html.escape(talk["hindi_title"])}</p>' if talk["hindi_title"] else ""
        warning_note = ""
        if talk["badge_lbl"] == "Partial":
            warning_note = '<div class="toc-box" style="background:var(--badge-warn-bg);color:var(--badge-warn-fg);border-color:#d8b36a;"><strong>Partial translation:</strong> The opening and closing align with the English talk, while a middle/latter section is condensed or incomplete.</div>'
        elif talk["badge_lbl"] in ("Summary", "Condensed"):
            warning_note = f'<div class="toc-box" style="background:var(--badge-info-bg);color:var(--badge-info-fg);"><strong>{talk["badge_lbl"]} edition:</strong> This Hindi file is a {talk["badge_lbl"].lower()} rendering rather than a verbatim line-by-line translation.</div>'

        audio_html = ""
        has_audio = bool(talk["audios"])
        if has_audio:
            a0 = talk["audios"][0]
            a0_mb = f" ({a0['size']/1048576:.1f} MB)" if a0.get("size") else ""
            atabs = ""
            if len(talk["audios"]) > 1:
                abtns = []
                for ai, aa in enumerate(talk["audios"]):
                    act = " active" if ai == 0 else ""
                    lbl = aa.get("label") or f"Audio {ai+1}"
                    abtns.append(
                        f'<button type="button" class="btn{act}" '
                        f'data-audio-url="{html.escape(aa["url"], quote=True)}" '
                        f'data-audio-title="{html.escape(aa.get("title",""), quote=True)}" '
                        f'data-audio-dur="{html.escape(aa.get("duration",""), quote=True)}" '
                        f'data-audio-size="{aa.get("size",0)}">{html.escape(lbl)}</button>'
                    )
                atabs = f'<div class="video-tabs">{"".join(abtns)}</div>'
            yt_toggle_btn = '<button type="button" class="btn" data-toggle-video>▶ Show YouTube Video</button>' if talk["videos"] else ""
            audio_html = (
                f'<section class="audio-card">'
                f'<div class="audio-card-head">'
                f'<span class="audio-card-title">🎧 Listen to Audio (64 kbps MP3)</span>'
                f'<div class="audio-actions">'
                f'{yt_toggle_btn}'
                f'<a class="btn audio-dl-link" href="{html.escape(a0["url"], quote=True)}" download>↓ Download MP3{a0_mb}</a>'
                f'</div>'
                f'</div>'
                f'{atabs}'
                f'<audio class="audio-el" controls preload="none" '
                f'data-audio-url="{html.escape(a0["url"], quote=True)}" '
                f'data-audio-title="{html.escape(a0.get("title",""), quote=True)}" '
                f'data-audio-dur="{html.escape(a0.get("duration",""), quote=True)}" '
                f'data-audio-size="{a0.get("size",0)}"></audio>'
                f'<div class="audio-controls-row">'
                f'<div class="skip-group">'
                f'<button type="button" class="btn" data-skip="-30">−30s</button>'
                f'<button type="button" class="btn" data-skip="-15">−15s</button>'
                f'<button type="button" class="btn" data-skip="15">+15s</button>'
                f'<button type="button" class="btn" data-skip="30">+30s</button>'
                f'</div>'
                f'<div class="speed-group">'
                f'<span>Speed:</span>'
                f'<input class="speed-slider" type="range" min="0.5" max="2.0" step="0.05" value="1.0" aria-label="Playback speed">'
                f'<span class="speed-readout">1.00×</span>'
                f'<div class="speed-presets">'
                f'<button type="button" class="btn" data-speed-preset="0.75">0.75×</button>'
                f'<button type="button" class="btn active" data-speed-preset="1.0">1×</button>'
                f'<button type="button" class="btn" data-speed-preset="1.25">1.25×</button>'
                f'<button type="button" class="btn" data-speed-preset="1.5">1.5×</button>'
                f'<button type="button" class="btn" data-speed-preset="1.75">1.75×</button>'
                f'<button type="button" class="btn" data-speed-preset="2.0">2×</button>'
                f'</div>'
                f'</div>'
                f'</div>'
                f'<p class="audio-caption">{html.escape(a0.get("title",""))}{(" · " + html.escape(a0["duration"])) if a0.get("duration") else ""}</p>'
                f'</section>'
            )

        video_html = ""
        if talk["videos"]:
            v0 = talk["videos"][0]
            v0_url = f"https://www.youtube.com/shorts/{v0['id']}" if v0.get("kind") == "short" else f"https://www.youtube.com/watch?v={v0['id']}"
            vtabs = ""
            if len(talk["videos"]) > 1:
                btns = []
                for vi, vv in enumerate(talk["videos"]):
                    act = " active" if vi == 0 else ""
                    lbl = vv.get("label") or f"Video {vi+1}"
                    btns.append(
                        f'<button type="button" class="btn{act}" data-video-id="{html.escape(vv["id"], quote=True)}" '
                        f'data-video-title="{html.escape(vv["title"], quote=True)}" '
                        f'data-video-kind="{html.escape(vv.get("kind", "video"), quote=True)}" '
                        f'data-video-dur="{html.escape(vv.get("duration", ""), quote=True)}">{html.escape(lbl)}</button>'
                    )
                vtabs = f'<div class="video-tabs">{"".join(btns)}</div>'
            video_label = "Watch & Listen on YouTube" if v0.get("kind") != "short" else "Watch Short on YouTube"
            hidden_attr = " hidden" if has_audio else ""
            video_html = (
                f'<section class="video-card"{hidden_attr}>'
                f'<div class="video-card-head">'
                f'<span class="video-card-title">▶ {video_label}</span>'
                f'<a class="btn video-ext-link" href="{html.escape(v0_url, quote=True)}" target="_blank" rel="noopener">Open on YouTube ↗</a>'
                f'</div>'
                f'{vtabs}'
                f'<div class="video-frame-wrap{" is-short" if v0.get("kind") == "short" else ""}" '
                f'data-video-id="{html.escape(v0["id"], quote=True)}" '
                f'data-video-title="{html.escape(v0["title"], quote=True)}" '
                f'data-video-kind="{html.escape(v0.get("kind", "video"), quote=True)}" '
                f'data-video-dur="{html.escape(v0.get("duration", ""), quote=True)}"></div>'
                f'<p class="video-caption">{html.escape(v0["title"])}{(" · " + html.escape(v0["duration"])) if v0.get("duration") else ""}</p>'
                f'</section>'
            )

        body = (
            f'<main class="reader-shell">'
            f'<div class="reader-header">'
            f'<div class="breadcrumb">{bc}</div>'
            f'<h1>{html.escape(talk["title"])}</h1>'
            f'{hi_sub}'
            f'<div class="reader-meta">'
            f'<span class="badge {talk["badge_cls"]}">{talk["badge_lbl"]}</span>'
            f'<span>{html.escape(talk["teacher"])}</span> · '
            f'<span>~{talk["read_min"]} min read</span> · '
            f'<span>{talk["words"]:,} words total</span>'
            f'</div>'
            f'</div>'
            f'{warning_note}'
            f'{audio_html}'
            f'{video_html}'
            f'<div class="lang-bar">{"".join(lang_btns)}</div>'
            f'{toc_html}'
            f'<section class="panes">{"".join(panes_html)}</section>'
            f'<nav class="talk-nav">{nav_prev}{nav_next}</nav>'
            f'</main>'
        )
        (out_dir / "index.html").write_text(page_shell(talk["title"], rel_root, body, is_reader=True), encoding="utf-8")

    # Render index.html
    coll_cards = []
    for c in collections_data:
        coll_cards.append(
            f'<button class="coll-card" type="button" data-filter-coll="{c["slug"]}">'
            f'<h3>{html.escape(c["name"])}</h3>'
            f'<p>{c["count"]} teaching{"s" if c["count"] != 1 else ""} · {c["words"]:,} words</p>'
            f'</button>'
        )

    sections_html = []
    for c in collections_data:
        # Group by book
        groups = {}
        for t in c["talks"]:
            groups.setdefault(t["book"], []).append(t)
        groups_html = []
        for bname, gtalks in groups.items():
            cards = []
            for t in gtalks:
                search_blob = html.escape(f"{t['title']} {t['hindi_title']} {t['teacher']} {t['collection_name']} {t['book']} {' '.join(t['lang_keys'])} {t['badge_lbl']}".lower(), quote=True)
                lbadges = "".join(f'<span class="badge badge-lang">{LANG_LABELS.get(k, k)}</span>' for k in t["lang_keys"])
                hi_line = f'<div class="talk-hi-title">{html.escape(t["hindi_title"])}</div>' if t["hindi_title"] else ""
                vbadge = ""
                abadge = ""
                has_v = "1" if t["videos"] else "0"
                if t["audios"]:
                    abadge = '<span class="badge badge-audio">🎧 Audio</span>'
                if t["videos"]:
                    vk = "Short" if all(v.get("kind") == "short" for v in t["videos"]) else ("Videos" if len(t["videos"]) > 1 else "Video")
                    vbadge = f'<span class="badge badge-video">▶ {vk}</span>'
                cards.append(
                    f'<a class="talk-card" href="{t["url"]}" data-search="{search_blob}" data-status="{t["badge_lbl"].lower()}" data-has-video="{has_v}">'
                    f'<div class="talk-title">{html.escape(t["title"])}</div>'
                    f'{hi_line}'
                    f'<div class="talk-meta">'
                    f'<span class="badge {t["badge_cls"]}">{t["badge_lbl"]}</span>'
                    f'{abadge}{vbadge}'
                    f'{lbadges}'
                    f'<span>~{t["read_min"]} min</span>'
                    f'</div>'
                    f'</a>'
                )
            bhead = f'<h3 class="book-heading">{html.escape(bname)}</h3>' if bname else ""
            groups_html.append(f'<div class="book-group">{bhead}<div class="talk-list">{"".join(cards)}</div></div>')
        sections_html.append(
            f'<section class="coll-section" id="coll-{c["slug"]}" data-coll="{c["slug"]}">'
            f'<div class="coll-section-header"><h2>{html.escape(c["name"])}</h2><span>{c["count"]} teaching{"s" if c["count"] != 1 else ""}</span></div>'
            f'{"".join(groups_html)}'
            f'</section>'
        )

    hero_html = (
        f'<section class="hero">'
        f'<h1>{SITE_TITLE}</h1>'
        f'<p class="subtitle">A calm reading library of Hindi, Hinglish, and bilingual translations of Buddhist, Advaita, and contemplative teachings — with instant search, side-by-side English comparison, and reading themes.</p>'
        f'<div class="stats-row">'
        f'<div class="stat"><strong>{len(collections_data)}</strong><span>Collections</span></div>'
        f'<div class="stat"><strong>{len(all_talks)}</strong><span>Teachings</span></div>'
        f'<div class="stat"><strong>{linked_talks_count}</strong><span>With Video</span></div>'
        f'<div class="stat"><strong>{total_words/1e6:.2f}M</strong><span>Words</span></div>'
        f'</div>'
        f'</section>'
    )

    main_html = (
        f'{hero_html}'
        f'<main class="container">'
        f'<div class="search-panel">'
        f'<div class="search-box"><input id="search-input" type="search" placeholder="Search by title, Hindi title, teacher, or book… (press /)" autocomplete="off"></div>'
        f'<div class="filter-chips">'
        f'<button class="btn active" data-filter-coll="all">All Collections</button>'
        f'<span style="color:var(--border)">|</span>'
        f'<button class="btn active" data-filter-status="all">All</button>'
        f'<button class="btn" data-filter-status="complete">Complete</button>'
        f'<button class="btn" data-filter-status="summary">Summary</button>'
        f'<button class="btn" data-filter-status="condensed">Condensed</button>'
        f'<button class="btn" data-filter-status="partial">Partial</button>'
        f'<span style="color:var(--border)">|</span>'
        f'<button class="btn" data-filter-video="yes">▶ Has Video ({linked_talks_count})</button>'
        f'</div>'
        f'<div id="result-meta" class="result-meta"></div>'
        f'</div>'
        f'<div class="collections-grid">{"".join(coll_cards)}</div>'
        f'{"".join(sections_html)}'
        f'<div id="empty-state" class="empty-state" style="display:none">No teachings match your search. Try another keyword or clear filters.</div>'
        f'</main>'
    )

    (OUT / "index.html").write_text(page_shell("Library", "", main_html, is_reader=False), encoding="utf-8")

    # Emit lightweight catalog.json (without raw bodies)
    catalog = [
        {k: v for k, v in t.items() if k != "_langs"}
        for t in all_talks
    ]
    (OUT / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Built _site/: {len(collections_data)} collections, {len(all_talks)} teaching pages, {total_words:,} words.")

if __name__ == "__main__":
    build()
