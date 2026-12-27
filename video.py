"""Local MP4 renderer. Illustrated teacher, synthesized voice, no paid video API."""
import shutil, subprocess, tempfile, os, textwrap, wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W,H=960,540
VOICE=shutil.which('espeak-ng') or shutil.which('espeak')
def voice_available(lang):
    if not VOICE or not shutil.which('ffmpeg'): return False
    if lang=='en': return True
    try:
        out=subprocess.check_output([VOICE,'--voices'],text=True,timeout=5)
        return any(len(line.split())>1 and line.split()[1]=='ar' for line in out.splitlines())
    except Exception: return False

def font(size,lang,bold=False):
    family='NotoSansArabic' if lang=='ar' else 'DejaVuSans'
    filename=family+('-Bold.ttf' if bold else ('-Regular.ttf' if lang=='ar' else '.ttf'))
    path=Path('/usr/share/fonts/truetype')/('noto' if lang=='ar' else 'dejavu')/filename
    return ImageFont.truetype(str(path),size)

def teacher(d):
    d.rounded_rectangle((30,90,290,490),radius=32,fill='#e9e6ff')
    d.ellipse((72,112,249,295),fill='#3b3156')
    d.rounded_rectangle((55,302,264,490),radius=65,fill='#6557e8')
    d.rounded_rectangle((137,252,184,332),radius=17,fill='#c98f72')
    d.ellipse((95,136,225,284),fill='#edb69b')
    d.pieslice((83,112,237,239),180,355,fill='#3b3156')
    d.ellipse((124,196,135,208),fill='#31274a'); d.ellipse((184,196,195,208),fill='#31274a')
    d.arc((145,214,176,242),0,180,fill='#8e4055',width=4)
    d.polygon([(128,302),(160,341),(191,302),(202,321),(160,365),(117,321)],fill='#f5f7ff')
    d.rounded_rectangle((101,400,219,442),radius=12,fill='#fff'); d.text((160,421),'SAEED AI',font=font(17,'en',True),fill='#5143c7',anchor='mm')

def wrapped(draw,text,ft,maxwidth):
    words=text.split(); lines=[]; current=''
    for word in words:
        test=(current+' '+word).strip()
        if current and draw.textlength(test,font=ft)>maxwidth: lines.append(current); current=word
        else: current=test
    if current: lines.append(current)
    return lines

def slide(scene,i,n,lang,path):
    im=Image.new('RGB',(W,H),'#f5f7ff'); d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,65),fill='#31275e'); d.text((30,33),'SAEED / LEARNING STUDIO',font=font(19,'en',True),fill='white',anchor='lm')
    d.text((930,33),f'{i+1:02} / {n:02}',font=font(19,'en'),fill='white',anchor='rm')
    teacher(d); d.rounded_rectangle((315,90,930,490),radius=26,fill='white')
    ar=lang=='ar'; x=895 if ar else 345; anchor='ra' if ar else 'la'; direction='rtl' if ar else 'ltr'
    titlefont=font(30,lang,True); y=120
    for line in wrapped(d,scene['title'],titlefont,540)[:3]:
        d.text((x,y),line,font=titlefont,fill='#31275e',anchor=anchor,direction=direction); y+=47
    y+=15
    ft=font(25,lang)
    for point in scene['points']:
        lines=wrapped(d,point,ft,490)[:3]
        if y+len(lines)*37>465: break
        bx=900 if ar else 345; d.ellipse((bx-5,y+11,bx+5,y+21),fill='#6557e8')
        for line in lines:
            d.text((875 if ar else 368,y),line,font=ft,fill='#26324a',anchor=anchor,direction=direction); y+=37
        y+=15
    d.rectangle((30,514,930,520),fill='#ddd8fa'); d.rectangle((30,514,30+900*(i+1)/n,520),fill='#6557e8')
    im.save(path)

def run(args,timeout=120): subprocess.run(args,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=timeout)
def render_video(lesson,target):
    lang=lesson['language']; target=Path(target)
    if not voice_available(lang): raise RuntimeError('Voice unavailable')
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        tmp=Path(tmp); segments=[]
        for i,scene in enumerate(lesson['scenes']):
            png=tmp/f'{i}.png'; wav=tmp/f'{i}.wav'; mp4=tmp/f'{i}.mp4'; txt=tmp/f'{i}.txt'
            slide(scene,i,len(lesson['scenes']),lang,png); txt.write_text(scene['narration'],encoding='utf8')
            run([VOICE,'-v','ar' if lang=='ar' else 'en-us','-s','150','-f',str(txt),'-w',str(wav)])
            run(['ffmpeg','-nostdin','-y','-loop','1','-framerate','15','-i',str(png),'-i',str(wav),'-c:v','libx264','-preset','ultrafast','-tune','stillimage','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k','-shortest',str(mp4)])
            segments.append(mp4)
        manifest=tmp/'list.txt'; manifest.write_text(''.join(f"file '{p.name}'\n" for p in segments))
        output=tmp/'final.mp4'; run(['ffmpeg','-nostdin','-y','-f','concat','-safe','0','-i',str(manifest),'-c','copy','-movflags','+faststart',str(output)])
        os.replace(output,target)
