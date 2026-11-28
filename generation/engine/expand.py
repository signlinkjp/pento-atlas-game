import json, pathlib, re, io, hashlib, math
from PIL import Image
import cairosvg
D=pathlib.Path(__file__).parent
# Load only definitions from the old generator; do not regenerate existing 30 boards.
exec((D/'generate.py').read_text().split('flags=')[0])
old=json.loads((D/'data.js').read_text().removeprefix('const FLAGS=').strip().rstrip(';'))
def rect(x,y,w,h,c):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>'
def bands(w,h,colors,vert=False):return ''.join(rect(i*w/len(colors) if vert else 0,0 if vert else i*h/len(colors),w/len(colors) if vert else w,h if vert else h/len(colors),c) for i,c in enumerate(colors))
def star(x,y,r,c,n=5):return '<polygon fill="'+c+'" points="'+' '.join(f'{x+math.cos(-math.pi/2+i*math.pi/n)*r*(1 if i%2==0 else .382):.5f},{y+math.sin(-math.pi/2+i*math.pi/n)*r*(1 if i%2==0 else .382):.5f}' for i in range(n*2))+'"/>'
def cross(w,h,bg,outer,inner=None,x=0.34):
 a=rect(0,0,w,h,bg);t=h/5 if inner else h/6;a+=rect(w*x-t/2,0,t,h,outer)+rect(0,h/2-t/2,w,t,outer)
 if inner:t=h/10;a+=rect(w*x-t/2,0,t,h,inner)+rect(0,h/2-t/2,w,t,inner)
 return a
