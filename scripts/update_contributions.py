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
colors=['#17222e','#14496a','#176b9d','#168bc9','#55b8f2']
front=['#101923','#11314a','#124968','#0b5a83','#247fac']
side=['#0c151d','#0b283b','#103b54','#0a4a68','#1a688d']
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="220" viewBox="0 0 1000 220" role="img" aria-labelledby="title desc">',
'<title id="title">Contribuições no GitHub em 3D</title>',f'<desc id="desc">Calendário de contribuições visíveis de {min_dt} a {max_dt}, total {count}, intensidade do calendário e altura em escala logarítmica.</desc>',
'<rect x="1" y="1" width="998" height="218" rx="12" fill="#0d1117" stroke="#30363d" stroke-width="2"/>',
'<g font-family="Poppins, Arial, sans-serif">','<text x="28" y="33" font-size="20" fill="#f0f6fc" font-weight="600">Contribuições</text>',
'<text x="28" y="51" font-size="11" fill="#8b949e" letter-spacing=".8">CALENDÁRIO · 12 MESES</text>',
f'<text x="970" y="33" text-anchor="end" fill="#58baff" font-size="22" font-weight="600">{count:,}</text>'.replace(',','.'),
'<text x="970" y="51" text-anchor="end" fill="#8b949e" font-size="11">contribuições visíveis no GitHub</text>']
# depth axis and month labels
months=['jan','fev','mar','abr','mai','jun','jul','ago','set','out','nov','dez']
monthseen=set()
for w,d,dt,n,l in sorted(days):
 date=datetime.date.fromisoformat(dt)
 key=(date.year,date.month)
 if key not in monthseen:
  monthseen.add(key)
  if date.day<=7:
   parts.append(f'<text x="{29+w*16}" y="77" fill="#8b949e" font-size="11">{months[date.month-1]}</text>')
for w,d,dt,n,l in sorted(days,key=lambda x:(x[1],x[0])):
 x=30+w*16+d*7.0;y=112+d*11
 h=0 if not n else 4+27*math.log1p(n)/math.log1p(max(1,maxc))
 x2=x+12.6;sx=6;sy=7.4
 def p(coords): return ' '.join(f'{a:.1f},{b:.1f}' for a,b in coords)
 top=[(x,y-h),(x2,y-h),(x2+sx,y+sy-h),(x+sx,y+sy-h)]
 frontface=[(x+sx,y+sy-h),(x2+sx,y+sy-h),(x2+sx,y+sy),(x+sx,y+sy)]
 rightface=[(x2,y-h),(x2+sx,y+sy-h),(x2+sx,y+sy),(x2,y)]
 parts.append(f'<g><title>{dt}: {n} {"contribuição" if n==1 else "contribuições"}</title>')
 if h:
  parts.append(f'<polygon points="{p(frontface)}" fill="{front[l]}"/>')
  parts.append(f'<polygon points="{p(rightface)}" fill="{side[l]}"/>')
 parts.append(f'<polygon points="{p(top)}" fill="{colors[l]}"/></g>')
parts.append('<text x="30" y="199" font-size="10" fill="#8b949e">Cada bloco representa um dia · altura em escala logarítmica</text>')
parts.append('<text x="820" y="199" font-size="10" fill="#8b949e">Menos</text>')
for i,fill in enumerate(colors):parts.append(f'<rect x="{855+i*15}" y="190" width="12" height="12" rx="2" fill="{fill}"/>')
parts.append('<text x="970" y="199" text-anchor="end" font-size="10" fill="#8b949e">Mais</text></g></svg>')
args.output.parent.mkdir(parents=True,exist_ok=True)
tmp=args.output.with_suffix(args.output.suffix+'.tmp')
tmp.write_text('\n'.join(parts)+'\n',encoding='utf-8')
tmp.replace(args.output)
