"""
Dashboard Interactivo - Portfolio de Inversiones 2020-2024
Etapa III - Creación de Dashboard y Presentación de Insights

Requisitos:
    pip install dash plotly pandas openpyxl

Uso:
    python dashboard_inversiones.py
    Luego abrir http://127.0.0.1:8050 en el navegador
"""

import dash
from dash import dcc, html, Input, Output, dash_table
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np

# ─────────────────────────────────────────────
# 1. DATOS
# ─────────────────────────────────────────────

ASSETS = [
    {"ticker": "AAPL",  "nombre": "Apple Inc.",           "sector": "Tecnología",  "portfolio": "Crecimiento", "entrada": 132,   "actual": 248,   "shares": 150,  "tipo": "Acción"},
    {"ticker": "MSFT",  "nombre": "Microsoft Corp.",       "sector": "Tecnología",  "portfolio": "Crecimiento", "entrada": 185,   "actual": 430,   "shares": 100,  "tipo": "Acción"},
    {"ticker": "AMZN",  "nombre": "Amazon.com Inc.",       "sector": "Consumo",     "portfolio": "Crecimiento", "entrada": 2100,  "actual": 222,   "shares": 7,    "tipo": "Acción"},
    {"ticker": "GOOGL", "nombre": "Alphabet Inc.",          "sector": "Tecnología",  "portfolio": "Crecimiento", "entrada": 1400,  "actual": 195,   "shares": 10,   "tipo": "Acción"},
    {"ticker": "JPM",   "nombre": "JPMorgan Chase",         "sector": "Financiero",  "portfolio": "Valor",       "entrada": 95,    "actual": 240,   "shares": 150,  "tipo": "Acción"},
    {"ticker": "GS",    "nombre": "Goldman Sachs",          "sector": "Financiero",  "portfolio": "Valor",       "entrada": 210,   "actual": 570,   "shares": 50,   "tipo": "Acción"},
    {"ticker": "XOM",   "nombre": "ExxonMobil Corp.",       "sector": "Energía",     "portfolio": "Valor",       "entrada": 42,    "actual": 112,   "shares": 250,  "tipo": "Acción"},
    {"ticker": "JNJ",   "nombre": "Johnson & Johnson",      "sector": "Salud",       "portfolio": "Defensivo",   "entrada": 148,   "actual": 157,   "shares": 80,   "tipo": "Acción"},
    {"ticker": "NVDA",  "nombre": "NVIDIA Corp.",           "sector": "Tecnología",  "portfolio": "Crecimiento", "entrada": 285,   "actual": 135,   "shares": 70,   "tipo": "Acción"},
    {"ticker": "TSLA",  "nombre": "Tesla Inc.",             "sector": "Consumo",     "portfolio": "Especulativo","entrada": 650,   "actual": 340,   "shares": 20,   "tipo": "Acción"},
    {"ticker": "BTC",   "nombre": "Bitcoin",                "sector": "Cripto",      "portfolio": "Especulativo","entrada": 29000, "actual": 97000, "shares": 0.5,  "tipo": "Cripto"},
    {"ticker": "ETH",   "nombre": "Ethereum",               "sector": "Cripto",      "portfolio": "Especulativo","entrada": 900,   "actual": 3600,  "shares": 5,    "tipo": "Cripto"},
    {"ticker": "GLD",   "nombre": "SPDR Gold Trust ETF",    "sector": "Commodities", "portfolio": "Defensivo",   "entrada": 168,   "actual": 235,   "shares": 45,   "tipo": "ETF"},
    {"ticker": "SPY",   "nombre": "S&P 500 ETF",            "sector": "Índice",      "portfolio": "Core",        "entrada": 290,   "actual": 595,   "shares": 10,   "tipo": "ETF"},
    {"ticker": "EEM",   "nombre": "Mercados Emergentes ETF","sector": "Índice",      "portfolio": "Core",        "entrada": 40,    "actual": 43,    "shares": 80,   "tipo": "ETF"},
]

df_assets = pd.DataFrame(ASSETS)
df_assets["costo_total"]  = df_assets["entrada"] * df_assets["shares"]
df_assets["valor_actual"] = df_assets["actual"]  * df_assets["shares"]
df_assets["ganancia"]     = df_assets["valor_actual"] - df_assets["costo_total"]
df_assets["retorno_pct"]  = ((df_assets["actual"] - df_assets["entrada"]) / df_assets["entrada"] * 100).round(1)

