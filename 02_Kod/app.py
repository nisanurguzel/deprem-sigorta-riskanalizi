import streamlit as st
import pandas as pd
import numpy as np
import os

import glob
import json
import unicodedata
import plotly.express as px

st.set_page_config(
    page_title="Deprem Sigorta Risk Analizi",
    layout="wide"
)

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #0B1220, #172B45) !important;
    color: #F8FAFC !important;
}

.stApp h1,
.stApp h2,
.stApp h3 {
    color: #FFFFFF !important;
}

[data-testid="stAlert"] p {
    color: #334155 !important;
}


/* Genel metinler */
.stApp p,
.stApp label,
.stApp span,
.stApp li {
    color: #F1F5F9;
}

/* Sol menü yazıları */
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span {
    color: #F8FAFC;
}

/* Risk kartlarının başlıkları */
[data-testid="stMetricLabel"] p {
    color: #CBD5E1 !important;
}

/* Sekme başlıkları */
.stTabs [data-baseweb="tab"] {
    color: #E2E8F0 !important;
}

.stTabs [aria-selected="true"] {
    color: #FFFFFF !important;
}

/* Kaydırıcı ve açıklama yazıları */
[data-testid="stSlider"] label,
[data-testid="stCaptionContainer"] p {
    color: #CBD5E1 !important;
}

/* Açılır menülerin seçili metinleri */
[data-baseweb="select"] *,
[data-baseweb="popover"] * {
    color: #0F172A;
}

/* Sayısal giriş alanları */
[data-testid="stNumberInput"] input {
    color: #0F172A !important;
}


