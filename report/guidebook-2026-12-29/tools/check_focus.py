#!/usr/bin/env python3
"""Exercise the key-change filter for a full manuscript in offline Chromium.
Use with three paths. The original source JSON, the built reader and its key-tags file.
"""
from pathlib import Path
import json
import sys
from playwright.sync_api import sync_playwright

source, html, tags = map(Path, sys.argv[1:])
rows = json.loads(source.read_text(encoding="utf-8-sig"))
chosen = set(line.strip() for line in tags.read_text(encoding="utf-8-sig").splitlines())
focus = [r for r in rows if r["tag"] in chosen or r["kind"] in {"figure", "table"}]
keytags = {r["tag"] for r in focus}
assert 3 <= len(focus) < len(rows)
ordinary = [r for r in rows if r["tag"] not in keytags]
n = len(rows)
m = len(focus)
report = dict(rows=n, keys=m, kinds=list(set(r["kind"] for r in focus)))
errors, requests = [], []
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    context = browser.new_context(offline=True, viewport=dict(width=1160, height=920),
                                  accept_downloads=True)
    p = context.new_page()
    p.set_default_timeout(12000)
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    p.on("request", lambda r: requests.append(r.url[:100]) if r.url.startswith("http") else None)
    p.on("dialog", lambda d: (errors.append(d.message), d.dismiss()))

    def select(id): return p.locator("#"+id)
    def click(id): select(id).click()
    def txt(id): return select(id).inner_text()
    def active(id): return select(id).get_attribute("aria-pressed") == "true"
    def export():
        with p.expect_download() as e: click("export")
        return json.loads(Path(e.value.path()).read_bytes())
    def ingest(obj):
        select("file").set_input_files({
            "name": "choices.json", "mimeType": "application/json",
            "buffer": json.dumps(obj).encode()})
        select("load").click()
    def checkrow(r):
        assert txt("code") == r["file"] + " · " + r["tag"], (txt("code"), r["tag"])
    def snap(name): p.screenshot(path="focus-"+name+".png",full_page=True)

    p.goto(html.resolve().as_uri())
    assert txt("summary")==f"0 of {n} reviewed"
    assert txt("keyProgress")==f"0 of {m} key changes reviewed"
    assert txt("keys")==f"Key changes ({m})" and txt("all")==f"All changes ({n})"
    assert active("keys") and not active("all")
    checkrow(focus[0])
    for width in (320,390,736,1160):
        p.set_viewport_size(dict(width=width,height=920))
        click("keys")
        p.evaluate("window.scrollTo(0,0)")
        snap(str(width))
        result=p.evaluate(r"""() => {
          const ui = id => document.getElementById(id);
          const issues=[], tags=[];
          while (true) {
            tags.push(ui('code').textContent.split(' · ').at(-1));
            if (document.documentElement.scrollWidth > window.innerWidth) issues.push('page');
            for(const b of document.querySelectorAll('#views button, #choices button')) {
              if (b.scrollWidth>b.clientWidth+1) issues.push(b.id);
            }
            if (ui('next').disabled) break;
            ui('next').click();
          }
          return {issues,tags};
        }""")
        assert not result["issues"], (width,result["issues"][:4])
        assert result["tags"] == [r["tag"] for r in focus]
        checkrow(focus[-1])
    click("keys")
    p.keyboard.press("a")
    checkrow(focus[1])
    p.keyboard.press("r")
    checkrow(focus[2])
    p.keyboard.press("ArrowLeft")
    checkrow(focus[1])
    p.keyboard.press("u")
    assert txt("indicator")=="Undecided"
    p.keyboard.press("Control+z")
    assert txt("indicator")=="Rejected"
    assert txt("summary") == f"2 of {n} reviewed"
    assert txt("keyProgress")==f"2 of {m} key changes reviewed"
    assert export()=={focus[0]["tag"]:"accept",focus[1]["tag"]:"reject"}
    p.reload()
    assert active("keys")
    checkrow(focus[1])
    click("all")
    assert active("all")
    p.reload()
    assert active("all")
    select("state").select_option("accept")
    select("section").select_option(focus[0]["section"])
    select("query").fill(focus[0]["tag"])
    click("keys")
    assert select("state").input_value()=="accept"
    assert select("section").input_value()==focus[0]["section"]
    assert select("query").input_value()==focus[0]["tag"]
    checkrow(focus[0])
    select("query").fill("never-matches-000")
    assert select("empty").is_visible()
    click("reset")
    assert active("all")
    assert not select("query").input_value() and not select("state").input_value()
    # Add a decision outside the key subset. It must remain explicit when changing views.
    select("query").fill(ordinary[0]["tag"])
    checkrow(ordinary[0])
    click("accept")
    select("query").fill("")
    click("keys")
    checkrow(focus[2])
    expected={ordinary[0]["tag"]:"accept",focus[0]["tag"]:"accept",focus[1]["tag"]:"reject"}
    assert export()==expected
    for i,r in enumerate(focus[2:]):
        checkrow(r)
        p.keyboard.press("r" if i%2 else "a")
        expected[r["tag"]]="reject" if i%2 else "accept"
    assert select("more").is_visible()
    assert txt("keyProgress")==f"{m} of {m} key changes reviewed"
    assert txt("summary")==f"{m+1} of {n} reviewed"
    snap("complete")
    assert export()==expected
    click("more")
    assert active("all") and select("state").input_value()=="undecided"
    checkrow(ordinary[1])
    assert export()==expected
    click("undo")
    assert active("keys") and txt("indicator")=="Undecided"
    checkrow(focus[-1])
    assert not select("more").is_visible()
    # Import supports partial decisions made outside key changes.
    ingest({ordinary[0]["tag"]:"reject"})
    assert active("keys")
    assert txt("summary")==f"1 of {n} reviewed" and txt("keyProgress")==f"0 of {m} key changes reviewed"
    checkrow(focus[0])
    assert export()=={ordinary[0]["tag"]:"reject"}
    assert not errors,errors
    assert not requests,requests
    report.update(complete_export=len(expected),widths=[320,390,736,1160],
                  unchanged_undecided=n-len(expected),requests=requests,errors=errors)
    print(json.dumps(report))
    context.close()
    browser.close()