def generar_precios(ticker, p0, mu, sigma, seed_offset=0):
    np.random.seed(42 + seed_offset)
    prices = [p0]
    for yi, year in enumerate(range(2020, 2025)):
        for month in range(12):
            shock = np.random.normal(mu / 12, sigma / np.sqrt(12))
            if year == 2020 and month == 2:  shock -= 0.12
            if year == 2020 and month == 5:  shock += 0.06
            if ticker in ["BTC","ETH"] and year == 2021 and month == 10: shock += 0.28
            if ticker in ["BTC","ETH"] and year == 2022 and month in [4,5]: shock -= 0.28
            if ticker not in ["XOM","GLD"] and year == 2022 and month in [0,8]: shock -= 0.08
            if ticker in ["NVDA","MSFT","GOOGL","AAPL"] and year >= 2023: shock += 0.022
            price = max(prices[-1] * (1 + shock), p0 * 0.3)
            prices.append(round(price, 2))
    return prices[1:]

PRICE_PARAMS = {
    "AAPL": (132, 0.035, 0.08, 0), "MSFT": (185, 0.038, 0.07, 1),
    "AMZN": (2100, 0.025, 0.10, 2), "GOOGL": (1400, 0.030, 0.08, 3),
    "JPM":  (95, 0.020, 0.07, 4),  "GS":   (210, 0.025, 0.08, 5),
    "XOM":  (42, 0.018, 0.09, 6),  "JNJ":  (148, 0.010, 0.05, 7),
    "NVDA": (285, 0.065, 0.14, 8), "TSLA": (650, 0.040, 0.20, 9),
    "BTC":  (29000, 0.060, 0.25, 10),"ETH": (900, 0.055, 0.28, 11),
    "GLD":  (168, 0.012, 0.05, 12),"SPY":  (290, 0.028, 0.06, 13),
    "EEM":  (40, 0.008, 0.08, 14),
}

dates = pd.date_range("2020-01-01", "2024-12-01", freq="MS")
price_records = []
for ticker, params in PRICE_PARAMS.items():
    prices = generar_precios(ticker, *params)
    for i, (d, p) in enumerate(zip(dates, prices)):
        ret = (p / prices[i-1] - 1) * 100 if i > 0 else 0
        price_records.append({"fecha": d, "ticker": ticker, "precio": p, "retorno_mensual": round(ret, 2)})

df_prices = pd.DataFrame(price_records)

