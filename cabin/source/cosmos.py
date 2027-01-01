# Paints every view on the star chart, and a sharper close-up of each sight the telescope can magnify.
# Each view is a function of direction, so a close-up is the same scene worked out again at higher resolution.
# usage: python3 cosmos.py draft|final [place,place..]
import numpy as np, cv2, math, sys, json, time
from numba import njit, prange
from PIL import Image
pi=math.pi; D2R=pi/180
K=dict(fastmath=True,cache=True)
@njit(inline='always',**K)
def hh(i,j,k,s):
    n=(i*374761393+j*668265263+k*1274126177+s*974711)&0xffffffff; n=((n^(n>>13))*1103515245)&0xffffffff; n=((n^(n>>16))*668265263)&0xffffffff; return n^(n>>15)
@njit(inline='always',**K)
def h1(i,j,k,s): return (hh(i,j,k,s)&0xffffff)/16777216.
@njit(inline='always',**K)
def gr(h,x,y,z):
    h&=15; u=x if h<8 else y; v=y if h<4 else (x if h==12 or h==14 else z); return (u if h&1==0 else -u)+(v if h&2==0 else -v)
@njit(**K)
def ns(x,y,z,s):
    i=int(math.floor(x));j=int(math.floor(y));k=int(math.floor(z));x-=i;y-=j;z-=k
    u=x*x*x*(x*(x*6-15)+10);v=y*y*y*(y*(y*6-15)+10);w=z*z*z*(z*(z*6-15)+10)
    a=gr(hh(i,j,k,s),x,y,z);b=gr(hh(i+1,j,k,s),x-1,y,z);c=gr(hh(i,j+1,k,s),x,y-1,z);d=gr(hh(i+1,j+1,k,s),x-1,y-1,z)
    e=gr(hh(i,j,k+1,s),x,y,z-1);f=gr(hh(i+1,j,k+1,s),x-1,y,z-1);g=gr(hh(i,j+1,k+1,s),x,y-1,z-1);h=gr(hh(i+1,j+1,k+1,s),x-1,y-1,z-1)
    a+=(b-a)*u;c+=(d-c)*u;e+=(f-e)*u;g+=(h-g)*u;a+=(c-a)*v;e+=(g-e)*v;return a+(e-a)*w
@njit(**K)
def fb(x,y,z,o,s,g=.5):   # o may be fractional: the last octave fades in
    a=.5;r=0.;n=int(max(1,math.ceil(o)))
    for i in range(n):
        w=1. if i+1<=o else max(.0,o-i)
        r+=a*w*ns(x,y,z,s+i);a*=g;x,y,z=x*1.62+z*1.21,y*2.02+.37,z*1.62-x*1.21
    return r*1.9
@njit(**K)
def rd(x,y,z,o,s,g=.5):   # ridges: bright thin lines
    a=.5;r=0.;n=int(max(1,math.ceil(o)));p=1.
    for i in range(n):
        w=1. if i+1<=o else max(.0,o-i);v=1-abs(ns(x,y,z,s+i))*2.1;v=max(0.,v);v*=v
        r+=a*w*v*p;p=min(1.,v*1.6);a*=g;x,y,z=x*1.62+z*1.21,y*2.02+.37,z*1.62-x*1.21
    return r
@njit(inline='always',**K)
def ss(a,b,x):
    t=(x-a)/(b-a);t=0. if t<0 else 1. if t>1 else t;return t*t*(3-2*t)
@njit(inline='always',**K)
def oc(L,f,cap): return max(1.,min(cap,L-math.log2(f)-.6))
@njit(**K)
def dirv(az,el): a=az*D2R;e=el*D2R;return math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e)
@njit(**K)
def basis(az,el,roll):  # right, up, forward at a point of the sky, turned by roll
    fx,fy,fz=dirv(az,el);a=az*D2R;rx,ry,rz=math.cos(a),0.,-math.sin(a);ux,uy,uz=fy*rz-fz*ry,fz*rx-fx*rz,fx*ry-fy*rx;c,s=math.cos(roll),math.sin(roll)
    return np.array([[rx*c+ux*s,ry*c+uy*s,rz*c+uz*s],[-rx*s+ux*c,-ry*s+uy*c,-rz*s+uz*c],[fx,fy,fz]])
# ------------------------------------------------------------------ stars
@njit(**K)
def stars(x,y,z,px,n,warm,sd):
    r=g=b=0.;L=((11.,1.5,2.4),(34.,.55,1.),(90.,.30,.52),(210.,.17,.34),(560.,.085,.16),(1500.,.05,.085))
    for q in range(6):
        f,am,pr=L[q]
        if px*f>.24: break
        X,Y,Z=x*f,y*f,z*f;i,j,k=int(math.floor(X)),int(math.floor(Y)),int(math.floor(Z))
        if h1(i,j,k,sd+q*7)>n*.46: continue
        sx,sy,sz=i+h1(i,j,k,sd+q*7+1),j+h1(i,j,k,sd+q*7+2),k+h1(i,j,k,sd+q*7+3);m=f/math.sqrt(sx*sx+sy*sy+sz*sz+1e-9);sx*=m;sy*=m;sz*=m
        a,c,e=sx-i,sy-j,sz-k
        if min(a,c,e)<.2 or max(a,c,e)>.8: continue
        dx,dy,dz=(X-sx)/f,(Y-sy)/f,(Z-sz)/f;d=math.sqrt(dx*dx+dy*dy+dz*dz);lim=.2/f
        if d>lim: continue
        mag=h1(i,j,k,sd+q*7+4);mag=am*(.13+mag**6*3.2);sg=max(px*.62,.00030);v=mag*math.exp(-d*d/(2*sg*sg))*min(1.,(.0009/sg)**.5+.35)
        ed=1-d/lim;v+=mag*.02*ed*ed*(sg/(d+sg))**1.6*2
        if q==0 and mag>1.2:
            u=dx/max(1e-6,math.sqrt(max(1e-9,1-sx*sx/f/f)));sp=math.exp(-abs(u)/(sg*.55))+math.exp(-abs(dy)/(sg*.55));v+=mag*.10*sp*ed**4
        t=h1(i,j,k,sd+q*7+5)
        if t<warm: r+=v;g+=v*.66;b+=v*.40
        elif t<.72: r+=v*.88;g+=v*.93;b+=v
        else: r+=v*.58;g+=v*.74;b+=v
    return r,g,b
# ------------------------------------------------------------------ clouds of gas
@njit(**K)
def dens(s,x,y,z,L,hi):   # glowing gas, dark dust, colour mixer
    cap=7.5 if hi else 2.6
    if s==0:
        wx,wy,wz=fb(x*1.5,y*1.5,z*1.5,3,11),fb(x*1.5+7,y*1.5,z*1.5,3,12),fb(x*1.5,y*1.5+9,z*1.5,3,13);X,Y,Z=x+wx*.50,y+wy*.50,z+wz*.50
        n=fb(X*2.3,Y*2.3,Z*1.5,oc(L,2.3,cap),21,.54);a=x*.80+y*.60;c=-x*.60+y*.80+.015;band=math.exp(-(c*c)/.032-(a-.08)**2/.40);far=.55*math.exp(-((x+.62)**2)/.30-(y-.05)**2/.35)+.42*math.exp(-((x-.95)**2)/.25-(y-.1)**2/.3)+.20*math.exp(-((x+.20)**2)/.05-(y-.06)**2/.04)
        r=rd(X*3.1+3,Y*3.1,Z*1.3,oc(L,3.1,cap+1),31,.60);g0=n*1.35+band*.72+far*.78-.24;gas=ss(0.,.85,g0);gas=gas*(.16+1.75*ss(.25,1.,r)*(.45+.55*gas))
        dk=fb(X*3.3+5,Y*3.3,Z*1.5,oc(L,3.3,cap+1),41,.58)*1.5+.30*band+.12*far+(r-.6)*.30-.16;dust=ss(0.,.55,dk)*1.5
        return gas*1.1,dust,fb(x*1.3,y*1.3+4,z*1.3,2.5,51)*1.7
    if s==3:
        wx,wy=fb(x*2.2,y*2.2,z*2.2,3,61),fb(x*2.2+5,y*2.2,z*2.2,3,62);n=fb(x*5+wx*1.2,y*3.4+wy*1.1,z*3,oc(L,5,cap+1),63,.60)+.20*(rd(x*9+wx*2,y*5+wy*2,z*4,oc(L,9,cap-.5),64,.58)-.55);d=-9.
        for i in range(5):
            px,pz,top,rr,ln=((-.16,1.34,.00,.058,.10),(.085,1.25,.095,.072,.16),(.26,1.42,-.045,.050,-.05),(-.62,1.50,.06,.085,.12),(.80,1.45,.10,.095,-.14))[i]
            h=top-y;cx=px+ln*h+.045*math.sin(y*9+i*2);w=rr*(.55+1.0*max(0.,h)**.8+.35*math.exp(-(h-.035)**2/.0016));e=math.hypot(x-cx,(z-pz)*.9)/w;v=1-e-max(0.,-h)*26;d=max(d,v)
        fl=(-.27+.10*fb(x*2.5,0,z*2.5,3,66)-y)*5.;d=max(d,fl);core=d+n*1.05+wx*.35;dust=ss(.0,.34,core)*11.
        gas=max(0.,.16+.62*fb(x*1.7+wx*.8,y*1.7+wy*.8,z*1.1,oc(L,1.7,cap),67,.56)-.12*abs(y)-.08*abs(x-.1))*(.5+.8*rd(x*3+wx,y*3+wy,z*1.2,oc(L,3,cap),69,.58))+.55*ss(-.42,.0,core)*(1-ss(.0,.22,core))
        return gas,dust,fb(x*1.5+3,y*1.5,z*1.5,3,68)*1.6
    if s==15:
        wx,wy=fb(x*1.7,y*1.7,z*1.7,3,151),fb(x*1.7+5,y*1.7,z*1.7,3,152);X,Y=x+wx*.45,y+wy*.45;a=X*.86+Y*.5;c=-X*.5+Y*.86
        n=fb(a*1.9,c*2.6,z*1.4,oc(L,2.3,cap),153,.54);f=rd(a*1.7+2+wy*.6,c*7.5,z*1.5,oc(L,7,cap-.5),154,.60);e=math.exp(-((x-.03)**2)/.34-(y+.04)**2/.13)
        return ss(0.,.95,n*1.15+f*.35+e*.52-.42)*(.10+1.9*ss(.25,1.1,f)**1.4),max(0.,fb(X*2.1+9,Y*2.1,z*2.1,oc(L,2.1,cap),155,.55)+.1-.25*e)*.8,wx
    return 0.,0.,0.
