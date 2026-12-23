import argparse, datetime, math, re, urllib.request
from pathlib import Path
parser=argparse.ArgumentParser(description="Render public GitHub contribution calendar as a lightweight isometric SVG.")
parser.add_argument("--html", type=Path, help="Offline public calendar fixture for testing.")
parser.add_argument("--output", type=Path, default=Path("assets/contributions-lego.svg"))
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
# LEGO-style blocks in an original horizontal cabinet projection. No post-render skew.
colors=["#344553","#37b455","#078fdb","#f7bc15","#ed3d46"]
front=["#24333f","#239142","#0573b2","#c99910","#b9242f"]
side=["#1d2934","#187132","#09598c","#9e790d","#93202c"]
tops=["#536775","#63d17a","#4ab8f2","#ffdb57","#ff747a"]
parts=['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="235" viewBox="0 0 1000 235" role="img" aria-labelledby="title desc">',
'<title id="title">Contribuições em peças LEGO horizontais</title>',f'<desc id="desc">Calendário de contribuições visíveis de {min_dt} a {max_dt}; total {count}. Cada peça representa um dia; cor e altura representam intensidade.</desc>',
'<rect x="1" y="1" width="998" height="233" rx="12" fill="#0d1117" stroke="#30363d" stroke-width="2"/>',
'<defs>']
def pts(coords): return " ".join(f"{a:.1f},{b:.1f}" for a,b in coords)
for l in range(5):
    h=2 if l==0 else l*8
    parts.append(f'<g id="brick{l}">')
    for n in range(max(1,l)):
        z0=0 if l==0 else n*8
        z1=h if l==0 else (n+1)*8
        faces=[([(14,-z1),(8,8-z1),(8,8-z0),(14,-z0)],side[l]),
               ([(8,8-z1),(-6,8-z1),(-6,8-z0),(8,8-z0)],front[l])]
        for poly,fill in faces:
            parts.append(f'<polygon points="{pts(poly)}" fill="{fill}" stroke="#0d1117" stroke-opacity=".25" stroke-width=".35"/>')
    top=[(0,-h),(14,-h),(8,8-h),(-6,8-h)]
    parts.append(f'<polygon points="{pts(top)}" fill="{colors[l]}" stroke="#0d1117" stroke-opacity=".34" stroke-width=".45"/>')
    # Each stud is constructed as a small cylinder with horizontal ellipse and visible vertical edge.
    for u,v in [(0.24,.24),(.73,.24),(.24,.73),(.73,.73)]:
        x=14*u-6*v; y=8*v-h
        parts.append(f'<ellipse cx="{x:.2f}" cy="{y+.45:.2f}" rx="2.0" ry="1.18" fill="{front[l]}"/>')
        parts.append(f'<path d="M{x-2:.2f} {y-1.0:.2f}V{y+.35:.2f}Q{x:.2f} {y+1.85:.2f} {x+2:.2f} {y+.35:.2f}V{y-1.0:.2f}Z" fill="{side[l]}"/>')
        parts.append(f'<ellipse cx="{x:.2f}" cy="{y-1:.2f}" rx="2" ry="1.18" fill="{tops[l]}" stroke="{front[l]}" stroke-width=".3"/>')
    parts.append("</g>")
parts.append("</defs>")
parts.extend(['<g font-family="Poppins, Arial, sans-serif">','<text x="29" y="34" font-size="20" fill="#f0f6fc" font-weight="600">Contribuições</text>',
'<text x="29" y="53" font-size="11" fill="#8b949e" letter-spacing=".8">CALENDÁRIO · 12 MESES</text>',
f'<text x="972" y="34" text-anchor="end" fill="#58baff" font-size="22" font-weight="600">{count:,}</text>'.replace(",","."),'<text x="972" y="53" text-anchor="end" fill="#8b949e" font-size="11">contribuições visíveis no GitHub</text>'])
months=["jan","fev","mar","abr","mai","jun","jul","ago","set","out","nov","dez"]
monthseen=set()
for w,d,dt,n,l in sorted(days):
    date=datetime.date.fromisoformat(dt);key=(date.year,date.month)
    if key not in monthseen:
        monthseen.add(key)
        if date.day<=7:parts.append(f'<text x="{74+w*16.3}" y="77" fill="#8b949e" font-size="11">{months[date.month-1]}</text>')
# Straight week axis. The front edge of every brick is horizontal; only depth recedes.
def coord(w,d):return 72+w*16.3-d*6,116+d*10
for w,d,dt,n,l in sorted(days,key=lambda t:(t[1],t[0])):
    x,y=coord(w,d); label=f'{dt}: {n} {"contribuição" if n==1 else "contribuições"}'
    parts.append(f'<use xlink:href="#brick{l}" x="{x:.1f}" y="{y:.1f}"><title>{label}</title></use>')
parts.append('<text x="30" y="210" fill="#8b949e" font-size="10">Cada peça representa um dia · altura e cor seguem a intensidade do GitHub</text>')
parts.append('<text x="817" y="210" font-size="10" fill="#8b949e">Menos</text>')
for i,fill in enumerate(colors):parts.append(f'<rect x="{853+i*15}" y="201" width="12" height="12" rx="2" fill="{fill}"/>')
parts.append('<text x="970" y="210" text-anchor="end" font-size="10" fill="#8b949e">Mais</text></g></svg>')
args.output.parent.mkdir(parents=True,exist_ok=True)
tmp=args.output.with_suffix(args.output.suffix+".tmp")
tmp.write_text("\n".join(parts)+"\n",encoding="utf-8")
tmp.replace(args.output)
