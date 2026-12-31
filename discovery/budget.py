"""Exact finite decision-tree bound. Includes tests ending in silent pushes."""
from collections import defaultdict
from functools import lru_cache
from itertools import product
from discovery.search import SPECS,simulate

def all_ops():
    for length in range(1,8):
        for bits in product((0,1),repeat=length):
            yield tuple(sum(bits[:i+1]) if b else 0 for i,b in enumerate(bits))

def partition(specs,ops):
    groups=defaultdict(list)
    for spec in specs:
        groups[tuple(simulate(spec,ops))].append(spec)
    return tuple(tuple(v) for v in groups.values())

# Two tests yielding the same partition on the full domain always induce
# the same partition on any subset. Keep one witness per partition.
WITNESSES={}
for ops in all_ops():
    WITNESSES.setdefault(partition(SPECS,ops),ops)

@lru_cache(None)
def optimum(specs,depth):
    if not depth or len(specs)==1:
        return 1,()
    best=(1,())
    for test in WITNESSES.values():
        groups=partition(specs,test)
        if len(groups)==1:
            continue
        leaves=sum(optimum(group,depth-1)[0] for group in groups)
        if leaves>best[0]:
            best=(leaves,test)
    return best

if __name__=="__main__":
    for d in range(4):
        print(d,optimum(tuple(SPECS),d))
