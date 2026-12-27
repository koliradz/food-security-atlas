# Food Security Atlas

An interactive cross-country study of food insecurity, economic development, prices and gender using five FAO extracts. Built with Streamlit, pandas and Plotly. Independent project, unaffiliated with FAO.

**Research question**  
How much does access to adequate food vary among economies with comparable incomes?

In 2022–2024, a cross-sectional regression of moderate or severe food insecurity on log GDP per capita yields R² = 0.677 across 130 economies. A 10% higher income is associated with a 1.60 percentage point lower fitted prevalence. This is a descriptive association. Residuals cannot identify policy effects.

## Run locally

Use Python 3.12. The data are included.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

On macOS, Launch.command also supports the default Anaconda installation. To run the interface checks, use `python test_app.py`. To deploy on Streamlit Community Cloud, select app.py at the repository root. The Plotly world basemap needs network access.

## Explore

- **Overview** compares three-year estimates, trends and changes between non-overlapping windows.
- **Income & access** fits the income gradient and shows country-level deviations.
- **Food prices** compares monthly inflation, annual gaps and the cost of a healthy diet.
- **Inequality** compares adult food insecurity by gender and matched household survey groups.
- **Methods** reports sample coverage, model estimates and limitations.

## Reproduce

The app reads the prepared CSV files in data/. The snapshot/ directory contains text extracts from five spreadsheets, with displayed precision retained. To regenerate the data, install openpyxl and JupyterLab and run FAO_data_cleaning_v2.ipynb from the project root. The notebook and detailed data notes (DATA_RU.md) are in Russian. The preview is a separate fixed-period selection generated with python preview.py.

## Sources and interpretation

FAO, [Suite of Food Security Indicators](https://www.fao.org/faostat/en/#data/FS), [consumer prices](https://www.fao.org/faostat/en/#data/CP), [cost of a healthy diet](https://www.fao.org/faostat/en/#data/CAHD) and [RuLIS](https://www.fao.org/in-action/rural-livelihoods-dataset-rulis/en/). The data were transformed for analysis. Source terms and attribution apply to their respective datasets.

FIES refers to moderate or severe food insecurity. PoU estimates below 2.5% are censored. Overlapping windows are dependent. Income and cost series have different price bases. Survey coverage varies. Country summaries are unweighted. Food inflation is provisionally interpreted as year-on-year because the supplied percentage series lacks an explicit reference period. Confirm this before citing inflation gaps. The last monthly observations are from March 2026.
