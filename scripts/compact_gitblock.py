"""Recompose the upstream Git Block SVG as a horizontal calendar; preserve its actual bricks.
Upstream renderer: https://github.com/yoshi389111/github-profile-3d-contrib (MIT).
"""
import argparse, math, re
from pathlib import Path
import xml.etree.ElementTree as ET
NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
T = lambda n: f"{{{NS}}}{n}"
p = argparse.ArgumentParser()
p.add_argument("source", type=Path)
p.add_argument("destination", type=Path)
args = p.parse_args()
src = ET.parse(args.source).getroot()
assert src.tag == T("svg") and not any(e.tag == T("script") for e in src.iter())
groups = [e for e in src if e.tag == T("g")]
cal = next(g for g in groups if 365 <= len(g) <= 372 and all('translate(' in x.get('transform','') for x in g))
summary = next(g for g in groups if any(e.tag==T("text") and (e.text or "").strip()=="contributions" for e in g))
count = next(e.text for e in summary if e.tag==T("text") and re.fullmatch(r"[0-9,]+",(e.text or "").strip()))
period = next(e.text for e in summary if e.tag==T("text") and re.fullmatch(r"\d{4}-\d{2}-\d{2} / \d{4}-\d{2}-\d{2}",(e.text or "").strip()))
coords=[]
for cell in cal:
    m=re.fullmatch(r"translate\(([-.\d]+)\s+([-.\d]+)\)",cell.get("transform",""))
    assert m
    x,y=map(float,m.groups())
    coords.append((x,y))
    for parent in cell.iter():
        for c in list(parent):
            if c.tag==T("animateTransform"):parent.remove(c)
shear=math.tan(math.pi/6)
minx=min(x for x,y in coords)-6
maxx=max(x for x,y in coords)+45
ys=[y-shear*x for x,y in coords]
miny=min(ys)-29
maxy=max(ys)+12
scale=min(950/(maxx-minx),214/(maxy-miny))
left=(1000-scale*(maxx-minx))/2-scale*minx
top=68-scale*miny
height=math.ceil(68+scale*(maxy-miny)+30)
out=ET.Element(T("svg"),{"width":"1000","height":str(height),"viewBox":f"0 0 1000 {height}","role":"img","aria-label":"Calendário horizontal de contribuições em peças LEGO"})
def sub(parent,tag,attr,text=None):
    e=ET.SubElement(parent,T(tag),{k:str(v) for k,v in attr.items()});e.text=text;return e
style=src.find(T("style"));assert style is not None
sty=style.text or ""
# Keep the official stud bitmap patterns. Adapt only the empty base to the profile's dark theme,
# and the violet-blue rank to the site's blues.
recolors={
 "cont-top-bg-0":"#293a49","cont-top-fg-0":"#526777",
 "cont-right-bg-0":"#192631","cont-right-fg-0":"#324757",
 "cont-left-bg-0":"#202f3b","cont-left-fg-0":"#42596a",
 "cont-top-bg-2":"#0494ea","cont-top-fg-2":"#074568",
 "cont-right-bg-2":"#05649c","cont-right-fg-2":"#063750",
 "cont-left-bg-2":"#077bbd","cont-left-fg-2":"#06415e",
}
for cls,color in recolors.items():
    sty,n=re.subn(r'(\.'+cls+r'\s*\{\s*fill:\s*)[^;]+;',lambda m:m.group(1)+color+';',sty)
    assert n>=1,cls
sub(out,"style",{},sty)
defs=src.find(T("defs"));assert defs is not None;out.append(defs)
sub(out,"rect",{"x":1,"y":1,"width":998,"height":height-2,"rx":12,"fill":"#0d1117","stroke":"#30363d","stroke-width":2})
t=sub(out,"g",{"font-family":"Poppins, Arial, sans-serif"})
sub(t,"text",{"x":28,"y":33,"font-size":20,"font-weight":600,"fill":"#f0f6fc"},"Contribuições")
sub(t,"text",{"x":28,"y":52,"font-size":11,"fill":"#8b949e","letter-spacing":".8"},"CALENDÁRIO · 12 MESES")
sub(t,"text",{"x":972,"y":33,"text-anchor":"end","font-size":22,"font-weight":600,"fill":"#58baff"},count.replace(",","."))
sub(t,"text",{"x":972,"y":52,"text-anchor":"end","font-size":11,"fill":"#8b949e"},"contribuições visíveis no GitHub")
cal.set("transform",f"translate({left:.5f},{top:.5f}) scale({scale:.6f}) matrix(1,-{shear:.9f},0,1,0,0)")
out.append(cal)
sub(out,"text",{"x":28,"y":height-13,"font-family":"Poppins, Arial, sans-serif","font-size":10.5,"fill":"#8b949e"},period.replace(" / "," — "))
sub(out,"text",{"x":972,"y":height-13,"text-anchor":"end","font-family":"Poppins, Arial, sans-serif","font-size":10.5,"fill":"#8b949e"},"Cada peça representa um dia")
args.destination.parent.mkdir(parents=True,exist_ok=True)
tmp=args.destination.with_suffix(".svg.tmp")
ET.ElementTree(out).write(tmp,encoding="utf-8",xml_declaration=True)
tmp.replace(args.destination)