@njit(**K)
def nebula(s,dx,dy,dz,L,N,ji):
    if s==0: t0,t1,lx,ly,lz,I0,sh=1.0,1.75,.13,.06,1.38,1.,1
    elif s==3: t0,t1,lx,ly,lz,I0,sh=1.0,1.85,.16,.42,1.62,1.,1
    else: t0,t1,lx,ly,lz,I0,sh=.9,1.9,.03,-.03,1.3,1.,0
    dt=(t1-t0)/N;T=1.;r=g=b=0.;SL=((-.055,-.02,1.27,1.0),(.115,-.075,1.33,.8),(.06,.055,1.42,.65),(-.19,-.10,1.40,.6),(.235,.03,1.25,.55),(-.50,.03,1.35,.7),(.66,-.10,1.3,.6))
    for i in range(N):
        t=t0+(i+ji)*dt;x,y,z=dx*t,dy*t,dz*t;gas,du,m=dens(s,x,y,z,L,True);ed=ss(0.,.18,(t-t0))*ss(0.,.2,t1-t);gas*=ed;du*=ed
        if gas+du<.004: continue
        if s==15:
            er=eg=eb=0.
            for k in range(7):
                a,c,e,w=SL[k];q=(x-a)**2+(y-c)**2+(z-e)**2;v=w*(.0035/(q+.0035)+.10*math.exp(-q/.07));er+=v*.28;eg+=v*.52;eb+=v*1.1
            k=gas*8.5;er=er*k+gas*(.035+.10*max(0.,-m));eg=eg*k+gas*.035;eb=eb*k+gas*.13;ext=gas*.9+du*2.2
        else:
            qx,qy,qz=lx-x,ly-y,lz-z;q=qx*qx+qy*qy+qz*qz;qd=math.sqrt(q);od=0.
            for k in range(4):
                u=min(qd,.34)*(.10+.24*k);ga,dd,_=dens(s,x+qx/qd*u,y+qy/qd*u,z+qz/qd*u,L,False);od+=dd*min(qd,.34)*(.24)
            if s==0:
                sdw=math.exp(-od*6.);I=(.055/(q+.055))*sdw;far=math.exp(-q/.9);w=ss(-.25,.45,m-.9*x-.1)
                er=gas*(I*2.6*1.+far*(.10+.34*(1-w)))+du*I*.24;eg=gas*(I*1.10+far*(.06+.16*w))+du*I*.08;eb=gas*(I*1.30+far*(.34+.85*w))+du*I*.12;k=4.2;er*=k;eg*=k;eb*=k;ext=gas*.8+du*7.5
            else:
                sdw=math.exp(-od*1.25)+.05*math.exp(-od*.25);I=.30/(q+.10);w=ss(-.3,.5,m+x*.5)
                gas*=1.45;er=gas*(.10+.08*I)*(.20+.9*w*w)+du*I*sdw*1.25;eg=gas*(.27+.10*I)*(.75+.2*w)+du*I*sdw*.64;eb=gas*(.32+.08*I)*(1.05-.55*w)+du*I*sdw*.30;k=2.1;er*=k;eg*=k;eb*=k;er+=du*.022;eg+=du*.016;eb+=du*.016;ext=gas*.35+du*6.
        a=math.exp(-ext*dt*1.6);w=T*(1-a)/max(ext*1.6,1e-4);r+=er*w;g+=eg*w;b+=eb*w;T*=a
        if T<.012: break
    return r,g,b,T
@njit(**K)
def shell(s,X,Y,L,sz):  # 11: a dying star's shells; 13: an exploded star. X,Y in units of the shell radius
    r=g=b=0.;T=1.;N=90
    if s==11:
        R=1.9;rr=X*X+Y*Y
        if rr>R*R: return 0.,0.,0.,1.
        zz=math.sqrt(R*R-rr);dt=2*zz/N
        for i in range(N):
            z=-zz+(i+.5)*dt;ax=X*.91-z*.41;az=X*.41+z*.91;ay=Y;q=math.sqrt(ax*ax*1.08+ay*ay+az*az*.62);ux,uy,uz=ax/(q+1e-3),ay/(q+1e-3),az/(q+1e-3)
            lo=fb(ux*2.2,uy*2.2,uz*2.2,4,201);ray=rd(ux*5.5+lo,uy*5.5,uz*5.5,oc(L,9,5),203,.55);n=fb(ax*4,ay*4,az*4,oc(L,4*sz,7),205,.55);q2=q+lo*.20
            inn=math.exp(-((q2-.60)/.20)**2)*(.42+1.5*n+.45*ray);shl=math.exp(-((q2-.93+.08*n)/.085)**2)*(.35+1.5*ray+.6*n);out=math.exp(-((q2-1.28)/.24)**2)*(.05+.85*ray*ray)*.55;cen=math.exp(-(q/.42)**2)*.35
            inn=max(0.,inn);shl=max(0.,shl);r+=dt*(inn*.05+shl*1.05+out*.62+cen*.16);g+=dt*(inn*.74+shl*.33+out*.10+cen*.34);b+=dt*(inn*.88+shl*.11+out*.17+cen*.95)
        # knots: little comets of gas pointing away from the star
        ph=math.atan2(Y,X);q=math.sqrt(rr)
        for l in range(2):
            M=61+l*52;c=math.floor(ph/(2*pi)*M);
            for u in range(3):
                h=h1(int(c),u+l*9,0,207);q0=.46+.44*h1(int(c),u+l*9,1,207)**.6;f=ph/(2*pi)*M-c-.5;s_=.10+.10*h;w=abs(f)*q*2*pi/M;tl=q-q0
                if h>.58 and abs(f)<.45: hd=math.exp(-(w*w+tl*tl)/(.0000575*(1+h)));ta=(1. if tl>0 else 0.)*math.exp(-tl/.11)*math.exp(-(w/(.0075+tl*.05))**2);k=(h-.5)*1.3;r+=(hd*1.1+ta*.34)*k;g+=(hd*.50+ta*.12)*k;b+=(hd*.22+ta*.06)*k
        k=.66*(.55+.45*ss(.05,.6,q));return r*k,g*k,b*k,math.exp(-.3*(r+g))
    R=1.35;rr=X*X+Y*Y
    if rr>R*R: return 0.,0.,0.,1.
    zz=math.sqrt(R*R-rr);dt=2*zz/N
    for i in range(N):
        z=-zz+(i+.5)*dt;wx,wy,wz=fb(X*1.7,Y*1.7,z*1.7,3,221),fb(X*1.7+4,Y*1.7,z*1.7,3,222),fb(X*1.7,Y*1.7+8,z*1.7,3,223);ax,ay,az=X+wx*.34,Y+wy*.34,z+wz*.34;q=math.sqrt(ax*ax+ay*ay*1.25+az*az)
        e=math.exp(-((q-.86)/.13)**2)+.30*math.exp(-(q/.62)**4)
        if e<.01: continue
        f=rd(ax*3.1,ay*3.1,az*3.1,oc(L,3.1*sz,7),225,.56);f2=rd(ax*5.2+9,ay*5.2,az*5.2,oc(L,5.2*sz,6),226,.55);v=ss(.42,.95,f)**2*e*3.4;v2=ss(.45,.95,f2)**2*e*2.4;m=ss(-.35,.35,wx*1.4+wz+.3*X);h=.05*e
        r+=dt*(v*(1.25-.85*m)+v2*.9+h*.5);g+=dt*(v*(.20+.50*m)+v2*.34+h*.5);b+=dt*(v*(.16+1.0*m)+v2*.10+h*1.3)
    return r,g,b,1.
