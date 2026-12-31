#!/usr/bin/env python3
"""Build a self-contained offline author review. Edition 2026-12-29 v2.

    python3 -IB build_reader.py CHANGES_JSON OUTPUT_HTML [--key-tags TAG_FILE]

Input is an ordered JSON list of objects with unique "tag", "section",
"kind", "file", "before" and "after" strings. Optional "beforeImage" and
"afterImage" are local PNG paths relative to CHANGES_JSON's directory.
Use an empty string on one side for an addition or deletion. The downloaded
JSON is a flat mapping of reviewed tags to "accept" or "reject". An omitted
tag stays undecided. The page never writes the manuscript or uploads data.
TAG_FILE optionally lists one tag per line for the opening view. It also
includes every figure and table. This filter never changes a decision.
"""

import argparse
import base64
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path
import re
import sys


FIELDS = {"tag", "section", "kind", "file", "before", "after"}
KINDS = {"sentence", "heading", "caption", "note", "figure", "table"}
IMAGES = {"beforeImage", "afterImage"}


def unique(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"Duplicate input key {key!r}")
        result[key] = value
    return result


def group(source, position, left="{", right="}"):
    """Read one balanced TeX argument, skipping escaped delimiters."""
    if position >= len(source) or source[position] != left:
        return None, position
    depth, j = 1, position + 1
    while j < len(source):
        if source[j] == "\\":
            j += 2
            continue
        if source[j] == left:
            depth += 1
        if source[j] == right:
            depth -= 1
            if depth == 0:
                return source[position + 1:j], j + 1
        j += 1
    return None, position


WRAPPERS = {"textbf", "textit", "emph", "textsl", "textsf", "texttt", "mbox",
            "textrm", "textnormal", "textsc", "underline", "text", "mathrm",
            "operatorname", "ensuremath", "AIadd", "AIdel", "AInote"}
CITATIONS = {"cite", "citep", "citet", "citealp", "citealt", "citeauthor", "citeyear"}
REFS = {"ref", "eqref", "pageref", "autoref", "cref", "Cref"}
LITERAL = {"%": "%", "&": "&", "{": "{", "}": "}", "$": "$", "_": "_",
           "#": "#", " ": " ", ",": " ", "!": "", "quad": " ", "qquad": " ",
           "ldots": "…", "dots": "…", "taubench": "τ-bench",
           "textendash": "–", "textemdash": "—", "textasciitilde": "~",
           "textbackslash": "\\", "textgreater": ">", "textless": "<",
           "LaTeX": "LaTeX", "TeX": "TeX", "reviewbreak": ""}
COMMAND = re.compile(r"\\([A-Za-z]+|.)", re.DOTALL)


def preview(source, depth=0):
    """Lightweight reading text. Retain the source of complex math verbatim."""
    if depth > 16:
        return source
    out = []
    pos = 0
    while pos < len(source):
        if source.startswith(r"\[", pos) or source.startswith(r"\(", pos):
            closer = r"\]" if source[pos + 1] == "[" else r"\)"
            end = source.find(closer, pos + 2)
            if end != -1:
                out.append(source[pos:end+2])
                pos = end + 2
                continue
        if source[pos] == "$":
            delim = "$$" if source.startswith("$$", pos) else "$"
            end = source.find(delim, pos + len(delim))
            if end > pos:
                body = source[pos+len(delim):end]
                if delim == "$" and re.fullmatch(r"[+-]?[0-9]+(?:\.[0-9]+)?", body):
                    out.append(body.replace("-", "−"))
                else:
                    out.append(source[pos:end+len(delim)])
                pos = end + len(delim)
                continue
        match = COMMAND.match(source, pos)
        if not match:
            out.append(" " if source[pos] == "~" else source[pos])
            pos += 1
            continue
        cmd, pos = match[1], match.end()
        if cmd in LITERAL:
            out.append(LITERAL[cmd])
            if source.startswith("{}", pos):
                pos += 2
            continue
        if cmd == "\\":
            out.append(" ")
            continue
        if cmd not in WRAPPERS | CITATIONS | REFS | {"texorpdfstring"}:
            out.append(match[0])
            continue
        start = pos
        if source.startswith("*", start):
            start += 1
        while start < len(source) and source[start].isspace():
            start += 1
        opts = []
        while source.startswith("[", start):
            arg, finish = group(source, start, "[", "]")
            if arg is None:
                break
            opts.append(preview(arg, depth + 1))
            start = finish
        body, finish = group(source, start)
        if body is None:
            out.append(match[0])
            continue
        pos = finish
        if cmd in CITATIONS:
            parts = [key.strip() for key in body.split(",")]
            if len(opts) == 2:
                parts.insert(0, opts[0])
            if opts:
                parts.append(opts[-1])
            out.append("[" + ", ".join(parts) + "]")
        elif cmd in REFS:
            out.append("[" + body + "]")
        else:
            out.append(preview(body, depth + 1))
            if cmd == "texorpdfstring":
                _, pos = group(source, pos)
    return "".join(out).replace("‘‘", "“").replace(chr(96) * 2, "“").replace(
        "''", "”").replace("---", "—").replace("--", "–").strip()


