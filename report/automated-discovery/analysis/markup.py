"""Check the AI review syntax and bibliography of a paper source archive."""
from pathlib import Path
import re,sys,hashlib
folder=Path(sys.argv[1])
if not __debug__:
    raise RuntimeError("Run with assertions enabled")
assert hashlib.sha256((folder/'spec-related.pdf').read_bytes()).hexdigest()=="16073c3e514b52718ca5ccc7c269a80ca3e85a80d774e8e452680e32707724db"
keys=re.findall(r"^@\w+\{([^,]+),",(folder/'spec-sources.bib').read_text(),re.M)
assert len(keys)==len(set(keys))
allcited=set()
figures=set()
for name in ("specification.tex","spec-results.tex","spec-appendix.tex","spec-evidence.md"):
    txt=(folder/name).read_text()
    assert all(v not in txt for v in ("@@","\\ANG","\\AIdel","TODO","FIXME"))
    matches=[]
    at=0
    outside=''
    for m in re.finditer(r'\\(AIadd|AInote|AIdel)\[([\w-]+)\]\{',txt):
        assert at<=m.start(),'nested mark'
        outside+=txt[at:m.start()]
        level=1
        i=m.end()
        while level and i<len(txt):
            c=txt[i]
            if c=='\\':
                i+=2
                continue
            if c=='{':level+=1
            if c=='}':level-=1
            if c=='%' and name.endswith(".tex"):raise ValueError("unescaped comment")
            i+=1
        assert level==0
        body=txt[m.end():i-1]
        assert body.strip() and "\n\n" not in body
        at=i
        matches.append((m.group(1),m.group(2)))
    outside+=txt[at:]
    outside=re.sub(r'^\\pdfstringdefDisableCommands\{\\def\\AIadd\[#1\]#2\{#2\}\\def\\AInote\[#1\]#2\{\}\\def\\taubench\{tau-bench\}\}$','',outside,flags=re.M)
    assert '\\AI' not in outside
    if name.endswith('.tex'):
        for line in outside.splitlines():
            assert not line.strip() or line.strip().startswith(('\\','%','{\\ifdefined','{\\LARGE')),('unmarked',line)
        allcited.update(k for batch in re.findall(r'\\cite[pt]?\{([^}]+)\}',txt) for k in batch.split(','))
        figures.update(re.findall(r'\\includegraphics\[[^\]]+\]\{([^}]+)\}',txt))
    else:
        allcited.update(k for batch in re.findall(r'<d-cite key="([^"]+)"',txt) for k in batch.split(','))
        for line in outside.splitlines():
            assert not line.strip() or line.startswith(('---','bibliography:','<!--','#')),('unmarked',line)
    print(name,len(matches),"balanced review marks",sum(k=='AInote' for k,t in matches),"author notes")
assert set(keys)==allcited,(keys,allcited)
assert figures=={"spec-"+v+".pdf" for v in ("related","undo","plans","consequences","timing")}
assert all((folder/f).is_file() for f in figures),figures
assert r"\usepackage[review]{acl}" in (folder/'specification.tex').read_text()
assert all((folder/f).is_file() for f in ('acl.sty','acl_natbib.bst','sec/aimarkup.sty'))
print("All",len(keys),"cited entries resolve. Four figures. Original related literature preserved.")
