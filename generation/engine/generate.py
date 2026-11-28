import random,json,io,hashlib
import cairosvg
from PIL import Image
from pathlib import Path
P={'F':[(1,0),(2,0),(0,1),(1,1),(1,2)],'I':[(0,0),(1,0),(2,0),(3,0),(4,0)],'L':[(0,0),(0,1),(0,2),(0,3),(1,3)],'P':[(0,0),(1,0),(0,1),(1,1),(0,2)],'N':[(0,0),(0,1),(1,1),(1,2),(1,3)],'T':[(0,0),(1,0),(2,0),(1,1),(1,2)],'U':[(0,0),(2,0),(0,1),(1,1),(2,1)],'V':[(0,0),(0,1),(0,2),(1,2),(2,2)],'W':[(0,0),(0,1),(1,1),(1,2),(2,2)],'X':[(1,0),(0,1),(1,1),(2,1),(1,2)],'Y':[(0,0),(0,1),(1,1),(0,2),(0,3)],'Z':[(0,0),(1,0),(1,1),(1,2),(2,2)]}
def norm(p):
 a=min(x for x,y in p);b=min(y for x,y in p);return tuple(sorted((x-a,y-b) for x,y in p))
def orientations(p):
 out=set()
 for f in [1,-1]:
  q=[(x*f,y) for x,y in p]
  for _ in range(4):out.add(norm(q));q=[(-y,x) for x,y in q]
 return sorted(out)
def generate(w,h,seed):
 rng=random.Random(seed);N=w*h;full=(1<<N)-1; by=[[] for _ in range(N)]
 for i,(name,p) in enumerate(P.items()):
  for q in orientations(p):
   for y in range(h-max(y for x,y in q)):
    for x in range(w-max(x for x,y in q)):
     cells=[(x+a,y+b) for a,b in q]; idx=[b*w+a for a,b in cells];m=sum(1<<j for j in idx);v=(m,1<<i,name,cells)
     for j in idx:by[j].append(v)
 for a in by:rng.shuffle(a)
 def solve(mask,used):
  if mask==full:return []
  empty=full^mask;best=None
  while empty:
   bit=empty&-empty;empty-=bit;j=bit.bit_length()-1
   opt=[v for v in by[j] if not(v[0]&mask or v[1]&used)]
   if not opt:return None
   if best is None or len(opt)<len(best):best=opt
   if len(best)==1:break
  for m,b,n,c in best:
   r=solve(mask|m,used|b)
   if r is not None:return [(n,c)]+r
  return None
 return solve(0,0)
