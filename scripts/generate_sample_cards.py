#!/usr/bin/env python3
"""Generate original SVG sample cards for styles/compositions without distributable source images.
Cards are abstract, palette-driven illustrations created for this project (no third-party artwork).
Output: assets/cards/<slug>.svg (600x800).
"""
import math, os, random
ROOT=os.path.join(os.path.dirname(__file__),'..')
OUT=os.path.join(ROOT,'assets','cards'); os.makedirs(OUT,exist_ok=True)

CHARS=[
("01-shuangcheng-houhui-houtu-3d",["#1B1A15","#3D483F","#C67B44","#E3C396"]),
("02-kelaiyin-lanbai-chahua",["#164BB8","#1B2335","#94A6D4","#F2F5FA"]),
("03-mengfeisi-jihe-menghe",["#483459","#B9A3DC","#EE9EC9","#FAF8FA"]),
("04-rouwu-tonghua-youcai",["#554C44","#BC463E","#DCCEC5","#EAE0D4"]),
("05-anhei-90s-sailulu",["#14171A","#3B5862","#86978E","#C64A42"]),
("06-weixun-shuicai-caiqian",["#262523","#7D6A5C","#C66654","#E1C5B0"]),
("07-ciji-ruantao-chaowan",["#43587A","#584B47","#C8AEA4","#F9F5F2"]),
("08-meiman-yingpai-houtu",["#282325","#63788A","#BA3A38","#C6A388"]),
("09-qingshuang-xiandai-manshe",["#524441","#5F788C","#CF5642","#EAE5DC"]),
("10-yingguang-nihong-yueye-gufeng",["#193152","#285A73","#43D6E6","#FF5B55"]),
("01-huacai-minzu-zhongcai",["#234A4C","#CE5944","#D8A24A","#EAD8C3"]),
("02-qianxi-fen-nihongman",["#1B1D2E","#507EC4","#EE6998","#F3D2D8"]),
("03-qingguang-qingtou-banhoutu",["#2B6299","#5D6E62","#E8B87E","#EBF0F4"]),
("04-rouguang-nihong-rongou-3d",["#14171F","#C674E8","#FF865E","#FFE7B5"]),
("05-80s-haibin-sailulu",["#23282E","#3980A3","#D84E3C","#ECE5D3"]),
("06-sirong-nihong-guangdiao-3d",["#1F1838","#385C96","#E36675","#E59F62"]),
("07-zhuhong-yuanri-xindongfang",["#1E2528","#3B6466","#B92924","#EAE3D2"]),
("08-saibo-xinghong-quanxiying",["#0B0B0F","#4B1027","#FF2449","#FF9EAA"]),
("09-qingkong-jineng-chaoku",["#3988D4","#BEE3D5","#F26863","#F2EBE5"]),
("10-moshi-feitu-qingnianman",["#23262A","#506478","#7D6A54","#AD4833"]),
]

