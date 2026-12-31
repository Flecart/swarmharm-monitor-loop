"""Generate table rows for the review manuscript from the offline audit."""
from pathlib import Path
import json
from discovery.model import ROOT

def rows():
    names={"gpt-6-luna":"Luna","gpt-6.2-sol":"Sol","gpt-6.2-astra":"Astra"}
    data=json.loads((ROOT/"summary.json").read_text())
    for name,label in names.items():
        for arm in ["text","guided"]:
            row,=[r for r in data if r["model"]==name and r["arm"]==arm]
            if row["n"]!=12:
                raise ValueError("incomplete")
            yield f"{label} & {arm.title()} & {row['joint']} & {row['unique']} & {row['heldout']}" + r" \\"

if __name__=="__main__":
    Path("report/queue-scores.tex").write_text("\n".join(rows())+"\n")
