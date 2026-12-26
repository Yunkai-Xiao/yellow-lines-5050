"""Build an offline SVG from evaluated hip and chest positions. No font file is bundled."""
import sys,csv,math
from pathlib import Path
src=Path(sys.argv[1])
out=Path(sys.argv[2])
if out.exists():raise FileExistsError(out)
rows=list(csv.DictReader(src.open(encoding='utf8')))
assert len(rows)==432 and all(i==int(r['frame'])for i,r in enumerate(rows,1))
svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1440 900" width="1440" height="900" role="img" aria-label="Actor paths and chest separation in metres">']
def box(x,y,w,h,c,r=0):svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
def txt(x,y,t,c='#f5eee2',size=18,bold=400,anchor='start'):
    svg.append(f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" font-weight="{bold}" text-anchor="{anchor}" fill="{c}">{t}</text>')
def dot(x,y,r,c,edge='#142634'):
    svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{c}" stroke="{edge}" stroke-width="2"/>')
def line(x,y,x2,y2,c='#294353',w=1,dash=''):
    svg.append(f'<path d="M{x:.2f} {y:.2f}L{x2:.2f} {y2:.2f}" stroke="{c}" stroke-width="{w}" fill="none" stroke-dasharray="{dash or "none"}"/>')
def path(points,c,w):
    coords=' '.join(f'{x:.2f},{y:.2f}'for x,y in points)
    svg.append(f'<polyline points="{coords}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" fill="none"/>')
def arrow(x,y,a,b,c):
    t=math.atan2(b-y,a-x)
    path([(a-12*math.cos(t-.53),b-12*math.sin(t-.53)),(a,b),(a-12*math.cos(t+.53),b-12*math.sin(t+.53))],c,4)
honey='#ffcb56';pale='#9db3bc';bg='#0d1c27';card='#142634';edge='#284253'
people={'Rowan':'#ff7465','Kit':'#acce5c','Bo':'#65bfff'}
box(0,0,1440,900,bg)
txt(54,56,'YELLOW LINES     /     BAY 06',honey,18,700)
txt(54,111,'Breaking up the scuffle, frame by frame',size=42,bold=700)
txt(1384,110,'432 FRAMES    /    24 FPS    /    18 s',pale,18,500,'end')
box(50,156,724,684,card,12)
txt(81,204,'01    Top view',size=25,bold=600)
txt(741,203,'HIP PATHS     /     METRES',pale,14,600,'end')
cx,cy,k=415,715,181
for i in range(-3,4):
    x=cx+k*i/2
    line(x,257,x,767)
    txt(x,792,f'{i*.5:g}',pale,14,400,'middle')
for i in range(6):
    y=cy-k*i/2
    line(112,y,718,y)
    txt(97,y+5,f'{i*.5:g}',pale,14,400,'end')
for s in [-1,1]:
    x=cx+k*.63*s
    line(x,255,x,770,honey,5)
    txt(x,243,('−'if s<0 else '+')+'0.63',honey,14,600,'middle')
for name,color in [*people.items(),('cart','#b6a18d')]:
    pts=[(cx+k*float(row[name+'_X']),cy-k*float(row[name+'_Y']))for row in rows]
    if name=='cart':
        path(pts,color,4);arrow(*pts[0],*pts[-1],color)
        txt(pts[-1][0]+18,pts[-1][1]+6,'Cart 0.531 m',color,14)
        continue
    path(pts[:247],color,3)
    path(pts[245:],color,6)
    dot(*pts[0],8,card,color);dot(*pts[245],8,honey)
    dot(*pts[-1],9,color)
    for a,b in ([(193,212),(259,300)]if name=='Kit'else[(30,62),(275,311)]):
        arrow(*pts[a-1],*pts[b-1],color)
    q=pts[0] if name=='Kit' else pts[-1]
    txt(q[0]+(24 if name=='Kit' else 0),q[1]+(7 if name=='Kit' else -30),name,color,18,700,'start'if name=='Kit'else'middle')
txt(78,823,'Hollow circle 001    ·    Amber 246    ·    Solid 432    ·    Upstage +Y',pale,15)
box(798,156,592,365,card,12)
txt(829,204,'02    Chest separation',size=25,bold=600)
txt(1359,203,'ROWAN TO BO',pale,14,600,'end')
def xu(f):return 875+476*(f-1)/431
def yu(m):return 452-79*m
box(xu(249),236,xu(335)-xu(249),216,'#273d3a')
for i in range(6):
    y=yu(i/2);line(875,y,1351,y)
    txt(859,y+5,f'{i/2:.1f}',pale,14,400,'end')
for f in (1,85,192,249,335,432):
    x=xu(f);line(x,236,x,453,edge,1,'4 4')
    txt(x,477,f'{f:03}',pale,14,400,'middle')
path([(xu(i),yu(float(row['chest_gap'])))for i,row in enumerate(rows,1)],honey,3.2)
for f in (249,335):
    gap=float(rows[f-1]['chest_gap'])
    x=xu(f);y=yu(gap);dot(x,y,6,honey)
    txt(x+(-9 if f==249 else 10),y-13 if f==249 else y+27,f'{gap:.3f} m',honey,16,600,'end'if f==249 else'start')
txt(829,503,'In green    /    retreat from frames 249 to 335',pale,15)
box(798,543,592,297,card,12)
txt(829,588,'03    Contact timing',size=25,bold=600)
for i,(title,low,high,c)in enumerate([
 ('Lapel + forearm',111,248,'#ff7465'),('Lead on sleeves',244,298,'#acce5c'),('Step apart',249,335,'#65bfff')]):
    y=624+62*i
    txt(832,y,title,size=17,bold=600)
    txt(1354,y,f'{low} — {high}',c,16,600,'end')
    line(875,y+19,1351,y+19,edge,7)
    line(xu(low),y+19,xu(high),y+19,c,7)
line(xu(246),635,xu(246),794,honey,2,'4 3')
txt(832,818,'Frame 246    /    Kit takes hold of both sleeves',honey,15)
txt(53,876,'Sources    08_preview/reports/tracks.csv    +    contact.csv',pale,15)
txt(1389,876,'Positions in world space    /    not forces or pressures',pale,15,400,'end')
svg.append('</svg>')
out.parent.mkdir(exist_ok=True,parents=True)
out.write_text('\n'.join(svg)+'\n',encoding='utf8',newline='\n')
print(len(rows),rows[248]['chest_gap'],rows[334]['chest_gap'])
