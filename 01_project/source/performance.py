"""Grip and hand-off blocking. x follows a loading-bay cross-section, +Y is upstage."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from motion_math import ramp,blend,elbow,pulse,frames
from mathutils import Vector as V
from math import sin,cos,pi,sqrt
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))

NAMES={-1:"Rowan",1:"Bo",0:"Kit"}
def strain(f):
    return ramp(f,85,116)-ramp(f,228,274)

def knock(f):
    return ramp(f,114,130)-ramp(f,135,151)

def cart_advance(f):
    # Kick then coast. The leading face follows the boot up to the hand-off.
    if f<122:return 0.
    if f<125:return .192*(knock(f)-.5)
    t=min(1.,(f-125)/62)
    return .192*(knock(125)-.5)+(.192*6*(11/16)*(5/16)/16)*62*(t-t*t/2)

def contact_weight(f,s):
    if s==0:return ramp(f,220,244)-ramp(f,298,313)
    return ramp(f,90,111)-ramp(f,249,267)

def pose(f,s):
    fight=strain(f)
    approach=ramp(f,29,93)
    drive=pulse((f-113)/34)
    counter=pulse((f-144)/28)
    check=pulse((f-172)/35)
    shift=fight*(.085*sin((f-118)*.11)+.026*sin(.16*f))
    shift+=.074*drive-.115*counter+.067*check
    push=fight*sin((f-115)*.075)
    split=ramp(f,249,335)
    if s==0:
        hurry=ramp(f,178,243)
        through=ramp(f,271,335)
        y=2.26-1.51*hurry-.712*through
        crouch=(ramp(f,207,242)-ramp(f,287,329))
        x=.055*sin(.28*f)*hurry*(1-ramp(f,214,240))
        sprint=(ramp(f,173,187)-ramp(f,228,244))
        run=.021*sin((f-177)*pi/5.5)*sprint
        lean=.067*pulse((f-169)/49)
        point=V((x,y-lean,1.49-.083*crouch+run+.007*sin(.092*f)))
        pelvis=V((x,y+.094*crouch,.946-.052*crouch+run))
        return point,pelvis,-Y,X
    compressed=(ramp(f,70,99)-ramp(f,257,326))
    reach=.94-.614*approach+.908*split+.031*drive-.021*counter+.024*check
    y=s*(.055*(1-approach)+.028*push-.07*split+.027*drive-.028*counter)
    yield_to_load=(drive if s==1 else counter)
    duck=.063*compressed+.032*s*push+.013*abs(push)+.091*yield_to_load+.039*check
    protest=(ramp(f,8,19)-ramp(f,70,93))*sin(.146*f+s)
    breathe=.009*sin(.101*f+.96*s)+.013*protest
    recover=pulse((f-343-6*s)/41)
    center=V((s*reach+shift-.032*protest,y,1.465-.018*s-duck+breathe-.04*recover))
    pelvis=V((s*(reach+.048+.105*compressed)+.45*shift,y,.93-.068*compressed-.02*s*push-.012*recover-.078*yield_to_load-.022*check))
    forward=-s*X
    return center,pelvis,forward,Y

def foot_base(f,s,h):
    center,hip,front,across=pose(f,s)
    if s==0:
        p=hip+X*(h*.157)+Y*(h*.108)
    else:
        p=hip+Y*(h*.157)+X*(.172*h)
        p.x+=.065*s
    p.z=.093
    return p

def phases(s):
    return [(176,242,6,1),(269,338,4,-1)] if s==0 else [(27,95,4,-s),(249,338,5,s)]
def walk(f,s,h):
    p=foot_base(1,s,h)
    for a,b,n,first in phases(s):
        ts=frames(a,b,n)
        for i in range(n):
            if h!=(first if i%2==0 else -first):continue
            if f<=ts[i]:return p,True
            stop=ts[i+1]
            goal=foot_base((stop+ts[i+2])*.5 if i+2<n else b,s,h)
            if f<stop:
                t=(f-ts[i])/(stop-ts[i])
                return p.lerp(goal,blend(t))+Z*(pulse(t)*(.093 if s==0 else .081)),False
            p=goal
    return p,True

def foot(f,s,h):
    p,firm=walk(f,s,h)
    if s==1 and h==1 and 114<f<151:
        return p+Y*(.192*knock(f))+Z*(.053*pulse((f-114)/37)),False
    return p,firm

def stance(f,s):
    shoulder,base,front,width=pose(f,s)
    feet={h:foot(f,s,h)for h in (-1,1)}
    cap=.89
    for h,(p,firm) in feet.items():
        diff=p-base-width*(h*.1)
        base.z=min(base.z,p.z+sqrt(max(.14,cap*cap-diff.x**2-diff.y**2)))
    d=dict(base=base,chest=shoulder,front=front,side=width,limbs={})
    for h,(p,firm) in feet.items():
        hip=base+width*(h*.1)
        knee=elbow(hip,p,front+width*(h*.19),.454,.447)
        d["limbs"][h]=dict(foot=p,firm=firm,knee=knee,hip=hip,shoulder=shoulder+width*(h*.194))
    return d

def fit_arm(body,h,target,guide,mark="free",contact=None):
    limb=body['limbs'][h];joint=limb['shoulder']
    mid=elbow(joint,target,guide,.355,.338)
    limb.update(elbow=mid,hand=target,mode=mark,anchor=contact)

def contact(a,b,k,guide,r):
    axis=(b-a).normalized()
    normal=(guide-axis*guide.dot(axis)).normalized()
    return a.lerp(b,k)+normal*r

def action(f):
    bs={s:stance(f,s) for s in (-1,1,0)}
    grip=contact_weight(f,1)
    check=111<=f<=248
    brake=ramp(f,248,265)-ramp(f,298,313)
    for s in (-1,1):
        b=bs[s];h=s
        start=b['limbs'][h]['shoulder']
        pulse0=ramp(f,21+8*s,48+8*s)-ramp(f,58+6*s,83+6*s)
        loose=start+V((-s*(.166+.12*pulse0),h*.047,-.528+.325*pulse0+.065*pulse0*sin(f*.27)))
        anchor=bs[-s]['chest']+V((s*.165,h*.092,-.055+.018*sin(.124*f)))
        stop=b['chest']+V((-s*.188,.18,-.147))
        # One worker smooths the front of the jacket as the other backs down.
        if s==-1:
            reset=ramp(f,347,365)-ramp(f,384,408)
            own=b['chest']+V((.175,-.098,-.056-.116*ramp(f,362,386)))
            loose=loose.lerp(own,reset)
        hand=loose.lerp(anchor,grip)
        if h==1:hand=hand.lerp(stop,brake)
        fit_arm(b,h,hand,V((.1*s,.88*h,-1.0)),'lapel' if check else 'free',anchor if check else None)
    for s in (-1,1):
        b=bs[s];h=-s
        start=b['limbs'][h]['shoulder']
        gesture=ramp(f,12+7*s,40+7*s)-ramp(f,73,103)
        loose=start+V((-s*(.17+.12*gesture),h*.067,-.525+.378*gesture+.042*gesture*cos(f*.27)))
        opponent=bs[-s]['limbs'][h]
        anchor=contact(opponent['hand'],opponent['elbow'],.42,V((0,h*.52,-1.0)),.103)
        if s==1:
            concede=ramp(f,327,348)-ramp(f,365,394)
            loose=loose.lerp(start+V((-.319,-.139,-.158)),concede)
        hand=loose.lerp(anchor,grip)
        stop=b['chest']+V((-s*.188,.18,-.147))
        if h==1:hand=hand.lerp(stop,brake)
        fit_arm(b,h,hand,V((s*.28,h*.80,-.82)),'sleeve' if check else 'free',anchor if check else None)
    intervene=contact_weight(f,0)
    green=bs[0]
    for h in (-1,1):
        joint=green['limbs'][h]['shoulder']
        rip=sin(.23*f)*(ramp(f,172,190)-ramp(f,212,233))
        idle=joint+V((h*.125,-.15-.162*rip*h,-.52+.072*abs(rip)))
        victim=bs[h]['limbs'][1]
        # Settle on the two outer sleeves, with a short slide during the release.
        touch=contact(victim['shoulder'],victim['elbow'],.46,V((-.29*h,1,.34)),.117)
        guard=joint+V((h*.387,-.168,-.183))
        out=ramp(f,295,308)-ramp(f,369,423)
        hand=idle.lerp(guard,out).lerp(touch,intervene)+Y*(.052*pulse((f-228)/16)+.021*pulse((f-298)/9))
        active=244<=f<=298
        fit_arm(green,h,hand,V((h*.6,.31,-1)),'stop' if active else 'free',touch if active else None)
    return bs
