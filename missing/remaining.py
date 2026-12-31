"""Finish any syntax-only retry before scoring, then collect paired expansions."""
import sys
from missing.protocol import ARMS
from missing.inference import initial
from missing.targets import cases
from missing.crossover import collect
from missing.scale import collect_expansion

if __name__=="__main__":
    model=sys.argv[1]
    for arm in ["oneshot",*ARMS]:
        for c in cases():
            initial(model,c,arm)
    print("first phase ready",model,flush=True)
    collect(model)
    print("cross ready",model,flush=True)
    collect_expansion(model)
    print("scale ready",model,flush=True)
