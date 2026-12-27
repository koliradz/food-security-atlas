"""Food Security Atlas. Run with streamlit run app.py."""
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Food Security Atlas", page_icon="🌾", layout="wide")
ROOT = Path(__file__).resolve().parent
GREEN, GOLD, RED, BLUE = "#436931", "#B17A1E", "#B34E39", "#226C75"
INK, GRID = "#233820", "#D7DFC0"
FONT = '"Bricolage Grotesque", Arial, sans-serif'
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@400;500;600;700;800&display=swap');
:root{--atlas:"Bricolage Grotesque",Arial,sans-serif;--ink:#233820;--cream:#FAF7E8;--line:#D4DFB7}
html,body,.stApp,.stApp :is(h1,h2,h3,h4,h5,p,li,a,label,small,button,input,textarea,div,table,th,td,summary),
[role="listbox"] *,.js-plotly-plot text{font-family:var(--atlas)!important}
.stApp,[data-testid="stAppViewContainer"]{background:var(--cream);color:var(--ink)}
[data-testid="stHeader"]{background:#faf7e8f5}
.block-container{max-width:1410px;padding-top:4.15rem;padding-bottom:3rem}
.hero{background:#DCE9AE;color:#203B1D;padding:29px 36px 30px;border-radius:22px;
position:relative;overflow:hidden;isolation:isolate;border:1px solid #CFDE9F}
.hero:after{content:"";position:absolute;inset:0 0 0 auto;width:44%;z-index:-1;
background:repeating-radial-gradient(ellipse at 82% 150%,transparent 0 11px,#42632655 12px 13px,transparent 14px 19px);
mask-image:linear-gradient(90deg,transparent,#000 45%)}
.hero h1{font-size:clamp(34px,4.7vw,68px);font-weight:700;letter-spacing:-.055em;line-height:1.04;color:#203B1D;padding:0 0 10px}
.hero .intro{font-size:clamp(16px,1.35vw,20px);line-height:1.35;max-width:66%;margin-bottom:20px}
.hero a.source,.hero a.source:visited{display:inline-block;font-size:14px;font-weight:600;color:#F9F9DF;
background:#294821;padding:7px 15px;border-radius:30px;text-decoration:none}
.hero a.source:hover{background:#41682D;text-decoration:underline}
[data-testid="stMetric"]{padding:16px 19px;background:#F1F4D9;border:1px solid var(--line);border-radius:16px}
[data-testid="stMetricValue"]{font-size:clamp(28px,2.7vw,40px);font-weight:600;color:#355724;letter-spacing:-.035em;font-variant-numeric:tabular-nums}
h2,h3{letter-spacing:-.035em;color:var(--ink);font-weight:650}
div[role="radiogroup"]{gap:10px 24px;padding:8px 0 15px;border-bottom:1px solid #C8D6A9}
div[role="radiogroup"] p{font-weight:600}
div[role="radiogroup"] label:has(input:checked) p{color:#3C611D;text-decoration:underline;text-underline-offset:5px}
[data-baseweb="select"]>div{background-color:#E7EECF;border-radius:12px}
[data-testid="stCaptionContainer"] p{color:#506045}
.stApp a:not(.source){color:#365F26}
.catalog{border:1px solid var(--line);border-radius:16px;overflow:hidden;background:#FFFDF2;margin-bottom:12px}
.catalog section{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:12px;padding:13px 18px;align-items:center}
.catalog section+section{border-top:1px solid #E1E6CA}
.catalog section small{display:block;color:#54634A;line-height:1.4;margin-top:3px;font-size:14px}
.catalog a{display:inline-block;font-size:14px;font-weight:600;margin-left:12px;text-underline-offset:3px}
.catalog strong{font-weight:600}
.catalog .tools{white-space:nowrap}
@media(max-width:750px){.hero{padding:22px 18px}.hero:after{width:24%;opacity:.48}.hero .intro{max-width:94%}
.catalog section{grid-template-columns:1fr;gap:6px}.catalog a{margin:0 16px 0 0}
div[role="radiogroup"]{gap:8px 14px}[data-testid="stMetric"]{padding:10px 14px}}
</style>
<section class="hero">
<h1>Food Security Atlas</h1>
<div class="intro">Explore how access to food varies with income, prices and gender.</div>
<a class="source" href="https://www.fao.org/faostat/en/#data/FS" target="_blank" rel="noopener noreferrer">Data source · FAOSTAT ↗</a>
</section>
""",unsafe_allow_html=True)

@st.cache_data
def read(name, stamp):
    return pd.read_csv(ROOT / "data" / (name+".csv"))

def load(name):
    return read(name,(ROOT / "data" / (name+".csv")).stat().st_mtime_ns)

def plot(fig,height=360,**layout):
    fig.update_layout(template="plotly_white",height=height,margin=dict(l=12,r=20,t=20,b=20),
        font=dict(family=FONT,color=INK,size=13),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(orientation="h",y=1.03,yanchor="bottom"),hoverlabel=dict(bgcolor="#FFFDF2",font_family=FONT),**layout)
    fig.update_xaxes(gridcolor=GRID,automargin=True)
    fig.update_yaxes(gridcolor=GRID,automargin=True)
    st.plotly_chart(fig,use_container_width=True,theme=None,config={"displaylogo":False,"scrollZoom":False})

def cards(*items):
    for col,(name,value) in zip(st.columns(len(items)),items):
        col.metric(name,value)

def table(df,title):
    with st.expander(f"{title}  ·  {len(df):,} rows"):
        st.download_button("Download CSV",df.to_csv(index=False).encode("utf-8-sig"),
                           title.lower().replace(" ","_")+".csv","text/csv",key=title)
        st.dataframe(df,hide_index=True,use_container_width=True)

def lines(df,x,series,unit,period=False):
    fig=go.Figure()
    for (col,name),color in zip(series.items(),[GREEN,RED,BLUE,GOLD,"#805678"]):
        fig.add_scatter(x=df[x],y=df[col],name=name,mode="lines+markers" if period else "lines",
                        line=dict(color=color,width=2.7),connectgaps=False,
                        hovertemplate="%{y:.2f} "+unit+"<extra>"+name+"</extra>")
    fig.update_yaxes(title=unit,zerolinecolor=INK)
    if period:
        fig.update_xaxes(type="category",tickangle=-30)
    plot(fig,hovermode="x unified")

def bars(df,metric,unit,n=8,both=False):
    ordered=df.dropna(subset=[metric]).sort_values(metric)
    if both:
        ordered=pd.concat([ordered.head(n),ordered.tail(n)]).drop_duplicates("iso3")
    else:
        ordered=ordered.tail(n)
    if ordered.empty:
        st.info("No matched observations in this period.")
        return
    fig=go.Figure(go.Bar(x=ordered[metric],y=ordered.iso3,orientation="h",
        marker_color=[RED if v>0 and both else GREEN for v in ordered[metric]],
        customdata=ordered.Country,text=ordered[metric].map("{:.1f}".format),textposition="auto",
        hovertemplate="%{customdata} · %{x:.1f} "+unit+"<extra></extra>"))
    fig.update_xaxes(title=unit,zerolinecolor=INK)
    plot(fig,365)

def scatter(df,x,y,xname,yname,model=None):
    data=df.dropna(subset=[x,y])
    if data.empty:
        st.info("No matched observations.")
        return
    fig=go.Figure()
    if model is not None:
        fit=data.sort_values(x)
        fig.add_scatter(x=fit[x],y=fit.FIES_fitted,mode="lines",line=dict(color=GOLD,width=3),
                        name="OLS fit",hoverinfo="skip")
        fig.update_xaxes(type="log")
    fig.add_scatter(x=data[x],y=data[y],mode="markers",text=data.Country,
        marker=dict(color=GREEN,size=10,opacity=.78,line=dict(width=1,color="white")),
        hovertemplate="%{text}<br>"+xname+" · %{x:,.2f}<br>"+yname+" · %{y:.1f}<extra></extra>")
    fig.update_xaxes(title=xname)
    fig.update_yaxes(title=yname)
    plot(fig,showlegend=False)
    st.caption(f"{len(data)} matched economies. Each point represents one country or territory.")

sec=load("food_security")
fies=sec.dropna(subset=["FIES"])
periods=sorted(fies.Period.unique(),reverse=True)
page=st.radio("Section",["Overview","Income & access","Food prices","Inequality","Methods"],
              horizontal=True,label_visibility="collapsed")

if page=="Overview":
    left,right=st.columns([2,1])
    metric=left.selectbox("Indicator",["Moderate or severe food insecurity (FIES)","Undernourishment (PoU)"])
    key="FIES" if metric.startswith("Moderate") else "PoU"
    period=right.selectbox("Three-year average",periods if key=="FIES" else sorted(sec.Period.unique(),reverse=True))
    df=sec[sec.Period==period].copy()
    obs=df.dropna(subset=[key])
    censored=df[df.PoU_upper_exclusive.notna()] if key=="PoU" else df.iloc[:0]
    count=len(obs)+len(censored)
    cards(("Economies covered",count),("Highest reported share",f"{obs[key].max():.1f}%"),
          ("At or above 20%",int((obs[key]>=20).sum())),("No estimate",len(df)-count))
    a,b=st.columns([1.85,1])
    with a:
        st.subheader("Prevalence across economies")
        fig=go.Figure(go.Choropleth(locations=obs.iso3,z=obs[key],text=obs.Country,
            colorscale=["#EFF6C9","#C0D881","#86AE50","#456F32","#183D20"],
            zmin=0,zmax=100 if key=="FIES" else 60,marker_line_width=.45,marker_line_color="white",
            colorbar=dict(title="%",len=.72,thickness=10),hovertemplate="%{text} · %{z:.1f}%<extra></extra>"))
        if len(censored):
            fig.add_choropleth(locations=censored.iso3,z=np.zeros(len(censored)),text=censored.Country,
                colorscale=[[0,"#EDCB82"],[1,"#EDCB82"]],showscale=False,marker_line_width=.4,
                hovertemplate="%{text} · &lt;2.5%<extra></extra>")
        fig.update_geos(projection_type="natural earth",showframe=False,showcoastlines=False,
                        showland=True,landcolor="#DED8BF",bgcolor="rgba(0,0,0,0)",lataxis_range=[-58,86])
        plot(fig)
        st.caption("Sand indicates missing data. "+("Gold indicates less than 2.5%. " if key=="PoU" else "")+
                   "The map needs internet access for its base layer. All values are available below.")
    with b:
        st.subheader("Highest shares")
        bars(obs,key,"% of population")
    st.subheader("Compare country trends")
    options=sorted(sec.dropna(subset=[key]).Country.unique())
    selected=st.multiselect("Select up to five economies",options,
        default=[c for c in ["Albania","Brazil","Kenya"] if c in options],max_selections=5)
    if selected:
        trend=sec.pivot(index="Period",columns="Country",values=key).reindex(columns=selected)
        if key=="FIES":
            trend=trend.loc[sorted(periods)]
        lines(trend.reset_index(),"Period",{c:c for c in selected},"%",True)
        st.caption("Adjacent periods share two years. Missing or below-threshold estimates leave gaps.")
    if key=="FIES" and df.FIES_change_3y_pp.notna().any():
        st.subheader("Largest shifts in food insecurity")
        end=int(df.End.iloc[0])
        st.caption(f"{end-5}–{end-3} to {period} · Negative values indicate improvement.")
        bars(df,"FIES_change_3y_pp","percentage points",5,True)
    table(df if key=="FIES" else df[["Country","iso3","Period","PoU_label","PoU","PoU_upper_exclusive"]],"Country estimates")

elif page=="Income & access":
    models=load("regression").set_index("Period")
    period=st.selectbox("Matched three-year window",sorted(models.index,reverse=True))
    m=models.loc[period]
    df=sec[(sec.Period==period)&sec.FIES_fitted.notna()]
    st.caption("GDP ends in 2024. The model requires three complete years of income data.")
    cards(("Matched economies",int(m.N)),("Model R²",f"{m.R2:.3f}"),
          ("Slope on log GDP",f"{m.Log_GDP:.2f}"),("10% higher GDP per capita",f"{m.Log_GDP*np.log(1.1):+.2f} pp"))
    a,b=st.columns([1.55,1])
    with a:
        st.subheader("Income and food insecurity")
        scatter(df,"GDP_PPP_2021_3y","FIES","GDP per capita · 2021 PPP dollars, log scale","FIES (%)",m)
    with b:
        st.subheader("Largest model deviations")
        bars(df,"FIES_residual_pp","actual minus fitted FIES · pp",5,True)
    st.caption("Gold line shows the fitted association. Red bars indicate higher food insecurity than the model predicts. Differences do not measure policy effectiveness.")
    country=st.selectbox("Inspect an economy",sorted(df.Country))
    row=df[df.Country==country].iloc[0]
    cards(("Observed FIES",f"{row.FIES:.1f}%"),("Fitted FIES",f"{row.FIES_fitted:.1f}%"),
          ("Difference",f"{row.FIES_residual_pp:+.1f} pp"))
    st.subheader("Undernourishment and access to food")
    scatter(sec[sec.Period==period],"PoU","FIES","Undernourishment (%)","Food insecurity (%)")
    st.caption("Estimates below the reporting threshold are excluded from this comparison.")
    table(df,"Income model sample")

elif page=="Food prices":
    prices=load("monthly_prices")
    annual=load("country_year")
    st.subheader("When do food prices rise faster?")
    st.caption("The supplied food inflation series is interpreted as year-on-year. Its reference period requires confirmation.")
    countries=sorted(prices.dropna(subset=["Gap_pp"]).Country.unique())
    a,b=st.columns([1,2])
    country=a.selectbox("Economy",countries,index=countries.index("Brazil"))
    months=prices[prices.Country==country].copy()
    lo,hi=int(months.Year.min()),int(months.Year.max())
    start,stop=b.slider("Years",lo,hi,(max(lo,2017),hi)) if hi>lo else (lo,hi)
    months=months[months.Year.between(start,stop)].sort_values("Date")
    paired=months.dropna(subset=["Gap_pp"])
    if not paired.empty:
        last=paired.iloc[-1]
        cards(("Latest paired month",last.Date[:7]),("Food inflation",f"{last.Food_yoy_pct:.1f}%"),
              ("General inflation",f"{last.General_yoy_pct:.1f}%"),("Difference",f"{last.Gap_pp:+.1f} pp"))
        months["Date"]=pd.to_datetime(months.Date)
        full=months.set_index("Date").reindex(pd.date_range(months.Date.min(),months.Date.max(),freq="MS",name="Date")).reset_index()
        lines(full,"Date",{"Food_yoy_pct":"Food","General_yoy_pct":"All items"},"%")
        table(months,"Monthly prices")
    else:
        st.info("No matched months. Expand the year range.")
    st.subheader("Annual price pressure")
    years=sorted(annual.dropna(subset=["Gap_pp"]).Year.unique(),reverse=True)
    year=st.selectbox("Year with complete pairs",years)
    cross=annual[annual.Year==year].dropna(subset=["Gap_pp"])
    st.caption(f"{len(cross)} economies with all 12 months. Positive gaps indicate faster food inflation.")
    bars(cross,"Gap_pp","food minus general inflation · pp",5,True)
    table(cross,"Annual price gaps")
    st.subheader("Cost of a healthy diet")
    st.caption("PPP dollars per person per day. Cost alone cannot establish whether a household can afford the diet.")
    diet=annual.dropna(subset=["CoHD"])
    opts=sorted(diet.Country.unique())
    names=st.multiselect("Compare diet costs",opts,list(dict.fromkeys([country if country in opts else "Brazil","Albania","India"])),max_selections=5)
    if names:
        pivot=diet.pivot(index="Year",columns="Country",values="CoHD")[names].reset_index()
        lines(pivot,"Year",{x:x for x in names},"PPP $",True)
        table(diet[diet.Country.isin(names)],"Diet costs")
    change=sec.dropna(subset=["CoHD_3y_change_pct","FIES_change_3y_pp"])
    window=st.selectbox("Change from the preceding three-year window",sorted(change.Period.unique(),reverse=True))
    scatter(change[change.Period==window],"CoHD_3y_change_pct","FIES_change_3y_pp","Change in diet cost (%)","Change in FIES (pp)")

elif page=="Inequality":
    period=st.selectbox("Three-year average",periods)
    gender=sec[sec.Period==period].dropna(subset=["Gender_gap_pp"])
    cards(("Paired adult estimates",len(gender)),("Higher FIES among women",int((gender.Gender_gap_pp>0).sum())),
          ("Median gap",f"{gender.Gender_gap_pp.median():+.1f} pp"))
    st.subheader("Food insecurity among adults")
    st.caption("The gender gap is the female share minus the male share. Estimates are descriptive.")
    opts=sorted(gender.Country)
    default=gender.loc[gender.Gender_gap_pp.abs().nlargest(10).index,"Country"].tolist()
    selection=st.multiselect("Compare economies · largest absolute gaps selected initially",opts,default,max_selections=15,key=period)
    def paired_chart(data,x,y,label,left,right,unit):
        fig=go.Figure()
        for _,r in data.iterrows():
            fig.add_shape(type="line",x0=r[x],x1=r[y],y0=r[label],y1=r[label],line=dict(color="#B3C493",width=3),layer="below")
        for col,name,color in [(x,left,GREEN),(y,right,RED)]:
            fig.add_scatter(x=data[col],y=data[label],name=name,mode="markers",marker=dict(size=11,color=color),
                hovertemplate="%{y} · %{x:.2f} "+unit+"<extra>"+name+"</extra>")
        fig.update_xaxes(title=unit)
        plot(fig,max(270,100+len(data)*32))
    if selection:
        paired_chart(gender[gender.Country.isin(selection)].sort_values("Gender_gap_pp"),
                     "FIES_male","FIES_female","Country","Men","Women","%")
    table(gender[["Country","iso3","Period","FIES_male","FIES_female","Gender_gap_pp"]],"Gender estimates")
    st.subheader("Rural livelihoods")
    st.caption("Each row compares groups in one survey period. Survey dates vary across countries. Records flagged for period review are excluded.")
    surveys=load("survey_pairs")
    indicators={24243:"Daily income per capita",24246:"Low pay in agriculture"}
    code=st.selectbox("Survey indicator",list(indicators),format_func=indicators.get)
    groups={"Residence":("Rural","Urban"),"Producer size":("Small-scale food producers","Non small-scale food producers")}
    dim=st.radio("Comparison",list(groups),horizontal=True)
    x,y=groups[dim]
    data=surveys[(surveys.Code==code)&~surveys.Period_review].dropna(subset=[x,y]).copy()
    data["Label"]=data.iso3+" · "+data.Period.astype(str)
    data=data.sort_values("End",ascending=False)
    if data.empty:
        st.info("No paired estimates in this breakdown.")
    else:
        options=list(data.Label.unique())
        chosen=st.multiselect("Survey periods",options,options[:10],max_selections=15,key=str(code)+dim)
        if chosen:
            paired_chart(data[data.Label.isin(chosen)],x,y,"Label",x,y,"2011 PPP $ per day" if code==24243 else "%")
        table(data,"Paired surveys")

else:
    st.subheader("Data sources")
    st.write("Open the FAOSTAT collection or download the exact series used here. The CSV files preserve the original units, missing values and reporting thresholds. FAOSTAT may publish later revisions.")
    raw="https://raw.githubusercontent.com/koliradz/food-security-atlas/main/"
    portal="https://www.fao.org/faostat/en/#data/"
    def catalog(rows):
        html=[]
        for title,detail,domain,path in rows:
            collection=(f'<a href="{portal}{domain}" target="_blank" rel="noopener noreferrer">FAOSTAT ↗</a>'
                        if domain else "")
            html.append(f'<section><div><strong>{title}</strong><small>{detail}</small></div>'
                        f'<div class="tools">{collection}<a aria-label="CSV for {title}" '
                        f'href="{raw}{path}.csv" target="_blank" rel="noopener noreferrer">CSV ↓</a></div></section>')
        st.markdown('<div class="catalog">'+''.join(html)+'</div>',unsafe_allow_html=True)

    st.markdown("#### Food security and income")
    catalog([
        ("Undernourishment · PoU","Population share · three-year average (%)","FS","indicators/pou"),
        ("Moderate or severe food insecurity · FIES","Total population · three-year average (%)","FS","indicators/fies"),
        ("Food insecurity among women","Moderate or severe · adult women · three-year average (%)","FS","indicators/fies-female"),
        ("Food insecurity among men","Moderate or severe · adult men · three-year average (%)","FS","indicators/fies-male"),
        ("GDP per capita","Annual · constant 2021 international dollars at PPP","FS","indicators/gdp"),
    ])
    st.markdown("#### Consumer prices and diet costs")
    catalog([
        ("General consumer price index","Monthly · all items · 2015 = 100","CP","snapshot/general"),
        ("Food price inflation","Monthly observations (%) · reference period unconfirmed","CP","snapshot/food"),
        ("Cost of a healthy diet","Annual · PPP dollars per person per day","CAHD","indicators/diet-ppp"),
    ])
    st.markdown("#### Rural livelihoods · RuLIS")
    st.caption("The dashboard compares income and low pay. The last three series are retained in the survey data for replication.")
    catalog([
        ("Daily income per capita","24243 · constant 2011 international dollars at PPP","RLIS","indicators/rulis-24243"),
        ("Low pay rate in agriculture","24246 · agricultural workers (%)","RLIS","indicators/rulis-24246"),
        ("Small-scale food producers","24234 · share of agricultural households (%)","RLIS","indicators/rulis-24234"),
        ("Non-small-scale food producers","24233 · share of agricultural households (%)","RLIS","indicators/rulis-24233"),
        ("Women’s share of family labour in crop production","24216 · family labour input, ages above 15 (%)","RLIS","indicators/rulis-24216"),
    ])
    st.subheader("Calculated indicators")
    st.caption("Each CSV contains the results for the measures listed in its row. Percentage-point differences are labelled pp.")
    catalog([
        ("Gender gap and changes in food insecurity","Female minus male FIES (pp). Changes compare a three-year mean with the previous non-overlapping window.","","data/food_security"),
        ("Matched income, diet cost and price windows","Means require three complete years. Cost and income changes are relative to the preceding window (%).","","data/food_security"),
        ("Monthly inflation gap","Food inflation minus the 12-month percentage change in the general CPI (pp).","","data/monthly_prices"),
        ("Annual inflation, volatility and growth","Mean of 12 paired months and sample standard deviation of food inflation (pp). GDP and diet cost growth compare consecutive years (%).","","data/country_year"),
        ("Survey gaps","Income gap = (urban − rural) / urban × 100. Low pay gap = rural minus urban (pp).","","data/survey_pairs"),
        ("Fitted FIES and residuals","The residual is observed minus fitted food insecurity (pp).","","data/food_security"),
        ("Regression estimates","Sample size, intercept, slope and R² by window. The 10% income comparison equals slope × ln(1.10).","","data/regression"),
        ("Coverage","Economies with available estimates per window. Counts and medians use equal weights.","","data/coverage"),
    ])
    st.markdown("[Reproduce the calculations in the analysis notebook ↗](https://github.com/koliradz/food-security-atlas/blob/main/FAO_data_cleaning_v2.ipynb)")
    st.subheader("Reading the estimates")
    st.markdown("""
**Food insecurity (FIES)** measures the share experiencing moderate or severe difficulty accessing food. The total population and the adult gender estimates have different denominators.

**Undernourishment (PoU)** estimates chronic dietary energy insufficiency. Values reported below 2.5% are kept as bounds. Sand-coloured areas have no estimate in this sample.

**Time and coverage** · Adjacent three-year windows overlap. Changes compare each window with the preceding non-overlapping window. All counts refer to economies with data. Country medians are unweighted. Mainland China and the Chinese aggregate are kept separate.

**Income model** · An ordinary least squares regression is fitted separately in each period using complete observations. GDP per capita is averaged over three years in constant 2021 international dollars. The linear model can predict values outside 0–100%. The sample varies over time.
""")
    st.markdown("**Fitted FIES = intercept + slope × ln(mean GDP per capita)**")
    st.markdown("""
**Prices** · General inflation compares each CPI with the same month a year earlier. The food series is supplied as percentages and assumed to be year-on-year. Verify the reference period before using the gap in published research. Annual gaps require 12 matched months. The 2026 series is partial.

**Survey evidence** · RuLIS estimates come from selected surveys. Income in constant 2011 PPP dollars cannot be divided directly by current diet costs. Gender and survey gaps are descriptive, with no tests of statistical significance.

""")
    table(load("coverage"),"Coverage counts")
    table(load("regression"),"OLS coefficients")
st.divider()
st.caption("FOOD SECURITY ATLAS    /    Independent analysis of FAO data    ·    pp = percentage points")