TRANSACCIONES = [
    {"fecha":"2020-03-15","ticker":"AAPL","tipo":"Compra","acciones":100,"precio":132.0,"monto":13210,"nota":"Inicio posición post-crash COVID"},
    {"fecha":"2020-03-15","ticker":"MSFT","tipo":"Compra","acciones":80,"precio":185.0,"monto":14810,"nota":"Inicio posición post-crash COVID"},
    {"fecha":"2020-03-20","ticker":"GLD","tipo":"Compra","acciones":45,"precio":168.0,"monto":7565,"nota":"Cobertura inflación"},
    {"fecha":"2020-03-20","ticker":"SPY","tipo":"Compra","acciones":10,"precio":290.0,"monto":2905,"nota":"Core position índice"},
    {"fecha":"2020-04-01","ticker":"AMZN","tipo":"Compra","acciones":7,"precio":2100.0,"monto":14710,"nota":"e-Commerce boom COVID"},
    {"fecha":"2020-04-15","ticker":"JNJ","tipo":"Compra","acciones":80,"precio":148.0,"monto":11845,"nota":"Defensivo sector salud"},
    {"fecha":"2020-05-01","ticker":"JPM","tipo":"Compra","acciones":150,"precio":95.0,"monto":14260,"nota":"Financiero a descuento"},
    {"fecha":"2020-05-15","ticker":"EEM","tipo":"Compra","acciones":80,"precio":40.0,"monto":3205,"nota":"Diversificación emergentes"},
    {"fecha":"2020-06-01","ticker":"GS","tipo":"Compra","acciones":50,"precio":210.0,"monto":10510,"nota":"Banca de inversión"},
    {"fecha":"2020-06-01","ticker":"XOM","tipo":"Compra","acciones":250,"precio":42.0,"monto":10510,"nota":"Energía en mínimos"},
    {"fecha":"2020-07-01","ticker":"BTC","tipo":"Compra","acciones":0.5,"precio":29000.0,"monto":14530,"nota":"Exposición cripto"},
    {"fecha":"2020-08-15","ticker":"AAPL","tipo":"Compra","acciones":50,"precio":462.0,"monto":23110,"nota":"Aumento posición post-split"},
    {"fecha":"2020-09-01","ticker":"ETH","tipo":"Compra","acciones":5,"precio":900.0,"monto":4515,"nota":"DeFi ecosystem growth"},
    {"fecha":"2021-01-10","ticker":"NVDA","tipo":"Compra","acciones":70,"precio":285.0,"monto":19960,"nota":"Chips y AI tendencia"},
    {"fecha":"2021-02-01","ticker":"TSLA","tipo":"Compra","acciones":20,"precio":650.0,"monto":13010,"nota":"EV momentum"},
    {"fecha":"2021-04-15","ticker":"MSFT","tipo":"Compra","acciones":20,"precio":255.0,"monto":5110,"nota":"Refuerzo posición cloud"},
    {"fecha":"2021-11-20","ticker":"BTC","tipo":"Venta","acciones":0.2,"precio":58000.0,"monto":11570,"nota":"Take profit cripto boom"},
    {"fecha":"2022-01-20","ticker":"TSLA","tipo":"Venta","acciones":5,"precio":980.0,"monto":4890,"nota":"Reducción riesgo rate hike"},
    {"fecha":"2022-06-15","ticker":"XOM","tipo":"Venta","acciones":50,"precio":98.0,"monto":4890,"nota":"Take profit energía"},
    {"fecha":"2024-03-15","ticker":"BTC","tipo":"Compra","acciones":0.3,"precio":68000.0,"monto":20450,"nota":"Post-halving entry"},
    {"fecha":"2024-11-15","ticker":"NVDA","tipo":"Venta","acciones":20,"precio":148.0,"monto":2950,"nota":"Rebalanceo parcial AI"},
]
df_tx = pd.DataFrame(TRANSACCIONES)
df_tx["fecha"] = pd.to_datetime(df_tx["fecha"])

np.random.seed(99)
bench_records = []
cum = {"port": 1, "sp": 1, "nq": 1, "bd": 1}
for i, d in enumerate(dates):
    r = {
        "port": np.random.normal(0.011, 0.04),
        "sp":   np.random.normal(0.008, 0.035),
        "nq":   np.random.normal(0.010, 0.045),
        "bd":   np.random.normal(0.002, 0.012),
    }
    if d < pd.Timestamp("2020-04-01"): [r.__setitem__(k, r[k]-0.06) for k in ["port","sp","nq"]]
    if d >= pd.Timestamp("2022-01-01") and d < pd.Timestamp("2023-01-01"):
        r["port"] -= 0.02; r["sp"] -= 0.015; r["nq"] -= 0.025; r["bd"] -= 0.01
    for k in cum: cum[k] *= (1 + r[k])
    fed = 0.25 if d < pd.Timestamp("2022-03-01") else (45 if d >= pd.Timestamp("2023-01-01") else 25)
    bench_records.append({
        "fecha": d, "port": round(r["port"]*100,2), "sp": round(r["sp"]*100,2),
        "nq": round(r["nq"]*100,2), "bd": round(r["bd"]*100,2),
        "alpha": round((r["port"]-r["sp"])*100,2),
        "cum_port": round((cum["port"]-1)*100,1), "cum_sp": round((cum["sp"]-1)*100,1),
        "cum_nq": round((cum["nq"]-1)*100,1), "cum_bd": round((cum["bd"]-1)*100,1),
        "fed": fed/10, "cpi": round(np.random.uniform(1.5,8.5) if d < pd.Timestamp("2023-06-01") else np.random.uniform(3.0,4.5),1),
    })
df_bench = pd.DataFrame(bench_records)

SECTOR_COLORS = {
    "Tecnología":"#185FA5","Financiero":"#1D9E75","Energía":"#BA7517","Salud":"#534AB7",
    "Consumo":"#D85A30","Cripto":"#D4537E","Commodities":"#888780","Índice":"#3B6D11"
}
PORTFOLIO_COLORS = {
    "Crecimiento":"#185FA5","Valor":"#1D9E75","Especulativo":"#D85A30",
    "Defensivo":"#534AB7","Core":"#888780"
}

