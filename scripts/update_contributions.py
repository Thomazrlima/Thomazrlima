import argparse, datetime, math, re, urllib.request
from pathlib import Path
parser=argparse.ArgumentParser(description="Render public GitHub contribution calendar as a lightweight isometric SVG.")
parser.add_argument("--html", type=Path, help="Offline public calendar fixture for testing.")
parser.add_argument("--output", type=Path, default=Path("assets/contributions-3d.svg"))
args=parser.parse_args()
if args.html:
    s=args.html.read_text(encoding="utf-8")
else:
    url="https://github.com/users/Thomazrlima/contributions"
    request=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0","Accept":"text/html"})
    with urllib.request.urlopen(request,timeout=30) as response:
        s=response.read(2_000_000).decode("utf-8")
tips=dict(re.findall(r'<tool-tip\b[^>]*for="(contribution-day-component-[^"]+)"[^>]*>([^<]*)</tool-tip>',s))
days=[]
for tag in re.findall(r'<td\b[^>]*data-date[^>]*>',s):
 a=dict(re.findall(r'([\w-]+)="([^"]*)"',tag))
 if a.get('id') not in tips: continue
 x=re.match(r'([\d,]+) contribution',tips[a['id']])
 if not x and not tips[a['id']].startswith('No contributions'): raise ValueError('Unexpected contribution tooltip')
 count=int(x.group(1).replace(',','')) if x else 0
 day,week=map(int,a['id'].split('-')[-2:])
 days.append((week,day,a['data-date'],count,int(a['data-level'])))
assert 365<=len(days)<=372 and len(days)==len({d[2] for d in days})
assert len(days)==len(tips)
assert all(0<=d<=6 and 0<=w<=53 and 0<=l<=4 and n>=0 for w,d,dt,n,l in days)
dates=sorted(datetime.date.fromisoformat(d[2]) for d in days)
assert all((b-a).days==1 for a,b in zip(dates,dates[1:]))
if not args.html: assert abs((datetime.date.today()-dates[-1]).days)<=2
assert all(n>0 or level==0 for _,_,_,n,level in days)
count=sum(d[3] for d in days);min_dt=min(d[2] for d in days); max_dt=max(d[2] for d in days)
maxc=max(d[3] for d in days)
print(len(days),count,min_dt,max_dt,maxc)
colors=["#2a3745","#176493","#168cc3","#25a9eb","#65ceff"]
front=["#1b2631","#10486f","#106691","#1282b3","#389fd2"]
side=["#202b37","#145681","#1378a8","#1993cb","#47b1e4"]
tops=["#344758","#2383bc","#2aaee2","#57c2f5","#a3e8ff"]
parts=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="505" viewBox="0 0 1000 505" role="img" aria-labelledby="title desc">',
'<title id="title">Calendário de contribuições em peças 3D</title>',f'<desc id="desc">Calendário de contribuições visíveis de {min_dt} a {max_dt}, total {count}. Cada dia tem uma peça com intensidade definida pelo calendário público do GitHub.</desc>',
'<rect x="1" y="1" width="998" height="503" rx="12" fill="#0d1117" stroke="#30363d" stroke-width="2"/>',
'<defs>']
def pts(coords): return ' '.join(f'{a:.1f},{b:.1f}' for a,b in coords)
# Reusable stacked toy-brick geometry, four circular studs on each exposed face.
for l in range(5):
    h=2 if l==0 else l*7
    parts.append(f'<g id="brick{l}">')
    for n in range(max(1,l)):
        z0=0 if l==0 else n*7
        z1=h if l==0 else (n+1)*7
        # Visible side and front faces; layers retain a visible horizontal seam.
        faces=[([(14,5-z1),(4.5,10.2-z1),(4.5,10.2-z0),(14,5-z0)],side[l]),
               ([(4.5,10.2-z1),(-9.5,5.2-z1),(-9.5,5.2-z0),(4.5,10.2-z0)],front[l])]
        for poly,fill in faces:
            parts.append(f'<polygon points="{pts(poly)}" fill="{fill}" stroke="#0d1117" stroke-opacity=".2" stroke-width=".35"/>')
    top=[(0,-h),(14,5-h),(4.5,10.2-h),(-9.5,5.2-h)]
    parts.append(f'<polygon points="{pts(top)}" fill="{colors[l]}" stroke="#0d1117" stroke-opacity=".28" stroke-width=".4"/>')
    for u,v in [(0.24,0.24),(.73,.24),(.24,.73),(.73,.73)]:
        x=14*u-9.5*v; y=5*u+5.2*v-h
        # Raised stud: ellipse at the base, narrow sidewall and brighter top face.
        parts.append(f'<ellipse cx="{x:.2f}" cy="{y+.6:.2f}" rx="1.93" ry="1.02" fill="{front[l]}"/>')
        parts.append(f'<path d="M{x-1.93:.2f} {y-.8:.2f}V{y+.35:.2f}Q{x:.2f} {y+1.85:.2f} {x+1.93:.2f} {y+.35:.2f}V{y-.8:.2f}Z" fill="{side[l]}"/>')
        parts.append(f'<ellipse cx="{x:.2f}" cy="{y-.8:.2f}" rx="1.93" ry="1.02" fill="{tops[l]}" stroke="{colors[l]}" stroke-width=".25"/>')
    parts.append('</g>')
parts.append('</defs>')
parts.extend(['<g font-family="Poppins, Arial, sans-serif">','<text x="29" y="34" font-size="20" fill="#f0f6fc" font-weight="600">Contribuições</text>',
'<text x="29" y="53" font-size="11" fill="#8b949e" letter-spacing=".8">CALENDÁRIO · 12 MESES</text>',
f'<text x="972" y="34" text-anchor="end" fill="#58baff" font-size="22" font-weight="600">{count:,}</text>'.replace(',','.'),
'<text x="972" y="53" text-anchor="end" fill="#8b949e" font-size="11">contribuições visíveis no GitHub</text>'])
# Isometric projection along week and weekday axes.
def coord(w,d): return 112+w*16.0-d*10.5, 100+w*6.05+d*5.8
# Paint far to near based on screen depth.
for w,d,dt,n,l in sorted(days,key=lambda t:(coord(t[0],t[1])[1],t[0],t[1])):
    x,y=coord(w,d)
    label=f'{dt}: {n} {"contribuição" if n==1 else "contribuições"}'
    parts.append(f'<use xlink:href="#brick{l}" x="{x:.1f}" y="{y:.1f}"><title>{label}</title></use>')
# The full 12-month interval is explicit rather than inferred from chart orientation.
parts.append(f'<text x="30" y="476" fill="#8b949e" font-size="12">{min_dt[8:10]}/{min_dt[5:7]}/{min_dt[:4]} — {max_dt[8:10]}/{max_dt[5:7]}/{max_dt[:4]}</text>')
parts.append('<text x="30" y="491" font-size="10" fill="#8b949e">Cada peça representa um dia · altura e cor seguem a intensidade do GitHub</text>')
parts.append('<text x="817" y="482" font-size="10" fill="#8b949e">Menos</text>')
for i,fill in enumerate(colors): parts.append(f'<rect x="{853+i*15}" y="473" width="12" height="12" rx="2" fill="{fill}"/>')
parts.append('<text x="970" y="482" text-anchor="end" font-size="10" fill="#8b949e">Mais</text></g></svg>')
args.output.parent.mkdir(parents=True,exist_ok=True)
tmp=args.output.with_suffix(args.output.suffix+'.tmp')
tmp.write_text('\n'.join(parts)+'\n',encoding='utf-8')
tmp.replace(args.output)