A='アジア';E='ヨーロッパ';F='アフリカ';N='北中米・カリブ海';S='南アメリカ';O='オセアニア'
rows=[]
def add(code,ja,en,cap,ce,reg,w,h,svg,lon,lat):rows.append(dict(code=code,ja=ja,en=en,cap=cap,capen=ce,region=reg,fw=w,fh=h,svg=svg,coord=[lon,lat],st=[]))
def tri(code,ja,en,cap,ce,reg,w,h,c,lon,lat,vert=False):add(code,ja,en,cap,ce,reg,w,h,bands(w,h,c,vert),lon,lat)
tri('BE','ベルギー','Belgium','ブリュッセル','Brussels',E,15,13,['#000','#fae042','#ed2939'],4.35,50.85,True)
tri('RO','ルーマニア','Romania','ブカレスト','Bucharest',E,3,2,['#002b7f','#fcd116','#ce1126'],26.10,44.43,True)
tri('HU','ハンガリー','Hungary','ブダペスト','Budapest',E,2,1,['#ce2939','#fff','#477050'],19.04,47.50)
tri('BG','ブルガリア','Bulgaria','ソフィア','Sofia',E,5,3,['#fff','#00966e','#d62612'],23.32,42.70)
tri('EE','エストニア','Estonia','タリン','Tallinn',E,11,7,['#0072ce','#000','#fff'],24.75,59.44)
tri('LT','リトアニア','Lithuania','ビリニュス','Vilnius',E,5,3,['#fdb913','#006a44','#c1272d'],25.28,54.69)
tri('LU','ルクセンブルク','Luxembourg','ルクセンブルク','Luxembourg',E,5,3,['#ed2939','#fff','#00a3e0'],6.13,49.61)
tri('MC','モナコ','Monaco','モナコ','Monaco',E,5,4,['#ce1126','#fff'],7.42,43.73)
tri('AM','アルメニア','Armenia','エレバン','Yerevan',A,2,1,['#d90012','#0033a0','#f2a800'],44.51,40.18)
tri('YE','イエメン','Yemen','サヌア','Sana’a',A,3,2,['#ce1126','#fff','#000'],44.21,15.37)
tri('TH','タイ','Thailand','バンコク','Bangkok',A,3,2,['#a51931','#fff','#2d2a4a','#2d2a4a','#fff','#a51931'],100.50,13.76)
tri('NG','ナイジェリア','Nigeria','アブジャ','Abuja',F,2,1,['#008753','#fff','#008753'],7.49,9.08,True)
tri('CI','コートジボワール','Côte d’Ivoire','ヤムスクロ','Yamoussoukro',F,3,2,['#f77f00','#fff','#009e60'],-5.28,6.82,True)
tri('GN','ギニア','Guinea','コナクリ','Conakry',F,3,2,['#ce1126','#fcd116','#009460'],-13.58,9.64,True)
tri('ML','マリ','Mali','バマコ','Bamako',F,3,2,['#14b53a','#fcd116','#ce1126'],-8.0,12.64,True)
tri('TD','チャド','Chad','ンジャメナ','N’Djamena',F,3,2,['#002664','#fecb00','#c60c30'],15.05,12.13,True)
tri('SL','シエラレオネ','Sierra Leone','フリータウン','Freetown',F,3,2,['#1eb53a','#fff','#0072c6'],-13.23,8.48)
tri('GA','ガボン','Gabon','リーブルビル','Libreville',F,4,3,['#009e60','#fcd116','#3a75c4'],9.45,.39)
tri('MU','モーリシャス','Mauritius','ポートルイス','Port Louis',F,3,2,['#ea2839','#1a206d','#ffd500','#00a551'],57.50,-20.16)
tri('BO','ボリビア','Bolivia','スクレ','Sucre',S,22,15,['#d52b1e','#f9e300','#007934'],-65.26,-19.04)
tri('PE','ペルー','Peru','リマ','Lima',S,3,2,['#d91023','#fff','#d91023'],-77.04,-12.05,True)
add('CO','コロンビア','Colombia','ボゴタ','Bogotá',S,3,2,rect(0,0,3,1,'#fcd116')+rect(0,1,3,.5,'#003893')+rect(0,1.5,3,.5,'#ce1126'),-74.07,4.71)
add('CL','チリ','Chile','サンティアゴ','Santiago',S,3,2,rect(0,0,3,1,'#fff')+rect(0,1,3,1,'#d52b1e')+rect(0,0,1,1,'#0039a6')+star(.5,.5,.34,'#fff'),-70.67,-33.45)
add('SO','ソマリア','Somalia','モガディシュ','Mogadishu',F,3,2,rect(0,0,3,2,'#4189dd')+star(1.5,1,.43,'#fff'),45.32,2.05)
add('VN','ベトナム','Vietnam','ハノイ','Hanoi',A,3,2,rect(0,0,3,2,'#da251d')+star(1.5,1,.6,'#ff0'),105.83,21.03)
add('MA','モロッコ','Morocco','ラバト','Rabat',F,3,2,rect(0,0,3,2,'#c1272d')+'<path d="M1.5 .58 1.75 1.34 1.10 .87 1.90 .87 1.25 1.34 Z" fill="none" stroke="#006233" stroke-width=".05"/>',-6.84,34.02)
add('CH','スイス','Switzerland','ベルン','Bern',E,1,1,rect(0,0,1,1,'#d52b1e')+rect(.40625,.1875,.1875,.625,'#fff')+rect(.1875,.40625,.625,.1875,'#fff'),7.45,46.95)
add('SE','スウェーデン','Sweden','ストックホルム','Stockholm',E,16,10,cross(16,10,'#006aa7','#fecc00',x=6/16),18.07,59.33)
add('FI','フィンランド','Finland','ヘルシンキ','Helsinki',E,18,11,rect(0,0,18,11,'#fff')+rect(5,0,3,11,'#003580')+rect(0,4,18,3,'#003580'),24.94,60.17)
add('DK','デンマーク','Denmark','コペンハーゲン','Copenhagen',E,37,28,rect(0,0,37,28,'#c60c30')+rect(12,0,4,28,'#fff')+rect(0,12,37,4,'#fff'),12.57,55.68)
add('NO','ノルウェー','Norway','オスロ','Oslo',E,22,16,rect(0,0,22,16,'#ba0c2f')+rect(6,0,4,16,'#fff')+rect(0,6,22,4,'#fff')+rect(7,0,2,16,'#00205b')+rect(0,7,22,2,'#00205b'),10.75,59.91)
add('IS','アイスランド','Iceland','レイキャビク','Reykjavík',E,25,18,rect(0,0,25,18,'#02529c')+rect(7,0,4,18,'#fff')+rect(0,7,25,4,'#fff')+rect(8,0,2,18,'#dc1e35')+rect(0,8,25,2,'#dc1e35'),-21.94,64.15)
add('JM','ジャマイカ','Jamaica','キングストン','Kingston',N,2,1,rect(0,0,2,1,'#009b3a')+'<path d="M0 0 1 .5 0 1Z M2 0 1 .5 2 1Z" fill="#000"/><path d="M0 0 2 1 M0 1 2 0" stroke="#fed100" stroke-width=".15"/>',-76.79,18.0)
add('BS','バハマ','Bahamas','ナッソー','Nassau',N,2,1,bands(2,1,['#00abc9','#fae042','#00abc9'])+'<path d="M0 0 .866 .5 0 1Z"/>',-77.35,25.08)
add('PW','パラオ','Palau','ンゲルルムッド','Ngerulmud',O,8,5,rect(0,0,8,5,'#4aadd6')+'<circle cx="3.5" cy="2.5" r="1.5" fill="#ffde00"/>',134.62,7.5)
add('TO','トンガ','Tonga','ヌクアロファ','Nukuʻalofa',O,2,1,rect(0,0,2,1,'#c10000')+rect(0,0,.8,.5,'#fff')+rect(.35,.10,.10,.30,'#c10000')+rect(.25,.20,.30,.10,'#c10000'),-175.2,-21.14)
# Previous boards remain byte-for-byte identical. Only add new difficulties 3 and 4.
records=old+rows; seen=set()
def sig(w,h,pieces):
 def s(fx,fy):
  a=['.']*(w*h)
  for n,c in pieces:
   for x,y in c:a[(h-1-y if fy else y)*w+(w-1-x if fx else x)]=n
  return ''.join(a)
 return (w,h,min(s(x,y) for x in [0,1] for y in [0,1]))