flags=[('JP','日本','Japan','東京','Tokyo','アジア',3,2,'<rect width="3" height="2" fill="white"/><circle cx="1.5" cy="1" r=".6" fill="#bc002d"/>'),('FR','フランス','France','パリ','Paris','ヨーロッパ',3,2,'<rect width="1" height="2" fill="#0055a4"/><rect x="1" width="1" height="2" fill="white"/><rect x="2" width="1" height="2" fill="#ef4135"/>'),('IT','イタリア','Italy','ローマ','Rome','ヨーロッパ',3,2,'<rect width="1" height="2" fill="#009246"/><rect x="1" width="1" height="2" fill="white"/><rect x="2" width="1" height="2" fill="#ce2b37"/>'),('DE','ドイツ','Germany','ベルリン','Berlin','ヨーロッパ',5,3,'<rect width="5" height="1" fill="#000"/><rect y="1" width="5" height="1" fill="#dd0000"/><rect y="2" width="5" height="1" fill="#ffce00"/>'),('IE','アイルランド','Ireland','ダブリン','Dublin','ヨーロッパ',6,3,'<rect width="2" height="3" fill="#169b62"/><rect x="2" width="2" height="3" fill="white"/><rect x="4" width="2" height="3" fill="#ff883e"/>'),('NL','オランダ','Netherlands','アムステルダム','Amsterdam','ヨーロッパ',3,2,'<rect width="3" height=".666667" fill="#ae1c28"/><rect y=".666667" width="3" height=".666667" fill="white"/><rect y="1.333333" width="3" height=".666667" fill="#21468b"/>'),('UA','ウクライナ','Ukraine','キーウ','Kyiv','ヨーロッパ',3,2,'<rect width="3" height="1" fill="#0057b7"/><rect y="1" width="3" height="1" fill="#ffd700"/>'),('PL','ポーランド','Poland','ワルシャワ','Warsaw','ヨーロッパ',8,5,'<rect width="8" height="2.5" fill="white"/><rect y="2.5" width="8" height="2.5" fill="#dc143c"/>'),('ID','インドネシア','Indonesia','ジャカルタ','Jakarta','アジア',3,2,'<rect width="3" height="1" fill="#ce1126"/><rect y="1" width="3" height="1" fill="white"/>'),('BD','バングラデシュ','Bangladesh','ダッカ','Dhaka','アジア',10,6,'<rect width="10" height="6" fill="#006a4e"/><circle cx="4.5" cy="3" r="2" fill="#f42a41"/>')]
# Indonesia omitted capital pending date-specific verification; use alternate simple flag.
flags[8]=('AT','オーストリア','Austria','ウィーン','Vienna','ヨーロッパ',3,2,'<rect width="3" height="2" fill="#ed2939"/><rect y=".666667" width="3" height=".666667" fill="white"/>')
records=[];seen=set()
for i,f in enumerate(flags):
 code,ja,en,cap,capen,region,fw,fh,svg=f;st=[]
 for d,(w,h) in enumerate([(5,4),(6,5),(10,6)]):
  for retry in range(100):
   pieces=generate(w,h,1000*i+100*d+retry); assert pieces
   def sig(fx,fy):
    a=['.']*(w*h)
    for n,c in pieces:
     for x,y in c:a[(h-1-y if fy else y)*w+(w-1-x if fx else x)]=n
    return ''.join(a)
   s=(w,h,min(sig(x,y) for x in [0,1] for y in [0,1]))
   if s not in seen:seen.add(s);break
  else:raise RuntimeError('duplicate')
  assert len(pieces)==w*h//5 and len({n for n,c in pieces})==len(pieces)
  assert {p for n,c in pieces for p in c}=={(x,y) for y in range(h) for x in range(w)}
  assert all(len(c)==5 and norm(c) in orientations(P[n]) for n,c in pieces)
  svgdoc=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*20}" height="{h*20}" viewBox="0 0 {fw} {fh}" preserveAspectRatio="xMidYMid meet"><rect width="{fw}" height="{fh}" fill="#e5e7eb"/>{svg}</svg>'
  raster=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svgdoc.encode()))).convert('RGBA')
  def sign(tile):
   sample=tile.resize((5,5),Image.Resampling.NEAREST)
   return hashlib.sha256(bytes(v//32 for pixel in sample.getdata() for v in pixel)).hexdigest()[:16]
  tiles=[]
  for y in range(h):
   for x in range(w):
    tile=raster.crop((x*20,y*20,x*20+20,y*20+20)); orientations_=[]
    for o in range(8):
     t=tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if o&4 else tile
     for _ in range(o&3):t=t.transpose(Image.Transpose.ROTATE_270)
     orientations_.append(sign(t))
    tiles.append(orientations_)
  st.append({'w':w,'h':h,'pieces':pieces,'tiles':tiles})
 records.append(dict(code=code,ja=ja,en=en,cap=cap,capen=capen,region=region,fw=fw,fh=fh,svg=svg,st=st))
 print(code,flush=True)
Path(__file__).with_name('data.js').write_text('const FLAGS='+json.dumps(records,ensure_ascii=False,separators=(',',':'))+';\n')
print('PASS: 30 distinct solutions, 30 exact covers, all pieces pentominoes')