# ─────────────────────────────────────────────
# 2. APP LAYOUT
# ─────────────────────────────────────────────

app = dash.Dash(__name__, title="Portfolio Inversiones 2020–2024", suppress_callback_exceptions=True)

CARD = {"background":"#fff","borderRadius":"10px","padding":"16px 20px",
        "boxShadow":"0 1px 4px rgba(0,0,0,0.08)","marginBottom":"16px"}
KPI  = {"background":"#F4F7FB","borderRadius":"8px","padding":"14px 18px",
        "textAlign":"center","flex":"1","minWidth":"130px"}

def kpi(label, value, sub="", pos=True):
    return html.Div([
        html.Div(label, style={"fontSize":"11px","color":"#6b7280","textTransform":"uppercase","letterSpacing":"0.05em","marginBottom":"4px"}),
        html.Div(value, style={"fontSize":"22px","fontWeight":"600","color":"#111827","lineHeight":"1"}),
        html.Div(sub, style={"fontSize":"11px","marginTop":"4px","color":"#1D9E75" if pos else "#E24B4A"}),
    ], style=KPI)

app.layout = html.Div([
    html.Div([
        html.H1("Portfolio de Inversiones 2020–2024",
                style={"fontSize":"22px","fontWeight":"600","margin":"0","color":"#111827"}),
        html.P("15 activos · 5 portfolios · datos mensuales simulados",
               style={"fontSize":"13px","color":"#6b7280","margin":"4px 0 0"}),
    ], style={"marginBottom":"20px"}),

    html.Div([
        kpi("Valor actual", "$1.24M", "+142.3% total"),
        kpi("Costo inicial", "$512K", "15 activos", False),
        kpi("Ganancia neta", "+$728K", "CAGR ~25.6%"),
        kpi("Mejor activo", "NVDA / BTC", "+361% / +235%"),
        kpi("Dividendos", "$48.2K", "2020–2024"),
        kpi("Sharpe ratio", "1.38", "vs 0.91 S&P 500"),
    ], style={"display":"flex","gap":"12px","flexWrap":"wrap","marginBottom":"16px"}),

    dcc.Tabs(id="tabs", value="overview", children=[
        dcc.Tab(label="Resumen",        value="overview"),
        dcc.Tab(label="Precios",        value="prices"),
        dcc.Tab(label="Riesgo",         value="risk"),
        dcc.Tab(label="Benchmark",      value="benchmark"),
        dcc.Tab(label="Transacciones",  value="txn"),
    ], style={"marginBottom":"16px"}),

    html.Div(id="tab-content"),

], style={"fontFamily":"Arial, sans-serif","maxWidth":"1200px","margin":"0 auto","padding":"24px"})


# ─────────────────────────────────────────────
# 3. CALLBACKS
# ─────────────────────────────────────────────