# ------------------------------------------------------------------ galaxies
@njit(**K)
def galaxy(dx,dy,dz,px,B,rad,inc,arms,pit,sd,hue,dk):
    R=math.sin(rad*D2R);X,Y,Z=(B[0,0]*dx+B[0,1]*dy+B[0,2]*dz),(B[1,0]*dx+B[1,1]*dy+B[1,2]*dz),(B[2,0]*dx+B[2,1]*dy+B[2,2]*dz)
    if Z<=.2: return 0.,0.,0.,1.
    u,v=X/Z/R,Y/Z/R
    if u*u+v*v>4: return 0.,0.,0.,1.
    ci,si=math.cos(inc*D2R),math.sin(inc*D2R);pxl=px/R;L=-math.log2(pxl);N=30;H=.15;tl=min(1.6,H/max(ci,.06));r=g=b=0.;T=1.
    for i in range(N):
        w=((i+.5)/N*2-1);w=w*abs(w)**.7;dt=.0;t=w*tl+max(-1.5,min(1.5,-v*si/max(ci,.05)));w2=((i+1)/N*2-1);w1=(i/N*2-1);dt=(w2*abs(w2)**.7-w1*abs(w1)**.7)*tl
        y=v*ci-t*si;z=v*si+t*ci;q=math.sqrt(u*u+y*y)+1e-4
        if q>1.7: continue
        th=math.atan2(y,u);n=fb(u*3.2,y*3.2,z*3,oc(L,3.2,7),sd,.56);lw=fb(u*1.6,y*1.6,0,3,sd+20);ph=arms*(th-math.log(q+.03)*pit)+lw*1.3+n*.75
        a=(.5+.5*math.cos(ph))**2.2;ad=(.5+.5*math.cos(ph+.85))**3.;fall=math.exp(-q/.40)*(1-ss(.85,1.45,q+lw*.3));fine=max(0.,.50+n*1.35+.95*fb(u*9,y*9,z*5,oc(L,9,6),sd+80,.62))
        st=fall*math.exp(-abs(z)/.022)*(.10+2.3*a*fine*fine*ss(.06,.2,q))*17;old=fall*math.exp(-abs(z)/.05)*1.1;bq=math.sqrt(q*q+z*z*2.2);bu=math.exp(-bq/.045)*26+math.exp(-bq/.12)*1.9
        kk=max(0.,fb(u*12,y*12,z*6,oc(L,12,7),sd+40,.62)-.06);kn=min(1.6,kk*kk*13)*(.05+1.35*a*a)*fall*math.exp(-abs(z)/.012)*26*ss(.15,.3,q)
        du=dk*(ad*(.25+1.7*max(0.,rd(u*4.2+lw,y*4.2,z*4,oc(L,4.2,6),sd+60,.55)-.15))+.25*max(0.,n))*math.exp(-q/.42)*math.exp(-(z/.013)**2)*58*ss(.02,.12,q)
        A=math.exp(-du*dt);w=T*dt
        r+=w*(st*(.42+.35*hue)+old*1.+bu*1.+kn*1.);g+=w*(st*(.58+.08*hue)+old*.70+bu*.76+kn*.26);b+=w*(st*(1.05-.45*hue)+old*.48+bu*.48+kn*.50);T*=A
    return r,g,b,.25+.75*T
# ------------------------------------------------------------------ worlds
@njit(**K)
def craters(x,y,z,f,sd):   # height added by one size of crater
    X,Y,Z=x*f,y*f,z*f;i0,j0,k0=int(math.floor(X)),int(math.floor(Y)),int(math.floor(Z));h=0.
    for i in range(i0-1,i0+2):
        for j in range(j0-1,j0+2):
            for k in range(k0-1,k0+2):
                if h1(i,j,k,sd)>.34: continue
                a,b,c=i+h1(i,j,k,sd+1)-X,j+h1(i,j,k,sd+2)-Y,k+h1(i,j,k,sd+3)-Z;r=.22+.42*h1(i,j,k,sd+4);d=math.sqrt(a*a+b*b+c*c)/r
                if d<1.5: h+=r*((min(d,1.)**2.6-1)*.55*(1. if d<1 else 0.)+.30*math.exp(-((d-1.)/.16)**2)+(.10*(1-ss(0,.22,d)) if r>.45 else 0.))
    return h/f
@njit(**K)
def height(k,x,y,z,L):
    if k==2:
        w=fb(x*3,y*3,z*3,3,311)*.06;h=fb(x*2,y*2,z*2,oc(L,2,9),312)*.045;f=2.6
        for q in range(5):
            if L<math.log2(f)+2.2: break
            h+=craters(x+w,y+w,z-w,f,320+q*5)*.85;f*=2.15
        return h
    if k==3:   # ice: long cracks and ridges
        wx=fb(x*2,y*2,z*2,4,331)*.35;r=rd(x*2.2+wx,y*2.2-wx,z*2.2,oc(L,2.2,8),332,.58);r2=rd(x*6+wx,y*6,z*6+wx,oc(L,6,6),333,.55);return r*.030+r2*.008+fb(x*9,y*9,z*9,oc(L,9,6),334)*.006
    if k==4: w=fb(x*2.1,y*2.1,z*2.1,4,341)*.5;return rd(x*2.6+w,y*2.6,z*2.6-w,oc(L,2.6,8),342,.55)*-.03+fb(x*5,y*5,z*5,oc(L,5,8),343,.55)*.022
    return fb(x*2.4,y*2.4,z*2.4,oc(L,2.4,9),351,.54)*.03
STM=np.array([[.30,-.36,.88,.20,2.6,1.],[-.50,-.50,.70,.085,-3.,0.],[-.32,-.53,.78,.06,-3.,0.],[.62,.34,.70,.075,3.,0.],[-.15,.42,.89,.10,2.6,2.],[-.72,.16,.67,.07,3,0.],[.10,-.62,.78,.05,-3,0.],[.02,.13,.99,.05,2.5,2.]])
@njit(**K)
def bands(x,y,z,L,sd,storm):   # returns latitude after the wind has stirred it, fine grain, storm tint
    tint=0.;eye=0.
    if storm>0:
        for i in range(STM.shape[0]):
            cx,cy,cz,r,tw,kd=STM[i];m=1/math.sqrt(cx*cx+cy*cy+cz*cz);cx*=m;cy*=m;cz*=m;ex,ey,ez=x-cx,(y-cy)*1.55,z-cz;d=math.sqrt(ex*ex+ey*ey+ez*ez)/r
            if d<3.2:
                a=(tw*math.exp(-d*d*1.1)*2.2+tw*.5*math.exp(-d*d*.25))*(1-ss(1.6,3.2,d));c,s=math.cos(a),math.sin(a);dt=cx*x+cy*y+cz*z;X=x*c+(cy*z-cz*y)*s+cx*dt*(1-c);Y=y*c+(cz*x-cx*z)*s+cy*dt*(1-c);Z=z*c+(cx*y-cy*x)*s+cz*dt*(1-c);x,y,z=X,Y,Z
                w=math.exp(-(d/1.02)**6)
                if kd==1.: tint=max(tint,w)
                elif kd==0.: eye=max(eye,w)
                else: eye=min(eye,-w*.8)
    f=3.2;A=.052
    for q in range(6):
        if L<math.log2(f)+1: break
        e=.35/f;n0=ns(x*f,y*f*2.1,z*f,sd+q);gx=(ns((x+e)*f,y*f*2.1,z*f,sd+q)-n0)/e;gy=(ns(x*f,(y+e)*f*2.1,z*f,sd+q)-n0)/e;gz=(ns(x*f,y*f*2.1,(z+e)*f,sd+q)-n0)/e
        k=A/f;x,y,z=x+(y*gz-z*gy)*k,y+(z*gx-x*gz)*k*.62,z+(x*gy-y*gx)*k;m=1/math.sqrt(x*x+y*y+z*z);x*=m;y*=m;z*=m;f*=1.9;A*=.98
    return y+fb(x*2.5,y*9,z*2.5,4,sd+20)*.018,fb(x*6,y*34,z*6,oc(L,34,5),sd+30,.46),tint,eye
