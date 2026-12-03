"""Independently verify combinatorial coverage of all three-root spanning forests."""
import argparse
from collections import defaultdict
from itertools import combinations
import json
from pathlib import Path
import shutil
import subprocess


def require(condition, label):
    if not condition:
        raise ValueError(label)


def ep(u,v):
    return (u,v) if u<v else (v,u)


def loops(f):
    return zip(f,f[1:]+f[:1])


class Disk:
    def __init__(self,d):
        self.n=d["vertices"]
        self.roots=tuple(d["rim"])
        self.I=tuple(range(len(self.roots),self.n))
        self.Iset=set(self.I)
        self.F=[tuple(f) for f in d["faces"]]
        self.E=[tuple(e) for e in d["edges"]]
        self.edge_index={ep(*e):i for i,e in enumerate(self.E)}
        require(self.roots==(0,1,2) and self.n==43,"rim and vertices")
        require(len(self.F)==81 and len(self.E)==123 and len(self.edge_index)==len(self.E),"triangulation totals")
        self.neighbors=[[] for _ in range(self.n)]
        self.incident=defaultdict(list)
        self.next={}
        for i,(a,b) in enumerate(self.E):
            require(0<=a<self.n and 0<=b<self.n and a!=b,f"invalid edge {i}")
            self.neighbors[a].append(b)
            self.neighbors[b].append(a)
        for i,f in enumerate(self.F):
            require(len(f)==len(set(f))==3 and all(0<=v<self.n for v in f),f"invalid triangle {i}")
            for u,v in loops(f):
                self.incident[self.edge_index[ep(u,v)]].append((i,u,v))
        rim_edges={self.edge_index[e] for e in combinations(self.roots,2)}
        require(set(self.incident)==set(range(len(self.E))),"missing edge incidence")
        for e,T in self.incident.items():
            require(len(T)==(1 if e in rim_edges else 2),f"triangles at edge {e}")
            if len(T)==2:
                require(T[0][1:]==T[1][1:][::-1],f"inconsistent orientation at edge {e}")
        require(self.n-len(self.E)+len(self.F)==1,"disk Euler characteristic")
        for v in self.I:
            around={i for i,f in enumerate(self.F) if v in f}
            require(bool(around),f"absent interior vertex {v}")
            for i in around:
                f=self.F[i]
                w=f[(f.index(v)+2)%3]
                e=self.edge_index[ep(v,w)]
                j=next(other for other,_,_ in self.incident[e] if other!=i)
                require(j in around,f"boundary encountered at {v}")
                self.next[v,i]=(j,e)
            a=min(around)
            seen={a}
            j=self.next[v,a][0]
            while j not in seen:
                seen.add(j)
                j=self.next[v,j][0]
            require(j==a and seen==around,f"disconnected fan at {v}")

    def leaf(self,d):
        u,a,b=(d[t] for t in ('v','A','B'))
        X=frozenset(d["X"])
        require(u in self.Iset and a!=b and (u,a) in self.next and (u,b) in self.next,"leaf endpoints")
        p=a
        cross=set()
        while p!=b:
            p,e=self.next[u,p]
            cross.add(e)
        require(cross==X and len(X)==len(d["X"]),"leaf fan arc")
        tags=d["tracked"]
        bits=d["pattern"]
        require(len(tags)==len(bits)==len(set(tags)) and bool(tags),"leaf membership dimensions")
        require(set(tags)<=self.Iset-{u} and set(bits)<={0,1},"leaf membership variables")
        return u,X,tuple(zip(tags,bits))

    def path(self,d):
        f,e=d["faces"],d["edges"]
        require(len(f)==len(e)+1 and len(e)>0 and len(set(f))==len(f) and len(set(e))==len(e),"simple path")
        for i,j,g in zip(f,f[1:],e):
            adjacent={t[0] for t in self.incident[g]}
            require(adjacent=={i,j},"dual step")
        return e

    def count(self):
        D=[[0]*len(self.I) for _ in self.I]
        for i,v in enumerate(self.I):
            D[i][i]=len(self.neighbors[v])
            for u in self.neighbors[v]:
                if u in self.Iset:
                    D[i][u-len(self.roots)]-=1
        product=1
        for i in range(len(D)-1):
            p=D[i][i]
            require(p>0,"nonpositive grounded Laplacian pivot")
            for j in range(i+1,len(D)):
                for k in range(i+1,len(D)):
                    value,rem=divmod(p*D[j][k]-D[j][i]*D[i][k],product)
                    require(rem==0,"Bareiss exact division")
                    D[j][k]=value
            product=p
        return D[-1][-1]


