"""Yellow Lines | cuts-only edit, independent previews and audit.

Run from any directory. The package's shotlist.csv is the edit decision list.
Requires Python 3.12, av 18.0.0 with libx264 and Pillow 10.4.0.
"""
import argparse,csv,json,math
from fractions import Fraction
from pathlib import Path
import av
from PIL import Image,ImageDraw,ImageChops,ImageStat

ROOT=Path(__file__).resolve().parent.parent
FPS=24
BASE=Fraction(1,FPS)
def timeline():
    with (ROOT/'shotlist.csv').open(encoding='utf8',newline='') as file:
        rows=list(csv.DictReader(file))
    seq=[]
    for job in rows:
        code=job['id']; low,high=int(job['first_frame']),int(job['last_frame'])
        assert code=='S%02d'%(len(seq)+1)
        assert high-low+1==int(job['frame_count']) and int(job['fps'])==FPS
        assert low==(seq[-1][2]+1 if seq else 1)
        assert job['take_folder']=='04_render/'+code
        seq.append((code,low,high))
    assert seq[-1][2]==432 and len(seq)==4
    return seq
def sources(code,start,end):
    return [ROOT/'04_render'/code/f'YL_{i:04}.png'for i in range(start,end+1)]
def png(path):
    with av.open(str(path))as src:
        f=next(src.decode(video=0))
        assert (f.width,f.height,f.format.name)==(1280,720,'rgb48be')
    return f
def edit(items,dest,preview=False):
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():raise FileExistsError(f'Please choose a fresh output folder. Found {dest.name}')
    w,h=(640,360)if preview else(1280,720)
    stage=dest.with_suffix('.partial.mp4')
    with av.open(str(stage),'w',options={'movflags':'+faststart'})as out:
        stream=out.add_stream('libx264',rate=FPS)
        stream.width=w;stream.height=h;stream.pix_fmt='yuv420p'
        stream.codec_context.thread_count=4
        stream.codec_context.colorspace=1
        stream.codec_context.color_primaries=1
        stream.codec_context.color_trc=1
        stream.codec_context.color_range=1
        stream.options={'preset':'medium','crf':'26' if preview else '16',
                        'maxrate':'580k' if preview else '14M','bufsize':'1160k' if preview else '28M',
                        'g':'48','keyint_min':'1'}
        for i,item in enumerate(items):
            original=png(item)
            # PNG is full range. Convert the samples before tagging H.264 limited range.
            v=original.reformat(width=w,height=h,format='yuv420p',dst_colorspace='ITU709',
                                dst_color_range=1,interpolation='LANCZOS')
            assert v.color_range==1 and v.colorspace==1
            v.pts=i;v.time_base=BASE
            v.pict_type=av.video.frame.PictureType.I if item.stem[-4:]in {'0001','0085','0192','0320'} else 0
            for packet in stream.encode(v):out.mux(packet)
        for packet in stream.encode():out.mux(packet)
    stage.rename(dest)
    print('ENCODED',dest.name,len(items),dest.stat().st_size,flush=True)
