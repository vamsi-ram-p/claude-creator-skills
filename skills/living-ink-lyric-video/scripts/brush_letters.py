"""Jagged hand-drawn brush capitals for mass songs. draw(img, "WORD", x, y, height, bgr) paints one line on an OpenCV picture; width("WORD", height) measures it."""
import numpy as np,cv2,random,math
S=360   # cap height in pixels
# each stroke: points (x,y) in cap heights, y down; then width at start, middle, end (end near 0 = drip point)
def q(*p): return list(p)
A={
'A':(.56,[(q((.33,-.02),(.22,.45),(.07,1.05)),.13,.14,.05),(q((.31,-.01),(.40,.5),(.47,1.18)),.13,.16,.02),(q((.13,.66),(.45,.58)),.09,.10,.06)]),
'B':(.50,[(q((.13,.0),(.12,.5),(.07,1.06)),.14,.15,.05),(q((.10,.06),(.38,.05),(.40,.26),(.17,.47)),.11,.13,.09),(q((.17,.46),(.46,.52),(.43,.82),(.10,.95)),.10,.15,.07)]),
'C':(.46,[(q((.44,.14),(.34,.02),(.14,.22),(.08,.62),(.20,.93),(.44,.80)),.11,.16,.05)]),
'D':(.52,[(q((.14,.02),(.12,.5),(.08,1.02)),.14,.15,.07),(q((.08,.05),(.40,.14),(.48,.48),(.34,.80),(.09,.96)),.11,.15,.07)]),
'E':(.47,[(q((.14,.04),(.12,.5),(.09,.96)),.14,.16,.12),(q((.11,.08),(.47,-.01)),.12,.12,.05),(q((.13,.50),(.40,.42)),.11,.11,.05),(q((.07,.95),(.46,.84)),.13,.13,.05)]),
'F':(.45,[(q((.14,.04),(.12,.5),(.08,1.14)),.14,.16,.02),(q((.11,.08),(.47,-.01)),.12,.12,.05),(q((.13,.50),(.38,.43)),.11,.11,.05)]),
'G':(.52,[(q((.46,.13),(.33,.01),(.13,.24),(.08,.62),(.21,.94),(.43,.86),(.45,.55)),.11,.16,.10),(q((.27,.60),(.52,.53)),.10,.10,.05)]),
'H':(.54,[(q((.15,-.03),(.12,.5),(.06,1.12)),.14,.15,.02),(q((.46,-.06),(.43,.45),(.42,1.02)),.13,.15,.05),(q((.10,.54),(.47,.44)),.10,.11,.08)]),
'I':(.24,[(q((.14,-.03),(.12,.5),(.12,1.24)),.14,.16,.01)]),
'J':(.40,[(q((.31,-.02),(.31,.5),(.26,.86),(.13,.97),(.03,.80)),.14,.15,.04),(q((.14,.03),(.45,-.03)),.09,.09,.05)]),
'K':(.54,[(q((.15,-.02),(.12,.5),(.07,1.14)),.15,.16,.02),(q((.48,-.03),(.31,.30),(.13,.56)),.12,.13,.08),(q((.19,.45),(.35,.75),(.50,1.12)),.11,.15,.02)]),
'L':(.42,[(q((.15,-.03),(.12,.5),(.10,.95)),.14,.16,.12),(q((.07,.94),(.44,.84)),.13,.13,.05)]),
'M':(.70,[(q((.14,-.02),(.12,.5),(.05,1.06)),.15,.16,.04),(q((.14,.0),(.25,.35),(.34,.68)),.13,.14,.07),(q((.57,-.05),(.45,.35),(.33,.66)),.13,.13,.06),(q((.57,-.05),(.58,.5),(.61,1.18)),.14,.17,.02)]),
'N':(.55,[(q((.14,.0),(.12,.5),(.06,1.08)),.14,.15,.03),(q((.14,.0),(.27,.45),(.42,.98)),.13,.15,.06),(q((.49,-.07),(.46,.4),(.42,.98)),.12,.13,.07)]),
'O':(.52,[(q((.33,.03),(.13,.16),(.07,.58),(.19,.93),(.40,.82),(.47,.40),(.34,.05),(.24,.09)),.12,.15,.07)]),
'P':(.48,[(q((.14,.0),(.12,.5),(.08,1.20)),.14,.16,.01),(q((.09,.07),(.38,.02),(.46,.26),(.34,.48),(.13,.57)),.11,.14,.05)]),
'Q':(.54,[(q((.33,.03),(.13,.16),(.07,.58),(.19,.90),(.40,.82),(.47,.40),(.34,.05)),.12,.15,.08),(q((.28,.66),(.53,1.12)),.12,.12,.02)]),
'R':(.53,[(q((.14,.0),(.12,.5),(.07,1.10)),.14,.16,.03),(q((.09,.07),(.38,.02),(.45,.24),(.33,.45),(.14,.53)),.11,.14,.07),(q((.20,.50),(.36,.75),(.50,1.13)),.11,.15,.02)]),
'S':(.46,[(q((.43,.13),(.32,.01),(.13,.15),(.14,.36),(.34,.54),(.38,.78),(.22,.97),(.04,.86)),.09,.16,.05)]),
'T':(.48,[(q((.25,-.10),(.24,.45),(.22,1.12)),.12,.15,.02),(q((.02,.25),(.49,.17)),.11,.12,.06)]),
'U':(.50,[(q((.13,-.02),(.10,.5),(.15,.90),(.31,.93),(.41,.60)),.14,.15,.10),(q((.45,-.06),(.42,.5),(.42,1.04)),.13,.14,.03)]),
'V':(.52,[(q((.10,-.04),(.17,.5),(.26,1.10)),.15,.16,.04),(q((.50,-.05),(.38,.45),(.25,1.08)),.13,.13,.04)]),
'W':(.74,[(q((.10,-.03),(.13,.5),(.20,1.04)),.15,.16,.05),(q((.40,.12),(.30,.6),(.20,1.03)),.12,.12,.05),(q((.39,.10),(.43,.6),(.48,1.0)),.12,.13,.05),(q((.70,-.06),(.60,.45),(.47,1.04)),.14,.14,.04)]),
'X':(.52,[(q((.08,.0),(.27,.5),(.48,1.12)),.14,.16,.02),(q((.47,-.04),(.27,.5),(.06,1.04)),.12,.14,.04)]),
'Y':(.50,[(q((.08,-.03),(.15,.3),(.27,.52)),.14,.14,.09),(q((.49,-.05),(.33,.45),(.16,1.18)),.13,.15,.01)]),
'Z':(.50,[(q((.07,.09),(.47,.02)),.12,.13,.08),(q((.44,.03),(.27,.5),(.07,.94)),.12,.14,.10),(q((.05,.95),(.49,.85)),.13,.14,.04)]),
"'":(.18,[(q((.11,-.05),(.07,.24)),.12,.10,.01)]),'!':(.24,[(q((.15,-.05),(.13,.4),(.10,.74)),.16,.15,.03),(q((.09,.93),(.10,1.0)),.15,.15,.10)]),
}
def curve(P,n=90):   # smooth curve through the points
    P=np.array(P,float)
    if len(P)==2: P=np.array([P[0],(P[0]+P[1])/2+[0,-.012],P[1]])
    E=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(len(P)-1):
        a,b,c,d=E[i:i+4];t=np.linspace(0,1,n//(len(P)-1)+1)[:-1,None]
        o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(o+[P[-1:]])
cache={}
def glyph(ch,var=0):
    # returns alpha mask, x origin, y origin (of cap top) and advance, for cap height S; var gives a different hand each time
    if (ch,var) in cache: return cache[(ch,var)]
    adv,ST=A[ch];r=np.random.RandomState(ord(ch)*7+var*101);pad=int(.35*S);W=int(adv*S)+2*pad;H=int(1.35*S)+2*pad;M=np.zeros((H,W),np.uint8)
    for (P,w0,w1,w2) in ST:
        c=curve(P)+r.normal(0,.008,2);n=len(c);u=np.linspace(0,1,n);d=np.gradient(c,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;nn=np.stack([-d[:,1],d[:,0]],1)
        c=c*[1.07,1];w=np.where(u<.5,w0+(w1-w0)*np.sin(u*np.pi),w2+(w1-w2)*np.clip((1-u)/.5,0,1)**.62)*1.14
        def rough(k,a): z=r.normal(0,1,n);z=np.convolve(z,np.ones(k)/k,'same')*np.sqrt(k);return z*a
        e1=w/2*(1+rough(9,.045)+rough(3,.05));e2=w/2*(1+rough(9,.045)+rough(3,.05))
        L=c+nn*e1[:,None];R=c-nn*e2[:,None]
        # torn start: a few bristle teeth sticking out beyond the stroke
        k=r.randint(2,5);f=np.sort(np.r_[0,r.uniform(.05,.95,k*2-1),1]);cap=[]
        for j,x in enumerate(f): cap.append(R[0]+(L[0]-R[0])*x-d[0]*(r.uniform(.015,.06) if j%2 else r.uniform(-.015,.02)))
        poly=np.vstack([np.array(cap),L,R[::-1]])*S+pad
        cv2.fillPoly(M,[np.round(poly*8).astype(np.int32)],255,cv2.LINE_AA,3)
        # dry bristle scratches near the start and end, along the stroke
        for _ in range(r.randint(2,4)):
            s0=int(n*r.choice([r.uniform(.0,.12),r.uniform(.5,.75)]));ln=int(n*r.uniform(.06,.16));o=r.uniform(-.36,.36);z=np.arange(s0,min(n-1,s0+ln))
            if len(z)>2: pts=(c[z]+nn[z]*(w[z]*o)[:,None])*S+pad;cv2.polylines(M,[np.round(pts*8).astype(np.int32)],False,0,int(r.randint(1,4)),cv2.LINE_AA,3)
        for _ in range(r.randint(1,3)):   # ink specks
            z=r.randint(0,n);p=(c[z]+nn[z]*w[z]*r.choice([-1,1])*r.uniform(.6,.85))*S+pad;cv2.circle(M,tuple(int(x) for x in p),int(r.randint(1,4)),255,-1,cv2.LINE_AA)
    sl=math.tan(math.radians(5));M=cv2.warpAffine(M,np.float32([[1,-sl,sl*(pad+S*.5)],[0,1,0]]),(W,H))
    cache[(ch,var)]=(M,pad,pad,int((adv*1.07+.05)*S));return cache[(ch,var)]
def width(t,h): return sum((.30*S if c==' ' else glyph(c)[3]) for c in t)*h/S
def draw(img,text,x,y,h,col,edge=None,seed=0):   # one line; every letter has its own size, lift and tilt
    for i,c in enumerate(text):
        if c==' ': x+=.30*h;continue
        r=random.Random(seed*97+i);M,px,py,ad=glyph(c,(text[:i].count(c)));k=h/S*r.uniform(.93,1.08);a=r.uniform(-4,4)
        g=cv2.resize(M,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);g=cv2.warpAffine(g,cv2.getRotationMatrix2D((g.shape[1]/2,g.shape[0]/2),a,1),g.shape[::-1])
        X=int(x-px*k);Y=int(y-py*k+r.uniform(-.045,.045)*h)
        def put(al,co):
            x0,y0=max(0,X),max(0,Y);x1,y1=min(img.shape[1],X+g.shape[1]),min(img.shape[0],Y+g.shape[0])
            if x1>x0 and y1>y0:
                q=al[y0-Y:y1-Y,x0-X:x1-X,None].astype(np.float32)/255;img[y0:y1,x0:x1]=(img[y0:y1,x0:x1]*(1-q)+np.array(co,np.float32)*q).astype(np.uint8)
        if edge: put(cv2.dilate(g,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15))),edge)
        put(g,col);x+=ad*h/S
    return x
if __name__=='__main__':
    K,RD,W=(12,14,17),(14,14,190),(255,255,255);im=np.full((1500,2000,3),(28,205,253),np.uint8)
    draw(im,'ABCDEFGHIJ',40,60,230,K);draw(im,'KLMNOPQRST',40,370,230,K,seed=2);draw(im,"UVWXYZ'!",40,680,230,RD,seed=3)
    draw(im,'LIVING INK',40,1010,190,K,seed=4);cv2.imwrite('alpha.jpg',im)
