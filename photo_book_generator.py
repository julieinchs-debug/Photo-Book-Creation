import argparse,json,html,math,shutil,csv
from pathlib import Path
from PIL import Image,ImageOps
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from review_form import add_review
ROOT=Path(__file__).resolve().parent

def paragraph(c,text,x,top,w,style):
    p=Paragraph(html.escape(text),style); _,h=p.wrap(w,1000); p.drawOn(c,x,top-h); return h

def build(book,out,mode):
    data=json.loads(book.read_text()); t=json.loads((ROOT/'book_template.json').read_text()); out.mkdir(parents=True,exist_ok=True)
    W,H,M=t['page_width'],t['page_height'],t['margin']; accent=HexColor(t['accent']); ink=HexColor(t['ink']); review=mode=='review'; extra=110 if review else 0
    pages=data['pages']; rows=[]
    def source(photo):
        p=(book.parent/photo['file']).resolve()
        if not p.is_relative_to(book.parent.resolve()): raise ValueError('Photo path outside book folder')
        return p
    for n,p in enumerate(pages,1):
        for a in p['photos']:
            if not source(a).is_file(): raise FileNotFoundError(source(a))
            rows.append([n,p['country'],p['city'],a['file'],a.get('original',a['file']),a.get('selection','keep'),a.get('editing','unmodified'),a['caption']])
    if mode=='html':
        site=out/'web'; site.mkdir(exist_ok=True); assets=site/'photos'; assets.mkdir(exist_ok=True); sections=[]
        for n,p in enumerate(pages,1):
            figs=[]
            for j,a in enumerate(p['photos']):
                name=f'{n}-{j}.jpg'; im=ImageOps.exif_transpose(Image.open(source(a))).convert('RGB'); im.thumbnail((1800,1800)); im.save(assets/name,quality=90)
                figs.append(f'<figure><img src="photos/{name}" alt="{html.escape(a["caption"],quote=True)}"><figcaption>{html.escape(a["caption"])}</figcaption></figure>')
            sections.append(f'<section><small>{html.escape(p["country"])} / {html.escape(p["city"])}</small><h2>{html.escape(p["title"])}</h2><h3>{html.escape(p["subtitle"])}</h3><p>{html.escape(p["text"])}</p><div class="photos">{"".join(figs)}</div></section>')
        (site/'index.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+html.escape(data['title'])+'</title><style>body{font:18px Georgia;color:#24313a;max-width:1050px;margin:auto;padding:24px}section{border-top:1px solid #aaa;padding:30px 0}small,h3{color:#254b60}.photos{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:20px}figure{margin:0}img{width:100%;height:350px;object-fit:contain}figcaption{font:14px Arial;text-align:center}</style><h1>'+html.escape(data['title'])+'</h1>'+''.join(sections)+'</html>')
    else:
        c=canvas.Canvas(str(out/f'{mode}.pdf'),pagesize=(W,H+extra)); c.setTitle(data['title']); body=ParagraphStyle('body',fontName='Helvetica',fontSize=10,leading=14,textColor=ink); cap=ParagraphStyle('cap',fontName='Helvetica',fontSize=9,leading=11,textColor=ink,alignment=1)
        for n,p in enumerate(pages,1):
            c.setFillColor(HexColor(t['background'])); c.rect(0,extra,W,H,fill=1,stroke=0); c.setFillColor(accent); c.setFont('Helvetica-Bold',9); c.drawString(M,H+extra-30,f'{p["country"]} / {p["city"]}'.upper());
            title=ParagraphStyle('title',fontName='Times-Bold',fontSize=28,leading=31,textColor=ink); top=H+extra-46; top-=paragraph(c,p['title'],M,top,W-2*M,title)+5; top-=paragraph(c,p['subtitle'],M,top,W-2*M,ParagraphStyle('sub',fontName='Helvetica-Bold',fontSize=13,leading=16,textColor=accent))+10; top-=paragraph(c,p['text'],M,top,W-2*M,body)+14
            photos=p['photos']; count=len(photos); cols=1 if count==1 else (3 if count==3 else 2); nr=math.ceil(count/cols); gap=14; cw=(W-2*M-gap*(cols-1))/cols; ch=(top-extra-45-gap*(nr-1))/nr
            if ch<85: raise ValueError(f'Page {n}: too much content')
            for j,a in enumerate(photos):
                x=M+(j%cols)*(cw+gap); y=top-(j//cols)*(ch+gap); im=ImageOps.exif_transpose(Image.open(source(a))).convert('RGB'); im.thumbnail((2200,2200)); iw,ih=im.size; caption=Paragraph(html.escape(a['caption']),cap); _,hh=caption.wrap(cw,1000); avail=ch-hh-5; scale=min(cw/iw,avail/ih); dw,dh=iw*scale,ih*scale; import io; buf=io.BytesIO(); im.save(buf,format="JPEG",quality=90); buf.seek(0); c.drawImage(ImageReader(buf),x+(cw-dw)/2,y-dh,dw,dh); caption.drawOn(c,x,y-dh-hh-5)
            c.setFont('Helvetica',9); c.setFillColor(accent); c.drawRightString(W-M,extra+22,f'{p["city"].upper()} / {n:02d}')
            if review: add_review(c,n,W)
            c.showPage()
        c.save()
    with (out/'photo_register.csv').open('w',newline='') as f:
        w=csv.writer(f); w.writerow(['page','country','city','file','original filename','selection','editing','caption']); w.writerows(rows)

if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('--book',type=Path,required=True); a.add_argument('--out',type=Path,required=True); a.add_argument('--mode',choices=['review','final','html'],required=True); args=a.parse_args(); build(args.book.resolve(),args.out.resolve(),args.mode)
