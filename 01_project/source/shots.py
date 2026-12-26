"""An uninterrupted move for every shot. Splines are defined in world metres."""
from block_shapes import *
from performance import action
# Per knot: frame, camera, aim, lens, f-stop.
TRACKS=[
('S01','Inbound',[
    (1,(-.08,-7.37,.539),(0,.54,.855),46,3.6),
    (29,(-.35,-5.95,.901),(.01,.51,.952),45,3.6),
    (59,(-.706,-4.78,1.221),(.01,.41,.985),42,4.3),
    (84,(-.459,-3.92,1.33),(-.019,.13,1.086),40,4.8)]),
('S02','Friction',[
    (85,(.406,-2.775,1.41),(.006,.025,1.33),44,3.6),
    (105,(.012,-2.921,1.218),(-.05,.035,1.253),41,4.7),
    (124,(-1.49,-3.694,.766),(.073,.14,.895),35,6.3),
    (138,(-1.389,-3.379,.976),(.148,.093,1.049),36,5.2),
    (162,(-.227,-2.824,1.33),(-.037,.033,1.335),44,3.7),
    (191,(.524,-2.481,1.57),(.027,.038,1.398),46,4.1)]),
('S03','Intervention',[
    (192,(1.63,-2.78,1.62),(.073,.537,1.228),42,5),
    (216,(.924,-2.094,2.538),(.015,.57,1.29),32,5.8),
    (235,(.29,-.758,3.269),(.008,.377,1.25),28,6),
    (246,(.041,-.199,3.733),(0,.242,1.215),29,6),
    (259,(-.137,-.45,3.572),(.0,.271,1.248),28,5.5),
    (278,(-.96,-2.204,2.386),(0,.366,1.262),32,5.5),
    (301,(-1.249,-3.316,1.468),(.012,.219,1.22),37,5.6),
    (319,(-.759,-3.589,1.106),(.013,.202,1.128),37,5.7)]),
('S04','Clear aisle',[
    (320,(-.295,-2.439,.215),(0,.22,.372),26,6.3),
    (339,(.04,-3.2,.459),(0,.14,.788),27,6.3),
    (359,(.346,-3.94,.958),(0,.099,.983),34,6.1),
    (396,(.518,-4.893,1.446),(0,.172,.962),39,6.1),
    (432,(.176,-5.56,1.811),(0,.358,.966),41,6.3)])]

def at(values,k):
    if k<0:return values[0]
    return values[min(k,len(values)-1)]
def interpolate(knots,f):
    k=next(i-1 for i,t in enumerate(knots) if t[0]>=f and i>0)
    a,b,c,d=[at(knots,j) for j in range(k-1,k+3)]
    delta=c[0]-b[0];u=(f-b[0])/delta
    def curve(j):
        x,y,z,w=[V(t[j]) if j<=2 else t[j] for t in (a,b,c,d)]
        p=(z-x)*(delta/(c[0]-a[0]))
        q=(w-y)*(delta/(d[0]-b[0]))
        return y+(z-y)*(u*u*(3-2*u))+p*(u*(1-u)**2)-q*(u*u*(1-u))
    return [curve(j)for j in range(1,5)]

def cameras(scene):
    layer('Camera rail | Four shots')
    cams=[]
    for code,title,k in TRACKS:
        start=k[0][0];end=k[-1][0]
        ob=camera(k[0][1],k[0][2])
        ob.name=code+' | '+title
        ob.data.name=code+' | Prime'
        ob.data.dof.use_dof=True
        ob.data.display_size=.24
        marker=scene.timeline_markers.new(ob.name,frame=start)
        marker.camera=ob
        cams.append(ob)
        old=None
        for f in range(start,end+1):
            eye,aim,lens,fnum=interpolate(k,f)
            ob.location=eye
            q=look(eye,aim)
            if old and q.dot(old)<0:q.negate()
            ob.rotation_quaternion=q;old=q
            ob.keyframe_insert(data_path='location',frame=f)
            ob.keyframe_insert(data_path='rotation_quaternion',frame=f)
            ob.data.lens=lens
            ob.data.keyframe_insert(data_path='lens',frame=f)
            ob.data.dof.aperture_fstop=fnum
            ob.data.dof.focus_distance=(aim-eye).length
            ob.data.dof.keyframe_insert(data_path='aperture_fstop',frame=f)
            ob.data.dof.keyframe_insert(data_path='focus_distance',frame=f)
    scene.camera=cams[0]
    return cams
