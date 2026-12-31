#!/usr/bin/env python3
"""Offline verification of a built author reader against an input edition.
Requires Playwright with Chromium. The generator itself uses only stdlib.
Usage: python3 -IB check_reader.py CHANGES_JSON OUTPUT_HTML [--images]
"""
from playwright.sync_api import sync_playwright
from pathlib import Path
import argparse
import collections
import hashlib
import json


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("changes_json", type=Path)
parser.add_argument("reader", type=Path)
parser.add_argument("--images", action="store_true")
args = parser.parse_args()
source = args.changes_json.resolve()
html = args.reader.resolve()
rows = json.loads(source.read_text(encoding="utf-8-sig"))
size = len(rows)
widths = [320, 390, 736, 1160]
report = dict(changes_sha256=digest(source), reader_sha256=digest(html),
              edits=size, sections=len({r["section"] for r in rows}),
              kinds=dict(collections.Counter(r["kind"] for r in rows)),
              layouts=widths)
errors, requests = [], []


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    report["chromium"] = browser.version
    context = browser.new_context(offline=True, viewport=dict(width=1160, height=920),
                                  accept_downloads=True)
    page = context.new_page()
    page.set_default_timeout(12000)
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    page.on("request", lambda r: requests.append(r.url[:100]) if r.url.startswith("http") else None)
    page.on("dialog", lambda d: (errors.append(d.message), d.dismiss()))

    def export():
        with page.expect_download() as e:
            page.locator("#export").click()
        return json.loads(Path(e.value.path()).read_bytes())

    def upload(choices):
        page.locator("#file").set_input_files({
            "name": "choices.json", "mimeType": "application/json",
            "buffer": json.dumps(choices, ensure_ascii=False).encode("utf-8")
        })

    def snap(name):
        page.screenshot(path="actual-" + name + ".png", full_page=True)

    page.goto(html.as_uri())
    assert page.locator("#summary").inner_text() == f"0 of {size} reviewed"
    assert page.locator("a").evaluate_all(
        "aa => aa.map(a=>a.getAttribute('href'))") == ["clean.pdf", "review.pdf"]
    report["edition"] = page.locator("#edition").text_content()

    # Check verbatim data all the way to DOM, including literal punctuation, slashes, etc.
    fields = ['tag', 'section', 'kind', 'file', 'before', 'after']
    actual = page.evaluate("""fields => JSON.parse(document.getElementById('changes').textContent)
                            .map(r=>fields.map(k=>r[k]))""", fields)
    assert actual == [[r[k] for k in fields] for r in rows]
    # Check each rendered item, including all embedded PNGs.
    program = r"""async () => {
      const ui = id => document.getElementById(id);
      const rows = JSON.parse(ui('changes').textContent);
      const errors = [], images = [];
      const start = () => {ui('reset').click();};
      const check = (v, why, i) => {if (!v) errors.push([rows[i].tag, why])};
      const fits = () => document.documentElement.scrollWidth <= window.innerWidth;
      const strip = parts => parts.map(p=>p[1]).join('');
      start();
      for (let i=0; i<rows.length; ++i) {
        const r = rows[i];
        check(ui('code').textContent === r.file + " · " + r.tag, 'tag', i);
        check(ui('heading').textContent === r.section, 'section', i);
        check(ui('position').textContent === (i+1) + ' of ' + rows.length, 'position', i);
        check(ui('prev').disabled === (i===0), 'prev', i);
        check(ui('next').disabled === (i===rows.length-1), 'next', i);
        const shown = [...document.querySelectorAll('#sample .phrase')].map(e=>e.textContent);
        const expected = [strip(r.old),strip(r.new)].filter(Boolean);
        check(JSON.stringify(shown) === JSON.stringify(expected),'reading text',i);
        const source = [...document.querySelectorAll('#sources pre')].map(e=>e.textContent);
        check(JSON.stringify(source)===JSON.stringify([r.before,r.after].filter(Boolean)), 'source', i);
        const imgs = [...document.querySelectorAll('#sample img')];
        check(imgs.length === [r.beforeImage,r.afterImage].filter(Boolean).length, 'image count', i);
        for (const img of imgs) {
          await img.decode();
          check(img.naturalWidth>0 && img.naturalHeight>0,'PNG',i);
          images.push([r.tag, img.naturalWidth, img.naturalHeight]);
          img.parentNode.click();
          await ui('bigPic').decode();
          check(ui('enlarge').open && fits(), 'enlarged PNG',i);
          ui('close').click();
        }
        check(fits(), 'width', i);
        for (const e of document.querySelectorAll('#choices button')) {
            check(e.scrollWidth<=e.clientWidth+1, 'button '+e.id, i);
        }
        ui('raw').open = ui('near').open = true;
        check(fits(), 'extra width', i);
        if (i<rows.length-1) ui('next').click();
      }
      start();
      for (const s of new Set(rows.map(r=>r.section))) {
        ui('section').value = s;
        ui('section').dispatchEvent(new Event('input'));
        check(ui('heading').textContent === s, 'section filter', rows.findIndex(r=>r.section===s));
      }
      start();
      return {images, errors};
    }"""
    for width in widths:
        page.set_viewport_size(dict(width=width, height=920))
        result = page.evaluate(program)
        assert not result['errors'], (width, result['errors'][:3])
        report["embedded_images"] = len(result["images"])
        assert len(result["images"]) == sum(bool(r.get(k, "")) for r in rows
                                           for k in ['beforeImage', 'afterImage'])
        if args.images and width in (320, 1160):
            snap("first-" + str(width))

    if args.images:
        indices = {}
        for i, row in enumerate(rows):
            indices.setdefault(row["kind"], i)
            if r"\[" in row["after"] or r"\[" in row["before"]:
                indices.setdefault("math", i)
        indices['longest'] = max(range(size), key=lambda i: sum(len(rows[i][k]) for k in ("before", "after")))
        for key, index in indices.items():
            page.evaluate("""i => {
              document.getElementById('reset').click();
              for(let j=0; j<i; j++)document.getElementById('next').click();
            }""", index)
            snap(key)

    # Cycle through accept, reject, skip. Verify that only explicit decisions are returned.
    expected = {r["tag"]: ["accept", "reject"][i % 3] for i, r in enumerate(rows) if i % 3 < 2}
    page.evaluate("""() => {
      const ui = id => document.getElementById(id);
      ui('reset').click();
      const n = ui('progress').max;
      for(let j=0; j<n; j++)ui(['accept','reject','next'][j%3]).click();
    }""")
    assert page.locator('#summary').inner_text() == f"{len(expected)} of {size} reviewed"
    assert export() == expected
    page.reload()
    assert export() == expected
    upload({"unknown-tag-000000000": "accept"})
    page.wait_for_function("document.getElementById('notice').textContent.includes('Unknown tag')")
    assert export() == expected
    upload({r['tag']: 'accept' for r in rows})
    page.locator('#load').click()
    assert page.locator('#summary').inner_text() == f"{size} of {size} reviewed"
    assert export() == {r["tag"]: "accept" for r in rows}
    page.locator('#undo').click()
    assert export() == expected
    assert errors == [], errors
    assert requests == [], requests
    report.update(roundtrip_choices=len(expected), omitted=size-len(expected), restored=True,
                  invalid_import_refused=True, requests=requests, browser_errors=errors)
    context.close()
    browser.close()

print(json.dumps(report, indent=2))
