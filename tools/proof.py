"""Compare an independent render folder against the delivered 16-bit masters.
Source and retake are shown side by side. Full file checksums are compared first.
"""
from pathlib import Path
import csv,sys,hashlib,json
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'05_edit'))
from assemble import timeline,digits

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def compare(code,idxs,refroot,dest):
    dest.mkdir(parents=True,exist_ok=True)
    image=Image.new('RGB',(1424,len(idxs)*390+14),'#122431')
    ink=ImageDraw.Draw(image)
    rows=[]
    for i,f in enumerate(idxs):
        y=12+i*390
        ref=ROOT/'04_render'/code/f'YL_{f:04}.png'
        take=refroot/code/ref.name
        a,b=sha(ref),sha(take)
        assert ref.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n' and ref.read_bytes()[24]==16
        assert take.read_bytes()[24]==16
        digits(ink,20,y+31,f'{f:04}',2)
        for j,file in enumerate([ref,take]):
            with Image.open(file)as v:
                assert v.size==(1280,720)
                image.paste(v.resize((656,369),Image.Resampling.LANCZOS),(87+667*j,y))
        state='#a4ce72' if a==b else '#fc694c'
        ink.rectangle((21,y+78,64,y+82),fill=state)
        rows.append((code,f,ref.name,a,b,int(a==b)))
    image.save(dest/(code+'.png'))
    with (dest/(code+'.csv')).open('w',encoding='utf8',newline='')as fh:
        wr=csv.writer(fh,lineterminator='\n')
        wr.writerow(['shot','frame','file','master_sha256','rerender_sha256','identical_file'])
        wr.writerows(rows)
    print(code,len(rows),'byte identical',sum(r[-1]for r in rows))
    return rows
def main():
    ref=Path(sys.argv[1]);dest=Path(sys.argv[2])
    selector=sys.argv[3] if len(sys.argv)>3 else 'all'
    allrows=[]
    for code,start,end in timeline():
        if selector not in (code,'all'):continue
        samples=[start,(start+end)//2,end]+[n for n in (122,246,368) if start<n<end]
        allrows+=compare(code,sorted(samples),ref,dest)
    assert allrows
    if selector=='all':
        assert len(allrows)==15
        result={'checked':len(allrows),'identical_files':sum(r[-1]for r in allrows),
                'differences':[r[1]for r in allrows if not r[-1]]}
        (dest/'summary.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8',newline='\n')
    if not all(row[-1]for row in allrows):raise SystemExit('Render files differ. Inspect pixels and build settings.')
if __name__=='__main__':main()