.stApp {
    background: linear-gradient(135deg, #0B1220, #172B45);
    color: #F8FAFC;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}
h1, h2, h3 {
    color: #F8FAFC !important;
    font-weight: 700 !important;
}
h1 {
    border-left: 5px solid #38BDF8;
    padding-left: 18px;
}
[data-testid="stSidebar"] {
    background: #111D30;
    border-right: 1px solid #334155;
}
[data-testid="stMetric"] {
    background: #1E293B;
    border: 1px solid #334155;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 6px 20px rgba(0,0,0,0.15);
}
[data-testid="stMetricValue"] {
    color: #38BDF8;
    font-weight: 700;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
}
.stTabs [data-baseweb="tab"] {
    background: #1E293B;
    border-radius: 10px;
    padding: 12px 18px;
}
.stTabs [aria-selected="true"] {
    background: #075985;
    color: white;
}
.stButton > button {
    background: #0284C7;
    color: white;
    border-radius: 10px;
    border: none;
}
[data-testid="stDataFrame"] {
    border-radius: 12px;
    overflow: hidden;
}

/* ANA PANEL */
.stApp {
    background: linear-gradient(
        135deg,
        #081321 0%,
        #10243B 55%,
        #12354B 100%
    ) !important;
    color: #F1F5F9 !important;
}

/* ANA BASLIKLAR */
.stApp h1,
.stApp h2,
.stApp h3 {
    color: #F8FAFC !important;
}

.stApp h1 {
    border-left: 5px solid #22D3EE;
    padding-left: 18px;
    font-size: 2.3rem;
}

/* BILGI KARTLARI */
[data-testid="stMetric"] {
    background: linear-gradient(
        145deg, #1E344C, #13263C
    ) !important;
    border: 1px solid #286078 !important;
    border-radius: 16px !important;
    padding: 22px !important;
    box-shadow: 0 8px 24px rgba(0,0,0,0.20);
}

[data-testid="stMetricLabel"] p {
    color: #CBD5E1 !important;
    font-size: 15px !important;
}

[data-testid="stMetricValue"] {
    color: #22D3EE !important;
    font-size: 2rem !important;
    font-weight: 800 !important;
}

/* SEKMELER */
.stTabs [data-baseweb="tab"] {
    background: #1E344C !important;
    color: #E2E8F0 !important;
    border-radius: 9px 9px 0 0;
    padding: 12px 18px;
}

.stTabs [aria-selected="true"] {
    background: #087E9B !important;
    color: #FFFFFF !important;
}

/* SOL MENU */
[data-testid="stSidebar"] {
    background: #0C1C2E !important;
    border-right: 1px solid #286078;
}

/* GRAFIK ALANLARI */
[data-testid="stPlotlyChart"] {
    border: 1px solid #286078;
    border-radius: 14px;
    overflow: hidden;
}

</style>
""", unsafe_allow_html=True)
def norm(x):
    x = str(x).strip().lower()
    x = x.replace("ı", "i")
    x = unicodedata.normalize("NFKD", x)
    return "".join(c for c in x if not unicodedata.combining(c))

def sutun_bul(veri, adaylar):
    for sutun in veri.columns:
        if any(norm(a) in norm(sutun) for a in adaylar):
            return sutun
    return None

@st.cache_data
def veri_oku(yol):
    return pd.read_csv(yol, low_memory=False)

st.sidebar.header("Veri dosyaları")
risk_yollari = [
    "01_Veri/il_risk_skorlari.csv",
    "../01_Veri/il_risk_skorlari.csv",
    "il_risk_skorlari.csv",
    "01_Veri/il_risk_skorlari.csv.csv",
    "01il_risk_skorlari.csv",
]
from pathlib import Path

proje_klasoru = Path(__file__).resolve().parent.parent

risk_yollari = [
    str(p) for p in proje_klasoru.rglob("*.csv")
    if "risk_skorlari" in p.name
]


risk_yolu = next(
    (p for p in risk_yollari if os.path.exists(p)),
    None
)

if risk_yolu is None:
    st.error("il_risk_skorlari.csv bulunamadı.")
    st.stop()

df = veri_oku(risk_yolu)

deprem_yollari = [
    "01_Veri/deprem_temiz.csv",
    "../01_Veri/deprem_temiz.csv"
]

deprem_yolu = next(
    (p for p in deprem_yollari if os.path.exists(p)),
    None
)

deprem = veri_oku(deprem_yolu) if deprem_yolu else None

def sec(veri, baslik, adaylar, opsiyonel=False):
    kolonlar = list(veri.columns)
    bulunan = sutun_bul(veri, adaylar)
    secenekler = (["Yok"] + kolonlar) if opsiyonel else kolonlar

    varsayilan = (
        secenekler.index(bulunan)
        if bulunan in secenekler
        else 0
    )

    secilen = st.sidebar.selectbox(
        baslik,
        secenekler,
        index=varsayilan
    )

    return None if secilen == "Yok" else secilen
st.sidebar.caption("Otomatik bulundu. Yanlışsa buradan değiştirin.")
IL = sec(df, "İl sütunu", ["il", "province", "sehir"])
SKOR = sec(df, "Risk skoru / segment (1-5)", ["risk_skoru"], True)
NUFUS = sec(df, "Nüfus", ["nufus", "pop"], True)
SAYI = sec(df, "Deprem sayısı", ["sayi", "count", "adet", "n_"], True)
MAXM = sec(df, "Maks. büyüklük", ["max", "maks"], True)

if not IL or not SKOR:
    st.error("İl ve risk skoru sütunları seçilmeli (soldaki menü).")
    st.dataframe(df.head())
    st.stop()

s = df[SKOR].astype(float)
if s.min() < 1 or s.max() > 5:
    s = 1 + 4 * (s - s.min()) / (s.max() - s.min() + 1e-9)
df["risk_1_5"] = s.round().clip(1, 5).astype(int)

# ---------------- Prim formülü ----------------
st.sidebar.header("Prim varsayımları")
MIN_K, MAX_K = 1.00, 1.60
MEVCUT = st.sidebar.number_input("Mevcut (varsayılan) prim katsayısı", 0.80, 2.00, 1.30, 0.05)


def baz_katsayi(skor):
    return MIN_K + (skor - 1) / 4 * (MAX_K - MIN_K)


def yas_ek(yas):
    if yas <= 10: return 0.00
    if yas <= 30: return 0.03
    if yas <= 50: return 0.06
    return 0.10


def kat_ek(kat):
    if kat <= 3: return 0.00
    if kat <= 7: return 0.02
    return 0.05


def prim(skor, yas, kat):
    return baz_katsayi(skor) * (1 + yas_ek(yas) + kat_ek(kat))


df["onerilen_katsayi"] = df["risk_1_5"].apply(baz_katsayi)
df["mevcut_katsayi"] = MEVCUT
df["fark"] = df["onerilen_katsayi"] - df["mevcut_katsayi"]

# ---------------- Arayüz ----------------
st.title("Deprem Verisiyle Sigorta Risk Segmentasyonu")
st.subheader("Genel Risk Özeti")

c1, c2, c3 = st.columns(3)

c1.metric("Toplam İl", df[IL].nunique())
c2.metric("Yüksek Riskli İl", df[df["risk_1_5"] >= 4][IL].nunique())
c3.metric("Ortalama Risk Skoru", f'{df["risk_1_5"].mean():.2f}')
st.warning(
    "Bu uygulama deprem tahmini yapmaz. Geçmiş sismik aktiviteye dayalı bir risk "
    "segmentasyonu sunar; gelecekte deprem olup olmayacağını söylemez."
)

t1, t2, t3, t4 = st.tabs(["Harita", "İl risk profili", "Prim hesaplayıcı", "Mevcut vs önerilen prim"])

with t1:
    st.subheader("Deprem haritası ve il risk skorları")
    if deprem is not None:
        la = sutun_bul(deprem, ["lat"])
        lo = sutun_bul(deprem, ["lon"])
        mg = sutun_bul(deprem, ["mag"])
        if la and lo:
            min_m = st.slider("Minimum büyüklük", 2.5, 7.0, 4.0, 0.1)
            d = deprem[deprem[mg] >= min_m] if mg else deprem
            d = d.sample(min(len(d), 6000), random_state=1)
            fig = px.scatter_map(
    d,
    lat=la,
    lon=lo,
    color=mg,
    size=mg if mg else None,
    color_continuous_scale=[
        [0.0, "#22D3EE"],
        [0.5, "#FACC15"],
        [1.0, "#F43F5E"]
    ],
    zoom=4.5,
    height=600,
    center={"lat": 39, "lon": 35},
    map_style="carto-darkmatter",
    opacity=0.8,
    hover_data={mg: True} if mg else None
)
            st.plotly_chart(fig, use_container_width=True)
    gj = next(iter(glob.glob("*.geojson") + glob.glob("01_Veri/*.geojson") + glob.glob("../01_Veri/*.geojson")), None)
    if gj:
        with open(gj, encoding="utf-8") as f:
            geo = json.load(f)
        anahtar = next((k for k in geo["features"][0]["properties"] if norm(k) in ("name", "ad", "il", "adi", "ilad")), None)
        if anahtar:
            fig2 = px.choropleth_mapbox(
                df, geojson=geo, locations=IL, featureidkey=f"properties.{anahtar}",
                color="risk_1_5", color_continuous_scale="YlOrRd", range_color=(1, 5),
                zoom=4.5, center={"lat": 39, "lon": 35}, mapbox_style="carto-positron", height=550,
            )
            st.plotly_chart(fig2, use_container_width=True)
    else:
        st.caption("İl bazlı renkli harita için bir .geojson dosyasını app.py'nin yanına koyun.")
        fig3 = px.bar(
    df.sort_values("risk_1_5", ascending=False).head(30),
    x=IL,
    y="risk_1_5",
    color="risk_1_5",
    color_continuous_scale=[
        [0.0, "#22D3EE"],
        [0.5, "#FACC15"],
        [1.0, "#F43F5E"]
    ],
    range_color=(1, 5),
    title="En Yüksek Riskli 30 İl",
    labels={"risk_1_5": "Risk Seviyesi"}
)

fig3.update_layout(
    template="plotly_dark",
    paper_bgcolor="#112238",
    plot_bgcolor="#112238",
    font=dict(color="#F8FAFC"),
    title_font_size=22,
    xaxis_tickangle=-45,
    coloraxis_colorbar=dict(title="Risk"),
    margin=dict(l=20, r=20, t=65, b=80)
)

st.plotly_chart(fig3, use_container_width=True)

with t2:
    il = st.selectbox("İl seçin", sorted(df[IL].astype(str).unique()))
    satir = df[df[IL].astype(str) == il].iloc[0]
    c1, c2, c3 = st.columns(3)
    c1.metric("Risk segmenti (1-5)", int(satir["risk_1_5"]))
    c2.metric("Önerilen baz katsayı", f"{satir['onerilen_katsayi']:.2f}")
    if NUFUS: c3.metric("Nüfus", f"{satir[NUFUS]:,.0f}")
    st.write("Tüm özellikler")
    st.dataframe(satir.drop(["fark"]).astype(str).to_frame("değer"))
    if deprem is not None and "place" in deprem.columns:
        gecmis = deprem[deprem["place"].astype(str).map(norm).str.contains(norm(il), na=False)]
        st.write("Yer bilgisinde ilin adı geçen en büyük 20 deprem (yaklaşık eşleştirme)")
        st.dataframe(gecmis.sort_values("mag", ascending=False).head(20))

with t3:
    st.subheader("Prim katsayısı hesaplayıcı")
    a, b, c = st.columns(3)
    il_p = a.selectbox("İl", sorted(df[IL].astype(str).unique()), key="p_il")
    yas = b.number_input("Bina yaşı", 0, 150, 20)
    kat = c.number_input("Kat sayısı", 1, 60, 5)
    sk = int(df[df[IL].astype(str) == il_p]["risk_1_5"].iloc[0])
    k = prim(sk, yas, kat)
    st.metric("Önerilen prim katsayısı", f"{k:.3f}", f"il segmenti {sk}")
    st.caption(
        f"Baz katsayı {baz_katsayi(sk):.2f} × (1 + yaş eki {yas_ek(yas):.2f} + kat eki {kat_ek(kat):.2f})"
    )
    st.info("Bu bir deprem tahmini değildir; geçmiş aktiviteye dayalı segmentasyondur.")

with t4:
    st.subheader("Hangi illerde mevcut prim riskin altında kalıyor?")
    alt = df[df["fark"] > 0].sort_values("fark", ascending=False)
    st.write(f"Mevcut katsayı {MEVCUT:.2f} varsayımıyla **{len(alt)} ilde** önerilen katsayı mevcuttan yüksek.")
    st.dataframe(alt[[IL, "risk_1_5", "mevcut_katsayi", "onerilen_katsayi", "fark"]])
    st.plotly_chart(px.bar(alt.head(25), x=IL, y="fark", color="risk_1_5",
                           color_continuous_scale="YlOrRd"), use_container_width=True)
