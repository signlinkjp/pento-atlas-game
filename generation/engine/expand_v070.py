import json, pathlib, io, hashlib, math
from PIL import Image
import cairosvg
D=pathlib.Path(__file__).parent
# Reuse the existing generator and drawing primitives without executing the old expansion.
exec((D/'expand.py').read_text().split("tri('BE'")[0])
old=json.loads((D/'data-v060.js').read_text().removeprefix('const FLAGS=').strip().rstrip(';'))
def circle(x,y,r,c):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'
def poly(points,c):return '<polygon fill="'+c+'" points="'+' '.join(f'{x},{y}' for x,y in points)+'"/>'
def rotated_star(x,y,r,c,angle=0,n=5,inner=.381966):return poly([(x+math.cos(-math.pi/2+angle+i*math.pi/n)*r*(1 if i%2==0 else inner),y+math.sin(-math.pi/2+angle+i*math.pi/n)*r*(1 if i%2==0 else inner)) for i in range(n*2)],c)

# Independent vector drawings; editorial review remains required.
add('AZ','アゼルバイジャン','Azerbaijan','バクー','Baku',A,2,1,bands(2,1,['#00b5e2','#ef3340','#509e2f'])+circle(.94,.5,.125,'white')+circle(.97,.5,.10,'#ef3340')+rotated_star(1.13,.5,.073,'white',n=8,inner=.48),49.87,40.41)
add('SD','スーダン','Sudan','ハルツーム','Khartoum',F,2,1,bands(2,1,['#d21034','white','#000'])+poly([(0,0),(.66,.5),(0,1)],'#007229'),32.56,15.5)
add('SS','南スーダン','South Sudan','ジュバ','Juba',F,2,1,rect(0,0,2,1,'white')+rect(0,0,2,.3,'#000')+rect(0,.35,2,.3,'#da121a')+rect(0,.7,2,.3,'#078930')+poly([(0,0),(.866,.5),(0,1)],'#0f47af')+rotated_star(.29,.5,.18,'#fcdd09',-math.pi/2),31.58,4.85)
add('CD','コンゴ民主共和国','Democratic Republic of the Congo','キンシャサ','Kinshasa',F,4,3,rect(0,0,4,3,'#007fff')+'<path d="M0 3L4 0" stroke="#f7d618" stroke-width=".8"/><path d="M0 3L4 0" stroke="#ce1021" stroke-width=".55"/>'+star(.66,.66,.50,'#f7d618'),15.27,-4.32)
add('LY','リビア','Libya','トリポリ','Tripoli',F,2,1,rect(0,0,2,1,'#239e46')+rect(0,0,2,.25,'#e70013')+rect(0,.25,2,.5,'#000')+circle(.96,.5,.17,'white')+circle(1.02,.5,.15,'#000')+rotated_star(1.12,.5,.08,'white',math.pi/2),13.19,32.89)
add('TN','チュニジア','Tunisia','チュニス','Tunis',F,3,2,rect(0,0,3,2,'#e70013')+circle(1.5,1,.5,'white')+circle(1.45,1,.34,'#e70013')+circle(1.55,1,.28,'white')+rotated_star(1.64,1,.19,'#e70013',math.pi/2),10.18,36.81)
add('DZ','アルジェリア','Algeria','アルジェ','Algiers',F,3,2,bands(3,2,['#006233','white'],True)+circle(1.5,1,.5,'#d21034')+'<defs><clipPath id="dz1"><rect width="1.5" height="2"/></clipPath><clipPath id="dz2"><rect x="1.5" width="1.5" height="2"/></clipPath></defs>'+f'<g clip-path="url(#dz1)">{circle(1.67,1,.4,"#006233")}</g><g clip-path="url(#dz2)">{circle(1.67,1,.4,"white")}</g>'+rotated_star(1.68,1,.25,'#d21034',math.pi/2),3.05,36.75)
add('MR','モーリタニア','Mauritania','ヌアクショット','Nouakchott',F,3,2,rect(0,0,3,2,'#00a95c')+rect(0,0,3,.3,'#d01c1f')+rect(0,1.7,3,.3,'#d01c1f')+circle(1.5,1,.47,'#ffd700')+circle(1.5,.85,.45,'#00a95c')+star(1.5,.82,.21,'#ffd700'),-15.98,18.08)
add('KM','コモロ','Comoros','モロニ','Moroni',F,5,3,bands(5,3,['#ffc61e','white','#ce1126','#3a75c4'])+poly([(0,0),(2.5,1.5),(0,3)],'#3d8e33')+circle(.91,1.5,.60,'white')+circle(1.09,1.5,.51,'#3d8e33')+''.join(star(1.20,y,.13,'white') for y in [1.03,1.34,1.66,1.97]),43.25,-11.70)
add('CV','カーボベルデ','Cabo Verde','プライア','Praia',F,17,10,rect(0,0,17,10,'#003893')+rect(0,5,17,2.5,'white')+rect(0,5+2.5/3,17,2.5/3,'#cf2027')+''.join(star(6+1.66*math.sin(i*math.pi/5),6.25-1.66*math.cos(i*math.pi/5),.42,'#f7d116') for i in range(10)),-23.51,14.92)
add('ST','サントメ・プリンシペ','São Tomé and Príncipe','サントメ','São Tomé',F,2,1,rect(0,0,2,1,'#12ad2b')+rect(0,2/7,2,3/7,'#ffce00')+poly([(0,0),(.5,.5),(0,1)],'#d21034')+star(.88,.5,.13,'#000')+star(1.44,.5,.13,'#000'),6.73,.34)
add('CU','キューバ','Cuba','ハバナ','Havana',N,2,1,bands(2,1,['#002a8f','white','#002a8f','white','#002a8f'])+poly([(0,0),(.866,.5),(0,1)],'#cb1515')+star(.29,.5,.167,'white'),-82.36,23.11)
add('HN','ホンジュラス','Honduras','テグシガルパ','Tegucigalpa',N,2,1,bands(2,1,['#00bce4','white','#00bce4'])+''.join(star(x,y,.063,'#00bce4') for x,y in [(.72,.40),(1.28,.40),(1,.5),(.72,.60),(1.28,.60)]),-87.21,14.07)
add('PA','パナマ','Panama','パナマ市','Panama City',N,3,2,rect(0,0,3,2,'white')+rect(1.5,0,1.5,1,'#da121a')+rect(0,1,1.5,1,'#072357')+star(.75,.5,.30,'#072357')+star(2.25,1.5,.30,'#da121a'),-79.52,8.98)
add('CR','コスタリカ','Costa Rica','サンホセ','San José',N,5,3,rect(0,0,5,3,'#002b7f')+rect(0,.5,5,2,'white')+rect(0,1,5,1,'#ce1126'),-84.08,9.93)
add('KN','セントクリストファー・ネービス','Saint Kitts and Nevis','バセテール','Basseterre',N,3,2,rect(0,0,3,2,'#009739')+poly([(0,2),(3,0),(3,2)],'#ce1126')+'<path d="M0 2L3 0" stroke="#fcd116" stroke-width=".72"/><path d="M0 2L3 0" stroke="black" stroke-width=".50"/>'+rotated_star(.83,1.45,.20,'white',-.55)+rotated_star(2.17,.55,.20,'white',-.55),-62.73,17.3)
add('GY','ガイアナ','Guyana','ジョージタウン','Georgetown',S,5,3,rect(0,0,5,3,'#009e49')+poly([(0,0),(5,1.5),(0,3)],'white')+poly([(0,.10),(4.66,1.5),(0,2.90)],'#fcd116')+poly([(0,0),(2.5,1.5),(0,3)],'#000')+poly([(0,.17),(2.20,1.5),(0,2.83)],'#ce1126'),-58.16,6.81)
add('SR','スリナム','Suriname','パラマリボ','Paramaribo',S,3,2,rect(0,0,3,2,'#377e3f')+rect(0,.4,3,1.2,'white')+rect(0,.6,3,.8,'#b40a2d')+star(1.5,1,.32,'#ecc81d'),-55.17,5.85)
add('WS','サモア','Samoa','アピア','Apia',O,2,1,rect(0,0,2,1,'#ce1126')+rect(0,0,1,.5,'#002b7f')+''.join(star(x,y,r,'white') for x,y,r in [(.5,.09,.073),(.25,.24,.073),(.75,.24,.073),(.5,.41,.073),(.62,.30,.043)]),-171.75,-13.83)
add('NR','ナウル','Nauru','ヤレン（事実上）','Yaren (de facto)',O,2,1,rect(0,0,2,1,'#002b7f')+rect(0,.46,2,.08,'#ffc61e')+rotated_star(.5,.72,.17,'white',n=12,inner=.42),166.92,-.55)
add('SB','ソロモン諸島','Solomon Islands','ホニアラ','Honiara',O,2,1,rect(0,0,2,1,'#0051ba')+poly([(0,1),(2,0),(2,1)],'#215b33')+'<path d="M0 1L2 0" stroke="#fcd116" stroke-width=".12"/>'+''.join(star(x,y,.09,'white') for x,y in [(.22,.15),(.65,.15),(.435,.30),(.22,.45),(.65,.45)]),159.96,-9.43)
# Old flag artwork is kept unchanged, and old stages are never regenerated.
records=old+rows; seen=set()
exec((D/'expand.py').read_text().split('def sig(')[1].split('for f in old:')[0].join(['def sig(', '']))
for f in old:
 for b in f['st']:seen.add(sig(b['w'],b['h'],b['pieces']))
# Search past already-seen terminal solutions rather than retry only the first solution.
import random
src=(D/'generate.py').read_text().split('def generate(')[1].split('flags=')[0]
src='def generate_unique('+src
src=src.replace('def generate_unique(w,h,seed):','def generate_unique(w,h,seed,seen):')
src=src.replace('def solve(mask,used):','def solve(mask,used,path):').replace('if mask==full:return []','if mask==full:return [] if sig(w,h,path) not in seen else None').replace('r=solve(mask|m,used|b)','r=solve(mask|m,used|b,path+[(n,c)])').replace('return solve(0,0)','return solve(0,0,[])')
exec(src)
for i,f in enumerate(records):
 if f in old:continue
 for d,(w,h) in enumerate([(5,4),(6,5),(10,6),(8,5),(10,5)]):
  pieces=generate_unique(w,h,700000+i*1000+d*100,seen)
  if not pieces and d==0:
   w,h=5,5
   pieces=generate_unique(w,h,700000+i*1000+d*100,seen)
  if not pieces:raise RuntimeError(f'no unique board {f["code"]} {d} {w}x{h}')
  seen.add(sig(w,h,pieces))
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
