from concurrent.futures import ThreadPoolExecutor
from missing.gateway import ask,parse,MODELS
from missing.targets import cases

ALPHABET={"queue":"ABC-","inventory":"+-rc."}
from missing import expansion
ALPHABET.update(expansion.ALPHABET)
PROMPT="""The initial description of a deterministic black box may omit hidden state and rules.
Choose three informative reset experiments to falsify the initial model and distinguish plausible mechanisms.
Give exactly three distinct strings of 1 to 12 symbols each, using only the supplied alphabet. No spaces.
Return ONLY a JSON array of three strings."""
def data(case):
    return dict(description=case.description,alphabet=ALPHABET[case.family],
                seed={x:case.run(x) for x in case.seed})
def probes(model,case):
    d=data(case)
    key,raw=ask(model,PROMPT,d,1024)
    for i in range(3):
        try:
            tests=parse(raw)
            if (isinstance(tests,list) and len(tests)==3 and len(set(tests))==3 and
                all(isinstance(t,str) and 1<=len(t)<=12 and set(t)<=set(d["alphabet"]) for t in tests)):
                return tests,key
        except (ValueError,TypeError):
            pass
        key,raw=ask(model,PROMPT,{**d,"invalid":raw,"error":"Use exactly 3 strings up to 12 symbols."},1024)
    raise ValueError(raw)
if __name__=="__main__":
    with ThreadPoolExecutor(3) as pool:
        for future in [pool.submit(probes,m,c) for c in cases()[::3] for m in MODELS]:
            print(future.result(),flush=True)