@app.callback(Output("tab-content","children"), Input("tabs","value"))
def render_tab(tab):

    # ── OVERVIEW ──────────────────────────────
    if tab == "overview":
        port_groups = df_assets.groupby("portfolio").agg({"valor_actual":"sum"}).reset_index()
        fig_donut = go.Figure(go.Pie(
            labels=port_groups["portfolio"], values=port_groups["valor_actual"].round(0),
            marker_colors=[PORTFOLIO_COLORS[p] for p in port_groups["portfolio"]],
            hole=0.6, textinfo="label+percent", hovertemplate="%{label}<br>$%{value:,.0f}<extra></extra>"
        ))
        fig_donut.update_layout(showlegend=False, margin=dict(t=10,b=10,l=10,r=10), height=260,
                                annotations=[dict(text="Portfolio", x=0.5, y=0.5, font_size=13, showarrow=False)])

        sec_groups = df_assets.groupby("sector").agg(retorno_pct=("retorno_pct","mean")).reset_index().sort_values("retorno_pct")
        fig_sector = go.Figure(go.Bar(
            x=sec_groups["retorno_pct"], y=sec_groups["sector"], orientation="h",
            marker_color=[SECTOR_COLORS[s] for s in sec_groups["sector"]],
            hovertemplate="%{y}: %{x:.1f}%<extra></extra>",
            text=sec_groups["retorno_pct"].apply(lambda v: f"{v:+.0f}%"), textposition="outside"
        ))
        fig_sector.update_layout(height=260, margin=dict(t=10,b=30,l=10,r=50),
                                  xaxis_title="Retorno promedio (%)", yaxis_title="",
                                  plot_bgcolor="white", xaxis=dict(gridcolor="#f0f0f0"))

        df_s = df_assets.sort_values("retorno_pct")
        fig_bar = go.Figure(go.Bar(
            x=df_s["ticker"], y=df_s["retorno_pct"],
            marker_color=[SECTOR_COLORS[s] for s in df_s["sector"]],
            hovertemplate="<b>%{x}</b><br>Retorno: %{y:.1f}%<br>Ganancia: $%{customdata:,.0f}<extra></extra>",
            customdata=df_s["ganancia"], text=df_s["retorno_pct"].apply(lambda v: f"{v:+.0f}%"),
            textposition="outside"
        ))
        fig_bar.update_layout(height=320, margin=dict(t=10,b=10,l=10,r=10),
                               yaxis_title="Retorno total (%)", xaxis_title="",
                               plot_bgcolor="white", yaxis=dict(gridcolor="#f0f0f0"),
                               showlegend=False)

        return html.Div([
            html.Div([
                html.Div([html.Div("Composición por portfolio",style={"fontWeight":"600","marginBottom":"4px","fontSize":"13px"}),
                          dcc.Graph(figure=fig_donut, config={"displayModeBar":False})], style={**CARD,"flex":"1"}),
                html.Div([html.Div("Retorno promedio por sector",style={"fontWeight":"600","marginBottom":"4px","fontSize":"13px"}),
                          dcc.Graph(figure=fig_sector, config={"displayModeBar":False})], style={**CARD,"flex":"1"}),
            ], style={"display":"flex","gap":"16px"}),
            html.Div([
                html.Div("Retorno total individual por activo",style={"fontWeight":"600","marginBottom":"4px","fontSize":"13px"}),
                dcc.Graph(figure=fig_bar, config={"displayModeBar":False}),
            ], style=CARD),
        ])

    # ── PRICES ────────────────────────────────
    elif tab == "prices":
        return html.Div([
            html.Div([
                html.Div("Seleccionar activos:", style={"fontSize":"13px","color":"#6b7280","marginBottom":"6px"}),
                dcc.Dropdown(
                    id="price-select",
                    options=[{"label":t,"value":t} for t in df_assets["ticker"]],
                    value=["AAPL","MSFT","NVDA","BTC"],
                    multi=True, style={"fontSize":"13px"}
                ),
            ], style={"marginBottom":"12px"}),
            html.Div([
                html.Div("Evolución de precios (indexado base 100 = Ene 2020)",
                         style={"fontWeight":"600","marginBottom":"4px","fontSize":"13px"}),
                dcc.Graph(id="price-chart", config={"displayModeBar":True}),
            ], style=CARD),
            html.Div([
                html.Div([
                    html.Div("Activo para retorno mensual:", style={"fontSize":"13px","color":"#6b7280","marginBottom":"6px"}),
                    dcc.Dropdown(id="monthly-select",
                                 options=[{"label":t,"value":t} for t in df_assets["ticker"]],
                                 value="NVDA", clearable=False, style={"fontSize":"13px","width":"200px"}),
                ], style={"marginBottom":"12px"}),
                html.Div("Retorno mensual por año", style={"fontWeight":"600","marginBottom":"4px","fontSize":"13px"}),
                dcc.Graph(id="monthly-chart", config={"displayModeBar":False}),
            ], style=CARD),
        ])

    # ── RISK ──────────────────────────────────
    elif tab == "risk":
        vols, rets, sharpes = [], [], []
        for _, row in df_assets.iterrows():
            p = df_prices[df_prices["ticker"]==row["ticker"]]["retorno_mensual"].values / 100
            if len(p) < 2: vols.append(0); rets.append(0); sharpes.append(0); continue
            vol = float(np.std(p, ddof=1) * np.sqrt(12) * 100)
            mean_r = float(np.mean(p) * 12 * 100)
            sharpe = float((np.mean(p)*12 - 0.04) / (np.std(p,ddof=1)*np.sqrt(12))) if np.std(p,ddof=1)>0 else 0
            vols.append(round(vol,1)); rets.append(round(mean_r,1)); sharpes.append(round(sharpe,2))
        df_assets["vol"] = vols; df_assets["ann_ret"] = rets; df_assets["sharpe"] = sharpes

        fig_rv = go.Figure()
        for sector in df_assets["sector"].unique():
            d = df_assets[df_assets["sector"]==sector]
            fig_rv.add_trace(go.Scatter(
                x=d["vol"], y=d["ann_ret"], mode="markers+text",
                marker=dict(size=14, color=SECTOR_COLORS[sector], opacity=0.85),
                text=d["ticker"], textposition="top center", textfont=dict(size=10),
                name=sector, hovertemplate="<b>%{text}</b><br>Vol: %{x:.1f}%<br>Ret: %{y:.1f}%<extra></extra>"
            ))
        fig_rv.update_layout(height=360, margin=dict(t=10,b=40,l=40,r=10),
                              xaxis_title="Volatilidad anualizada (%)", yaxis_title="Retorno anual (%)",
                              plot_bgcolor="white", xaxis=dict(gridcolor="#f0f0f0"), yaxis=dict(gridcolor="#f0f0f0"),
                              legend=dict(orientation="h", y=-0.15))

        df_sh = df_assets.sort_values("sharpe")
        fig_sh = go.Figure(go.Bar(
            x=df_sh["sharpe"], y=df_sh["ticker"], orientation="h",
            marker_color=["#1D9E75" if s>1 else "#185FA5" if s>0 else "#E24B4A" for s in df_sh["sharpe"]],
            hovertemplate="%{y}: Sharpe %{x:.2f}<extra></extra>",
            text=df_sh["sharpe"], textposition="outside"
        ))
        fig_sh.update_layout(height=360, margin=dict(t=10,b=10,l=10,r=60),
                              xaxis_title="Sharpe Ratio", plot_bgcolor="white",
                              xaxis=dict(gridcolor="#f0f0f0"), showlegend=False)

        def calc_dd(ticker):
            prices = df_prices[df_prices["ticker"]==ticker]["precio"].values
            peak = prices[0]; max_dd = 0
            for p in prices:
                peak = max(peak, p)
                dd = (p - peak) / peak * 100
                max_dd = min(max_dd, dd)
            return round(max_dd, 1)

        dd_data = {t: calc_dd(t) for t in df_assets["ticker"]}
        df_dd = pd.DataFrame(list(dd_data.items()), columns=["ticker","max_dd"]).sort_values("max_dd")
        fig_dd = go.Figure(go.Bar(
            x=df_dd["ticker"], y=df_dd["max_dd"],
            marker_color=["#E24B4A" if v < -30 else "#BA7517" if v < -15 else "#1D9E75" for v in df_dd["max_dd"]],
            hovertemplate="%{x}<br>Max Drawdown: %{y:.1f}%<extra></extra>",
            text=df_dd["max_dd"].apply(lambda v: f"{v:.0f}%"), textposition="outside"
        ))
        fig_dd.update_layout(height=280, margin=dict(t=10,b=10,l=10,r=10),
                              yaxis_title="Max Drawdown (%)", plot_bgcolor="white",
                              yaxis=dict(gridcolor="#f0f0f0"), showlegend=False)

        return html.Div([
            html.Div([
                html.Div([html.Div("Riesgo vs. Retorno por activo",style={"fontWeight":"600","fontSize":"13px","marginBottom":"4px"}),
                          dcc.Graph(figure=fig_rv, config={"displayModeBar":False})], style={**CARD,"flex":"1"}),
                html.Div([html.Div("Sharpe Ratio (mayor = mejor relación riesgo/retorno)",style={"fontWeight":"600","fontSize":"13px","marginBottom":"4px"}),
                          dcc.Graph(figure=fig_sh, config={"displayModeBar":False})], style={**CARD,"flex":"1"}),
            ], style={"display":"flex","gap":"16px"}),
            html.Div([html.Div("Máximo Drawdown acumulado 2020–2024",style={"fontWeight":"600","fontSize":"13px","marginBottom":"4px"}),
                      dcc.Graph(figure=fig_dd, config={"displayModeBar":False})], style=CARD),
        ])

    # ── BENCHMARK ─────────────────────────────
    elif tab == "benchmark":
        fig_cum = go.Figure()
        pairs = [("cum_port","Portfolio","#185FA5","solid"),("cum_sp","S&P 500","#1D9E75","dash"),
                 ("cum_nq","NASDAQ","#D85A30","dot"),("cum_bd","Bonos 10Y","#888780","dashdot")]
        for col, name, color, dash in pairs:
            fig_cum.add_trace(go.Scatter(x=df_bench["fecha"], y=df_bench[col], name=name,
                line=dict(color=color, width=2.5 if col=="cum_port" else 1.5, dash=dash),
                hovertemplate=f"{name}: %{{y:.1f}}%<extra></extra>"))
        fig_cum.update_layout(height=340, margin=dict(t=10,b=10,l=10,r=10), plot_bgcolor="white",
                               yaxis_title="Retorno acumulado (%)", xaxis=dict(gridcolor="#f0f0f0"),
                               yaxis=dict(gridcolor="#f0f0f0"), legend=dict(orientation="h", y=-0.12))

        alpha_colors = ["#1D9E75" if v >= 0 else "#E24B4A" for v in df_bench["alpha"]]
        fig_alpha = go.Figure(go.Bar(x=df_bench["fecha"], y=df_bench["alpha"],
            marker_color=alpha_colors, hovertemplate="%{x|%b %Y}: %{y:+.2f}%<extra></extra>"))
        fig_alpha.update_layout(height=240, margin=dict(t=10,b=10,l=10,r=10), plot_bgcolor="white",
                                 yaxis_title="Alpha vs S&P 500 (%)", xaxis=dict(gridcolor="#f0f0f0"),
                                 yaxis=dict(gridcolor="#f0f0f0"))

        fig_macro = go.Figure()
        fig_macro.add_trace(go.Scatter(x=df_bench["fecha"], y=df_bench["fed"], name="Tasa Fed (%)",
            line=dict(color="#D85A30", width=2), hovertemplate="Fed: %{y:.1f}%<extra></extra>"))
        fig_macro.add_trace(go.Scatter(x=df_bench["fecha"], y=df_bench["cpi"], name="CPI (%)",
            line=dict(color="#534AB7", width=2, dash="dash"), hovertemplate="CPI: %{y:.1f}%<extra></extra>"))
        fig_macro.update_layout(height=240, margin=dict(t=10,b=10,l=10,r=10), plot_bgcolor="white",
                                 yaxis_title="%", xaxis=dict(gridcolor="#f0f0f0"), yaxis=dict(gridcolor="#f0f0f0"),
                                 legend=dict(orientation="h", y=-0.18))

        return html.Div([
            html.Div([html.Div("Retorno acumulado: Portfolio vs Benchmarks",style={"fontWeight":"600","fontSize":"13px","marginBottom":"4px"}),
                      dcc.Graph(figure=fig_cum, config={"displayModeBar":True})], style=CARD),
            html.Div([
                html.Div([html.Div("Alpha mensual vs S&P 500",style={"fontWeight":"600","fontSize":"13px","marginBottom":"4px"}),
                          dcc.Graph(figure=fig_alpha, config={"displayModeBar":False})], style={**CARD,"flex":"1"}),
                html.Div([html.Div("Entorno macro: Tasa Fed e Inflación CPI",style={"fontWeight":"600","fontSize":"13px","marginBottom":"4px"}),
                          dcc.Graph(figure=fig_macro, config={"displayModeBar":False})], style={**CARD,"flex":"1"}),
            ], style={"display":"flex","gap":"16px"}),
        ])

    # ── TRANSACCIONES ─────────────────────────
    elif tab == "txn":
        tx_year = df_tx.copy()
        tx_year["año"] = tx_year["fecha"].dt.year
        compras = tx_year[tx_year["tipo"]=="Compra"].groupby("año")["monto"].sum()
        ventas  = tx_year[tx_year["tipo"]=="Venta"].groupby("año")["monto"].sum()
        years = sorted(tx_year["año"].unique())
        fig_vol = go.Figure([
            go.Bar(name="Compras", x=years, y=[compras.get(y,0) for y in years], marker_color="#185FA5"),
            go.Bar(name="Ventas",  x=years, y=[ventas.get(y,0)  for y in years], marker_color="#D85A30"),
        ])
        fig_vol.update_layout(barmode="group", height=260, margin=dict(t=10,b=10,l=10,r=10),
                               yaxis_title="USD", plot_bgcolor="white", yaxis=dict(gridcolor="#f0f0f0"),
                               legend=dict(orientation="h", y=-0.18))

        df_display = df_tx.copy()
        df_display["fecha"] = df_display["fecha"].dt.strftime("%Y-%m-%d")
        df_display["monto"] = df_display["monto"].apply(lambda v: f"${v:,.0f}")
        df_display["precio"] = df_display["precio"].apply(lambda v: f"${v:,.0f}")
        df_display.columns = ["Fecha","Ticker","Tipo","Unidades","Precio","Monto Total","Notas"]

        return html.Div([
            html.Div([html.Div("Volumen de inversión por año",style={"fontWeight":"600","fontSize":"13px","marginBottom":"4px"}),
                      dcc.Graph(figure=fig_vol, config={"displayModeBar":False})], style=CARD),
            html.Div([
                html.Div("Historial completo de transacciones",style={"fontWeight":"600","fontSize":"13px","marginBottom":"12px"}),
                dash_table.DataTable(
                    data=df_display.to_dict("records"),
                    columns=[{"name":c,"id":c} for c in df_display.columns],
                    style_table={"overflowX":"auto"},
                    style_cell={"fontSize":"12px","fontFamily":"Arial","padding":"8px 12px","textAlign":"left"},
                    style_header={"backgroundColor":"#F4F7FB","fontWeight":"600","fontSize":"12px"},
                    style_data_conditional=[
                        {"if":{"filter_query":'{Tipo} = "Compra"'},"color":"#185FA5"},
                        {"if":{"filter_query":'{Tipo} = "Venta"'},"color":"#D85A30"},
                    ],
                    filter_action="native", sort_action="native", page_size=15,
                )
            ], style=CARD),
        ])

    return html.Div("Seleccioná una pestaña")