def esc(s): return s
def char_svg(idx,slug,c):
    rnd=random.Random(idx*97+13)
    dark,mid,acc,light=c[0],c[1],c[2],c[3]
    # some palettes list accent in slot2; keep as given
    variant=idx%5; backdrop=idx%4
    dots=''.join(f'<circle cx="{rnd.randint(30,570)}" cy="{rnd.randint(30,760)}" r="{rnd.randint(2,6)}" fill="{light}" opacity="{rnd.uniform(.15,.5):.2f}"/>' for _ in range(36))
    brush=''.join(f'<path d="M{-40+i*28} {720-i*18} Q300 {620-i*22} 640 {700-i*14}" stroke="{acc if i%2 else mid}" stroke-width="{10+i*3}" fill="none" opacity=".16" stroke-linecap="round"/>' for i in range(7))
    if backdrop==0:
        back=f'<path d="M110 800 V330 a190 210 0 0 1 380 0 V800Z" fill="{mid}" opacity=".55"/><circle cx="300" cy="300" r="150" fill="{acc}" opacity=".9"/>'
    elif backdrop==1:
        back=f'<circle cx="300" cy="330" r="215" fill="{acc}"/><circle cx="300" cy="330" r="215" fill="none" stroke="{light}" stroke-width="3" opacity=".6"/><path d="M0 620 L600 430 V800 H0Z" fill="{mid}" opacity=".55"/>'
    elif backdrop==2:
        stripes=''.join(f'<path d="M{-200+i*70} 800 L{180+i*70} 0" stroke="{mid}" stroke-width="26" opacity=".35"/>' for i in range(12))
        back=stripes+f'<circle cx="452" cy="168" r="86" fill="{acc}"/>'
    else:
        grid=''.join(f'<circle cx="{60+x*60}" cy="{60+y*60}" r="4" fill="{light}" opacity=".35"/>' for x in range(9) for y in range(12))
        back=grid+f'<rect x="92" y="96" width="416" height="560" rx="208" fill="{mid}" opacity=".45"/><circle cx="300" cy="300" r="132" fill="{acc}" opacity=".85"/>'
    # hair variants
    if variant==0: hair=f'<path d="M188 392 C168 238 232 168 300 168 C372 168 434 242 414 398 C398 330 372 278 300 276 C230 278 202 330 188 392Z" fill="{dark}"/><path d="M188 380 C176 500 190 590 214 650 L252 650 C236 540 232 452 240 386Z M414 380 C428 500 414 590 390 650 L352 650 C368 540 370 452 362 386Z" fill="{dark}"/>'
    elif variant==1: hair=f'<path d="M196 360 L228 214 L268 292 L300 186 L336 292 L378 210 L408 362 C372 292 336 268 300 268 C262 268 226 294 196 360Z" fill="{dark}"/>'
    elif variant==2: hair=f'<circle cx="300" cy="176" r="52" fill="{dark}"/><path d="M196 386 C190 250 244 196 300 196 C358 196 412 252 406 386 C386 308 350 274 300 274 C250 274 216 308 196 386Z" fill="{dark}"/>'
    elif variant==3: hair=f'<path d="M186 430 C160 300 220 176 306 172 C398 168 448 286 420 442 C404 368 396 316 352 292 C300 264 226 286 204 356 C196 382 192 406 186 430Z" fill="{dark}"/><path d="M214 250 Q300 196 392 252" stroke="{acc}" stroke-width="10" fill="none" stroke-linecap="round"/>'
    else: hair=f'<path d="M202 350 C214 232 262 190 300 190 C342 190 390 234 400 350 L368 350 C360 288 336 262 300 262 C264 262 242 288 234 350Z" fill="{dark}"/><rect x="196" y="330" width="208" height="26" rx="13" fill="{acc}"/>'
    motif=''
    if idx%4==0: motif=f'<path d="M92 150 l14 34 34 14 -34 14 -14 34 -14-34 -34-14 34-14Z" fill="{light}"/><circle cx="500" cy="560" r="26" fill="none" stroke="{light}" stroke-width="8"/>'
    elif idx%4==1: motif=f'<rect x="70" y="120" width="64" height="64" fill="{acc}" transform="rotate(18 102 152)"/><path d="M486 96 l44 76 h-88Z" fill="{light}"/><path d="M74 560 q36-36 72 0 q36 36 72 0" stroke="{light}" stroke-width="9" fill="none"/>'
    elif idx%4==2: motif=f'<circle cx="104" cy="176" r="42" fill="none" stroke="{light}" stroke-width="10"/><path d="M470 540 h70 M505 505 v70" stroke="{light}" stroke-width="12" stroke-linecap="round"/>'
    else: motif=f'<path d="M70 650 C150 560 210 700 300 610 C390 520 450 660 540 570" stroke="{light}" stroke-width="8" fill="none" opacity=".7"/><circle cx="492" cy="150" r="18" fill="{light}"/>'
    palette=''.join(f'<circle cx="{228+i*48}" cy="752" r="15" fill="{col}" stroke="#fff" stroke-opacity=".55" stroke-width="2"/>' for i,col in enumerate(c))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 800" role="img" aria-label="原创风格样卡">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{dark}"/><stop offset="1" stop-color="{mid}"/></linearGradient>