class ForestCNF:
    def __init__(self,disk):
        self.disk=disk
        self.nvars=0
        self.C=[]
        self.p={}
        self.by_edge=defaultdict(list)
        self.cache={}
        size=len(disk.I)
        levels={v:[self.var() for _ in range(size)] for v in disk.I}
        for row in levels.values():
            self.add(row[0])
            for u,v in zip(row,row[1:]):
                self.add(-v,u)
        for v in disk.I:
            own=[]
            for u in sorted(disk.neighbors[v]):
                lit=self.var()
                self.p[v,u]=lit
                self.by_edge[disk.edge_index[ep(v,u)]].append(lit)
                own.append(lit)
                if u in levels:
                    self.add(-lit,-levels[u][-1])
                    for a,b in zip(levels[u],levels[v][1:]):
                        self.add(-lit,-a,b)
            self.add(*own)
            for a,b in combinations(own,2):
                self.add(-a,-b)

    def var(self):
        self.nvars+=1
        return self.nvars

    def add(self,*lits):
        self.C.append(lits)

    def region(self,v,X):
        q=(v,X)
        if q in self.cache:
            return self.cache[q]
        B={u:self.var() for u in self.disk.I if u!=v}
        for (a,b),lit in self.p.items():
            if a==v:
                continue
            if b==v:
                self.add(-lit,B[a] if self.disk.edge_index[ep(a,b)] in X else -B[a])
            elif b in self.disk.Iset:
                self.add(-lit,-B[a],B[b])
                self.add(-lit,B[a],-B[b])
            else:
                self.add(-lit,-B[a])
        self.cache[q]=B
        return B

    def avoid_leaf(self,leaf):
        v,X,T=leaf
        B=self.region(v,X)
        out=[p for (i,j),p in self.p.items() if i==v and self.disk.edge_index[ep(i,j)] in X]
        return tuple(out+[(-B[u] if bit else B[u]) for u,bit in T])

    def avoid_path(self,path):
        return tuple(p for e in path for p in self.by_edge[e])

    def write(self,path,extra):
        with path.open("w") as out:
            print("p cnf",self.nvars,len(self.C)+len(extra),file=out)
            for C in (self.C,extra):
                for c in C:
                    print(*c,0,file=out)


def lines(path):
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def solve(cadical,cnf,result,proof=None):
    cmd=[cadical,"-q",str(cnf)]
    if proof:
        cmd.append(str(proof))
    p=subprocess.run(cmd,text=True,capture_output=True)
    result.write_text(p.stdout+p.stderr)
    require(p.returncode in (10,20),"SAT solver failed")
    require(("s SATISFIABLE" if p.returncode==10 else "s UNSATISFIABLE") in p.stdout.splitlines(),"SAT result")
    return p.returncode


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",type=Path,default=Path(__file__).resolve().parent)
    p.add_argument("--out",type=Path)
    p.add_argument("--cadical",default=shutil.which("cadical"))
    p.add_argument("--drat-trim",default=shutil.which("drat-trim"))
    a=p.parse_args()
    require(bool(a.cadical),"CaDiCaL is required")
    src=a.data
    out=a.out or src
    out.mkdir(exist_ok=True,parents=True)
    raw=json.loads((src/"topology.json").read_text())
    T=Disk(raw)
    N=T.count()
    require(N==2247851612225363333449728,"number of true three-root forests")
    l=[T.leaf(c) for c in lines(src/"leaves.jsonl")]
    records=lines(src/"paths.jsonl")
    s=[T.path(p) for p in records if p["kind"]=="seed"]
    d=[T.path(p) for p in records if p["kind"]=="learned"]
    require([len(l),len(s),len(d)]==[200,331,18],"certificate record counts")
    require(len(s)+len(d)==len({frozenset(c) for c in s+d}),"repeated dual paths")
    SAT=ForestCNF(T)
    leaves=[SAT.avoid_leaf(c) for c in l]
    seed=[SAT.avoid_path(c) for c in s]
    learned=[SAT.avoid_path(c) for c in d]
    cnf=out/"rooted.cnf"
    SAT.write(cnf,[])
    require(solve(a.cadical,cnf,out/"base-sat.log")==10,"forest encoding has no model")
    cnf=out/"coverage.cnf"
    proof=out/"coverage.drat"
    extra=leaves+seed+learned
    SAT.write(cnf,extra)
    require(solve(a.cadical,cnf,out/"coverage-sat.log",proof)==20,"uncovered forest exists")
    verified=None
    if a.drat_trim:
        q=subprocess.run([a.drat_trim,str(cnf),str(proof)],text=True,capture_output=True)
        (out/"proof-verification.log").write_text(q.stdout+q.stderr)
        require(q.returncode==0 and "s VERIFIED" in q.stdout,"DRAT proof failed")
        verified=True
    answer=dict(vertices=T.n,triangles=len(T.F),edges=len(T.E),rooted_forests=N,uncovered_forests=0,
                seeded_paths=len(seed),learned_paths=len(learned),leaves=len(leaves),
                variables=SAT.nvars,clauses=len(SAT.C)+len(extra),branch_regions=len(SAT.cache),
                forest_encoding_sat=True,coverage_encoding_unsat=True,drat_verified=verified)
    (out/"verification.json").write_text(json.dumps(answer,indent=2)+"\n")
    print(json.dumps(answer,indent=2))


if __name__=="__main__":
    main()
