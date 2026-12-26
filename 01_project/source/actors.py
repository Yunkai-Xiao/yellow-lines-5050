"""Toy workshop staff. All meshes are authored here, in the rig's rest space."""
from block_shapes import *
from performance import action, ramp, pulse, contact_weight, NAMES
from rig import Articulation, segments, side_of, looking, finger_layout
from mathutils import Quaternion
import design as P

def animation(ob,prop,f):
    ob.keyframe_insert(data_path=prop,frame=f)
def clamp(a):
    return min(1.,max(0.,a))

def body_mesh(rig,s,d):
    def bind(key,obj):
        obj.name=NAMES[s]+' | '+obj.name
        rig.bind(obj,key)
        return obj
    def torso(item):return bind("Spine",item)
    def head(item):return bind('Head',item)
    main=[P.Signal,P.Marine,P.Scarlet][s]
    skin=[P.Olive,P.Warm,P.Honey][s]
    trim=[P.Moss,P.Navy,P.Brick][s]
    hair=[P.Dark,P.Chocolate,P.Dark][s]
    front=d['front'];side=Z.cross(front)
    q=basis(front)
    base=d['base'];chest=d['chest']
    sp=chest-base
    tall=sp.length
    lean=Z.rotation_difference(sp.normalized())
    qt=lean@q
    fx=lean@front;sz=lean@Z
    bind("Root",orb('Hips',base,(.137,.178,.119),P.Pants,q))
    torso(ring("Coat",base,[(.02,.127,.169),(.061,.136,.18),(.13,.138,.18),(.61*tall,.146,.195),(.91*tall,.147,.205),(tall,.132,.176),(tall+.04,.097,.127)],main,qt,32))
    torso(ring('Belt',base,[(.019,.138,.186),(.066,.143,.192),(.078,.14,.189)],P.Belt,qt))
    torso(hull("Buckle",base+fx*.143+sz*.054,(.014,.083,.047),P.Brush,.008,qt))
    torso(ring('Stripe',base,[(.145,.144,.184),(.185,.146,.188)],P.Band,qt))
    for sign in [-1,1]:
        a=base+sz*.2+side*(.085*sign)+fx*.12
        b=base+sz*(tall-.028)+side*(.085*sign)+fx*.137
        torso(bar("Retroreflector",a,b,.024,P.Band))
        torso(bar("Back strip",a-fx*.24,b-fx*.274,.022,P.Band))
        p=base+sz*.225+fx*.119+side*.08*sign
        torso(hull('Pocket',p,(.029,.093,.067),trim,.009,qt))
        torso(hull('Flap',p+sz*.031+fx*.011,(.018,.098,.024),main,.007,qt))
    torso(rod("Teeth",base+fx*.14+sz*.079,chest+fx*.145,.009,trim))
    torso(hull("Pull",chest+fx*.145-sz*.052,(.015,.021,.045),P.Brush,.004,qt))
    p=base+sz*.34+fx*.135+side*.069
    torso(hull("Badge",p,(.016,.078,.056),P.Label,.005,qt))
    for i in range(2):
        torso(hull("Badge rule",p+fx*.009+sz*(.008-.015*i),(.002,.055-.017*i,.006),trim,0,qt))
    torso(link("Neck",chest-Z*.014,chest+Z*.154,.085,.079,skin))
    torso(ring("Collar",chest,[(.0,.123,.147),(.055,.119,.134),(.073,.103,.114)],trim,q))
    torso(ring("Collar hem",chest,[(.042,.124,.141),(.052,.123,.139)],main,q))
    for h,l in d['limbs'].items():
        code=side_of(d,h)
        def at(name,item):return bind(name+code,item)
        toe=l['foot'];k=l['knee']
        fwd=(front+d['side']*(h*.18)).normalized()
        qa=basis(fwd)
        boot=toe+fwd*.048
        at('Foot',hull('Sole',boot-Z*.072,(.268,.132,.042),P.Shoe,.012,qa))
        at('Foot',hull('Boot',boot-Z*.014,(.264,.127,.112),P.Boot,.032,qa))
        at('Foot',hull('Cap toe',boot+fwd*.083-Z*.017,(.114,.128,.089),P.Tan,.03,qa))
        for j in range(3):
            at('Foot',hull('Lace',boot+fwd*(.018*j-.018)+Z*.043,(.011,.075,.009),P.Twine,.004,qa))
        at('Thigh',link("Thigh",l['hip'],k,.092,.079,P.Pants))
        at('Shin',link("Shin",k,toe+Z*.019,.078,.064,P.Pants))
        at('Shin',orb("Knee pad",k+front*.042,(.051,.071,.083),P.Belt,q))
        at('Shin',rod("Hem",toe.lerp(k,.148),toe.lerp(k,.218),.071,P.Brush))
        at('Shin',rod("Ankle",toe.lerp(k,.061),toe.lerp(k,.148),.07,P.Belt))
        sh,el,hand=l['shoulder'],l['elbow'],l['hand']
        at('Upper arm',link('Sleeve',sh,el,.067,.059,main))
        at('Forearm',link('Cuff',el,el.lerp(hand,.912),.0525,.043,P.Pants))
        at('Forearm',orb("Elbow",el,.066,trim))
        for low,high,ink in ((.26,.425,P.Band),(.46,.495,trim),(.81,.978,trim)):
            at('Upper arm',rod("Arm band",sh.lerp(el,low),sh.lerp(el,high),.0715 if low<.5 else .065,ink))
        glove=P.Amber if s==0 else P.Gloves
        at('Forearm',rod("Glove cuff",hand.lerp(el,.089),hand.lerp(el,.246),.051 if s==0 else .0565,glove))
        at('Forearm',rod("Glove piping",hand.lerp(el,.237),hand.lerp(el,.27),.052 if s==0 else .0575,P.Tan if s==0 else P.Brush))
        at('Hand',orb("Palm"+code,hand,(.055,.053,.058),glove,q))
        for j,(a,b,v) in enumerate(finger_layout(s,h,d,1)):
            width=.0125 if j<4 else .019
            at(f'Digit_{j+1}',link(f"Finger {j+1}"+code,a,b,width,width*.94,glove))
            at(f'Digit_{j+1}',rod('Seam',a.lerp(b,.46),a.lerp(b,.503),width*1.022,P.Tan if s==0 else P.Belt))
    gaze,up=looking(s,1,d)
    lateral=up.cross(gaze)
    qs=Matrix((gaze,lateral,up)).transposed().to_quaternion()
    neck=chest+Z*.087
    center=neck+up*(.131-.008*s)+gaze*.044
    def pos(x=0,y=0,z=0):return center+gaze*x+lateral*y+up*z
    def dot(name,p,r,c):return head(orb(name,p,r,c,qs))
    head(ring('Face',center,[(-.143,.073,.079,.022),(-.118,.11,.111,.014),(-.085,.128,.124,.011),(.014,.132,.131),(.105,.119,.12),(.139,.092,.086),(.15,.054,.046)],skin,qs,32))
    dot("Hair",pos(-.041,0,.043),(.105,.129,.11),hair)
    eyes=[];brows=[]
    for n in [-1,1]:
        dot("Ear",pos(-.008,.126*n,-.008),(.03,.027,.045),skin)
        dot("Ear detail",pos(.005,.145*n,-.006),(.013,.01,.023),P.Cinnamon)
        dot("Sideburn",pos(-.015,.121*n,.036),(.047,.018,.031),hair)
        eye=pos(.126,.046*n,.003)
        eyes.extend([dot("White",eye,(.014,.025,.026),P.Label),
                     dot("Iris",eye+gaze*.01,(.011,.015,.018),P.Dark),
                     dot("Spark",eye+gaze*.02+up*.004,.0046,P.Paper)])
        brow=eye+up*.037-gaze*.003
        tilt=.009 if s else -.004
        ob=head(link("Brow",brow-lateral*.022*n-up*tilt,brow+lateral*.025*n+up*tilt,.01,.012,hair))
        brows.append((ob,n,ob.rotation_quaternion.copy()))
        if s==-1:
            for i in range(3):
                dot('Freckle',pos(.117-.004*i,n*(.062+i*.008),-.031-.006*(i%2)),.0034,P.Tan)
    dot("Nose",pos(.132,0,-.023),(.031,.024,.021),skin)
    if s==1:
        dot("Beard",pos(.038,0,-.098),(.116,.124,.075),hair)
        for n in [-1,1]:
            dot("Whiskers",pos(.121,.024*n,-.054),(.033,.051,.021),hair)
    mouth=dot('Mouth',pos(.15 if s==1 else .131,0,-.079),(.009,.034,.014),P.Dark)
    if s==0:
        head(ring('Hardhat',pos(z=.049),[(0,.163,.144,.006),(.017,.173,.16,.018),(.029,.15,.144),(.10,.136,.128),(.158,.099,.092),(.178,.046,.061)],P.Amber,qs,32))
        head(hull('Crest',pos(z=.196),(.213,.039,.065),P.Amber,.018,qs))
        head(ring("Helmet trim",pos(z=.049),[(.034,.15,.145),(.049,.15,.144)],P.Tan,qs,32))
        head(hull('Lamp base',pos(.143,0,.119),(.037,.081,.058),P.Belt,.011,qs))
        head(rod("Lens",pos(.158,0,.12),pos(.168,0,.12),.021,P.Band))
    elif s==1:
        head(ring("Beanie",pos(z=.06),[(0,.145,.139),(.012,.152,.145),(.063,.152,.145),(.07,.146,.137),(.138,.113,.097),(.161,.04,.056)],P.Navy,qs,32))
        head(ring("Welt",pos(z=.073),[(0,.152,.146),(.012,.152,.146)],main,qs,32))
        for i in range(28):
            t=2*pi*i/28
            dot('Rib',pos(.15*cos(t),.144*sin(t),.102),(.003,.003,.018),P.Rack)
        dot('Button',pos(z=.22),(.025,.025,.012),main)
    else:
        head(ring("Cap",pos(z=.054),[(0,.14,.138),(.076,.141,.139),(.113,.107,.102),(.126,.069,.054),(.133,.028,.027)],main,qs,32))
        dot("Peak",pos(.138,0,.059),(.079,.121,.013),main)
        dot("Button",pos(z=.188),(.016,.016,.012),trim)
        head(hull('Patch',pos(.141,0,.111),(.01,.069,.042),P.Ivory,.007,qs))
    blink={-1:[38,106,201,270,352,409],1:[27,79,164,239,310,388],0:[44,134,218,283,360,421]}[s]
    for f in sorted({1,432}|{a+i for a in blink for i in range(-3,4)}):
        v=max(pulse((f-b+3)/6) for b in blink)
        for o in eyes:
            o.scale.z=1.-.938*v
            animation(o,'scale',f)
    for f in range(1,433,2):
        upset=contact_weight(f,s)
        speech=(pulse((f-8-9*s)/76)+pulse((f-268-26*s)/61)) if s else (pulse((f-166)/74)+pulse((f-301)/68))
        mouth.scale.z=.43+.33*upset+speech*(.92+.63*sin(f*1.08+s))
        mouth.scale.y=1.-.22*speech-.12*upset
        animation(mouth,'scale',f)
        for ob,n,initial in brows:
            soft=ramp(f,257,313) if s else -pulse((f-178)/130)
            ob.rotation_quaternion=Quaternion(gaze,n*(-.47*soft+.071*speech*sin(.33*f)))@initial
            animation(ob,'rotation_quaternion',f)

def cast():
    actors={}
    for s,d in action(1).items():
        layer(NAMES[s]+' | '+{-1:'Outbound',1:'Inbound',0:'Shift lead'}[s])
        rig=Articulation('RIG_'+NAMES[s],segments(d,s,1))
        body_mesh(rig,s,d)
        actors[s]=rig
    layer('Controls | IK palms')
    controls={}
    for s,rig in actors.items():
        for h in [-1,1]:
            side=side_of(action(1)[s],h)
            target=obj('Touch_'+NAMES[s]+side)
            target.empty_display_type='SPHERE';target.empty_display_size=.064
            target.show_in_front=True
            hand=rig.pose['Forearm'+side]
            ik=hand.constraints.new('IK');ik.target=target;ik.name='Hand contact'
            ik.use_stretch=False;ik.chain_count=2;ik.iterations=48
            controls[s,h]=target,ik
    for f in range(1,433):
        for s,d in action(f).items():
            actors[s].key(f,segments(d,s,f))
            for h in [-1,1]:
                target,ik=controls[s,h]
                target.location=d['limbs'][h]['hand']
                animation(target,'location',f)
                ik.influence=contact_weight(f,s)
                animation(ik,'influence',f)
    for rig in actors.values():rig.finish()
    return actors