def highlights(old, new):
    """Highlight only local word changes. Avoid a wall of colour for large edits."""
    def words(value):
        return re.findall(r"\s+|\w+(?:['’]\w+)*|[^\w\s]", value)

    plain = ([[0, old]], [[0, new]])
    if not old or not new or old == new or len(old) + len(new) > 4000:
        return plain
    a, b = words(old), words(new)
    diff = SequenceMatcher(None, a, b, autojunk=False)
    if diff.ratio() < 0.62:
        return plain
    result = [], []
    for op, i, j, k, l in diff.get_opcodes():
        for side, chunk in enumerate((a[i:j], b[k:l])):
            if chunk:
                value = "".join(chunk)
                result[side].append([int(op != "equal" and bool(value.strip())), value])
    for parts in result:
        for i in range(len(parts) - 2, 0, -1):
            if parts[i][1].isspace() and parts[i - 1][0] and parts[i + 1][0]:
                parts[i-1:i+2] = [[1, "".join(p[1] for p in parts[i-1:i+2])]]
    return result


def embed(root, relative):
    if not relative:
        return ""
    if Path(relative).is_absolute():
        raise ValueError("Images must use local relative PNG paths")
    image = (root / relative).resolve(strict=True)
    if not image.is_relative_to(root) or image.suffix.lower() != ".png" or not image.is_file():
        raise ValueError("Image must be a PNG below the input directory")
    content = image.read_bytes()
    if not content.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError(f"Invalid PNG at {relative!r}")
    return "data:image/png;base64," + base64.b64encode(content).decode("ascii")