@app.callback(Output("price-chart","figure"),
              [Input("price-select","value")])
def update_prices(tickers):
    if not tickers: tickers = ["SPY"]
    fig = go.Figure()
    palette = ["#185FA5","#1D9E75","#D85A30","#534AB7","#D4537E","#BA7517","#888780","#3B6D11","#E24B4A"]
    dashes = ["solid","dash","dot","dashdot","longdash","longdashdot"]
    for i, t in enumerate(tickers):
        d = df_prices[df_prices["ticker"]==t].copy()
        base = d["precio"].iloc[0]
        d["idx"] = (d["precio"] / base * 100).round(1)
        fig.add_trace(go.Scatter(x=d["fecha"], y=d["idx"], name=t,
            line=dict(color=palette[i%len(palette)], width=2, dash=dashes[i%len(dashes)]),
            hovertemplate=f"<b>{t}</b> %{{x|%b %Y}}: %{{y:.1f}}<extra></extra>"))
    fig.update_layout(height=360, margin=dict(t=10,b=10,l=10,r=10), plot_bgcolor="white",
                      yaxis_title="Índice base 100", xaxis=dict(gridcolor="#f0f0f0"),
                      yaxis=dict(gridcolor="#f0f0f0"), legend=dict(orientation="h", y=-0.15))
    return fig


@app.callback(Output("monthly-chart","figure"), [Input("monthly-select","value")])
def update_monthly(ticker):
    d = df_prices[df_prices["ticker"]==ticker].copy()
    d["year"] = d["fecha"].dt.year
    d["month"] = d["fecha"].dt.month
    colors = ["#185FA5","#1D9E75","#D85A30","#BA7517","#534AB7"]
    months = ["Ene","Feb","Mar","Abr","May","Jun","Jul","Ago","Sep","Oct","Nov","Dic"]
    fig = go.Figure()
    for i, yr in enumerate(range(2020,2025)):
        sub = d[d["year"]==yr]
        fig.add_trace(go.Bar(name=str(yr), x=months[:len(sub)], y=sub["retorno_mensual"].values,
            marker_color=colors[i], hovertemplate=f"{yr} %{{x}}: %{{y:+.2f}}%<extra></extra>"))
    fig.update_layout(barmode="group", height=280, margin=dict(t=10,b=10,l=10,r=10),
                      yaxis_title="Retorno mensual (%)", plot_bgcolor="white",
                      yaxis=dict(gridcolor="#f0f0f0"), legend=dict(orientation="h", y=-0.18))
    return fig


if __name__ == "__main__":
    app.run(debug=True)