PAL1=np.array([[.20,.28,.52],[.42,.55,.82],[.30,.42,.74],[.66,.76,.92],[.48,.60,.86],[.80,.84,.90],[.58,.68,.88],[.86,.80,.72],[.62,.70,.86],[.90,.88,.84],[.52,.64,.88],[.74,.80,.90],[.38,.50,.80],[.60,.70,.90],[.28,.38,.68],[.18,.25,.48]])**np.array([2.3,1.75,1.15])
PAL2=np.array([[.20,.22,.28],[.42,.40,.40],[.30,.22,.19],[.70,.58,.45],[.48,.25,.14],[.84,.74,.60],[.58,.30,.15],[.92,.86,.74],[.84,.66,.44],[.50,.20,.09],[.90,.80,.66],[.60,.36,.20],[.80,.68,.55],[.36,.25,.20],[.48,.46,.46],[.22,.25,.34]])
@njit(**K)
def pal(P,v): v=min(.9999,max(0.,v))*(P.shape[0]-1);i=int(v);f=v-i;f=f*f*(3-2*f);return P[i,0]+(P[i+1,0]-P[i,0])*f,P[i,1]+(P[i+1,1]-P[i,1])*f,P[i,2]+(P[i+1,2]-P[i,2])*f
@njit(**K)
def ring1(q,L,k):   # how solid the ring is at q planet radii, and its tint
    if k==0 or q<1.28 or q>2.42: return 0.,0.
    n=0.;a=.5;f=9.
    for i in range(9):
        if L<math.log2(f)+.8: break
        n+=a*ns(q*f,.5,.5,401+i)*(1 if i%2 else 1.3);a*=.72;f*=2.07
    v=.62+n*.95;v*=ss(1.28,1.40,q)*.9+.1;v*=.35+.65*ss(1.48,1.53,q);v*=1-.97*math.exp(-((q-1.985)/.034)**4);v*=1-.85*math.exp(-((q-2.235)/.011)**4);v*=1-ss(2.36,2.42,q)
    return min(.97,max(0.,v)),n
