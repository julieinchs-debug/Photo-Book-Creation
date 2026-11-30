from pypdf import PdfReader
import json,sys

def add_review(c, page, width):
    c.setFont('Helvetica-Bold',10); c.drawString(36,94,f'EDITORIAL REVIEW | PAGE {page:02d}')
    c.setFont('Helvetica',9); c.drawString(36,74,'Revision needed?')
    for x,value,label in [(140,'Yes','Yes'),(220,'No','No - good as done')]:
        c.acroForm.radio(name=f'revision_{page}',value=value,selected=False,x=x,y=69,size=12,buttonStyle='check',fieldFlags='radio noToggleToOff')
        c.drawString(x+17,72,label)
    c.drawString(36,54,'Comments / requested changes')
    c.acroForm.textfield(name=f'comments_{page}',x=36,y=10,width=width-72,height=40,fontSize=9,fieldFlags='multiline',borderWidth=0.7,forceBorder=True)

def extract(path):
    return {k:str(v.get('/V','')) for k,v in (PdfReader(path).get_fields() or {}).items()}
if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit('Usage: python review_form.py reviewed.pdf comments.json')
    with open(sys.argv[2],'w') as f: json.dump(extract(sys.argv[1]),f,indent=2)
