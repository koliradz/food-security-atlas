"""Generate a portable interactive selection from the Streamlit charts."""
from streamlit.testing.v1 import AppTest
from pathlib import Path
import json
import plotly.io as pio
from plotly.offline import get_plotlyjs

app=AppTest.from_file(str(Path(__file__).with_name('app.py')),default_timeout=45).run()
sections=[]
for page, titles in [
    ('Overview',['Highest reported FIES shares · 2023–2025','Food insecurity across overlapping windows','Largest changes · 2020–2022 to 2023–2025']),
    ('Income & access',['Income gradient · 2022–2024','Largest deviations from the model · 2022–2024','Undernourishment and food insecurity · 2022–2024']),
    ('Food prices',['Brazil · monthly inflation, 2017–March 2026','Food inflation gaps · 2025','Daily cost of a healthy diet','Change in cost and access · 2020–2022 to 2023–2025']),
    ('Inequality',['Largest absolute gender gaps · 2023–2025','Rural and urban incomes · selected surveys'])]:
    app.radio[0].set_value(page).run()
    assert not app.exception
    charts=app.get('plotly_chart')
    if page=='Overview':
        charts=charts[1:]
    body=''
    for title,chart in zip(titles,charts,strict=True):
        fig=json.loads(chart.proto.spec)
        body+='<article><h3>'+title+'</h3>'+pio.to_html(fig,full_html=False,include_plotlyjs=False,config={'responsive':True,'displaylogo':False})+'</article>'
    sections.append('<section id="s'+str(len(sections))+'"><h2>'+page+'</h2>'+body+'</section>')
html="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Food Security Atlas</title>
<style>body{background:#f4f6f1;color:#143b38;font:16px/1.5 system-ui;margin:auto;max-width:1120px;padding:3vw}
header{background:#103f3b;color:white;padding:3vw;border-radius:20px}small{color:#efcb80;letter-spacing:2px}
h1,h2{font:normal clamp(32px,5vw,58px) Georgia;margin:12px 0}h2{font-size:34px;margin-top:30px}
article{background:white;border:1px solid #dfe7df;border-radius:15px;margin-bottom:16px;padding:1vw 2vw}
nav{display:flex;flex-wrap:wrap;gap:22px;padding:19px 0}a{color:#00695c;font-weight:600}p{max-width:850px}</style>
<script>"""+get_plotlyjs()+"""</script>
<header><small>DEVELOPMENT ECONOMICS &nbsp; / &nbsp; FAO DATA</small><h1>Food Security Atlas</h1>
<p>Moderate or severe food insecurity · 135 economies with estimates in 2023–2025</p></header>
<nav><a href="#s0">Overview</a><a href="#s1">Income & access</a><a href="#s2">Food prices</a><a href="#s3">Inequality</a></nav>
<p>Selected figures from the dashboard. Hover for values, drag to zoom and double-click to reset. Open the Streamlit app for the map, filters and CSV downloads.</p>
<p>FIES measures moderate or severe food insecurity. Income estimates are descriptive associations. The food inflation series is provisionally interpreted as year-on-year. Survey years differ. One pp is one percentage point.</p>"""+''.join(sections)+"""<footer>Independent analysis · FAOSTAT and RuLIS · Unweighted country comparisons</footer></html>"""
Path('Food_Security_Atlas.html').write_text(html,encoding='utf-8')