@njit(**K)
def world(dx,dy,dz,px,az,el,rad,kind,sx,sy,sz,ar,ag,ab,M,ringk,cr,cg,cb,T0,L0):
    """a lit sphere with air and maybe rings, over colour c; sun and M are in the sphere's own right/up/toward-us frame"""
    B=basis(az,el,0.);X=B[0,0]*dx+B[0,1]*dy+B[0,2]*dz;Y=B[1,0]*dx+B[1,1]*dy+B[1,2]*dz;Z=-(B[2,0]*dx+B[2,1]*dy+B[2,2]*dz);R=math.sin(rad*D2R);D=1/R   # planet radius 1, we sit at (0,0,D)
    if Z>-.05: return cr,cg,cb,T0
    b_=Z*D;cc=D*D-1;disc=b_*b_-cc;imp=math.sqrt(max(0.,D*D-b_*b_));pr=px*D;L=-math.log2(pr);cov=min(1.,max(0.,(1-imp)/pr+.5)) if disc<3 else 0.;tp=-b_-math.sqrt(max(0.,disc))
    nx,ny,nz_=M[1,0],M[1,1],M[1,2];den=X*nx+Y*ny+Z*nz_;rt=-D*nz_/den if abs(den)>1e-5 else -1.;ro=rq=0.;rl=0.
    if ringk>0 and rt>0:
        hx,hy,hz=X*rt,Y*rt,D+Z*rt;q=math.sqrt(hx*hx+hy*hy+hz*hz);ro,rn=ring1(q,L,ringk)
        if ro>0:
            d=hx*sx+hy*sy+hz*sz;im=math.sqrt(max(0.,q*q-d*d));lit=1. if d>0 else ss(.97,1.02,im);ph=.62+.38*max(0.,-(X*sx+Y*sy+Z*sz));rl=lit*ph*1.25+.012
            g_=ss(-.5,.6,rn);rr,rg,rb=rl*(.80+.16*g_),rl*(.70+.16*g_),rl*(.60+.20*g_)
    def_back=rt>tp or cov<=0
    if ro>0 and def_back: cr=cr*(1-ro)+rr*ro*(.35+.65*ro);cg=cg*(1-ro)+rg*ro*(.35+.65*ro);cb=cb*(1-ro)+rb*ro*(.35+.65*ro);T0*=1-ro
    mu=0.
    if imp>=1 and ar+ag+ab>0:   # the glow of air above the edge
        t=-b_;ex,ey,ez=X*t/imp,Y*t/imp,(D+Z*t)/imp;s=ex*sx+ey*sy+ez*sz;h=imp-1;hs=.011+.007*(kind>=3);v=math.exp(-h/hs)*1.15+math.exp(-h/(hs*4.5))*.20;v*=ss(-.42,.55,s)*(1+2.2*max(0.,(X*sx+Y*sy+Z*sz))**8*1.);w=ss(.35,-.25,s);cr+=v*(ar*(1-w)+1.0*w);cg+=v*(ag*(1-w)+.42*w);cb+=v*(ab*(1-w)+.16*w)
    if cov>0:
        x,y,z=X*tp,Y*tp,D+Z*tp;m=1/math.sqrt(x*x+y*y+z*z);x*=m;y*=m;z*=m;nl=x*sx+y*sy+z*sz;vw=-(x*X+y*Y+z*Z);u,v,w=M[0,0]*x+M[0,1]*y+M[0,2]*z,M[1,0]*x+M[1,1]*y+M[1,2]*z,M[2,0]*x+M[2,1]*y+M[2,2]*z;er=eg=eb=0.;sp=0.;foot=-math.log2(pr/max(vw,.06)**.5)
        if kind<=1:
            la,fi,ti,ey_=bands(u,v,w,foot,500 if kind==0 else 540,kind);a,g,b=pal(PAL1 if kind==0 else PAL2,.5+la*.52+fi*(.026 if kind==0 else .030));k=1+fi*.30;a*=k;g*=k;b*=k
            if kind==1:
                a+=(.78*k-a)*ti*.72;g+=(.30*k-g)*ti*.80;b+=(.15*k-b)*ti*.85;e=max(0.,ey_)*.62;a+=(1.0*k-a)*e;g+=(.95*k-g)*e;b+=(.88*k-b)*e;e=max(0.,-ey_);a*=1-.45*e;g*=1-.55*e;b*=1-.60*e
            dl=ss(-.08,.30,nl)*max(0.,nl*.9+.10)
        else:
            e=max(.0006,pr*1.1);h0=height(kind,u,v,w,foot);hx=(height(kind,u+e,v,w,foot)-h0)/e;hy=(height(kind,u,v+e,w,foot)-h0)/e;hz=(height(kind,u,v,w+e,foot)-h0)/e;d=hx*u+hy*v+hz*w;hx-=d*u;hy-=d*v;hz-=d*w
            bs=(0.,0.,1.0,1.1,1.5,.9)[kind];nu,nv,nw=u-hx*bs,v-hy*bs,w-hz*bs;m=1/math.sqrt(nu*nu+nv*nv+nw*nw);su,sv,sw=M[0,0]*sx+M[0,1]*sy+M[0,2]*sz,M[1,0]*sx+M[1,1]*sy+M[1,2]*sz,M[2,0]*sx+M[2,1]*sy+M[2,2]*sz;bl=(nu*su+nv*sv+nw*sw)*m;dl=max(0.,bl)*ss(-.10,.10,nl)
            if kind==2: k=.52+h0*2.4+.16*fb(u*3,v*3,w*3,5,361);a,g,b=k,k*.93,k*.86
            elif kind==3:
                r=ss(.006,.032,h0);k=fb(u*3.5,v*3.5,w*3.5,oc(foot,3.5,7),371);a,g,b=.60+.28*r+.12*k,.78+.16*r+.08*k,.92+.08*r;cz=ss(.010,-.012,h0);a*=1-.62*cz;g*=1-.38*cz;b*=1-.14*cz;rs=ss(.05,.45,fb(u*2.2+4,v*2.2,w*2.2,5,373))*.35;g*=1-rs*.45;b*=1-rs*.62
                c=ss(.10,.60,fb(u*3+.6*fb(u*5,v*5,w*5,4,375),v*6,w*3,oc(foot,4,8),376,.58)+.10);a+=(1-a)*c*.8;g+=(1-g)*c*.8;b+=(1-b)*c*.8;dl=dl*(1-c*.6)+c*.6*max(0.,nl*.9+.06)*ss(-.1,.1,nl)
            elif kind==4:
                k=.055+.05*fb(u*4,v*4,w*4,oc(foot,4,7),381)+h0*.5;a,g,b=k*1.1,k*.95,k*.92;wv=fb(u*2.1,v*2.1,w*2.1,4,341)*.5;c=rd(u*2.6+wv,v*2.6,w*2.6-wv,oc(foot,2.6,8),342,.55);hot=ss(.50,1.02,c+.30*fb(u*1.4,v*1.4,w*1.4,3,383));pool=ss(.22,.60,fb(u*1.9+3,v*1.9,w*1.9,oc(foot,1.9,7),385,.52)+.0)*(.35+.65*ss(.3,.8,rd(u*9,v*9,w*9,oc(foot,9,5),387)));q=hot**2.2+pool*.55;er=q*3.4+hot*.22;eg=q*q*1.35+q*.34;eb=q*q*q*.35
            else:
                h=h0/.03+.02;sea=ss(.16,.13,h);c1=ss(.13,.30,h);c2=ss(.35,.75,h);a=.30*(1-c1)+.085*c1;g=.27*(1-c1)+.145*c1;b=.17*(1-c1)+.055*c1;a+=(.40-a)*c2;g+=(.34-g)*c2;b+=(.27-b)*c2;po=ss(.80,.88,abs(v)+.07*fb(u*5,v*5,w*5,5,391));a+=(.92-a)*po;g+=(.95-g)*po;b+=(1-b)*po;sea*=1-po
                sh=ss(-.28,.14,h);a+=(.008+.045*sh**3-a)*sea;g+=(.045+.17*sh**3-g)*sea;b+=(.13+.20*sh**3-b)*sea;q=u*0.
                # clouds, stirred round a few low-pressure centres
                U,V,W=u,v,w
                for q in range(4):
                    cx,cy,cz,r_,tw=((.30,.30,.90,.34,3.6),(-.52,-.20,.83,.30,-3.4),(.66,-.42,.62,.26,-3.),(-.20,.62,.76,.26,3.))[q];d=math.sqrt((U-cx)**2+(V-cy)**2+(W-cz)**2)/r_
                    if d<2.6: aa=tw*math.exp(-d*1.9)*(1-ss(1.5,2.6,d));c,s=math.cos(aa),math.sin(aa);dt=cx*U+cy*V+cz*W;U,V,W=U*c+(cy*W-cz*V)*s+cx*dt*(1-c),V*c+(cz*U-cx*W)*s+cy*dt*(1-c),W*c+(cx*V-cy*U)*s+cz*dt*(1-c)
                wp=fb(U*3,V*3,W*3,4,393)*.30;c=fb(U*2.3+wp,V*4.2+wp,W*2.3,oc(foot,3,9),394,.60);c=ss(.06,.55,c+.10*math.cos(V*9));H_=max(0.,(x*(sx-X)+y*(sy-Y)+z*(sz-Z))/math.sqrt((sx-X)**2+(sy-Y)**2+(sz-Z)**2));sp=sea*(1-c)*(H_**70*.20+H_**14*.07)*(1+.8*fb(u*30,v*30,w*30,oc(L,30,4),399))*ss(0,.1,nl)
                dl=dl*(1-sea)+sea*max(0.,nl)*ss(-.1,.1,nl);cl=max(0.,nl*.95+.05)*ss(-.1,.12,nl);a=a*(1-c)*dl+c*.96*cl;g=g*(1-c)*dl+c*.97*cl;b=b*(1-c)*dl+c*1.*cl;dl=1.
        if ringk>0:   # the rings' shadow across the clouds
            d=sx*nx+sy*ny+sz*nz_;t=-(x*nx+y*ny+z*nz_)/d if abs(d)>1e-4 else -1.
            if t>0: q=math.sqrt((x+sx*t)**2+(y+sy*t)**2+(z+sz*t)**2);o,_=ring1(q,min(L,7.),ringk);dl*=1-.88*o
        tw=ss(.34,.02,nl)*ss(-.16,.02,nl) if kind!=2 else 0.;amb=.006;S=1.30 if kind==0 else 1.12 if kind==1 else 1.35 if kind==5 else 1.75
        a,g,b=(a*(dl*(1-.0*tw)+amb)*S+er,g*(dl*(1-.32*tw)+amb)*S+eg,b*(dl*(1-.55*tw)+amb*1.6)*S+eb);a+=sp*1.;g+=sp*.94;b+=sp*.82
        if kind!=2: f=min(1.,(1-vw)**3.2*.95+.045)*ss(-.22,.35,nl)*(1. if kind!=4 else .7);w=ss(.30,-.12,nl)*.8;a+=f*(ar*(1-w)+.95*w)*1.15;g+=f*(ag*(1-w)+.40*w)*1.15;b+=f*(ab*(1-w)+.18*w)*1.15
        cr=cr*(1-cov)+a*cov;cg=cg*(1-cov)+g*cov;cb=cb*(1-cov)+b*cov;T0*=1-cov
    if ro>0 and not def_back: cr=cr*(1-ro)+rr*ro;cg=cg*(1-ro)+rg*ro;cb=cb*(1-ro)+rb*ro;T0*=1-ro
    if kind==5 and imp<1.07:   # curtains of aurora round the poles
        e=1.055;d2=b_*b_-(D*D-e*e)
        if d2>0:
            a0=-b_-math.sqrt(d2);a1=tp if cov>.5 else -b_+math.sqrt(d2);N=44;dt=(a1-a0)/N
            for i in range(N):
                t=a0+(i+.5)*dt;x,y,z=X*t,Y*t,D+Z*t;q=math.sqrt(x*x+y*y+z*z);h=(q-1)/.055
                if h<0 or h>1: continue
                u,v,w=(M[0,0]*x+M[0,1]*y+M[0,2]*z)/q,(M[1,0]*x+M[1,1]*y+M[1,2]*z)/q,(M[2,0]*x+M[2,1]*y+M[2,2]*z)/q
                if v<.6: continue
                ln=v-.86+.055*fb(u*3,0,w*3,4,395);f=math.exp(-(ln/.013)**2)+.5*math.exp(-((ln-.05)/.009)**2);ry=.35+1.1*rd(u*16,0.,w*16,oc(L,16,4),397);dk=ss(.30,-.12,x*sx+y*sy+z*sz)/1.;k=f*ry*dk*dt*15*math.exp(-h*2.2)*ss(0,.08,h);cr+=k*(.10+.9*h);cg+=k*(1.-.8*h);cb+=k*(.42+.5*h)
    return cr,cg,cb,T0
@njit(**K)
def sun(dx,dy,dz,px,az,el,rad,cr,cg,cb,k,sd):   # a boiling star: cells, dark spots, loops of fire at the edge, streamers
    B=basis(az,el,0.);X=B[0,0]*dx+B[0,1]*dy+B[0,2]*dz;Y=B[1,0]*dx+B[1,1]*dy+B[1,2]*dz;Z=B[2,0]*dx+B[2,1]*dy+B[2,2]*dz
    if Z<.1: return 0.,0.,0.,1.
    R=math.tan(rad*D2R);X=X/Z/R;Y=Y/Z/R;q=math.sqrt(X*X+Y*Y);L=-math.log2(px/R);cov=min(1.,max(0.,(1-q)*R/px+.5));r=g=b=0.
    if cov>0:
        z=math.sqrt(max(0.,1-q*q));wx=fb(X*3,Y*3,z*3,4,sd)*.3;n=rd(X*7+wx,Y*7-wx,z*7,oc(L,7,6),sd+5,.55);big=fb(X*2+wx,Y*2,z*2,4,sd+9);ed=fb(X*5,Y*5,z*5,oc(L,5,6),sd+11);spot=ss(.34,.46,fb(X*2.6+1.3,Y*2.6,z*2.6,4,sd+12)+.10*ed);lim=.30+.70*math.sqrt(z);v=k*lim*(.50+.62*n+.45*big)*(1-.86*spot);v=max(v,.03*k);fa=ss(.50,.9,n+big*.5)*(1-z*.7)*k*.5*(1-spot)
        r+=cov*(v*cr+fa);g+=cov*(v*cg*(.70+.45*min(1.4,v/k))+fa*.9);b+=cov*(v*cb*(.55+.6*min(1.4,v/k))+fa*.7)
    if q>.97:
        h=q-1;a=math.atan2(Y,X);u,w=X/q,Y/q;st=.35+1.3*max(0.,fb(u*3.1,w*3.1,h*.35,4,sd+30)+.25);c=(math.exp(-h*3.2)*.34+math.exp(-h*.85)*.13)*st*k*.34*(1-ss(4.,7.,q));p=rd(u*4.5+h*2,w*4.5,h*5+2,oc(L,5,6),sd+40,.56)*math.exp(-max(0.,h)*13)*ss(.05,.5,fb(u*2.3,w*2.3,1,3,sd+50)+.22);o=1-cov;r+=o*(c*cr+p*k*.62*1.);g+=o*(c*cg+p*k*.62*(.30+.3*cg));b+=o*(c*cb+p*k*.62*(.10+.5*cb))
    return r,g,b,1-cov
