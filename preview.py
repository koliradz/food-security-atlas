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
<style>@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@400;500;600;700;800&display=swap');
body{background:#FAF7E8;color:#233820;font:16px/1.5 'Bricolage Grotesque',Arial,sans-serif;margin:auto;max-width:1120px;padding:3vw}
header{background:#DCE9AE;color:#203B1D;padding:3vw;border-radius:20px}
h1,h2{font-size:clamp(34px,5vw,58px);letter-spacing:-.04em;margin:12px 0}h2{font-size:34px;margin-top:30px}
article{background:#FFFDF2;border:1px solid #D4DFB7;border-radius:15px;margin-bottom:16px;padding:1vw 2vw}
nav{display:flex;flex-wrap:wrap;gap:22px;padding:19px 0}a{color:#365F26;font-weight:600}p{max-width:850px}</style>
<script>"""+get_plotlyjs()+"""</script>
<header><h1>Food Security Atlas</h1><a href="https://www.fao.org/faostat/en/#data/FS">Data source · FAOSTAT ↗</a>
<p>Moderate or severe food insecurity · 135 economies with estimates in 2023–2025</p></header>
<nav><a href="#s0">Overview</a><a href="#s1">Income & access</a><a href="#s2">Food prices</a><a href="#s3">Inequality</a></nav>
<p>Selected figures from the dashboard. Hover for values, drag to zoom and double-click to reset. Open the Streamlit app for the map, filters and CSV downloads.</p>
<p>FIES measures moderate or severe food insecurity. Income estimates are descriptive associations. The food inflation series is provisionally interpreted as year-on-year. Survey years differ. One pp is one percentage point.</p>"""+''.join(sections)+"""<footer>Independent analysis · FAOSTAT and RuLIS · Unweighted country comparisons</footer></html>"""
Path('Food_Security_Atlas.html').write_text(html,encoding='utf-8')