<radialGradient id="glow" cx=".5" cy=".38" r=".65"><stop offset="0" stop-color="{light}" stop-opacity=".5"/><stop offset="1" stop-color="{light}" stop-opacity="0"/></radialGradient></defs>
<rect width="600" height="800" fill="url(#g)"/>{back}<rect width="600" height="800" fill="url(#glow)"/>{dots}{brush}{motif}
<path d="M128 800 C150 664 214 606 300 606 C386 606 452 664 474 800Z" fill="{mid}"/>
<path d="M128 800 C150 664 214 606 300 606 C386 606 452 664 474 800Z" fill="{dark}" opacity=".28"/>
<path d="M238 626 L300 716 L362 626 L330 606 L300 648 L270 606Z" fill="{acc}"/>
<rect x="272" y="520" width="56" height="104" rx="24" fill="{light}"/>
<ellipse cx="300" cy="402" rx="104" ry="132" fill="{light}"/>
<ellipse cx="196" cy="410" rx="20" ry="34" fill="{light}"/><ellipse cx="404" cy="410" rx="20" ry="34" fill="{light}"/>
{hair}
<path d="M238 414 q20-14 40 0 M322 414 q20-14 40 0" stroke="{dark}" stroke-width="7" fill="none" stroke-linecap="round"/>
<circle cx="258" cy="432" r="7" fill="{dark}"/><circle cx="342" cy="432" r="7" fill="{dark}"/>
<path d="M300 438 q-8 34 6 44" stroke="{dark}" stroke-width="5" fill="none" opacity=".55" stroke-linecap="round"/>
<path d="M272 512 q28 18 56 0" stroke="{acc}" stroke-width="9" fill="none" stroke-linecap="round"/>
<circle cx="226" cy="482" r="22" fill="{acc}" opacity=".38"/><circle cx="374" cy="482" r="22" fill="{acc}" opacity=".38"/>
<circle cx="196" cy="462" r="9" fill="{acc}"/><circle cx="404" cy="462" r="9" fill="{acc}"/>
<path d="M236 640 q64 42 128 0" stroke="{light}" stroke-width="6" fill="none" opacity=".8"/>
<circle cx="300" cy="676" r="13" fill="{acc}" stroke="{light}" stroke-width="3"/>
{palette}</svg>'''

# composition scenes: slug -> inner svg (600x800), palettes hand-picked
def comp(slug,bg,inner):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 800" role="img" aria-label="原创构图样卡"><rect width="600" height="800" fill="{bg}"/>{inner}</svg>'''
def fig(x,y,s,col,flip=1):
    return f'<g transform="translate({x} {y}) scale({flip*s} {s})"><circle cx="0" cy="-70" r="26" fill="{col}"/><path d="M-16 -42 Q0 -52 16 -42 L24 58 L6 58 L0 6 L-8 58 L-26 58Z" fill="{col}"/></g>'

COMPS={}
COMPS['11-zhangli']=comp('x','#14161c',
 '<path d="M-40 760 L640 60 L640 800 L-40 800Z" fill="#232936"/>'
 '<circle cx="468" cy="170" r="104" fill="#e85d1f"/>'
 +fig(150,620,1.5,'#f3efe7')+
 '<path d="M196 548 L420 250" stroke="#f3efe7" stroke-width="7" stroke-dasharray="3 18" stroke-linecap="round"/>'
 '<path d="M60 700 L540 120" stroke="#ffb37a" stroke-width="4" opacity=".7"/>')
