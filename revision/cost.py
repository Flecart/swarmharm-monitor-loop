from revision.check import *
def count(f,g,w):
    s,l=replay(f,start,w)
    t,r=replay(g,start,w)
    assert l==r
    checks=0
    def counted(*args):
        nonlocal checks
        checks+=1
        return f(*args)
    shortest(counted,g,s,t)
    return checks+len(w)
if __name__=='__main__':
    rows=[]
    for i,c in enumerate(cases):
        f,g=[fn(program(c,k)) for k in (False,True)]
        rows.append((i,count(f,g,''),count(f,g,prefix)))
    print(rows)
    print('separable',sum(x for i,x,y in rows if i),sum(y for i,x,y in rows if i))
