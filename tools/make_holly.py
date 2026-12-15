import math, random, sys
INK='#1b1b1b'; GREEN='#2f6e3f'; GREEN2='#4d8f55'; RED='#c9302c'; RED_D='#8e1c1d'
def leaf(cx,cy,ang,L,W,bend,seed,flip=1):
    rnd=random.Random(seed)
    # local -> world with bend along length
    ca,sa=math.cos(ang),math.sin(ang)
    def P(t,s):  # t in 0..1 along, s signed width
        x=t*L; y=s+bend*L*(t*t-t)*flip
        return (cx+x*ca-y*sa, cy+x*sa+y*ca)
    def wid(t): return W*(math.sin(math.pi*min(1,t*1.05))**0.75)
    n=4
    tips=[0.10+i*(0.78/n)+rnd.uniform(-.02,.02) for i in range(n)]
    pts=[]
    # upper side base->tip
    def side(sign):
        seq=[]
        prev=0.03
        for i,t in enumerate(tips):
            mid=(prev+t)/2
            seq.append(('c',P(mid, sign*wid(mid)*0.40)))           # concave control
            seq.append(('p',P(t+0.06, sign*wid(t)*1.18+sign*rnd.uniform(0,3))))  # spike tip
            prev=t+0.06
        mid=(prev+1)/2
        seq.append(('c',P(mid, sign*wid(mid)*0.45)))
        return seq
    up=side(-1); lo=side(1)
    start=P(0.02,0); tip=P(1.04,0)
    d=f'M{start[0]:.1f},{start[1]:.1f} '
    for i in range(0,len(up),2):
        c=up[i][1]; p=up[i+1][1] if i+1<len(up) else tip
        d+=f'Q{c[0]:.1f},{c[1]:.1f} {p[0]:.1f},{p[1]:.1f} '
    # lower side tip->base
    seqlo=[]
    lopts=[x[1] for x in lo if x[0]=='p'][::-1]+[start]
    locs=[x[1] for x in lo if x[0]=='c'][::-1]
    for c,p in zip(locs,lopts):
        d+=f'Q{c[0]:.1f},{c[1]:.1f} {p[0]:.1f},{p[1]:.1f} '
    d+='Z'
    # midrib
    mr=' '.join(f'{x:.1f},{y:.1f}' for x,y in [P(t/20,0) for t in range(0,21)])
    # hatching on shaded (lower) half: short strokes from midrib outward-forward
    hatch=[]
    for i in range(34):
        t=0.06+i*0.026
        if t>0.97: break
        a=P(t,1.2); b=P(t+0.05, wid(t+0.04)*rnd.uniform(.55,.95))
        hatch.append(f'M{a[0]:.1f},{a[1]:.1f}L{b[0]:.1f},{b[1]:.1f}')
    # veins on light half
    veins=[]
    for t in tips:
        a=P(t-0.08,-1); b=P(t+0.01,-wid(t)*0.6)
        veins.append(f'M{a[0]:.1f},{a[1]:.1f}Q{P(t-0.02,-wid(t)*0.25)[0]:.1f},{P(t-0.02,-wid(t)*0.25)[1]:.1f} {b[0]:.1f},{b[1]:.1f}')
    stem=P(-0.08,0)
    cid=f'c{seed}'
    return f'''<g>
<clipPath id="{cid}"><path d="{d}"/></clipPath>
<path d="M{stem[0]:.1f},{stem[1]:.1f}L{start[0]:.1f},{start[1]:.1f}" stroke="{INK}" stroke-width="2.6" fill="none" stroke-linecap="round"/>
<path d="{d}" fill="#f6f3ee"/>
<g clip-path="url(#{cid})"><path d="{d}" fill="{GREEN2}" opacity=".16"/>
<path d="{' '.join(hatch)}" stroke="{GREEN}" stroke-width="1.6" stroke-linecap="round" fill="none"/>
<path d="{' '.join(veins)}" stroke="{GREEN}" stroke-width="1.2" fill="none" stroke-linecap="round" opacity=".9"/></g>
<polyline points="{mr}" stroke="{INK}" stroke-width="1.6" fill="none" stroke-linecap="round"/>
<path d="{d}" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>
</g>'''
def berry(x,y,r,seed):
    rnd=random.Random(seed)
    cid=f'b{seed}'
    hatch=' '.join(f'M{x-r+i*3.2:.1f},{y+r:.1f}L{x-r+i*3.2+r:.1f},{y-r*0.2:.1f}' for i in range(int(2*r/3.2)+2))
    return f'''<g><clipPath id="{cid}"><circle cx="{x}" cy="{y}" r="{r}"/></clipPath>
<circle cx="{x}" cy="{y}" r="{r}" fill="{RED}"/>
<g clip-path="url(#{cid})"><circle cx="{x+r*0.35}" cy="{y+r*0.4}" r="{r*0.85}" fill="none" stroke="{RED_D}" stroke-width="{r*0.5}" opacity=".55"/>
<path d="{hatch}" stroke="{RED_D}" stroke-width="1.1" opacity=".5" clip-path="url(#{cid})"/></g>
<ellipse cx="{x-r*0.35}" cy="{y-r*0.38}" rx="{r*0.28}" ry="{r*0.18}" transform="rotate(-35 {x-r*0.35} {y-r*0.38})" fill="#fff" opacity=".9"/>
<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{INK}" stroke-width="2.2"/>
<circle cx="{x+r*0.15}" cy="{y+r*0.25}" r="1.6" fill="{INK}"/></g>'''
def sprig(W,H,cx,cy,leaves,berries,name):
    body=''.join(leaf(cx,cy,*l) for l in leaves)+''.join(berry(*b) for b in berries)
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs><filter id="rough" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="2" seed="4"/><feDisplacementMap in="SourceGraphic" scale="2.6"/></filter></defs>
<g filter="url(#rough)">{body}</g></svg>'''
    open(name,'w').write(svg)
# top-right: sprig anchored near the corner, leaves fanning down-left
sprig(440,300,404,46,[
  (math.radians(180),235,38,-0.07,11),
  (math.radians(137),220,38, 0.09,12),
  (math.radians(96),190,36,-0.09,13),
],[(392,40,14,1),(414,58,13,2),(388,66,14,3),(368,48,12,4)],'holly-tr.svg')
# bottom-left: anchored near the corner, leaves fanning up-right
sprig(440,300,36,254,[
  (math.radians(0),235,38, 0.07,21),
  (math.radians(-43),220,38,-0.09,22),
  (math.radians(-84),190,36, 0.09,23),
],[(48,260,14,5),(26,242,13,6),(52,234,14,7),(72,252,12,8)],'holly-bl.svg')