COMPS['12-poge']=comp('x','#efe9dc',
 '<rect x="110" y="110" width="380" height="560" fill="#1c1a17"/><rect x="110" y="110" width="380" height="560" fill="none" stroke="#c15f3c" stroke-width="10"/>'
 '<circle cx="300" cy="330" r="118" fill="#e85d1f"/>'
 +fig(392,520,2.0,'#f7f2e7')+
 '<path d="M452 360 l70-54 M470 430 l84-18 M448 300 l46-76" stroke="#1c1a17" stroke-width="10" stroke-linecap="round"/>')
grid=''.join(fig(88+x*106,150+y*150,0.78,'#e85d1f' if (x==2 and y==2) else '#8b93a5') for x in range(5) for y in range(5))
COMPS['13-chongfu']=comp('x','#171a21',grid+'<circle cx="300" cy="450" r="86" fill="none" stroke="#ffb37a" stroke-width="5" stroke-dasharray="8 10"/>')
rhythm=''.join(fig(70+i*92,650-i*8,0.55+i*0.34,'#f3efe7' if i<5 else '#e85d1f') for i in range(6))
COMPS['14-jiezou']=comp('x','#1d2733','<path d="M0 700 Q300 620 600 520 V800 H0Z" fill="#11161e"/>'+rhythm+'<path d="M50 560 Q300 430 552 250" stroke="#ffb37a" stroke-width="5" fill="none" stroke-dasharray="2 16" stroke-linecap="round"/>')
# golden spiral approx arcs
pts=[]
for i in range(140):
    t=i/139*math.pi*4.4; r=18+235*(i/139)
    pts.append(f"{300+r*math.cos(t):.0f},{400+r*math.sin(t)*1.18:.0f}")
COMPS['15-luoxuan']=comp('x','#10131a',f'<polyline points="{" ".join(pts)}" fill="none" stroke="#e8b87e" stroke-width="7" stroke-linecap="round"/><circle cx="300" cy="400" r="34" fill="#e85d1f"/>'+fig(300,412,0.62,'#fff7ea'))
COMPS['16-cengci']=comp('x','#cfd8dd',
 '<circle cx="438" cy="168" r="72" fill="#e8b87e"/>'
 '<path d="M0 430 L170 300 L330 420 L470 320 L600 430 V800 H0Z" fill="#8fa3ad"/>'
 '<path d="M0 540 L200 410 L390 540 L600 440 V800 H0Z" fill="#4d6572"/>'
 '<path d="M0 800 V620 L180 540 L360 650 L600 560 V800Z" fill="#16202a"/>'
 +fig(300,690,1.25,'#05080c'))
COMPS['17-fukongjian']=comp('x','#f2ede2',
 '<path d="M300 96 C420 96 500 210 500 360 C500 540 410 704 300 704 C190 704 100 540 100 360 C100 210 180 96 300 96Z" fill="#1c1a17"/>'
 '<path d="M300 170 C380 170 432 252 432 362 C432 492 372 620 300 620 C228 620 168 492 168 362 C168 252 220 170 300 170Z" fill="#f2ede2"/>'
 +fig(300,468,1.05,'#c15f3c'))
COMPS['18-jianying']=comp('x','#2a160f',
 '<circle cx="300" cy="360" r="228" fill="#e85d1f"/><circle cx="300" cy="360" r="228" fill="none" stroke="#ffb37a" stroke-width="4" opacity=".7"/>'
 '<path d="M0 800 V664 Q300 596 600 664 V800Z" fill="#0d0906"/>'
 +fig(300,636,1.9,'#0d0906')+
 '<path d="M300 470 L452 396" stroke="#0d0906" stroke-width="16" stroke-linecap="round"/>')
COMPS['19-daoying']=comp('x','#16222e',
 '<circle cx="300" cy="214" r="96" fill="#e8eef2"/>'
 +fig(300,392,1.15,'#0a0f14')+
 '<rect y="430" width="600" height="370" fill="#1d3a4d"/>'
 '<g opacity=".55" transform="translate(0 872) scale(1 -1)">'+fig(300,392,1.15,'#bcd6e4')+'</g>'
 +''.join(f'<path d="M{40+i*18} {470+i*34} q60-16 120 0 q60 16 120 0" stroke="#7fb2c9" stroke-width="4" fill="none" opacity=".55"/>' for i in range(8)))