# ------------------------------------------------------------------ the black hole, by bending each ray of light
@njit(**K)
def hole(dx,dy,dz,px):
    az,el,D=2.,-3.5,54.;B=basis(az,el,.22);X=B[0,0]*dx+B[0,1]*dy+B[0,2]*dz;Y=B[1,0]*dx+B[1,1]*dy+B[1,2]*dz;Z=B[2,0]*dx+B[2,1]*dy+B[2,2]*dz;x,y,z=0.,0.,-D;r=g=b=0.;T=1.;imp=D*math.sqrt(max(0.,1-Z*Z));ti=.115;ci,si=math.cos(ti),math.sin(ti)
    if Z>0 and imp<34:
        cx,cy,cz=y*Z-z*Y,z*X-x*Z,x*Y-y*X;h2=cx*cx+cy*cy+cz*cz;po=y*ci-z*si
        t=D-36.;x+=X*t;y+=Y*t;z+=Z*t;po=y*ci-z*si
        for i in range(420):
            q2=x*x+y*y+z*z;q=math.sqrt(q2)
            if q<1.01: T=0.;break
            if q>38 and i>20: break
            s=min(.9,max(.018,.055*(q-.85)));k=-1.5*h2/(q2*q2*q);X+=x*k*s;Y+=y*k*s;Z+=z*k*s;x0,y0,z0=x,y,z;x+=X*s;y+=Y*s;z+=Z*s;p=y*ci-z*si
            if p*po<0:
                f=po/(po-p);u,v,w=x0+(x-x0)*f,y0+(y-y0)*f,z0+(z-z0)*f;w2=v*si+w*ci;rr=math.sqrt(u*u+w2*w2)
                if 2.9<rr<13.5:
                    ph=math.atan2(w2,u)+ 7.5/math.sqrt(rr)+rr*.10;L=-math.log2(px*D);n=.5+.9*fb(rr*1.5,math.cos(ph)*1.7,math.sin(ph)*1.7,oc(L,1.5,8),601,.62)+.55*fb(rr*5.5,math.cos(ph)*.9,math.sin(ph)*.9,oc(L,5.5,5),605,.6);n=max(0.,n);e=ss(2.9,3.5,rr)*(1-ss(7.5,13.5,rr));op=min(.94,e*(.25+1.1*n))
                    be=math.sqrt(.5/rr)*1.0;m=1/math.sqrt(X*X+Y*Y+Z*Z);ca=(-(X*(-w2)+(Y*si+Z*ci)*u)/rr)*m;dp=math.sqrt(1-be*be)/(1+be*ca);tm=(3.2/rr)**.78*dp;I=tm**2.7*4.6*n*e+tm*.12*e
                    r+=T*I*1.;g+=T*I*min(.95,.34+.46*tm);b+=T*I*min(1.1,.08+.52*tm*tm);T*=1-op
            po=p
            if T<.01: break
    m=1/math.sqrt(X*X+Y*Y+Z*Z);X*=m;Y*=m;Z*=m;return r,g,b,T,B[0,0]*X+B[1,0]*Y+B[2,0]*Z,B[0,1]*X+B[1,1]*Y+B[2,1]*Z,B[0,2]*X+B[1,2]*Y+B[2,2]*Z
# ------------------------------------------------------------------ the sixteen places
def rot(a,b,c):
    ca,sa,cb,sb,cc,sc=math.cos(a),math.sin(a),math.cos(b),math.sin(b),math.cos(c),math.sin(c);Rx=np.array([[1,0,0],[0,cb,-sb],[0,sb,cb]]);Ry=np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]]);Rz=np.array([[cc,-sc,0],[sc,cc,0],[0,0,1]]);return (Rz@Rx@Ry).T.copy()
def nrm(*v): v=np.array(v,float);return tuple(v/np.linalg.norm(v))
# az el rad kind sun(3) air(3) ring  spin,tip,lean
def W_(az,el,rad,kind,s,air,ring=0,r=(0.,0.,0.)): return [az,el,rad,kind,*nrm(*s),*air,ring,*rot(*r).ravel()]
BODY={1:[W_(-26,7,1.1,2,(-.75,.35,.5),(0.,0.,0.),0,(1,0,0)),W_(-9.5,-9.5,.95,2,(-.75,.35,.5),(0.,0.,0.)),W_(2.6,-3.6,6.2,0,(-.72,.40,.52),(.30,.52,1.),1,(.4,.30,-.34)),W_(27,-6,.7,2,(-.75,.35,.5),(0.,0.,0.),0,(2,1,0))],
 7:[W_(-9.5,1.5,1.5,2,(.50,-.06,-.50),(0.,0.,0.),0,(.7,.2,0)),W_(30,4,2.3,2,(.2,-.1,.25),(0.,0.,0.),0,(2.,.5,0)),W_(3,-37,31,3,(.10,.965,-.245),(.38,.68,1.),0,(.3,.5,.1))],
 9:[W_(-24,5,1.3,2,(.8,.3,.35),(0.,0.,0.),0,(1.4,0,0)),W_(3,-4,7.0,4,(.86,.34,-.10),(1.,.36,.12),0,(.5,.2,.2))],
 10:[W_(-10.2,1.6,1.05,2,(-.55,.30,.62),(0.,0.,0.),0,(.2,.1,0)),W_(3.2,-4.2,7.8,5,(-.66,.16,.60),(.26,.52,1.),0,(.9,.42,-.30))],
 12:[W_(-10.5,-8.6,.95,4,(.70,.25,.66),(.6,.4,.2),0,(.3,0,0)),W_(13.5,1.2,.75,2,(.70,.25,.66),(0.,0.,0.),0,(2.3,0,0)),W_(-28,-3,1.4,3,(.70,.25,.66),(.4,.6,1),0,(1,0,0)),W_(2.2,-3.6,7.9,1,(.66,.22,.70),(.95,.74,.50),0,(.15,.10,-.10))]}
GAL={5:[(2,-3.5,10.5,40,2,4.7,701,.0,1.,-.45),(11.8,1.8,.9,62,2,3.9,741,.3,1,.9),(-27,3,2.6,74,2,4.2,721,.35,1.1,.5)],
 14:[(-3.0,-2.0,8.2,36,2,3.3,801,.10,1.1,.5),(8.4,-6.6,5.4,55,2,1.7,821,.35,1.2,-.7)]}
def deep():
    r=np.random.default_rng(88);L=[(-3.5,-1.2,3.4,48,2,4.5,901,.1,1.,.4),(6.6,-7.0,3.0,86.5,2,4.2,911,.45,1.7,-.5),(8.6,1.2,1.7,22,3,2.0,921,.0,1.,.0),(-9.5,-8.6,1.3,66,2,4.5,931,.5,1.,1.2),(-25,1,2.8,58,2,3.9,941,.2,1,.9),(27,-5,2.4,80,2,4.0,951,.4,1.4,.3)]
    for i in range(190): L.append((r.uniform(-60,60),r.uniform(-34,26),.10+r.random()**3*.75,r.uniform(0,86),2,r.uniform(3,5),1000+i*3,r.random(),1.,r.uniform(0,3)))
    return L