def prepare(src):
    rows = json.loads(src.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty JSON list of changes")
    seen = set()
    assets = {}
    for i, row in enumerate(rows, 1):
        if (not isinstance(row, dict) or not FIELDS <= set(row) <= FIELDS | IMAGES
                or not all(isinstance(s, str) for s in row.values())):
            raise ValueError(f"Invalid change fields in row {i}")
        tag = row["tag"]
        if not tag.strip() or tag.strip() != tag or tag in seen:
            raise ValueError(f"Expected a unique, nonempty tag in row {i} ({tag!r})")
        if row["kind"] not in KINDS or not row["section"].strip():
            raise ValueError(f"Invalid kind or section for {tag!r}")
        if not any(row.get(side, "").strip() for side in ("before", "after", *IMAGES)):
            raise ValueError(f"Nothing to review for {tag!r}")
        seen.add(tag)
        for key in sorted(IMAGES):
            relative = row.get(key, "")
            row[key] = embed(src.resolve().parent, relative)
            if relative and row["kind"] in {"figure", "table"}:
                asset = (src.resolve().parent / relative).resolve()
                kind, previous = assets.setdefault(asset, (row["kind"], tag))
                if kind != row["kind"]:
                    print(f"Warning. {previous} and {tag} share {relative}. "
                          "Check that the figure and table use different previews.", file=sys.stderr)
        row["old"], row["new"] = highlights(preview(row["before"]), preview(row["after"]))
    return rows


def key_indices(rows, path):
    """Keep the original order and include figures and tables exactly once."""
    if path is None:
        return []
    selected = set()
    known = {row["tag"] for row in rows}
    for line, tag in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        tag = tag.strip()
        if not tag:
            continue
        if tag not in known:
            raise ValueError(f"Unknown key tag {tag!r} on line {line}")
        if tag in selected:
            raise ValueError(f"Repeated key tag {tag!r} on line {line}")
        selected.add(tag)
    return [i for i, row in enumerate(rows)
            if row["tag"] in selected or row["kind"] in {"figure", "table"}]


PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-@@JS@@'; style-src 'sha256-@@CSS@@'; img-src data:; connect-src 'none'; base-uri 'none'; form-action 'none'; object-src 'none'">
<meta name="referrer" content="no-referrer">
<title>Author review · Automated specification discovery</title>
<style>
:root{
 --paper:#fff;--bg:#f4f6f7;--ink:#172a38;--muted:#4b6170;--accent:#245d82;--line:#c8d3db;
 --soft:#eaf3f9;--warm:#855711;--mild:#fff1cf;--done:#146049;--donebg:#e7f6ef;
 --error:#a03028;--serif:Georgia,"Liberation Serif","Times New Roman",serif;
 color-scheme:light;accent-color:var(--accent);font:15px/1.5 system-ui,-apple-system,sans-serif;
 background:var(--bg);color:var(--ink);font-variant-numeric:tabular-nums
}
*{box-sizing:border-box}
[hidden]{display:none!important}
body{margin:0}
main{width:min(830px,100%);margin:0 auto;padding:32px 22px 48px}
h1,h2,p{margin:0}
h1,h2{font-family:var(--serif);font-weight:600;line-height:1.15;letter-spacing:-.02em}
h1{font-size:clamp(26px,4.4vw,36px);margin:10px 0 7px}
h2{font-size:clamp(23px,3vw,27px);overflow-wrap:anywhere}
a{color:var(--accent);text-decoration:underline;text-underline-offset:3px}
a:hover{color:var(--ink)}
button,input,select{font:inherit;color:inherit;border:1px solid var(--line);border-radius:6px;min-height:40px;
 background:var(--paper);min-width:0;padding:7px 12px}
button,select,summary,input[type=checkbox]{cursor:pointer}
button{font-weight:600;line-height:1.35}
button:hover:not(:disabled),input:hover,select:hover{border-color:var(--accent);background:var(--soft)}
button:disabled{opacity:.48;cursor:default}
button:focus-visible,summary:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible{
 outline:3px solid var(--accent);outline-offset:3px}
button.primary{color:white;background:var(--accent);border-color:var(--accent)}
button.primary:hover:not(:disabled){background:#153f5d;color:white}
.sr{position:absolute;width:1px;height:1px;padding:0;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.row{display:flex;align-items:center;gap:8px 16px;flex-wrap:wrap}
.between{justify-content:space-between}
.small,summary{font-size:.89rem}
.muted{color:var(--muted)}
.label{font-size:.76rem;line-height:1.3;font-weight:720;letter-spacing:.11em;text-transform:uppercase;
 color:var(--muted);overflow-wrap:anywhere}
.blue{color:var(--accent)}
#statusHeading{margin-top:24px}
#progress{appearance:none;display:block;width:100%;height:5px;margin:9px 0 16px;
 background:var(--line);border:0;border-radius:4px;overflow:hidden}
#progress::-webkit-progress-bar{background:var(--line)}
#progress::-webkit-progress-value{background:var(--accent)}
#progress::-moz-progress-bar{background:var(--accent)}
#scope{margin-bottom:11px;gap:7px 14px}
#views{display:flex;max-width:100%;border:1px solid var(--line);border-radius:7px;background:white}
#views button{border:0;border-radius:6px;min-height:36px;font-size:.9rem;white-space:nowrap}
#views button[aria-pressed=true]{background:var(--accent);color:white}
#views button:focus-visible{z-index:1}
#more{padding:5px 8px;min-height:34px}
#filters{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(155px,.75fr) minmax(0,1fr);gap:10px}
#filters>*{max-width:100%;width:100%;font-size:.94rem}
#filters select{text-overflow:ellipsis;padding-inline:9px}
#panel,#empty{margin:18px 0 0;background:var(--paper);border:1px solid var(--line);border-radius:10px}
#panel{scroll-margin:12px}
#empty{text-align:center;padding:32px 15px}
#empty p{margin:0 auto 15px}
#navigate{border-bottom:1px solid var(--line);padding:10px 18px;font-size:.93rem;flex-wrap:nowrap;gap:4px}
#position{font-size:.91rem;text-align:center}
.ghost{color:var(--accent);border-color:transparent;background:transparent;padding:5px 8px;min-height:34px}
button.ghost:hover:not(:disabled){border-color:transparent}
#paper{padding:21px 26px 15px}
#topicline{margin-bottom:7px}
#indicator,#label{font-weight:640;font-size:.86rem}
#indicator{color:var(--muted)}
#indicator[data-active="accept"]{color:var(--done)}
#indicator[data-active="reject"]{color:var(--warm)}
#sample{margin-top:22px}
.wording{margin:0 0 18px;border-left:3px solid var(--line);padding:0 0 0 16px;max-width:100%}
.wording.new{border-color:var(--accent)}
.phrase{white-space:pre-line;font:clamp(19px,2.4vw,22px)/1.44 var(--serif);overflow-wrap:anywhere;
 margin:5px 0 0;max-width:67ch}
mark{color:inherit;background:var(--mild);border-radius:2px}
.new mark{background:#dcebf6}
.diagram{margin-top:12px;display:block;padding:0;border:1px solid var(--line);line-height:0;
 background:white;max-width:100%;cursor:zoom-in}
.diagram img{display:block;width:auto;max-width:100%;max-height:270px;object-fit:contain;object-position:left}
.diagram.table img{max-height:540px}
#formatOnly{margin:0 0 12px}
#details{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:5px 15px}
#details details[open]{width:100%}
summary{font-weight:550;color:var(--accent);width:fit-content;padding:6px 0}
#code,pre,code{overflow-wrap:anywhere;white-space:pre-wrap;font:13px/1.56 ui-monospace,Menlo,Consolas,monospace}
#code{font-size:12px;color:var(--muted)}
pre,.adjacent{padding:10px 13px;background:var(--bg);margin:6px 0 11px;border-radius:4px}
.adjacent p{overflow-wrap:anywhere;margin:3px 0 8px}
#choices{padding:15px 26px;display:flex;gap:10px;justify-content:space-between;align-items:center;
 border-top:1px solid var(--line)}
#choices>div{display:flex;gap:8px;align-items:stretch}
#choices button{font-size:.95rem;min-height:43px;white-space:nowrap}
#choices button[aria-pressed=true]{background:var(--soft);border:1px solid var(--accent);color:var(--accent)}
#choices #accept[aria-pressed=true]{background:var(--donebg);border-color:var(--done);color:var(--done)}
#choices #reject[aria-pressed=true]{background:var(--mild);border-color:var(--warm);color:var(--warm)}
kbd{font:inherit;font-weight:400;font-size:.78rem;border:1px solid currentColor;border-radius:4px;opacity:.81;
 padding:1px 5px;margin-left:4px}
#choices label{cursor:pointer;display:flex;align-items:center;gap:7px;color:var(--muted);font-size:.89rem}
#advance{margin:0;min-height:0;width:16px;height:16px}
#feedback{min-height:39px;margin:2px 0 13px;gap:4px 8px;overflow-wrap:anywhere}
#notice{color:var(--muted);flex:1}
#notice.error,#storage.error{color:var(--error)}
#handoff{border-top:1px solid var(--line);padding-top:17px}
#handoff p{max-width:51ch;flex:1 1 270px;color:var(--muted)}
#handoff button{font-size:.93rem}
#handoff .row{gap:9px}
#storage{display:block;font-weight:560}
#help{margin-top:8px;color:var(--muted)}
#help p{max-width:78ch;margin-bottom:8px}
dialog{background:var(--paper);color:var(--ink);border:1px solid var(--line);border-radius:10px;
 padding:22px;width:min(470px,94vw);max-width:96vw;max-height:92vh}
dialog::backdrop{background:rgb(8 28 42/.58)}
dialog p{margin:13px 0}
dialog#enlarge{width:fit-content;max-width:96vw;padding:15px}
#bigPic{display:block;margin:10px auto 0;max-width:100%;max-height:calc(92vh - 95px);object-fit:contain}
@media (max-width:695px){
 main{padding:19px 14px 28px}
 #filters{grid-template-columns:minmax(0,1fr) minmax(136px,.65fr);gap:7px}
 #query{grid-column:span 2}
 #filters>*{font-size:16px}
 #paper,#choices{padding:16px}
 #choices{flex-wrap:wrap;gap:14px}
 #choices label{margin-left:auto}
 #choices>div{width:100%}
 #choices button{flex:1;padding:8px 5px}
 #navigate{padding:7px 9px}
 #feedback{margin-bottom:8px}
 #sample{margin-top:16px}
 #statusHeading{margin-top:16px;gap:4px}
 #handoff .row{width:100%}
 #handoff button{flex:1}
 .row{gap:6px 12px}
 #panel{margin-top:12px}
}
@media (max-width:460px){
 main{padding:14px 10px 26px}
 #views{width:100%}
 #views button{flex:1;font-size:.83rem;padding:8px 3px}
 #scope{margin-bottom:8px}
 #choices kbd,.narrow-hide{display:none}
 #choices,#paper{padding:14px}
 #choices button{font-size:.88rem;min-height:44px}
 #choices #undecided{flex-grow:1.26}
 h1{font-size:clamp(20px,6.35vw,27px);text-wrap:balance}
 #choices>div{gap:5px}
 #choices label{margin:0;font-size:.87rem}
 #navigate button{font-size:.85rem;padding:4px 2px}
 .wording{padding-left:10px}
 .label{font-size:.71rem}
 .small{font-size:.85rem}
 #position{font-size:.84rem}
 #progress{margin-bottom:10px}
}
@media (pointer:coarse){button,input,select{min-height:44px}#navigate button{min-height:42px}}
</style>
</head>
<body>
<main>
<header>
 <div class="row between">
   <span class="label blue">Author review</span>
   <nav class="row small" aria-label="Manuscript PDFs">
     <a href="clean.pdf" target="_blank" rel="noopener">Clean PDF</a>
     <a href="review.pdf" target="_blank" rel="noopener">Marked PDF</a>
   </nav>
 </div>
 <h1>Automated specification discovery</h1>
 <p class="muted small">AI wrote these suggestions. They await your review.</p>
</header>
<noscript><p>Open this file in a browser with JavaScript enabled to review the changes.</p></noscript>
<section aria-label="Review progress">
 <div class="row between" id="statusHeading">
  <strong id="summary"></strong>
  <span class="small muted" id="tally"></span>
 </div>
 <progress id="progress" value="0" max="1" aria-label="Changes reviewed"></progress>
</section>
<div id="scope" class="row between" hidden>
 <div id="views" role="group" aria-label="Which changes to show">
  <button id="keys" aria-pressed="false"></button>
  <button id="all" aria-pressed="false"></button>
 </div>
 <span class="muted small" id="keyProgress" aria-live="polite"></span>
</div>
<div id="filters" role="search" aria-label="Filter changes">
 <select id="section" aria-label="Section"><option value="">All sections</option></select>
 <select id="state" aria-label="Decision">
   <option value="">Any status</option>
   <option value="undecided">Undecided</option>
   <option value="accept">Accepted</option>
   <option value="reject">Rejected</option>
 </select>
 <input id="query" type="search" aria-label="Search text or tag" placeholder="Search text or tag" autocomplete="off" spellcheck="false">
</div>
<section id="empty" hidden>
 <p id="none"></p>
 <button id="reset">Show all changes</button>
</section>
<article id="panel" aria-labelledby="heading">
 <nav id="navigate" class="row between" aria-label="Browse changes">
  <button class="ghost" id="prev" aria-keyshortcuts="ArrowLeft">← Previous</button>
  <span id="position" aria-live="polite" aria-atomic="true"></span>
  <button class="ghost" id="next" aria-keyshortcuts="ArrowRight">Next →</button>
 </nav>
 <div id="paper">
  <div id="topicline" class="row between">
    <span id="kind" class="label blue"></span>
    <span id="indicator"></span>
  </div>
  <h2 id="heading"></h2>
  <div id="sample"></div>
  <p id="formatOnly" class="small muted" hidden>The wording looks the same. Open the source to compare formatting.</p>
  <div id="details">
    <details id="raw"><summary>Show TeX</summary><div id="sources"></div></details>
    <details id="near"><summary>Nearby edits</summary><div id="around"></div></details>
    <span id="code"></span>
  </div>
 </div>
 <div id="choices">
  <div role="group" aria-label="Decision for this change">
    <button id="reject" aria-keyshortcuts="R" aria-pressed="false">Reject <kbd aria-hidden="true">R</kbd></button>
    <button id="undecided" aria-keyshortcuts="U" aria-pressed="true">Undecided <kbd aria-hidden="true">U</kbd></button>
    <button id="accept" aria-keyshortcuts="A" class="primary" aria-pressed="false">Accept <kbd aria-hidden="true">A</kbd></button>
  </div>
  <label><input id="advance" type="checkbox" checked>Advance after each decision</label>
 </div>
</article>
<div class="row small" id="feedback">
 <span id="notice" role="status" aria-live="polite" aria-atomic="true"></span>
 <button id="undo" aria-keyshortcuts="Control+z" class="ghost" hidden>Undo</button>
 <button id="more" hidden></button>
</div>
<footer>
 <div class="row between" id="handoff">
   <p class="small"><span id="storage">Choices stay in this browser. Nothing is uploaded.</span>Return your exported JSON file to apply your choices to the paper.</p>
   <div class="row">
    <input type="file" id="file" hidden accept=".json,application/json" aria-label="Choose a JSON file">
    <button id="import">Import choices</button>
    <button id="export" class="primary">Export choices</button>
   </div>
 </div>
 <details class="small" id="help">
   <summary>Review instructions and keyboard shortcuts</summary>
   <p id="scopeHelp" hidden></p>
   <p>Gold highlights earlier wording and blue highlights proposed wording. Choose Accept to use the new version or Keep old to retain the earlier one. Undecided leaves the choice open.</p>
   <p>Press A to accept, R to reject or U to clear a choice. Use the left and right arrows to move and / to search. Ctrl+Z or ⌘+Z undoes your last decision.</p>
   <p>Export saves every explicit choice, including those hidden by filters. Import replaces the choices in this browser. The reader never edits Overleaf. Export before closing or moving this file.</p>
   <p>The preview simplifies TeX. Brackets show citation and reference keys. Open the PDF to see the layout or Show TeX to check the source. Nearby edits skip unchanged sentences.</p>
   <p>Edition <span id="edition"></span></p>
 </details>
</footer>
</main>
<dialog id="replace" aria-labelledby="replaceTitle">
 <h2 id="replaceTitle">Replace your choices?</h2>
 <p id="replaceText"></p>
 <div class="row between">
  <button id="cancel" autofocus>Cancel</button><button id="load" class="primary">Replace choices</button>
 </div>
</dialog>
<dialog id="enlarge" aria-labelledby="zoomTitle">
 <div class="row between"><strong id="zoomTitle"></strong><button id="close" autofocus>Close</button></div>
 <img id="bigPic" alt="">
</dialog>
<script type="application/json" id="changes">@@ROWS@@</script>
<script>


"use strict";
(() => {
  const ui = id => document.getElementById(id);
  const edition = "@@EDITION@@";
  const storageKey = "asd-review-v1-" + edition;
  const rows = JSON.parse(ui("changes").textContent);
  const tags = new Set(rows.map(r => r.tag));
  const keyRows = new Set(@@KEYS@@);
  const hasSelection = keyRows.size > 0 && keyRows.size < rows.length;
  const keySections = new Set(Array.from(keyRows, i => rows[i].section));
  let keyOnly = hasSelection;
  const inView = i => !keyOnly || keyRows.has(i);
  const kinds = {sentence:"Sentence",caption:"Caption",figure:"Figure",table:"Table",heading:"Heading",note:"Note"};
  const labels = {accept:"Accepted",reject:"Rejected",undecided:"Undecided"};
  const text = parts => parts.map(p => p[1]).join("");
  const short = str => str.length > 200 ? str.slice(0,197) + "…" : str;
  const search = rows.map(r => [r.tag, r.section, r.file, r.kind, r.before, r.after,
                                 text(r.old), text(r.new)].join(" ").toLowerCase());
  const elem = (name, value, cls) => {
    const node = document.createElement(name);
    if (value !== undefined) node.textContent = value;
    if (cls) node.className = cls;
    return node;
  };
  let decisions = new Map(), current = 0, visible = [], pendingImport = null;
  let cacheOK = true;
  const history = [];
  const decision = i => decisions.get(rows[i].tag) || "undecided";
  const choices = () => Object.fromEntries(rows.filter(r => decisions.has(r.tag))
                                              .map(r => [r.tag, decisions.get(r.tag)]));
  const countText = n => n + (n === 1 ? " decision" : " decisions");
  ui("edition").textContent = edition.slice(0, 12);
  if (hasSelection) {
    ui("scope").hidden = false;
    ui("keys").textContent = "Key changes (" + keyRows.size + ")";
    ui("all").textContent = "All changes (" + rows.length + ")";
    ui("keys").title = "Show selected edits and every figure and table";
    ui("scopeHelp").hidden = false;
    ui("scopeHelp").textContent = "Key changes include selected edits and every figure and table. " +
      "Switch to All changes to review the rest. Switching views keeps your choices and filters.";
  }
  for (const section of new Set(rows.map(r => r.section))) {
    ui("section").add(new Option(section, section));
  }
  function notice(msg="", warning=false) {
    ui("notice").textContent = msg;
    ui("notice").classList.toggle("error", warning);
    ui("undo").hidden = !history.length;
  }
  function validate(obj) {
    if (!obj || typeof obj !== "object" || Array.isArray(obj))
      throw Error("Use a JSON object with one choice per tag.");
    const entries = Object.entries(obj);
    for (const [tag, value] of entries) {
      if (!tags.has(tag)) throw Error("Unknown tag “" + short(tag) + "”. Check the edition.");
      if (value !== "accept" && value !== "reject")
        throw Error("Use “accept” or “reject” for “" + short(tag) + "”.");
    }
    return new Map(entries);
  }
  function storageIssue() {
    cacheOK = false;
    ui("storage").classList.add("error");
    ui("storage").textContent = "This browser cannot save your choices. Export before closing. Nothing is uploaded.";
  }
  try {
    const saved = localStorage.getItem(storageKey);
    if (saved !== null) {
      const state = JSON.parse(saved);
      decisions = validate(state.choices);
      current = Math.max(0, rows.findIndex(r => r.tag === state.current));
      keyOnly = hasSelection && state.keyOnly !== false && keyRows.has(current);
      ui("advance").checked = state.advance !== false;
    }
  } catch (_) {
    storageIssue();
  }
  function save() {
    if (!cacheOK) return;
    try {
      localStorage.setItem(storageKey, JSON.stringify({
        choices:choices(), current:rows[current].tag, keyOnly, advance:ui("advance").checked
      }));
    } catch (_) {
      storageIssue();
    }
  }
  function image(side, label, src) {
    const btn = elem("button", undefined, "diagram " + rows[current].kind);
    btn.setAttribute("aria-label", "Enlarge " + label.toLowerCase());
    const img = elem("img");
    img.alt = "Preview of the " + side.toLowerCase() + " " + rows[current].kind;
    img.src = src;
    btn.append(img);
    btn.onclick = () => {
      ui("zoomTitle").textContent = label;
      ui("bigPic").src = src;
      ui("bigPic").alt = img.alt;
      ui("enlarge").showModal();
    };
    return btn;
  }
  function wording(side, title, parts, img) {
    const box = elem("div", undefined, "wording " + side);
    const heading = elem("div", title, "label" + (side === "new" ? " blue" : ""));
    box.append(heading);
    if (text(parts)) {
      const p = elem("p", undefined, "phrase");
      for (const [changed, content] of parts) {
        p.append(changed ? elem("mark", content) : document.createTextNode(content));
      }
      box.append(p);
    }
    if (img) box.append(image(side === "old" ? "Earlier" : "Proposed", title, img));
    ui("sample").append(box);
  }
  function showRow() {
    const row = rows[current], chosen = decision(current);
    const hasOld = Boolean(row.before || row.beforeImage);
    const hasNew = Boolean(row.after || row.afterImage);
    const type = !hasOld ? "Addition" : !hasNew ? "Deletion" : "Edit";
    ui("heading").textContent = row.section;
    ui("kind").textContent = kinds[row.kind] + " · " + type;
    ui("indicator").textContent = labels[chosen];
    ui("indicator").dataset.active = chosen;
    ui("code").textContent = row.file + " · " + row.tag;
    ui("sample").replaceChildren();
    if (hasOld) wording("old", hasNew ? "Earlier version" : "Proposed removal", row.old, row.beforeImage);
    if (hasNew) wording("new", hasOld ? "Proposed version" : "Proposed addition", row.new, row.afterImage);
    ui("formatOnly").hidden = !(hasNew && hasOld && text(row.old) === text(row.new) &&
                                !row.beforeImage && !row.afterImage);
    for (const key of ["reject","undecided","accept"])
      ui(key).setAttribute("aria-pressed", String(chosen === key));
    ui("reject").firstChild.nodeValue = hasOld ? "Keep old " : "Decline ";
    ui("accept").firstChild.nodeValue = hasNew ? "Accept " : "Remove ";
    ui("raw").open = false;
    const desc = ["table","figure"].includes(row.kind);
    ui("raw").querySelector("summary").textContent = desc ? "Descriptions" : "Show TeX";
    ui("sources").replaceChildren();
    for (const [label, raw] of [["Earlier version",row.before], ["Proposed version",row.after]]) {
      if (raw) ui("sources").append(elem("div",label,"label"),elem("pre",raw));
    }
    ui("raw").hidden = desc && ui("formatOnly").hidden;
    ui("near").open = false;
    ui("around").replaceChildren();
    for (const [i, title] of [[current-1, "Previous edit"], [current+1,"Next edit"]]) {
      if (rows[i] && rows[i].section === row.section) {
        const r = rows[i], box = elem("div",undefined,"adjacent");
        const description = text(r.new) || ("Proposed removal of “" + text(r.old) + "”");
        box.append(elem("div",title,"label"), elem("p",short(description)));
        ui("around").append(box);
      }
    }
    ui("near").hidden = !ui("around").childElementCount;
  }
  function showScope() {
    if (!hasSelection) return;
    const done = Array.from(keyRows).filter(i => decisions.has(rows[i].tag)).length;
    const remaining = rows.length - decisions.size;
    ui("keys").setAttribute("aria-pressed", String(keyOnly));
    ui("all").setAttribute("aria-pressed", String(!keyOnly));
    ui("keyProgress").textContent = done + " of " + keyRows.size +
      (keyRows.size === 1 ? " key change reviewed" : " key changes reviewed");
    ui("more").hidden = !(keyOnly && done === keyRows.size && remaining);
    ui("more").textContent = "Review " + remaining + (remaining === 1 ? " remaining edit" : " remaining edits");
    for (const opt of ui("section").options) {
      opt.disabled = Boolean(keyOnly && opt.value && !opt.selected && !keySections.has(opt.value));
    }
  }
  function refresh(target=current, move=false) {
    const section = ui("section").value, filter = ui("state").value;
    const needle = ui("query").value.toLowerCase().trim();
    visible = [];
    rows.forEach((row,i) => {
      if (inView(i) && (!section || row.section === section) && (!filter || filter === decision(i))
          && (!needle || search[i].includes(needle))) visible.push(i);
    });
    let accepted = 0;
    for (const value of decisions.values()) accepted += Number(value === "accept");
    const count = decisions.size;
    ui("summary").textContent = count + " of " + rows.length + " reviewed";
    ui("tally").textContent = accepted + " accepted · " + (count-accepted) +
                              " rejected · " + (rows.length-count) + " undecided";
    ui("progress").max = rows.length;
    ui("progress").value = count;
    showScope();
    ui("panel").hidden = visible.length === 0;
    ui("empty").hidden = visible.length !== 0;
    if (!visible.length) {
      ui("none").textContent = filter === "undecided" && !needle ? "No undecided changes here."
                                                                    : "No changes match these filters.";
      return;
    }
    current = visible.find(i => i >= target) ?? visible[visible.length - 1];
    const pos = visible.indexOf(current);
    ui("prev").disabled = pos === 0;
    ui("next").disabled = pos === visible.length - 1;
    ui("position").textContent = (pos+1) + " of " + visible.length +
      (needle || section || filter ? (visible.length === 1 ? " match" : " matches") :
       keyOnly ? (keyRows.size === 1 ? " key change" : " key changes") : "");
    showRow();
    if (move && ui("panel").getBoundingClientRect().top < -6) ui("panel").scrollIntoView();
  }
  function remember() {
    history.push({choices:new Map(decisions), current, keyOnly});
    if (history.length > 120) history.shift();
  }
  function move(amount) {
    const target = visible[visible.indexOf(current) + amount];
    if (target === undefined) return;
    refresh(target, true);
    notice();
    save();
  }
  function choose(action) {
    if (!visible.length) return;
    const tag = rows[current].tag;
    if (decision(current) !== action) {
      remember();
      if (action === "undecided") decisions.delete(tag);
      else decisions.set(tag, action);
    }
    const next = ui("advance").checked && action !== "undecided" ?
                 visible[visible.indexOf(current)+1] : undefined;
    refresh(next ?? current, true);
    notice(labels[action] + " · " + tag +
        (decisions.size === rows.length ? " · All changes reviewed. Export your choices." : ""));
    save();
  }
  function clearFilters() {
    for (const id of ["query","state","section"]) ui(id).value = "";
  }
  function selectView(keys, clear=false, remaining=false) {
    keyOnly = keys && hasSelection;
    if (clear) clearFilters();
    if (remaining) ui("state").value = "undecided";
    const pending = rows.findIndex((r,i) => inView(i) && !decisions.has(r.tag));
    const selected = ui("query").value || ui("section").value || ui("state").value;
    refresh(selected || clear ? 0 : Math.max(0, pending), remaining);
    if (keyOnly && !visible.length && !keyRows.has(current))
      current = keyRows.values().next().value;
    notice();
    save();
  }
  function undo() {
    const prior = history.pop();
    if (!prior) return;
    decisions = prior.choices;
    keyOnly = prior.keyOnly;
    refresh(prior.current, true);
    if (!visible.includes(prior.current)) {
      clearFilters();
      refresh(prior.current, true);
    }
    notice("Last decision undone.");
    save();
  }
  function download() {
    const file = new Blob([JSON.stringify(choices(), null, 2) + "\n"], {type:"application/json"});
    const link = document.createElement("a");
    link.href = URL.createObjectURL(file);
    link.download = "review-choices-" + edition.slice(0,12) + ".json";
    document.body.append(link);
    link.click();
    link.remove();
    window.setTimeout(() => URL.revokeObjectURL(link.href), 5000);
    notice("Exported " + countText(decisions.size) + ". Undecided changes stay open.");
  }
  function applyImport(incoming) {
    remember();
    decisions = incoming;
    clearFilters();
    refresh(Math.max(0, rows.findIndex((r,i) => inView(i) && !decisions.has(r.tag))), true);
    notice("Imported " + countText(decisions.size) + ".");
    save();
  }
  async function importChoices() {
    const file = ui("file").files[0];
    ui("file").value = "";
    if (!file) return;
    notice("Checking file…");
    try {
      if (file.size > Math.max(1024 * 1024, 8 * Array.from(tags).join("").length + rows.length * 32))
        throw Error("This file is too large for these review choices.");
      const raw = await file.text();
      const obj = JSON.parse(raw);
      const incoming = validate(obj);
      // The schema is a flat object of strings. Match JSON keys, including escaped ones,
      // to detect duplicates that JSON.parse silently merges.
      const keys = Array.from(raw.matchAll(/"(?:\\.|[^"\\])*"(\s*:)?/g)).filter(item => item[1]);
      if (keys.length !== incoming.size) throw Error("The file contains duplicate tags.");
      if (!decisions.size) {
        applyImport(incoming);
      } else {
        pendingImport = incoming;
        ui("replaceText").textContent = "The file has " + countText(incoming.size) +
          ". It will replace " + countText(decisions.size) +
          " in this browser. Changes absent from the file will become undecided.";
        ui("replace").showModal();
      }
    } catch (e) {
      notice("Import cancelled. " + (e instanceof SyntaxError ? "Choose a valid JSON file." : e.message), true);
    }
  }
  ui("import").onclick = () => ui("file").click();
  ui("file").onchange = importChoices;
  ui("export").onclick = download;
  ui("load").onclick = () => {
    ui("replace").close();
    if (pendingImport) applyImport(pendingImport);
    pendingImport = null;
  };
  ui("cancel").onclick = () => ui("replace").close();
  ui("replace").onclose = () => {pendingImport = null;};
  ui("close").onclick = () => ui("enlarge").close();
  ui("advance").onchange = save;
  ui("prev").onclick = () => move(-1);
  ui("next").onclick = () => move(1);
  for (const action of ["accept","reject","undecided"]) ui(action).onclick = () => choose(action);
  ui("undo").onclick = undo;
  for (const id of ["section","state","query"]) ui(id).oninput = () => {refresh(0);notice();};
  ui("keys").onclick = () => selectView(true);
  ui("all").onclick = () => selectView(false);
  ui("reset").onclick = () => selectView(false, true);
  ui("more").onclick = () => selectView(false, true, true);
  document.addEventListener("keydown", event => {
    if (event.defaultPrevented || event.isComposing || event.altKey || event.repeat ||
        ui("replace").open || ui("enlarge").open ||
        event.target.closest("input,select,textarea,[contenteditable=true]")) return;
    const code = event.key.toLowerCase();
    if (event.metaKey || event.ctrlKey) {
      if (code === "z" && !event.shiftKey && history.length) {event.preventDefault();undo();}
      return;
    }
    const shortcuts = {a:() => choose("accept"), r:() => choose("reject"),
      u:() => choose("undecided"), arrowleft:() => move(-1), arrowright:() => move(1),
      "/":() => {ui("query").focus();ui("query").select();}};
    if (Object.hasOwn(shortcuts,code)) {event.preventDefault();shortcuts[code]();}
  });
  ui("query").onkeydown = event => {
    if (event.key === "Enter") {event.preventDefault();ui("query").blur();}
  };
  refresh();
})();
</script>
</body>
</html>
"""


def build(src, target, key_tags=None):
    edits = prepare(src)
    keys = key_indices(edits, key_tags)
    rows = json.dumps(edits, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    edition = hashlib.sha256(rows.encode("utf-8")).hexdigest()
    page = PAGE.replace("@@EDITION@@", edition).replace("@@KEYS@@", json.dumps(keys))
    for marker, tag in (("@@JS@@", "script"), ("@@CSS@@", "style")):
        code = page.split(f"<{tag}>", 1)[1].split(f"</{tag}>", 1)[0]
        digest = base64.b64encode(hashlib.sha256(code.encode("utf-8")).digest()).decode("ascii")
        page = page.replace(marker, digest)
    # Keep input inside the data block. The browser only creates DOM text nodes
    # and marks from manuscript strings. It never interprets them as HTML.
    safe = rows.replace("&", r"\u0026").replace("<", r"\u003c").replace(">", r"\u003e")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(page.replace("@@ROWS@@", safe).encode("utf-8"))
    focus = f" · {len(keys)} key changes" if keys and len(keys) < len(edits) else ""
    print(f"Author review {edition[:12]} · {len(edits)} changes{focus} · {target}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("changes_json", type=Path)
    parser.add_argument("output_html", type=Path)
    parser.add_argument("--key-tags", type=Path,
                        help="One tag per line. This view also includes all figures and tables.")
    args = parser.parse_args()
    if args.output_html.resolve() in {p.resolve() for p in (args.changes_json, args.key_tags) if p}:
        parser.error("Use a separate output file")
    build(args.changes_json, args.output_html, args.key_tags)

