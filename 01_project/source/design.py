"""Warm steel, matte workwear and a cold loading bay at the end of the shift."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from performance import action,ramp,blend,cart_advance
from block_shapes import *
def paints():
    palette={
        "Tarmac":"242f39","Rack":"19455f","Frame":"c75a21","Ivory":"ebdabb",
        "Warm":"e4a56c","Honey":"d98754","Olive":"9f573e","Cardboard":"b67a44","Label":"efeed9",
        "Scarlet":"d63222","Marine":"237abe","Signal":"82b13c","Pants":"293549",
        "Tan":"7c4724","Dark":"232027","Gloves":"303f4a","Boot":"432c23","Floor":"58636e",
        "Shoe":"252832","Belt":"242e3c","Band":"e5f6d5","Amber":"faae20","Brush":"94a6b0",
        "Sky":"365668","Door":"253b4a","Tag":"e8c077","Chocolate":"5e3023","Pallet":"9a6743",
        "Navy":"164e73","Moss":"446531","Brick":"881f13","Paper":"fff6e2","Twine":"b7926d",
        "Cinnamon":"b46549","Bolt":"8b9fad","Blacktop":"20252f","Duct":"506875"}
    for name,col in palette.items():
        globals()[name]=coat(name,col,.39 if name in ('Belt','Rack')else .49 if name=='Floor' else .66,.53 if name in ('Brush','Bolt')else 0.)
    for mat in (Floor,Cardboard,Pallet,Marine,Scarlet,Signal,Door,Amber,Brush):
        nodes=mat.node_tree.nodes
        wires=mat.node_tree.links
        shader=nodes['Principled BSDF']
        tc=nodes.new('ShaderNodeTexCoord');tc.location=(-870,95)
        tex=nodes.new('ShaderNodeTexNoise');tex.location=(-655,75)
        tex.inputs['Scale'].default_value=(9 if mat==Floor else 47 if mat==Pallet else 120)
        tex.inputs['Detail'].default_value=2
        wires.new(tc.outputs['Object'],tex.inputs['Vector'])
        bump=nodes.new('ShaderNodeBump');bump.location=(-345,30)
        bump.inputs['Strength'].default_value=.36 if mat==Floor else .23
        bump.inputs['Distance'].default_value=.0028 if mat==Floor else .0011
        wires.new(tex.outputs['Fac'],bump.inputs['Height'])
        wires.new(bump.outputs['Normal'],shader.inputs['Normal'])
    shader=Paper.node_tree.nodes['Principled BSDF']
    shader.inputs['Emission Color'].default_value=(1.,.71,.4,1.)
    shader.inputs['Emission Strength'].default_value=2.3
def depot():
    layer("Depot | Aisle 06")
    hull("Bay",(0,0,-.061),(10,20,.12),Floor,.0)
    for k in (-2,-1,1,2):
        hull("Joint",(k*1.73,0,.001),(.012,20,.002),Tarmac,0)
        hull("Joint",(0,k*2.36,.001),(10,.012,.002),Tarmac,0)
    for side in [-1,1]:
        hull("Lane",(side*.63,0,.0005),(.071,20,.001),Amber,.0)
        hull("Protector",(side*2.04,0,.09),(.09,20,.18),Frame,.025)
        for x in (2.27,3.13):
            x=side*x
            for y in (-2.2,-.14,1.92,3.98,6.04,8.10):
                hull('Pillar',(x,y,1.95),(.08,.095,3.9),Rack,.008)
                hull('Foot',(x,y,.235),(.14,.15,.47),Amber,.015)
                hull('Black',(x,y,.327),(.145,.155,.12),Dark,.005)
                if abs(x)<2.4:
                    for z in (.59,1.25,1.6,2.51,2.84,3.5):
                        rod('Pin',(x-side*.04,y,z),(x-side*.051,y,z),.011,Bolt)
            for z in (.29,1.43,2.67,3.77):
                hull("Girder",(x,2.94,z),(.086,10.39,.096),Frame,.012)
        for z in (.29,1.43,2.67):
            for j in range(5):
                y=-1.17+j*2.06
                hull("Shelf",(2.7*side,y,z),(.88,1.95,.045),Tarmac,.01)
                for h in range(3):
                    if (j*2+int(4*z)+h)%7==0:continue
                    t=.45+.073*((2*j+h+int(z)+side)%4)
                    p=V((2.68*side,y+(h-1)*.625,z+.035+t/2))
                    kraft=Warm if (h+j+int(z))%3 else Cardboard
                    hull("Crate",p,(.708,.569,t),kraft,.018)
                    hull('Seal',p,(.711,.082,t+.007),Tag,.003)
                    hull('Label',p-X*.358*side+Y*.12+Z*.04,(.007,.132,.086),Label,.002)
                    for q in range(3):
                        hull("Barcode",p-X*.365*side+Y*(.09+.022*q)+Z*.04,(.005,.009,.037+q*.009),Tarmac,0)
                bar("Brace",(2.25*side,y-.92,z-.015),(3.1*side,y-.92,z-.015),.05,Brush)
        for k in range(15):
            hull("Safety stud",(side*1.85,k*.555-2.1,.003),(.045,.21,.003),Ivory,.0)
    hull("Door",(0,8.31,2.21),(8,.12,4.42),Door,.01)
    for i in range(14):
        hull("Shutter",(0,8.19,.12+i*.253),(3.41,.133,.232),Sky,.012)
    for j in [-1,1]:
        hull("Tower",(j*1.8,8.09,1.77),(.15,.33,3.54),Rack,.016)
        for i in range(9):
            hull("Chevrons",(j*1.8,7.93,.23+i*.39),(.155,.045,.135),Amber,.009)
    for k in range(4):
        hull("Truss",(0,-.8+k*2.6,3.77),(5.2,.07,.13),Tarmac,.01)
        for i in [-1,1]:
            hull("Strip",(i*.83,-.8+k*2.6,3.65),(.7,.12,.081),Paper,.012)
    for sign in [-1,1]:
        hull("Side wall",(sign*3.4,2.,2.36),(.1,19,4.72),Door,.0)
        for j in range(28):
            x=sign*1.93
            hull("Edge",(x,(j-9)*.42,.081),(.03,.19,.09),Tarmac,.013)
    hull("Ceiling",(0,2,4.65),(8,20,.14),Tarmac,0)
    for x in [-2.61,-1.96,1.96,2.61]:
        rod("Pipe",(x,-6,4.06),(x,8.22,4.06),.062,Brush)
    # Stencil without typefaces. The rolling door carries the depot number.
    for k,n in enumerate(('abcdef','acdefg')):
        x=-.29+.58*k
        for code,dx,dz,w,h in [
            ('a',0,.37,.42,.079),('b',.19,.18,.071,.32),
            ('c',.19,-.18,.071,.32),('d',0,-.37,.42,.079),
            ('e',-.19,-.18,.071,.32),('f',-.19,.18,.071,.32),('g',0,0,.42,.079)]:
            if code in n:hull("Bay plate",(x+dx,8.112,2.46+dz),(w,.016,h),Duct,.004)
    for sign in [-1,1]:
        for j in range(4):
            hull("Floodlight",(sign*1.36,8.085,3.67-j*.127),(.129,.064,.068),Paper,.012)
        for j in (0,2,4):
            hull('Shelf tag',(sign*2.186,-1.87+2.06*j,1.43),(.014,.29,.11),Ivory,.004)
            for n in range(4):
                hull('Pip',(sign*2.177,-1.96+2.06*j+n*.054,1.43),(.006,.024,.053),Tarmac,0)
    # The lens emerges between two short piles of unladen pallets.
    layer('Depot | Pallets')
    for sign in [-1,1]:
        for k in range(5 if sign<0 else 4):
            c=V((sign*(1.08+.035*sin(2*k)), -4.94+.023*k, .012+.181*k))
            for dx in [-.46,0,.46]:
                hull("Stringer",c+X*dx+Z*.077,(.106,.91,.113),Cardboard,.006)
                hull("Runner",c+X*dx+Z*.013,(.13,.92,.026),Pallet,.006)
            for j in range(7):
                p=c+Y*(j-3)*.135+Z*.154
                hull("Deck",p,(1.126,.110,.049),Pallet if (k+j)%3 else Cardboard,.007)
                for dx in [-.46,.46]:rod('Nail',p+X*dx+Z*.024,p+X*dx+Z*.026,.009,Dark)

def trolley():
    layer('Props | Transfer cart')
    # Bumper is placed against the outside edge of the rising blue boot.
    foot=action(122)[1]['limbs'][1]['foot']
    out=V((-1,.18,0)).normalized()
    corner=foot+out*.182+V((out.y,-out.x,0))*.066
    # Account for the bevel on the rubber sole and leave the wheel tread clear.
    bumper=corner.y-.00205
    root=obj("Cart | rail")
    root.empty_display_size=.22
    def cart(o):
        o.parent=root
        return o
    c=V((0,0,.184))
    cart(hull("Deck",c,(.48,.648,.071),Rack,.019))
    cart(hull("Rubber guard",(0,-.325,.103),(.465,.057,.122),Blacktop,.006))
    for s in [-1,1]:
        p=c+X*.177*s+Y*.281
        cart(rod("Handle",p,p+Z*.692,.024,Brush))
        cart(rod("Grip",p+Z*.541,p+Z*.679,.03,Tarmac))
    cart(bar("Spar",(-.177,.281,.881),(.177,.281,.881),.061,Rack))
    cart(hull("Scuff guard",(0,.281,.348),(.341,.048,.077),Frame,.009))
    cart(hull('Transfer carton',(0,0,.361),(.39,.476,.282),Cardboard,.013))
    cart(hull('Packing tape',(0,0,.361),(.077,.479,.285),Tag,.004))
    cart(hull('Shipping label',(-.104,-.241,.376),(.112,.008,.079),Ivory,.003))
    for s in [-1,1]:
        for i in [-1,1]:
            p=V((s*.184,.213*i,.077))
            hub=cart(obj("Swivel axle",None,p))
            hub.empty_display_size=.055
            for key,width,off,rad,mat in [('Tread',.056,0,.077,Dark),('Hub',.059,0,.052,Brush),('Lock',.073,0,.021,Amber)]:
                tire=rod(key,X*(-width/2),X*(width/2),rad,mat)
                tire.parent=hub
            spot=rod("Index mark",X*.028*s+Z*.034,X*.031*s+Z*.034,.008,Dark)
            spot.parent=hub
            for f in range(122,188):
                hub.rotation_euler.x=-cart_advance(f)/.077
                hub.keyframe_insert(data_path='rotation_euler',frame=f)
    for f in range(122,188):
        root.location=V((.724,bumper+.3535+cart_advance(f),0))
        root.keyframe_insert(data_path='location',frame=f)

def lighting():
    layer("Lights | Dock at dusk")
    light('Warm cross',(-2.03,-2.31,3.06),(0,0,1.15),335,2.06,(1,.684,.409))
    light('Aisle wash',(2,-2.1,2.69),(0,0,1.18),173,2.4,(.49,.701,1))
    light('Door rim',(-.52,2.21,3.24),(0,0,1.36),650,1.7,(1,.70,.374))
    light('Roof',(0,4.27,3.55),(0,6.1,.28),414,2.55,(.46,.731,1))
    light('Back door',(0,7.45,3.64),(0,7.95,.9),193,2.18,(.29,.68,1))
    light('Apron',(-.35,-4.44,2.99),(-.11,-1.6,.27),237,3,(.56,.68,1))
    light('Bounce',(-.4,-1.94,.48),(.07,.23,1.2),40,2,(1,.66,.51))