GAL[8]=deep()
@njit(parallel=True,**K)
def paint(s,W,H,az,el,hw,he,bod,gal,gb,N,cap):
    out=np.zeros((H,W,4),np.float32);px=2*hw*D2R/W;L=-math.log2(px)
    for j in prange(H):
        for i in range(W):
            dx,dy,dz=dirv(az+(i+.5-W/2)/W*2*hw,el-(j+.5-H/2)/H*2*he);r=g=b=0.;T=1.;sx,sy,sz=dx,dy,dz;den,warm=.75,.22
            if s==0 or s==3 or s==15:
                if cap<2: tl=.122 if s==0 else 0.;r,g,b,T=nebula(s,dx,dy*math.cos(tl)+dz*math.sin(tl),dz*math.cos(tl)-dy*math.sin(tl),L,N,h1(i,j,0,5)*.9+.05)
                warm=.2 if s!=15 else .1
                if cap==1: out[j,i,0]=r;out[j,i,1]=g;out[j,i,2]=b;out[j,i,3]=T;continue
                if s==15 and cap!=2:
                    SL=((-.055,-.02,1.27,1.0),(.115,-.075,1.33,.8),(.06,.055,1.42,.65),(-.19,-.10,1.40,.6),(.235,.03,1.25,.55),(-.50,.03,1.35,.7),(.66,-.10,1.3,.6))
                    for k in range(7):
                        a,c,e,w=SL[k];m=1/math.sqrt(a*a+c*c+e*e);a=dx-a*m;c=dy-c*m;e=dz-e*m;q=math.sqrt(a*a+c*c+e*e)
                        if q<.13: f=1-q/.13;sg=max(.0011,px*.9);v=w*(18*math.exp(-(q/sg)**2)+.55*f*f*(sg/(q+sg))+.9*f**5*(math.exp(-abs(a)/(sg*.5))+math.exp(-abs(c)/(sg*.5)))*.5);r+=v*.62;g+=v*.80;b+=v*1.1
            elif s==6: r,g,b,T,sx,sy,sz=hole(dx,dy,dz,px);den=.9;warm=.35
            elif s==11 or s==13:
                ra=(6.6 if s==11 else 10.5);B=basis(2.5,-3.7,.35 if s==11 else -.2);X,Y,Z=B[0,0]*dx+B[0,1]*dy+B[0,2]*dz,B[1,0]*dx+B[1,1]*dy+B[1,2]*dz,B[2,0]*dx+B[2,1]*dy+B[2,2]*dz;R=math.tan(ra*D2R)
                if Z>.3:
                    X/=Z*R;Y/=Z*R;r,g,b,T=shell(s,X,Y,L-math.log2(1/R)*0,1/R)
                    if s==13: k=1.15;r*=k;g*=k;b*=k
                    if s==11: q=math.sqrt(X*X+Y*Y);sg=max(.011,px/R*.9);v=14*math.exp(-(q/sg)**2)+.9*math.exp(-q/.05);r+=v*.8;g+=v*.9;b+=v
                    else: q=math.sqrt((X-.05)**2+(Y+.02)**2);sg=max(.005,px/R*.8);v=9*math.exp(-(q/sg)**2)+.35*math.exp(-q/.03);r+=v*.7;g+=v*.85;b+=v
            elif s==4:
                den=.45;warm=.35;B=basis(2,-3.7,0.);X,Y,Z=B[0,0]*dx+B[0,1]*dy+B[0,2]*dz,B[1,0]*dx+B[1,1]*dy+B[1,2]*dz,B[2,0]*dx+B[2,1]*dy+B[2,2]*dz
                if Z>.3:
                    a=math.acos(min(1.,Z))/D2R;pr=1/(1+(a/2.1)**2)**1.35
                    for q in range(6):
                        f=(70.,150.,300.,620.,1300.,2700.)[q];rs=px*f<.34;lum=(3.2,1.7,1.0,.62,.36,.2)[q]
                        if not rs: k=pr**1.3*lum*(.30,.30,.30,.16,.10,.06)[q]*(1-ss(6,14,a))*.55;r+=k*1.;g+=k*.76;b+=k*.50;continue
                        X,Y,Z=dx*f,dy*f,dz*f
                        for di in range(4):   # four offset grids hide the cells
                            ox=di*.27;ii,jj,kk=int(math.floor(X+ox)),int(math.floor(Y+ox)),int(math.floor(Z+ox))
                            if h1(ii,jj,kk,451+q*9+di)>pr*(1.0,1.7,2.6,3.2,3.6,3.6)[q]*1.3: continue
                            ax,ay,az_=ii-ox+h1(ii,jj,kk,452+q*9+di),jj-ox+h1(ii,jj,kk,453+q*9+di),kk-ox+h1(ii,jj,kk,454+q*9+di);m=f/math.sqrt(ax*ax+ay*ay+az_*az_);ax*=m;ay*=m;az_*=m
                            e=min(ax+ox-ii,1-ax-ox+ii,ay+ox-jj,1-ay-ox+jj,az_+ox-kk,1-az_-ox+kk)
                            if e<.10: continue
                            d=math.sqrt((X-ax)**2+(Y-ay)**2+(Z-az_)**2)/f
                            if d>e/f: continue
                            sg=max(px*.66,.00022);v=lum*(.25+2.2*h1(ii,jj,kk,455+q*9)**3)*(math.exp(-d*d/(2*sg*sg))*min(1.,(.001/sg)**.4+.25)+.06*(1-d*f/e)**2*sg/(d+sg));t=h1(ii,jj,kk,456+q*9)
                            if t<.50: r+=v;g+=v*.78;b+=v*.50
                            elif t<.72: r+=v;g+=v*.48;b+=v*.26
                            else: r+=v*.66;g+=v*.82;b+=v
                    k=pr**1.5*.16*(1-ss(8,20,a));r+=k;g+=k*.74;b+=k*.46
            elif s==2:
                r2,g2,b2,T=sun(dx,dy,dz,px,8.6,-.6,1.5,.50,.72,1.,9.,870);r1,g1,b1,T1=sun(dx,dy,dz,px,-3.6,-5.0,3.9,1.,.50,.17,3.2,850)
                B=basis(8.6,-.6,.45);X,Y,Z=B[0,0]*dx+B[0,1]*dy+B[0,2]*dz,B[1,0]*dx+B[1,1]*dy+B[1,2]*dz,B[2,0]*dx+B[2,1]*dy+B[2,2]*dz;ga=0.;r,g,b=r2,g2,b2
                if Z>.3:   # a tilted disc of captured gas round the small star
                    u,v=X/D2R,Y/D2R/.20;q=math.sqrt(u*u+v*v)
                    if 1.7<q<6.5 and (v<0 or math.hypot(X,Y)>1.5*D2R):
                        ph=math.atan2(v,u)+q*1.1;n=.55+.9*fb(q*2.2,math.cos(ph)*1.5,math.sin(ph)*1.5,oc(L,60,6),881,.6);e=ss(1.7,2.1,q)*(1-ss(3.2,6.2,q+.6*n));k=max(0.,n)*e*(2.3/q)**1.3*1.9;o=min(.85,e*n*.8);r=r*(1-o)+k*1.;g=g*(1-o)+k*(.50+.5*(2.1/q)**2);b=b*(1-o)+k*(.20+.9*(2.1/q)**3);T*=1-o
                    # the stream
                u,v=az+(i+.5-W/2)/W*2*hw,el-(j+.5-H/2)/H*2*he;bd=99.;bt=0.
                if -3<u<12 and -9<v<4:
                    for k in range(70):
                        t=k/69.;cx=-1.2+t*6.3+t*t*1.1;cy=-2.9+4.6*t-1.55*t*t*t-.9*t*t;d=math.hypot(u-cx,v-cy)
                        if d<bd: bd=d;bt=t
                    wd=.95*(1-bt)**1.6+.20;n=fb(u*2.2+v*.6,v*2.2-u*.6,bt*3,oc(L,130,6),885,.58);n2=rd(bt*5,bd/wd*2.2,u*.4,oc(L,60,5),887,.55);k=math.exp(-(bd/wd*(1+.5*n))**2)*(.30+.9*n2+.5*n)*ss(0,.06,bt)*(1-.35*bt)*1.5;k=max(0.,k);r+=k*1.;g+=k*(.34+.28*bt);b+=k*(.10+.34*bt)
                r=r*T1+r1;g=g*T1+g1;b=b*T1+b1;T*=T1;n=max(0.,fb(dx*2+3,dy*2.6,dz*2,oc(L,2,6),889)+.15);r+=n*.045*T;g+=n*.012*T;b+=n*.016*T;warm=.5
            if gal.shape[0]>0:
                for k in range(gal.shape[0]):
                    G=gal[k];c=gb[k]
                    if c[2,0]*dx+c[2,1]*dy+c[2,2]*dz<math.cos(min(1.4,2.1*G[2]*D2R)): continue
                    a,d,e,t=galaxy(dx,dy,dz,px,c,G[2],G[3],G[4],G[5],int(G[6]),G[7],G[8]);m=1. if G[2]>1.2 else .5;r=r*t+a*m;g=g*t+d*m;b=b*t+e*m;T*=t
                lit=min(1.,(r+g+b)*.9)**.7;a,c,e=stars(dx,dy,dz,px,2.2,.16,1700);a2,c2,e2=stars(dx,dy,dz,px,2.2,.10,2300);lit*=3.4;r+=(a+a2)*lit;g+=(c+c2)*lit;b+=(e+e2)*lit*1.1
                if s==14:   # long tails of stars thrown out by the near miss
                    u,v=az+(i+.5-W/2)/W*2*hw,el-(j+.5-H/2)/H*2*he
                    for q in range(3):
                        P=((-5.,-5.0,-13.,-14.,-31.,0.),(10.5,-7.5,20.,-9.,30.,8.5),(.5,-3.5,3.5,-7.0,6.8,-6.0))[q];bd=99.;bt=0.
                        ox,oy=P[0],P[1]
                        for k in range(1,41):
                            t=k/40.;cx=(1-t)**2*P[0]+2*t*(1-t)*P[2]+t*t*P[4];cy=(1-t)**2*P[1]+2*t*(1-t)*P[3]+t*t*P[5];ex,ey=cx-ox,cy-oy;f=min(1.,max(0.,((u-ox)*ex+(v-oy)*ey)/(ex*ex+ey*ey)));d=math.hypot(u-ox-ex*f,v-oy-ey*f)
                            if d<bd: bd=d;bt=t-(1-f)/40.
                            ox,oy=cx,cy
                        if bd<5: n=fb(u*.55,v*.55,q*3,oc(L,32,7),831,.58);wd=(.55+1.5*bt) if q<2 else .8;k=math.exp(-(bd/wd)**2*(1+.8*n))*max(.0,.62+.75*n)*(.30*(1-bt)**1.1 if q<2 else .22)*ss(0,.1,bt+.02);kn=max(0.,fb(u*1.6,v*1.6,q,oc(L,92,6),841,.6))**1.5*k*4.;r+=k*.62+kn*.55;g+=k*.66+kn*.65;b+=k*.92+kn*1.25
            if cap==3: out[j,i,0]=r;out[j,i,1]=g;out[j,i,2]=b;continue
            n=ss(-.15,.8,fb(sx*1.8,sy*1.8,sz*1.8,4,97+s))
            if s in (1,7,9,10,12,6,4,5,8,14,13,11):
                C=((0.,0.,0.),(.020,.034,.085),(0.,0.,0.),(0.,0.,0.),(.022,.018,.040),(.008,.010,.024),(.030,.020,.022),(.014,.040,.075),(.005,.006,.014),(.060,.018,.016),(.014,.030,.070),(.010,.014,.032),(.045,.026,.034),(.016,.012,.030),(.010,.010,.026),(0.,0.,0.))[s];n2=max(0.,.5+fb(sx*4,sy*4,sz*4,oc(L,4,6),197+s));m=n*(.35+n2);r+=T*C[0]*m;g+=T*C[1]*m;b+=T*C[2]*m
            if s==8: den=.10
            if s==5 or s==14: den=.5
            a,c,e=stars(sx,sy,sz,px,den,warm,s*50+9);r+=a*T;g+=c*T;b+=e*T
            if s==7:   # the sun clearing the edge of the ice
                B=basis(6.3,-5.75,0.);Z=B[2,0]*dx+B[2,1]*dy+B[2,2]*dz;q=math.acos(min(1.,Z))/D2R;B2=basis(3,-37,0.);hz=math.acos(min(1.,B2[2,0]*dx+B2[2,1]*dy+B2[2,2]*dz))/D2R;o=ss(30.96,31.04,hz);v=16*math.exp(-(q/.34)**2)*o+(.75*math.exp(-q/.55)+.20*math.exp(-q/2.8))*(.25+.75*o);X=(B[0,0]*dx+B[0,1]*dy+B[0,2]*dz)/D2R;Y=(B[1,0]*dx+B[1,1]*dy+B[1,2]*dz)/D2R
                for k in range(3): a=k*pi/3+.26;v+=.5*math.exp(-abs(X*math.sin(a)+Y*math.cos(a))/.030)*math.exp(-q/1.3)*(.3+.7*o)
                r+=v;g+=v*.86;b+=v*.68
            for k in range(bod.shape[0]):
                Q=bod[k];r,g,b,T=world(dx,dy,dz,px,Q[0],Q[1],Q[2],int(Q[3]),Q[4],Q[5],Q[6],Q[7],Q[8],Q[9],Q[11:20].copy().reshape(3,3),int(Q[10]),r,g,b,T,L)
            out[j,i,0]=r;out[j,i,1]=g;out[j,i,2]=b;out[j,i,3]=T
    return out
