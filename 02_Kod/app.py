"""
app.py · Deprem Verisiyle Sigorta Risk Segmentasyonu (P7 / G07)

Aynı klasörde (02_Kod) şu dosya bulunmalı:  arayuz_ekleri.py
Veri: 01_Veri klasöründeki CSV'ler otomatik bulunur:
  - il bazlı risk tablosu (il, risk_skoru, nufus, deprem_sayisi, maks_mag)
  - tek tek deprem kayıtları (enlem, boylam, büyüklük, tercihen il ve yıl/tarih)
Bulunamazsa sol panelden elle yüklenebilir.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

import arayuz_ekleri as ek

st.set_page_config(page_title="Deprem Risk Segmentasyonu", page_icon="🌍", layout="wide")

st.markdown(
    """
    <style>
    /* Zemin */
    .stApp {background: linear-gradient(160deg, #0b1424 0%, #15233d 100%);}
    [data-testid="stHeader"] {background: transparent;}
    [data-testid="stSidebar"] {background: #0f1a2e;}

    /* Koyu zemin üzerinde okunur (açık renk) yazılar */
    .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6,
    .stApp [data-testid="stHeading"] * {color: #ffffff !important;}
    .stApp label, .stApp [data-testid="stWidgetLabel"] *,
    .stApp [data-testid="stCaptionContainer"] *,
    .stApp [data-testid="stMetricLabel"] *, .stApp [data-testid="stMetricValue"] *,
    .stApp [data-testid="stExpander"] summary *,
    .stApp [data-testid^="stSliderTickBar"], .stApp [data-testid="stTickBarMin"],
    .stApp [data-testid="stTickBarMax"] {color: #e8edf7 !important;}
    .stApp [data-testid="stMarkdownContainer"]:not([data-testid="stAlert"] *) * {color: #e8edf7 !important;}
    .stApp .stTabs [data-baseweb="tab"] p {color: #cfd8e8 !important;}
    .stApp .stTabs [aria-selected="true"] p {color: #ff7b7b !important;}

    /* Kartlar ve başlık */
    h1 {border-left: 6px solid #4aa8ff; padding-left: 12px;}
    [data-testid="stMetric"] {background: rgba(255,255,255,0.05); border: 1px solid rgba(255,255,255,0.12);
                              border-radius: 14px; padding: 14px 18px;}
    </style>
    """,
    unsafe_allow_html=True,
)

LAT_AD = ["enlem", "latitude", "lat"]
LON_AD = ["boylam", "longitude", "lon", "lng", "long"]
MAG_AD = ["mag", "magnitude", "buyukluk", "büyüklük"]
IL_AD = ["il", "il_adi", "il_ad", "province", "sehir", "şehir", "city"]


# ---------------------------------------------------------------------------
# Veri bulma ve okuma
# ---------------------------------------------------------------------------
def _bul(df, adaylar):
    kol = {str(c).lower(): c for c in df.columns}
    for a in adaylar:
        if a in kol:
            return kol[a]
    return None


def csv_oku(kaynak):
    """CSV'yi farklı kodlama/ayraçlarla okumayı dener."""
    for enc in ("utf-8-sig", "cp1254", "latin-1"):
        for ayarlar in ({}, {"sep": ";", "decimal": ","}):
            try:
                if hasattr(kaynak, "seek"):
                    kaynak.seek(0)
                d = pd.read_csv(kaynak, encoding=enc, **ayarlar)
                if d.shape[1] > 1:
                    return d
            except Exception:
                continue
    return None


def csv_adaylari():
    kok = Path(__file__).resolve().parent
    yollar, goruldu = [], set()
    for klasor in (kok / "01_Veri", kok.parent / "01_Veri", kok / "data", kok, kok.parent):
        if klasor.is_dir():
            for p in sorted(klasor.glob("*.csv")):
                if p.resolve() not in goruldu:
                    goruldu.add(p.resolve())
                    yollar.append(str(p))
    return tuple(yollar)


@st.cache_data(show_spinner="Veri okunuyor…")
def tum_csv_oku(yollar):
    sonuc = {}
    for y in yollar:
        d = csv_oku(Path(y))
        if d is not None and len(d):
            sonuc[Path(y).name] = d
    return sonuc


def il_tablosu_mu(d):
    if len(d) > 120:
        return False
    t = ek.sutun_tahmin(d)
    il, risk = t.get("il"), t.get("risk")
    return bool(il and risk and 60 <= d[il].nunique() <= 90)


def olay_tablosu_mu(d):
    return len(d) > 200 and _bul(d, LAT_AD) is not None and _bul(d, LON_AD) is not None \
        and _bul(d, MAG_AD) is not None


def veri_ayir(tablolar):
    il_ad = il_df = ev_ad = ev_df = None
    for ad, d in tablolar.items():
        if il_df is None and il_tablosu_mu(d):
            il_ad, il_df = ad, d
    for ad, d in tablolar.items():
        if ad != il_ad and olay_tablosu_mu(d) and (ev_df is None or len(d) > len(ev_df)):
            ev_ad, ev_df = ad, d
    return il_ad, il_df, ev_ad, ev_df


# ---------------------------------------------------------------------------
# Sol panel: veri dosyaları
# ---------------------------------------------------------------------------
st.sidebar.markdown("## Veri dosyaları")
tablolar = tum_csv_oku(csv_adaylari())
il_ad, df, ev_ad, ev = veri_ayir(tablolar)

with st.sidebar.expander("📁 Dosyayı elle yükle"):
    yuk_il = st.file_uploader("İl bazlı risk tablosu (CSV)", type="csv", key="yuk_il")
    yuk_ev = st.file_uploader("Deprem kayıtları (CSV)", type="csv", key="yuk_ev")
    if yuk_il is not None:
        d = csv_oku(yuk_il)
        if d is not None:
            il_ad, df = yuk_il.name, d
    if yuk_ev is not None:
        d = csv_oku(yuk_ev)
        if d is not None:
            ev_ad, ev = yuk_ev.name, d

if df is None:
    st.title("Deprem Verisiyle Sigorta Risk Segmentasyonu")
    st.error("İl bazlı risk tablosu bulunamadı. `01_Veri` klasörüne CSV'yi koyun ya da sol panelden yükleyin.")
    st.stop()

st.sidebar.caption(f"Otomatik bulundu: **{il_ad}**" + (f" · **{ev_ad}**" if ev is not None else " · deprem kaydı yok"))

# İl listesi sol panelin en üstünde görünsün diye yeri şimdiden ayrılır, aşağıda doldurulur
il_kutusu = st.sidebar.container()

# Sütun seçimi, il seçimi ve prim varsayımı (hepsi arayuz_ekleri.py içinde)
il_col, risk_col, nufus_col, deprem_col, mag_col, mevcut_katsayi = ek.sidebar_sutun_secimi(df)
try:
    secilen_il = ek.sidebar_il_secimi(df, il_col, kap=il_kutusu)
except TypeError:   # arayuz_ekleri.py eski sürümse (kap parametresi yok) yine de çalışsın
    secilen_il = ek.sidebar_il_secimi(df, il_col)

if not ek.sutunlari_dogrula(df, il_col, risk_col, nufus_col, deprem_col, mag_col):
    st.stop()

# ---------------------------------------------------------------------------
# Başlık ve genel özet
# ---------------------------------------------------------------------------
st.title("Deprem Verisiyle Sigorta Risk Segmentasyonu")
st.header("Genel Risk Özeti")

segmentler = ek.segmente_cevir(df[risk_col])
c1, c2, c3 = st.columns(3)
c1.metric("Toplam İl", len(df))
c2.metric("Yüksek Riskli İl", int((segmentler >= 4).sum()), help="Risk segmenti 4 ve 5 olan iller.")
c3.metric("Ortalama Risk Skoru", f"{df[risk_col].mean():.2f}")

st.warning("Bu uygulama deprem tahmini yapmaz. Geçmiş sismik aktiviteye dayalı bir risk segmentasyonu sunar; "
           "gelecekte deprem olup olmayacağını söylemez.")

# Seçilen ilin deprem bilgileri: seçim yapılınca sekmelerin hemen üstünde açılır
ek.il_detay_paneli(df, secilen_il, il_col, risk_col, nufus_col, deprem_col, mag_col,
                   mevcut_katsayi, olaylar=ev)
st.divider()

tab1, tab2, tab3, tab4 = st.tabs(["Harita", "İl risk profili", "Prim hesaplayıcı", "Mevcut vs önerilen prim"])


# ---------------------------------------------------------------------------
# Harita
# ---------------------------------------------------------------------------
def deprem_haritasi(ev, min_mag):
    import plotly.express as px

    lat, lon, mg = _bul(ev, LAT_AD), _bul(ev, LON_AD), _bul(ev, MAG_AD)
    d = ev[[lat, lon, mg]].apply(pd.to_numeric, errors="coerce").dropna()
    d = d[d[mg] >= min_mag].sort_values(mg, ascending=False).head(15000)
    if d.empty:
        return None, 0
    d["_boyut"] = np.clip(d[mg], 1, None)
    ortak = dict(lat=lat, lon=lon, color=mg, size="_boyut", size_max=14, opacity=0.65,
                 color_continuous_scale="Turbo", zoom=4.6, center={"lat": 39.0, "lon": 35.5},
                 height=560, hover_data={mg: ":.1f", "_boyut": False})
    if hasattr(px, "scatter_map"):
        fig = px.scatter_map(d, map_style="carto-darkmatter", **ortak)
    else:
        fig = px.scatter_mapbox(d, mapbox_style="carto-darkmatter", **ortak)
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0))
    return fig, len(d)


with tab1:
    ek.bilgi_kutusu("Noktalar tek tek depremleri gösterir; **renk ve boyut büyüklükle** artar. "
                    "Slider ile küçük depremleri eleyebilirsiniz. Aşağıdaki grafik en yüksek riskli illeri sıralar.")
    st.subheader("Deprem haritası ve il risk skorları")
    if ev is not None and _bul(ev, LAT_AD) and _bul(ev, MAG_AD):
        mg_serisi = pd.to_numeric(ev[_bul(ev, MAG_AD)], errors="coerce").dropna()
        alt, ust = float(np.floor(mg_serisi.min())), float(np.ceil(mg_serisi.max()))
        varsayilan = min(max(4.0, alt), ust)
        min_mag = st.slider("Minimum büyüklük", alt, ust, varsayilan, 0.1, help=ek.SIDEBAR_HELP["min_mag"])
        try:
            fig, adet = deprem_haritasi(ev, min_mag)
            if fig is None:
                st.info("Bu büyüklük ve üzerinde deprem yok; slider'ı küçültün.")
            else:
                st.plotly_chart(fig, use_container_width=True, theme=None)
                st.caption(f"{adet:,} deprem gösteriliyor (en büyük 15.000 ile sınırlı).")
        except Exception as hata:
            st.error(f"Harita çizilemedi: {hata}")
    else:
        st.info("Haritayı çizmek için enlem, boylam ve büyüklük sütunlu deprem kayıtları gerekir. "
                "Sol panelden **Dosyayı elle yükle** ile ekleyebilirsiniz.")

    ek.en_yuksek_riskli_ui(df, il_col, risk_col, deprem_col, n=30)


# ---------------------------------------------------------------------------
# İl risk profili
# ---------------------------------------------------------------------------
with tab2:
    ek.bilgi_kutusu("Bu sekmede 81 ilin risk tablosu var. Bir ilin deprem geçmişini, şiddetini ve prim önerisini "
                    "görmek için soldaki **İl seç** listesini kullanın; ayrıntılar sayfanın üstünde açılır.")
    st.subheader(f"📍 {secilen_il} - Veri Segmentasyonu")

    secilen_veri = df[
        df[il_col].astype(str).str.strip() == str(secilen_il).strip()
    ]

    if not secilen_veri.empty:
        st.dataframe(
            secilen_veri[
                [il_col, risk_col, deprem_col, mag_col, nufus_col]
            ],
            hide_index=True,
            use_container_width=True
        )
    else:
        st.warning("Seçilen ilin verileri bulunamadı.")

    st.divider()
    st.subheader("81 İlin Risk Karşılaştırması") 
    tablo = df[[il_col, risk_col, deprem_col, mag_col, nufus_col]].copy()
    tablo.columns = ["İl", "Risk skoru", "Deprem sayısı", "Maks. büyüklük", "Nüfus"]
    tablo.insert(1, "Segment", ek.segmente_cevir(df[risk_col]).to_numpy())
    tablo = tablo.sort_values(["Risk skoru", "Deprem sayısı"], ascending=False)
    st.dataframe(tablo, hide_index=True, use_container_width=True)
    st.download_button("⬇️ İl risk tablosunu CSV indir", tablo.to_csv(index=False).encode("utf-8-sig"),
                       "il_risk_tablosu.csv", "text/csv")
    if ev is not None and _bul(ev, IL_AD) and _bul(ev, MAG_AD):
        with st.expander("🔎 Özgün soru: b-değeri iller arasında farklı mı?"):
            ek.b_degeri_karsilastirma(ev, _bul(ev, IL_AD), _bul(ev, MAG_AD))


# ---------------------------------------------------------------------------
# Prim hesaplayıcı ve karşılaştırma
# ---------------------------------------------------------------------------
with tab3:
    ek.prim_hesaplayici_ui(df, il_col, risk_col, mevcut_katsayi)
    ek.varsayimlar_kutusu(mevcut_katsayi)

with tab4:
    ek.mevcut_vs_onerilen_ui(df, il_col, risk_col, mevcut_katsayi)

st.divider()
ek.model_bilgi_kutusu()          # biliyorsanız: eps_km=..., min_samples=..., k=..., silhouette=...
ek.sinirlar_ve_etik()