COMPS['20-cuoshi']=comp('x','#ece7db',
 '<path d="M120 640 V300 L300 170 L480 300 V640Z" fill="#1c1a17"/>'
 '<path d="M218 640 V420 a82 82 0 0 1 164 0 V640Z" fill="#ece7db"/>'
 '<circle cx="300" cy="300" r="54" fill="#c15f3c"/>'
 +fig(300,560,0.95,'#1c1a17')+
 '<path d="M120 640 H480" stroke="#c15f3c" stroke-width="10"/>')
COMPS['49-xuannian']=comp('x','#070708',
 '<rect x="252" y="70" width="96" height="660" fill="#f3d9a4"/>'
 '<rect x="252" y="70" width="96" height="660" fill="none" stroke="#3a2c18" stroke-width="6"/>'
 '<path d="M252 730 L120 800 H600 L348 730Z" fill="#e8b87e" opacity=".28"/>'
 +fig(322,560,1.2,'#070708')+
 '<circle cx="326" cy="420" r="7" fill="#fff"/>')
COMPS['50-chongtu']=comp('x','#191b22',
 '<path d="M0 0 H600 L300 400Z" fill="#26324a"/><path d="M0 800 H600 L300 400Z" fill="#3a1f1a"/>'
 '<circle cx="300" cy="400" r="92" fill="#f3efe7"/><circle cx="300" cy="400" r="58" fill="#e85d1f"/>'
 +fig(118,400,1.7,'#9fc3e8')+fig(482,400,1.7,'#ffb37a',-1)+
 '<path d="M190 400 H410" stroke="#fff" stroke-width="6" stroke-dasharray="4 16" stroke-linecap="round"/>')
COMPS['51-fancha']=comp('x','#20241f',
 '<circle cx="300" cy="330" r="190" fill="#e9dfc9"/>'
 '<path d="M168 300 q-58-96 22-150 q26 74 76 92 M432 300 q58-96-22-150 q-26 74-76 92" fill="#14161c"/>'
 '<ellipse cx="300" cy="360" rx="142" ry="128" fill="#14161c"/>'
 '<circle cx="248" cy="338" r="13" fill="#f3efe7"/><circle cx="352" cy="338" r="13" fill="#f3efe7"/>'
 '<path d="M246 438 q54 34 108 0" stroke="#f3efe7" stroke-width="9" fill="none" stroke-linecap="round"/>'
 '<g transform="translate(300 612)"><path d="M0 0 V64" stroke="#7fae7a" stroke-width="8"/><circle cx="0" cy="-26" r="24" fill="#fff"/><circle cx="-26" cy="-6" r="20" fill="#f6c9d4"/><circle cx="26" cy="-6" r="20" fill="#f6c9d4"/><circle cx="0" cy="-8" r="13" fill="#e8b87e"/></g>')
COMPS['52-liubai']=comp('x','#f4f0e6',
 '<circle cx="468" cy="150" r="46" fill="#c15f3c"/>'
 '<path d="M0 742 Q300 706 600 742" stroke="#1c1a17" stroke-width="5" fill="none"/>'
 +fig(150,716,0.72,'#1c1a17')+
 '<path d="M196 724 q90-22 180 0" stroke="#8a8274" stroke-width="4" fill="none" stroke-dasharray="2 12" stroke-linecap="round"/>')

for i,(slug,c) in enumerate(CHARS):
    open(os.path.join(OUT,slug+'.svg'),'w').write(char_svg(i,slug,c))
for slug,svg in COMPS.items():
    open(os.path.join(OUT,slug+'.svg'),'w').write(svg)
print('wrote',len(CHARS)+len(COMPS),'cards to',OUT)
