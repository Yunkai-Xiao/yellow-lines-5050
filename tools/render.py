"""Render frame ranges from an existing Blender master without changing it.
Usage from package root, with a destination separate from the distributed images:
blender -b --factory-startup --disable-autoexec -t 8 --python-exit-code 7 --python tools/render.py -- 01_project/YellowLines.blend test_output/frames 1-5 246
"""
import bpy,sys,struct,zlib,tempfile,time,hashlib
from pathlib import Path

def image_chunks(raw):
    if raw[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('Invalid PNG header')
    cursor=8
    while cursor<len(raw):
        size=int.from_bytes(raw[cursor:cursor+4],'big')
        block=raw[cursor:cursor+12+size]
        if len(block)!=12+size or zlib.crc32(block[4:-4])!=int.from_bytes(block[-4:],'big'):
            raise ValueError('PNG chunk check failed')
        name=block[4:8]
        if name==b'IHDR':
            assert struct.unpack('>IIBB',block[8:18])==(1280,720,16,2)
        yield name,block
        cursor+=size+12
    assert name==b'IEND'

def clean(raw):
    # Preserve colour management and the exact unmodified compressed raster.
    # Remove host-specific stamps and EXIF, including render time and filepath.
    chunks=[b for tag,b in image_chunks(raw) if tag in
            (b'IHDR',b'IDAT',b'IEND',b'sRGB',b'cHRM',b'gAMA',b'iCCP',b'pHYs')]
    assert chunks[0][4:8]==b'IHDR' and any(x[4:8]==b'IDAT'for x in chunks)
    return raw[:8]+b''.join(chunks)

def jobs(args):
    frames=set()
    for text in args or ['1-432']:
        pair=text.split('-')
        assert len(pair)<=2 and 1<=int(pair[0])<=int(pair[-1])<=432
        frames.update(range(int(pair[0]),int(pair[-1])+1))
    return sorted(frames)

def main():
    args=sys.argv[sys.argv.index('--')+1:]
    src=Path(args[0]).resolve()
    dest=Path(args[1]).resolve()
    order=jobs(args[2:])
    bpy.ops.wm.open_mainfile(filepath=str(src))
    scene=bpy.context.scene
    assert scene.render.engine=='CYCLES' and scene.cycles.samples==24
    assert scene.frame_start==1 and scene.frame_end==432 and scene.render.fps==24
    assert scene.render.image_settings.color_depth=='16'
    markers=sorted((m.frame,m.camera.name[:3])for m in scene.timeline_markers)
    assert markers==[(1,'S01'),(85,'S02'),(192,'S03'),(320,'S04')]
    dest.mkdir(parents=True,exist_ok=True)
    scene.cycles.device='CPU'
    scene.render.use_persistent_data=True
    scene.render.use_overwrite=True
    start=time.time()
    count=0
    with tempfile.TemporaryDirectory(dir=str(dest.parent),prefix='.yl-render-') as temp:
        stage=Path(temp)/'take.png'
        for idx in order:
            scene.frame_set(idx)
            code=scene.camera.name[:3]
            assert code==[name for f,name in markers if f<=idx][-1]
            path=dest/code/f'YL_{idx:04}.png'
            path.parent.mkdir(exist_ok=True)
            if path.exists():
                raw=path.read_bytes()
                if raw!=clean(raw):raise ValueError(f'Unexpected metadata in {path}')
                print('KEEP',code,idx,flush=True)
                continue
            before=time.time()
            scene.render.filepath=str(stage)
            result=bpy.ops.render.render(write_still=True)
            assert 'FINISHED' in result and stage.is_file()
            data=clean(stage.read_bytes())
            tmp=Path(temp)/'stripped.png'
            tmp.write_bytes(data)
            tmp.replace(path)
            stage.unlink()
            count+=1
            print('FRAME',code,idx,round(time.time()-before,2),len(data),hashlib.sha256(data).hexdigest()[:10],flush=True)
    print('RENDERED',count,'in',round(time.time()-start,1),'seconds',flush=True)
if __name__=='__main__':main()
