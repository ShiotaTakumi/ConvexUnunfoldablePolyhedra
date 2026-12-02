"""The planar chart of a strong cap in the form used by durer.certify (enclosed in Arb balls)."""
from collections import defaultdict
from fractions import Fraction

def add(u,v):return tuple(a+b for a,b in zip(u,v))
def sub(u,v):return tuple(a-b for a,b in zip(u,v))
def scale(t,u):return tuple(t*a for a in u)
def dot(u,v):return sum(a*b for a,b in zip(u,v))
def cross3(a,b):return tuple(a[i-2]*b[i-1]-a[i-1]*b[i-2] for i in range(3))
def cross2(a,b):return a[0]*b[1]-a[1]*b[0]
def unit(u):return scale(1/dot(u,u).sqrt(),u)

def rational(endpoint):
    m,e=endpoint.man_exp()
    return Fraction(int(m))*Fraction(2)**int(e)

def geometry(cap,top,world,cert):
    # e1,e2,e3 form an exactly orthonormal basis by construction. Arb encloses its entries.
    origin=world[0]
    u,v=sub(world[1],origin),sub(world[2],origin)
    span=dot(u,u).sqrt()
    e1=unit(u);e3=unit(cross3(u,v));e2=cross3(e3,e1)
    basis=(e1,e2,e3)
    moved=[tuple(dot(sub(p,origin),axis)/span for axis in basis) for p in world]
    plan=[p[:2] for p in moved]
    assert all(cross2(sub(plan[b],plan[a]),sub(plan[i],plan[a]))>0
               for a,b in ((0,1),(1,2),(2,0)) for i in range(3,len(plan)))
    zeta=[p[2]*2**512 for p in moved]
    def dy(x):
        return cert.Dy(cert.Dy.frac(rational(x.lower())).lo,cert.Dy.frac(rational(x.upper())).hi)
    # The original checker uses c[u] only for upper error bounds and cD[u] for signed displacements.
    class EnclosedCap(cert.Cap):
        pass
    c=object.__new__(EnclosedCap)
    c.faces=list(map(tuple,cap['faces']))
    c.edges=list(map(tuple,top['edges']))
    c.n=len(world);c.rim=tuple(top['rim'])
    c.interior=[i for i in range(c.n) if i not in c.rim]
    c.edge_id={p:i for i,(a,b) in enumerate(c.edges) for p in ((a,b),(b,a))}
    c.edge_faces=defaultdict(list)
    for i,f in enumerate(c.faces):
        for j in range(3):c.edge_faces[c.edge_id[f[j],f[(j+1)%3]]].append(i)
    c.P=[tuple(dy(x) for x in p) for p in plan]
    c.checks=[];c._fans()
    c.area2=[];grad=[];slopes=[]
    for a,b,d in c.faces:
        ux,uy=sub(plan[b],plan[a]);vx,vy=sub(plan[d],plan[a])
        area=ux*vy-uy*vx
        assert area>0
        c.area2.append(rational(area.lower()))
        u=zeta[b]-zeta[a];v=zeta[d]-zeta[a]
        g=((u*vy-v*uy)/area,(ux*v-vx*u)/area)
        grad.append(g);slopes.append(rational(dot(g,g).upper()))
    c.G2=max(slopes);c.c={};c.cD={}
    for i in c.interior:
        g=[grad[f] for f in c.fan[i][0]]
        for j,a in enumerate(g):
            b=g[(j+1)%len(g)]
            assert all(cross2(sub(b,a),sub(z,a))>0 for l,z in enumerate(g) if l not in (j,(j+1)%len(g)))
        area=sum(cross2(g[j],g[(j+1)%len(g)]) for j in range(len(g)))/2
        assert area>0
        c.c[i]=rational(area.upper())
        c.cD[i]=dy(area)
    c.K_tot=sum(c.c.values());c._lengths()
    return c

