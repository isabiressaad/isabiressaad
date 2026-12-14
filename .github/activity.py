from pathlib import Path
import re
from urllib.request import urlopen

with urlopen("https://github.com/users/isabiressaad/contributions", timeout=30) as response:
    html = response.read().decode()
dates = re.findall(r'data-date="([\d-]+)" id="([^"]+)"', html)
counts = dict(re.findall(r'for="(contribution-day-component-[^"]+)"[^>]*>(No|[\d,]+) contributions? on', html))
days = sorted((day, int(counts[key].replace("No","0").replace(",",""))) for day,key in dates)
if len(days) < 364:
    raise ValueError("Incomplete GitHub calendar")
values = [n for _,n in days[-364:]]
weeks = [sum(values[i:i+7]) for i in range(0,364,7)]
# Visit active cells in each week, weaving through quiet weeks.
route = []
for x in range(52):
    rows = [y for y in range(7) if values[7*x+y]]
    target = [3,2,1,1,2,3,4,5,5,4][x%10]
    y = route[-1][1] if route else 3
    route.append((x,y))
    for end in sorted(rows, reverse=y>3) or [target]:
        while y != end:
            y += 1 if end > y else -1
            route.append((x,y))

parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="370" viewBox="0 0 1000 370" font-family="Arial,sans-serif" fill="#ecf5ff">
<title>Public GitHub activity over 52 weeks</title>
<defs><linearGradient id="mint" x2="0" y2="1"><stop stop-color="#61f6d7"/><stop offset="1" stop-color="#9375ff"/></linearGradient></defs>
<rect width="1000" height="370" rx="18" fill="#0b152b"/>
<style>
.empty{fill:#21334e}.sub{fill:#adbfdf}.line{stroke:#31425f}
@media(prefers-color-scheme:light){svg>rect:first-of-type{fill:#f1f6ff}text{fill:#132744}.sub{fill:#405173}.empty{fill:#d5e1f4}.line{stroke:#c3cee7}}
@media(prefers-reduced-motion:no-preference){
.bar{transform-origin:bottom;transform-box:fill-box;animation:grow 6s ease-in-out infinite}
@keyframes grow{0%,100%{transform:scaleY(1)}8%{transform:scaleY(.08)}25%,95%{transform:scaleY(1)}}
.snake{animation:travel 16s linear infinite}
@keyframes travel{''']
for i,(x,y) in enumerate(route):
    opacity = min(1,i/2)
    parts.append(f'{95*i/(len(route)-1):.3f}%{{transform:translate({32+x*18}px,{80+y*18}px);opacity:{opacity}}}')
parts.append('98%{opacity:0}100%{opacity:0}}')
for i,v in enumerate(values):
    if v:
        at = 95*route.index(divmod(i,7))/(len(route)-1)
        parts.append(f'.day{i}{{animation:eat{i} 16s linear infinite}}@keyframes eat{i}{{{max(0,at-.2):.3f}%{{opacity:1}}{at+.2:.3f}%,96%{{opacity:.1}}100%{{opacity:1}}}}')
parts.append('}</style>')
def label(x,y,text,size=17,cls="sub"):
    parts.append(f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" font-weight="600">{text}</text>')
label(32,46,"Public contributions",25,"title")
label(700,46,"Last 52 weeks",19)
label(884,46,sum(values),22,"title")
for i,n in enumerate(values):
    x,y=divmod(i,7)
    style = f'class="day{i}" fill="{"#28c9b2" if n<4 else "#997afa"}"' if n else 'class="empty"'
    parts.append(f'<rect x="{32+x*18}" y="{80+y*18}" width="14" height="14" rx="4" {style}/>')
for j,color in reversed(list(enumerate(["#51ffdb","#25d4c3","#38b8d0","#578ee5","#8065ff","#997bff","#ae99ff"]))):
    parts.append(f'<g class="snake" style="animation-delay:{j*15.2/(len(route)-1):.4f}s" opacity="0"><rect width="15" height="15" rx="5" fill="{color}"/>')
    if not j:
        parts.append('<path d="M10 4v2m0 3v2" stroke="#091433" stroke-width="2.5" stroke-linecap="round"/>')
    parts.append('</g>')
parts.append('<path class="line" d="M32 220H965"/>')
label(32,253,"Weekly activity",21,"title")
label(750,253,f"Peak  /  {max(weeks)} per week")
for x,n in enumerate(weeks):
    h = 4+round(60*n/max(1,max(weeks)))
    parts.append(f'<rect class="bar" style="animation-delay:{x*.035:.3f}s" x="{32+x*18}" y="{329-h}" width="14" height="{h}" rx="3" fill="url(#mint)"/>')
label(32,355,days[-364][0])
label(867,355,days[-1][0])
Path("assets/activity.svg").write_text("\n".join(parts+["</svg>"]),encoding="utf8")