EX={0:1.05,3:1.15,15:1.4,8:1.5,5:1.0,14:1.15,11:1.1,13:1.2,4:1.0,6:1.0,2:.8}
def run(s,W,H,az,el,hw,he,N=72,SSA=1):
    bod=np.array(BODY.get(s,np.zeros((0,20))),float).reshape(-1,20);G=GAL.get(s,[])
    G=[g for g in G if abs(g[0]-az)<hw+2.2*g[2] and abs(g[1]-el)<he+2.2*g[2]];gal=np.array([g[:9] for g in G],float).reshape(-1,9);gb=np.array([basis(g[0],g[1],g[9]) for g in G]).reshape(-1,3,3)
    if s in (0,3,15):
        g=paint(s,W//2,H//2,az,el,hw,he,bod,gal,gb,N,1.);g=cv2.GaussianBlur(g,(0,0),.75);g=cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC);im=np.maximum(0,g[...,:3]);T=np.clip(g[...,3:],0,1)
        im=im+paint(s,W,H,az,el,hw,he,bod,gal,gb,N,2.)[...,:3]*T
        if s==15: im=im+paint(s,W,H,az,el,hw,he,bod,gal,gb,N,3.)[...,:3]
        return np.nan_to_num(im)
    im=paint(s,W*SSA,H*SSA,az,el,hw,he,bod,gal,gb,N,0.)[...,:3]
    if SSA>1: im=cv2.resize(np.minimum(im,24),(W,H),interpolation=cv2.INTER_AREA)
    return np.nan_to_num(im)
def bloom(im,ppd):   # soft glow round anything bright
    b=np.maximum(0,im-.55);b=np.minimum(b,14);o=np.zeros_like(im);H,W=im.shape[:2]
    for sg,k in((.16,.10),(.55,.055),(1.9,.030),(6.,.014)):
        s=sg*ppd;f=max(1,int(s/3));t=cv2.resize(b,(W//f,H//f),interpolation=cv2.INTER_AREA);t=cv2.GaussianBlur(t,(0,0),s/f);o+=cv2.resize(t,(W,H),interpolation=cv2.INTER_LINEAR)*k
    return o
def develop(im,ex):
    x=np.maximum(0,im*ex);l=x@np.array([.3,.55,.15],np.float32);x=x+np.maximum(0,l-2.2)[...,None]*.25;x=x*.85;y=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);y=np.clip(y,0,1);g=y@np.array([.3,.55,.15],np.float32);y=np.clip(g[...,None]+(y-g[...,None])*1.10,0,1);y=y**(1/2.2);return np.clip(y*255+np.random.default_rng(1).random(y.shape[:2]+(1,))*1.2-.1,0,255).astype('u1')
SIGHTS=json.load(open('/home/claude/cabin/src/sights.json'))
if __name__=='__main__':
    mode=sys.argv[1];P=[int(a) for a in sys.argv[2].split(',')] if len(sys.argv)>2 else range(16);OUT='/home/claude/cabin/sky/'
    import os;os.makedirs(OUT,exist_ok=True)
    for s in P:
        t=time.time();fin=mode=='final';W,H=(4096,2208) if fin else (2048,1104);aa=2 if s in BODY or s in(2,6) else 1
        im=run(s,W,H,0,0,115,62,(150 if s==15 else 90) if fin else 56,aa);bl=bloom(im,W/230);ex=EX.get(s,1.);o=Image.fromarray(develop(im+bl,ex))
        if fin: o.save(f'{OUT}{s}.webp',quality=90,method=5)
        else: o.save(f'/home/claude/t/c/d{s}.png')
        print(s,'base',round(time.time()-t),flush=True)
        if mode=='base': continue
        for k,(n,az,el,r,*_) in enumerate(SIGHTS[str(s)]):
            t=time.time();hw,he=3*r,2*r;w,h=(1920,1280) if fin else (480,320);p=run(s,w,h,az,el,hw,he,(170 if s==15 else 90) if fin else 56,aa if not fin or s in BODY else 1)
            mx=(((az-hw)/230+.5)*W,((az+hw)/230+.5)*W);my=((.5-(el+he)/124)*H,(.5-(el-he)/124)*H);mp=np.meshgrid(np.linspace(mx[0],mx[1],w,dtype=np.float32),np.linspace(my[0],my[1],h,dtype=np.float32));q=develop(p+cv2.remap(bl.astype(np.float32),mp[0],mp[1],cv2.INTER_LINEAR),ex);q=Image.fromarray(q)
            if fin: q.save(f'{OUT}{s}_{k}.webp',quality=86,method=5)
            else: q.save(f'/home/claude/t/c/d{s}_{k}.png')
            print('  ',n,round(time.time()-t),flush=True)
