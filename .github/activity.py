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
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="194" viewBox="0 0 1000 194" font-family="Arial,sans-serif" fill="#eef5ff"><rect width="1000" height="194" rx="18" fill="#0b192c"/>']
for x,label in [(32,f"{sum(values)} contributions"),(345,f"{sum(v>0 for v in values)} active days"),(645,"Last 52 weeks")]:
    parts.append(f'<text x="{x}" y="43" font-weight="bold" font-size="23">{label}</text>')
for i,v in enumerate(weeks):
    h = round(81*v/max(1,max(weeks)))+3
    color = "#67edd0" if v else "#425779"
    parts.append(f'<rect x="{32+i*18}" y="{143-h}" width="13" height="{h}" rx="2" fill="{color}"><title>{v} contributions</title></rect>')
for x,t in [(32,days[-364][0]),(425,"Weekly activity"),(864,days[-1][0])]:
    parts.append(f'<text x="{x}" y="174" fill="#acc1de" font-size="17">{t}</text>')
Path("assets/activity.svg").write_text("\n".join(parts+["</svg>"]),encoding="utf8")
