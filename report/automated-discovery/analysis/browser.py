"""Optional browser test of the offline notebook. Requires local Playwright + Chromium."""
import json
from pathlib import Path
import sys
import hashlib
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
file=root/"explore.html"
def main():
    directory=Path(sys.argv[1]) if len(sys.argv)>1 else None
    if directory: directory.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw:
        browser=pw.chromium.launch()
        page=browser.new_page(viewport={"width":1160,"height":1200},offline=True)
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.on("console",lambda msg:errors.append(msg.text) if msg.type=="error" else None)
        page.goto(file.as_uri())
        assert not errors,errors
        assert page.locator("#steps button").count()==7
        assert "private records differ" in page.locator("#observation").inner_text()
        page.get_by_role("button",name="Next call →").click()
        assert "step 6" in page.locator("#observation").inner_text()
        page.locator("#prev").click()
        page.locator("#queue summary").click()
        page.locator("button[data-call='Q']").click()
        assert "step 6" in page.locator("#observation").inner_text()
        page.get_by_role("button",name="Reset").click()
        assert page.locator("#steps button").count()==1
        page.locator("#queue summary").click()
        page.locator("#iface").select_option("0")
        page.locator("#iface").select_option("1")
        for width in (320,390,736,1160):
            page.set_viewport_size({"width":width,"height":1200})
            for name in ("queue","users","monitor","reversal"):
                page.locator("nav button[data-go='"+name+"']").click()
                if name=="users":
                    page.locator("#ownerUndo").click()
                    assert "Both policies agree" in page.locator("#pairVerdict").inner_text()
                    page.locator("#otherUndo").click()
                    assert "Refused" in page.locator("#undoReplies").inner_text()
                    assert "Only the shared queue accepts Alice" in page.locator("#pairVerdict").inner_text()
                delta=page.evaluate("document.documentElement.scrollWidth-innerWidth")
                assert delta<=1,(width,name,delta)
                if width in (390,1160) and directory:
                    page.screenshot(path=str(directory/f"{name}-{width}.png"),full_page=True)
                if name=="monitor":
                    for k in range(3):page.locator("#versions button").nth(k).click()
                    for d in page.locator("#monitor summary").all():d.click()
                    assert page.evaluate("document.documentElement.scrollWidth-innerWidth")<=1
                    for d in page.locator("#monitor summary").all():d.click()
                    page.locator("#versions button").nth(1).click()
                if name=="reversal":
                    assert "ever(C)" in page.locator("#changebody").inner_text()
        result=page.evaluate("""() => {
            let tests=0, versions=0, reviewed=0, stronger=0, full=0, residual=0, paired=0;
            go('queue');
            for(let i=0;i<8;i++){
                get('iface').value=i; chooseInterface();
                for (const [k,v] of Object.entries(data.queue.records[i])){
                    if(k==='search')continue;
                    for(const r of v){
                        const left=simulation(i,r.word,false), right=simulation(i,r.word,true);
                        const differs=left.some((entry,j)=>entry.r!==right[j].r||entry.q.join('')!==right[j].q.join(''));
                        if(differs!==r.hits.includes('clear'))throw Error('queue');
                        tests++;
                    }
                }
                for(const opt of get('test').options){get('test').value=opt.value;chooseTest();}
            }
            go('users');
            for(const plan of get('plan').options){
                get('plan').value=plan.value;
                for(const script of get('scriptNo').options){
                    get('scriptNo').value=script.value;
                    drawUsers(false);
                    if(get('undoReplies').innerText.includes('Refused'))throw Error('control');
                    drawUsers(true);
                    if(!get('undoReplies').innerText.includes('Refused')||get('users').innerHTML.includes('undefined'))throw Error('caller');
                    if(document.documentElement.scrollWidth>innerWidth+1)throw Error('overflow');
                    paired++;
                }
            }
            go('monitor');
            for(const [key,v] of Object.entries(data.records)){
               const [s,m,f]=key.split('.');
               get('suite').value=s;get('model').value=m;get('fold').value=f;
               for(let j=0;j<3;j++){
                    version=j;selectedMonitor();
                    if(!get('revision').innerText.includes(v.versions[j].chosen))throw Error(key);
                    if(get('outputs').querySelectorAll('tbody tr').length!==Object.keys(v.versions[j].active).length)throw Error('protections');
                    versions++;
               }
            }
            go('reversal');
            for(const k of groups){
                groupBox.value=k;fillChanges();
                for(const o of changeBox.options){
                    changeBox.value=o.value;drawChange();
                    if(get('changebody').innerHTML.includes('undefined'))throw Error('unknown');
                    if(data.changes[o.value].witness) stronger++;
                    const entry=data.changes[o.value];
                    if(entry.fullRule){
                        full++;
                        if(!get('changebody').innerText.includes(entry.fullReceipt))throw Error('Missing receipt');
                    }else if(entry.opposite){
                        residual++;
                        if(!get('changebody').innerText.includes('72.9%'))throw Error('Missing upper bound');
                    }
                    reviewed++;
                }
            }
            return {tests,versions,reviewed,stronger,full,residual,paired};
        }""")
        assert result==dict(tests=96,versions=180,reviewed=218,stronger=105,full=178,residual=1,paired=72),result
        page.locator("#openmonitor").click()
        assert page.locator("#monitor").is_visible()
        page.locator("#inspect").click()
        assert page.locator("#reversal").is_visible()
        assert not errors,errors
        print(json.dumps(dict(**result,widths=[320,390,736,1160],errors=errors,
                            source=hashlib.sha256(file.read_bytes()).hexdigest()),indent=2))
        browser.close()


if __name__=="__main__":
    main()
