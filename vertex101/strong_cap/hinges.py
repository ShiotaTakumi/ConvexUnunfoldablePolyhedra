"""Rigorous triangle developments and separating lines using python-flint."""
from collections import defaultdict
from flint import acb, arb, ctx


def cross(a, b):
    return (a.conjugate() * b).imag


class Mesh:
    def __init__(self, data, bits=768):
        ctx.prec = bits
        self.faces = data["outward_faces"]
        p = data["numerators"]  # A common positive scale does not affect intersections.
        self.neighbors = defaultdict(list)
        self.incident = defaultdict(list)
        self.base = []
        self.transform = {}
        def diff(a,b):
            return [y-x for x,y in zip(p[a],p[b])]
        for i,(a,b,c) in enumerate(self.faces):
            u,v = diff(a,b), diff(a,c)
            n=sum(x*x for x in u)
            dot=sum(x*y for x,y in zip(u,v))
            area=n*sum(y*y for y in v)-dot*dot
            length=arb(n).sqrt()
            self.base.append({a:acb(0),b:acb(length),c:acb(arb(dot)/length,arb(area).sqrt()/length)})
            for x,y in [(a,b),(b,c),(c,a)]:
                self.incident[tuple(sorted((x,y)))].append(i)
        for (a,b),incidence in self.incident.items():
            if len(incidence) == 1:
                continue
            i,j = incidence
            for f,g in [(i,j),(j,i)]:
                self.neighbors[f].append(g)
                x,y=self.base[f],self.base[g]
                rot=(x[b]-x[a])/(y[b]-y[a])
                self.transform[f,g]=rot,x[a]-rot*y[a]

    def develop(self, adj, root=0):
        parent={root:None}
        pose={root:(acb(1),acb(0))}
        triangles={}
        stack=[root]
        while stack:
            f=stack.pop()
            rot,pos=pose[f]
            triangles[f]=[rot*self.base[f][v]+pos for v in self.faces[f]]
            for g in adj[f]:
                if g not in parent:
                    r,t=self.transform[f,g]
                    pose[g]=rot*r,rot*t+pos
                    parent[g]=f
                    stack.append(g)
        return parent,triangles


def overlap(T,S):
    for A,B in ((T,S),(S,T)):
        for i,x in enumerate(A):
            e=A[(i+1)%3]-x
            if not any(cross(e,y-x)>0 for y in B):
                return False
    return True