for f in old:
 for b in f['st']:seen.add(sig(b['w'],b['h'],b['pieces']))
for i,f in enumerate(records):
 for d,(w,h) in enumerate([(5,4),(6,5),(10,6),(8,5),(10,5)]):
  if d<len(f['st']):continue
  for r in range(1000):
   pieces=generate(w,h,100000+i*1000+d*100+r)
   if pieces and sig(w,h,pieces) not in seen:seen.add(sig(w,h,pieces));break
  else:raise RuntimeError('no unique board')
  assert len(pieces)==w*h//5 and len({n for n,c in pieces})==len(pieces) and {p for n,c in pieces for p in c}=={(x,y) for y in range(h) for x in range(w)}
  assert all(len(c)==5 and norm(c) in orientations(P[n]) for n,c in pieces)
  svgdoc=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*20}" height="{h*20}" viewBox="0 0 {f["fw"]} {f["fh"]}" preserveAspectRatio="xMidYMid meet"><rect width="{f["fw"]}" height="{f["fh"]}" fill="#e5e7eb"/>{f["svg"]}</svg>'
  raster=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svgdoc.encode()))).convert('RGBA')
  def sign(tile):return hashlib.sha256(bytes(v//32 for pix in tile.resize((5,5),Image.Resampling.NEAREST).getdata() for v in pix)).hexdigest()[:16]
  tiles=[]
  for y in range(h):
   for x in range(w):
    tile=raster.crop((x*20,y*20,x*20+20,y*20+20));o8=[]
    for o in range(8):
     t=tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT) if o&4 else tile
     for _ in range(o&3):t=t.transpose(Image.Transpose.ROTATE_270)
     o8.append(sign(t))
    tiles.append(o8)
  f['st'].append(dict(w=w,h=h,pieces=pieces,tiles=tiles))
 print(f['code'],flush=True)
(D/'data-expanded.js').write_text('const FLAGS='+json.dumps(records,ensure_ascii=False,separators=(',',':'))+';\n')
print('PASS',len(records),len(seen))
