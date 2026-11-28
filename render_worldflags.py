"""Reproduce the 47 beta flag images from installed TeX Live worldflags (2023-11-12).
Requires pdflatex, PyMuPDF, Pillow. Does not access network or publish.
The exported raster reproductions are development assets, not official certification.
"""
from pathlib import Path
from fractions import Fraction
import base64, hashlib, io, json, re, subprocess, tempfile
import fitz
from PIL import Image,ImageDraw
D=Path(__file__).resolve().parent
BASE=D/'generation/base-v0170'
read=lambda p:json.loads(p.read_text().split('=',1)[1].strip().rstrip(';'))
old={f['code'] for f in read(BASE/'data-expanded.js')}
codes=sorted(set(x.split('|')[0] for x in (D/'pending-countries.tsv').read_text().splitlines())-old)
assert len(codes)==47
root=Path(subprocess.check_output(['kpsewhich','worldflags.sty'],text=True).strip()).parent
assert root.is_dir()
tex=r'\documentclass[multi=tikzpicture,border=0pt]{standalone}'+'\n'+r'\usepackage{worldflags}'+'\n'+r'\begin{document}'+'\n'+'\n'.join(r'\worldflag[width=35mm,framewidth=0mm,emblem]{'+c+'}' for c in codes)+'\n'+r'\end{document}'+'\n'
(D/'worldflags-render.tex').write_text(tex)
manifest=[x for x in json.loads((D/'FLAG-ASSET-MANIFEST.json').read_text()) if x['code'] not in codes]
preview=Image.new('RGB',(840,((len(codes)+5)//6)*106),'#e9edf1');draw=ImageDraw.Draw(preview)
with tempfile.TemporaryDirectory() as td:
 t=Path(td);(t/'flags.tex').write_text(tex)
 subprocess.run(['pdflatex','-interaction=nonstopmode','-halt-on-error','flags.tex'],cwd=t,check=True,stdout=subprocess.DEVNULL,timeout=180)
 pdf=fitz.open(t/'flags.pdf');assert len(pdf)==len(codes)
 for i,code in enumerate(codes):
  src=root/f'worldflag_{code}.tex';raw=src.read_bytes();ratio=Fraction(re.search(r'\\begin\{flagdescription\}\{([^}]+)\}',raw.decode()).group(1));fw,fh=ratio.denominator,ratio.numerator
  page=pdf[i];assert abs(page.rect.width/page.rect.height-fw/fh)<.001,(code,page.rect,fw,fh)
  scale=900/max(page.rect.width,page.rect.height);pix=page.get_pixmap(matrix=fitz.Matrix(scale,scale),alpha=False)
  im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
  assert len(im.getcolors(maxcolors=2) or [])!=1
  bio=io.BytesIO();im.save(bio,'PNG',optimize=True);png=bio.getvalue()
  svg=f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{fw}" height="{fh}" viewBox="0 0 {fw} {fh}"><image width="{fw}" height="{fh}" preserveAspectRatio="none" xlink:href="data:image/png;base64,{base64.b64encode(png).decode()}"/></svg>\n'
  dest=D/'flag-sources'/f'{code.lower()}.svg';dest.write_text(svg)
  manifest.append({'code':code,'source':'https://ctan.org/pkg/worldflags','source_version':'2023-11-12','source_file':src.name,'source_sha256':hashlib.sha256(raw).hexdigest(),'local_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'method':'rendered worldflags/TikZ via PDF into lossless 900px PNG; embedded in static SVG; exact source ratio','editorial_status':'beta draft; official/current flag and usage rules not yet fully reviewed'})
  im.thumbnail((124,75));x=(i%6)*140+(140-im.width)//2;y=(i//6)*106+5;preview.paste(im,(x,y));draw.text(((i%6)*140+56,(i//6)*106+83),code,fill='black')
  print(code,fw,fh,len(png),flush=True)
(D/'FLAG-ASSET-MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
(D/'approved-assets.txt').write_text('# technical internal beta import only; editorial release review pending\n'+'\n'.join(sorted(x['code'] for x in manifest))+'\n')
preview.save(D/'new-47-flags.png')