def inspect(items,file,preview=False):
    # Also compare decoded frames to the corresponding source at a diagnostic size.
    # Mean absolute error is in 8-bit RGB levels. It is not a perceptual score.
    errors=[]
    keyframes=[]
    with av.open(str(file))as source:
        stream=source.streams.video[0]
        assert len(source.streams)==1 and stream.codec_context.name=='h264'
        assert stream.average_rate==FPS
        w,h=(640,360) if preview else (1280,720)
        assert (stream.width,stream.height)==(w,h)
        assert source.duration==round(len(items)*av.time_base/FPS) or abs(source.duration-len(items)*av.time_base/FPS)<1500
        for idx,v in enumerate(source.decode(video=0)):
            assert v.pts*v.time_base==idx*BASE,(idx,v.pts)
            assert v.color_range==1 and v.colorspace==1 and v.format.name=='yuv420p'
            if v.key_frame:keyframes.append(idx+1)
            thumb=v.to_image().resize((160,90),Image.Resampling.BOX)
            with Image.open(items[idx]) as ref:
                expected=ref.resize((160,90),Image.Resampling.BOX)
            delta=ImageStat.Stat(ImageChops.difference(expected,thumb)).mean
            errors.append(sum(delta)/3)
    assert len(errors)==len(items)
    assert max(errors)<(6 if preview else 4),max(errors)
    if len(items)==432:assert set([1,85,192,320]).issubset(keyframes),keyframes
    stats={'file':file.name,'frames':len(errors),'fps':24,'seconds':round(len(errors)/24,6),
           'h264':'yuv420p','dimensions':[w,h],'audio_streams':0,'continuous_pts':True,
           'bits_per_second':round(8*file.stat().st_size*24/len(errors)),
           'first_keyframes':keyframes[:16],
           'thumb_mae_avg':round(sum(errors)/len(errors),5),'thumb_mae_peak':round(max(errors),5),
           'thumb_peak_frame':items[errors.index(max(errors))].stem}
    print('DECODED',stats,flush=True)
    return stats
def digits(draw,x,y,label,scale=3,ink='#ffcc55'):
    # Original seven-segment marks. No linked or distributed font.
    mapping=('abcdef','bc','abdeg','abcdg','bcfg','acdfg','acdefg','abc','abcdefg','abcdfg')
    lines=dict(a=(1,0,5,0),b=(6,1,6,5),c=(6,7,6,11),d=(1,12,5,12),e=(0,7,0,11),f=(0,1,0,5),g=(1,6,5,6))
    for ch in label:
        for seg in mapping[int(ch)]:
            x1,y1,x2,y2=lines[seg]
            draw.rectangle((x+x1*scale,y+y1*scale,x+(x2+1)*scale-1,y+(y2+1)*scale-1),fill=ink)
        x+=scale*10
def contacts(code,items,dest):
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():raise FileExistsError(dest.name)
    sheet=Image.new('RGB',(1504,354),'#132331')
    ink=ImageDraw.Draw(sheet)
    for k,idx in enumerate([0,(len(items)-1)//2,len(items)-1]):
        x=16+496*k
        with Image.open(items[idx]) as ref:
            sheet.paste(ref.resize((480,270),Image.Resampling.LANCZOS),(x,16))
        n=items[idx].stem[-4:]
        ink.line((x,296,x+479,296),fill='#355064',width=2)
        ink.line((x,296,x+round(479*int(n)/432),296),fill='#efb02d',width=3)
        digits(ink,x,310,code[1:],2)
        digits(ink,x+393,310,n,2,'#ece7d9')
    sheet.save(dest)
    print('CONTACTS',code,dest.name)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('destination',type=Path)
    p.add_argument('--shot',choices=['S01','S02','S03','S04','master','all'],default='all')
    p.add_argument('--verify-only',action='store_true')
    args=p.parse_args()
    folder=args.destination.resolve()
    report=folder/'08_preview/reports'
    report.mkdir(exist_ok=True,parents=True)
    def inspect_one(items,path,quick):
        assert all(p.is_file() for p in items),next(p.name for p in items if not p.is_file())
        if not args.verify_only:edit(items,path,quick)
        facts=inspect(items,path,quick)
        if not args.verify_only:
            (report/(path.stem+'.json')).write_text(json.dumps(facts,indent=2)+'\n',encoding='utf8',newline='\n')
    master=[]
    for code,start,end in timeline():
        files=sources(code,start,end)
        master+=files
        if args.shot not in (code,'all'):continue
        inspect_one(files,folder/f'08_preview/previews/{code}.mp4',True)
        if not args.verify_only:contacts(code,files,folder/f'08_preview/contacts/{code}.png')
    if args.shot in ('all','master'):
        inspect_one(master,folder/'07_output/YellowLines.mp4',False)
if __name__=='__main__':main()
