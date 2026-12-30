"""Monte la planche des plans : python scripts/planche_fixes.py <histoire> <sortie.jpg> <colonnes> <largeur> <images de la branche planche/<histoire>…>"""
import sys,json
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
R0=Path(__file__).resolve().parent.parent; sys.argv.pop(0)
s=json.loads((R0/'scripts'/f'{sys.argv[0]}.json').read_text())['plans']
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); fs=sys.argv[4:]
h=w*16//9; e=w/300; top=int(62*e); F=lambda g,t:ImageFont.truetype(str(R0/f'public/polices/Poppins-{g}.ttf'),int(t))
R=-(-len(fs)//cols); g=int(8*e)
P=Image.new('RGB',(cols*(w+g)+g,R*(h+top+g)+g),'#10162a'); d=ImageDraw.Draw(P); f=F('Bold',16*e)
for k,p in enumerate(fs):
    n,u=map(int,Path(p).stem.split('-')); q=s[n-1]; x=g+(k%cols)*(w+g); y=g+(k//cols)*(h+top+g)
    im=Image.open(p).convert('RGB').resize((w,h),Image.LANCZOS)
    if q.get('noir') and u/100>=q['noir'][1]: im=Image.new('RGB',(w,h))
    if q.get('texteEcran') and u/100>=q.get('texteEcranA',0):
        ImageDraw.Draw(im).text((w/2,h*.22),q['texteEcran'],font=F('Black',q.get('texteEcranTaille',187)/3.6*e),fill='#ff4d40',stroke_width=int(5*e),stroke_fill='white',anchor='mm')
    P.paste(im,(x,y+top)); l=['']
    for m in f"{n}. {q['texte']}".split():
        t=(l[-1]+' '+m).strip()
        if d.textlength(t,font=f)>w-4: l.append(m)
        else: l[-1]=t
    if len(l)>2: l=[l[0],l[1][:-2]+'…']
    d.multiline_text((x+2,y+8*e),'\n'.join(l),font=f,fill='white',spacing=4*e)
P.save(out,quality=88)
