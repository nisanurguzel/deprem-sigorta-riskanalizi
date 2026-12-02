"""
arayuz_ekleri.py
Deprem Verisiyle Sigorta Risk Segmentasyonu (P7 / G07) için hafif arayüz eklentileri.

Mevcut app.py'ye dokunmadan, yanına koyup ihtiyaç duyulan yerde çağrılır:
    import arayuz_ekleri as ek

Varsayılan sütun adları ekran görüntüsündeki seçimlerdir:
    il, risk_skoru, nufus, deprem_sayisi, maks_mag
"""
import unicodedata

import numpy as np
import pandas as pd
import streamlit as st

# ---------------------------------------------------------------------------
# Varsayımlar (ödev: segment 1 = 1,00 ... segment 5 = 1,60)
# ---------------------------------------------------------------------------
SEGMENT_KATSAYI = {1: 1.00, 2: 1.15, 3: 1.30, 4: 1.45, 5: 1.60}
SEGMENT_ETIKET = {1: "Çok düşük", 2: "Düşük", 3: "Orta", 4: "Yüksek", 5: "Çok yüksek"}
SEGMENT_RENK = {1: "#2e7d32", 2: "#9ccc65", 3: "#fbc02d", 4: "#fb8c00", 5: "#c62828"}

# Bina yaşı ve kat sayısı düzeltmeleri: ekibin KENDİ varsayımıdır, raporda belirtilmelidir.
YAS_DUZELTME = [(10, 0.00), (30, 0.05), (10_000, 0.10)]   # (üst sınır yıl, ek katsayı)
KAT_DUZELTME = [(4, 0.00), (8, 0.05), (10_000, 0.10)]     # (üst kat sınırı, ek katsayı)

SIDEBAR_HELP = {
    "il": "İl adlarının bulunduğu sütun. Her il için tek satır olmalı.",
    "risk": "1-5 arası risk skoru/segment. 1 = en düşük, 5 = en yüksek risk.",
    "nufus": "İlin nüfusu (TÜİK). Sayısal olmalı.",
    "deprem": "İl sınırları içinde kayıtlı toplam deprem sayısı (1990-bugün).",
    "mag": "İlde kaydedilen en büyük deprem büyüklüğü (Mw/ML).",
    "katsayi": "Şirketin bugün tüm illerde uyguladığı tek tip katsayı. "
               "Önerilen segment katsayısı ile karşılaştırılır.",
    "min_mag": "Haritada yalnızca bu büyüklük ve üzerindeki depremler gösterilir.",
}


# ---------------------------------------------------------------------------
# Genel yardımcılar
# ---------------------------------------------------------------------------
def bilgi_kutusu(metin, baslik="Bu sekme nasıl okunur?", acik=False):
    """Sekme başına eklenen kapanabilir yardım kutusu."""
    with st.expander(f"ℹ️ {baslik}", expanded=acik):
        st.markdown(metin)


def segmente_cevir(risk):
    """Risk skorunu (ondalıklı olabilir) 1-5 tam sayı segmente çevirir."""
    return np.clip(np.rint(pd.to_numeric(risk, errors="coerce")), 1, 5).astype("Int64")


def sutunlari_dogrula(df, il, risk, nufus, deprem, mag):
    """Sütun seçimlerini denetler. Sorun varsa kırmızı mesaj gösterir, False döner."""
    hatalar = []
    secilen = {"İl": il, "Risk skoru": risk, "Nüfus": nufus,
               "Deprem sayısı": deprem, "Maks. büyüklük": mag}
    for ad, sutun in secilen.items():
        if sutun not in df.columns:
            hatalar.append(f"**{ad}** için seçilen `{sutun}` sütunu veride yok.")
    if not hatalar:
        for ad, sutun in [("Risk skoru", risk), ("Nüfus", nufus),
                          ("Deprem sayısı", deprem), ("Maks. büyüklük", mag)]:
            if not pd.api.types.is_numeric_dtype(df[sutun]):
                hatalar.append(f"**{ad}** sayısal olmalı ama `{sutun}` sayısal değil. "
                               "Soldaki listeden doğru sütunu seçin.")
        if df[il].duplicated().any():
            hatalar.append(f"`{il}` sütununda tekrar eden il var; her il tek satır olmalı.")
        if pd.api.types.is_numeric_dtype(df[risk]) and not df[risk].dropna().between(1, 5).all():
            hatalar.append(f"`{risk}` değerleri 1-5 aralığında değil; segment/skor sütununu kontrol edin.")
    for h in hatalar:
        st.error(h)
    return not hatalar


def harita_lejandi():
    """Segment renkleri için kısa lejant."""
    kutular = "".join(
        f"<span style='display:inline-block;margin-right:14px'>"
        f"<span style='display:inline-block;width:12px;height:12px;border-radius:3px;"
        f"background:{SEGMENT_RENK[s]};margin-right:5px'></span>{s} · {SEGMENT_ETIKET[s]}</span>"
        for s in range(1, 6)
    )
    st.markdown(f"<div style='font-size:0.85rem'>{kutular}</div>", unsafe_allow_html=True)
    st.caption("Renkler il risk segmentini gösterir (1 = düşük, 5 = yüksek). "
               "Noktaların rengi ve boyutu deprem büyüklüğüne göre değişir.")


# ---------------------------------------------------------------------------
# Varsayımlar ve etik
# ---------------------------------------------------------------------------
def varsayimlar_kutusu(mevcut_katsayi=1.30):
    """Segment -> katsayı tablosu ve varsayımlar (ödev: 'varsayımlarınızı yazın')."""
    with st.expander("📋 Prim varsayımları (segment → katsayı)"):
        st.dataframe(pd.DataFrame({
            "Segment": list(SEGMENT_KATSAYI),
            "Etiket": [SEGMENT_ETIKET[s] for s in SEGMENT_KATSAYI],
            "Önerilen katsayı": list(SEGMENT_KATSAYI.values()),
        }), hide_index=True, use_container_width=True)
        st.markdown(
            f"- Mevcut (varsayılan) katsayı tüm illerde **{mevcut_katsayi:.2f}** kabul edilmiştir.\n"
            "- Önerilen katsayı doğrusaldır: segment 1 = 1,00 … segment 5 = 1,60.\n"
            "- Bina yaşı: 0-10 yıl +0,00 · 11-30 yıl +0,05 · 30 yıl üstü +0,10.\n"
            "- Kat sayısı: 1-4 kat +0,00 · 5-8 kat +0,05 · 9+ kat +0,10.\n"
            "- Düzeltmeler ekibin varsayımıdır; gerçek aktüeryal tarife değildir."
        )


def sinirlar_ve_etik():
    with st.expander("⚖️ Sınırlar ve etik"):
        st.markdown(
            "- Bu uygulama **deprem tahmini yapmaz**; geçmiş sismik aktiviteye dayalı risk segmentasyonu sunar.\n"
            "- Yüksek segment, yakında deprem olacağı anlamına gelmez; düşük segment güvenli olduğu anlamına gelmez.\n"
            "- İl bazlı özet, aynı ildeki farklı zemin ve fay koşullarını ayırt etmez.\n"
            "- Sonuçlar halka açık paylaşılırsa **panik riski** doğabilir; kurum içi karar desteği olarak kullanılmalıdır.\n"
            "- Katalog 2,5+ büyüklüğüyle sınırlıdır; 6 Şubat 2023 artçıları sayıları şişirmiş olabilir."
        )


# ---------------------------------------------------------------------------
# Prim hesaplayıcı
# ---------------------------------------------------------------------------
def _duzeltme(deger, tablo):
    for sinir, ek in tablo:
        if deger <= sinir:
            return ek
    return tablo[-1][1]


def prim_hesapla(segment, bina_yasi, kat_sayisi, baz_prim=10_000.0):
    """Adım adım prim hesabı. Sözlük döndürür."""
    taban = SEGMENT_KATSAYI[int(segment)]
    yas_ek = _duzeltme(bina_yasi, YAS_DUZELTME)
    kat_ek = _duzeltme(kat_sayisi, KAT_DUZELTME)
    katsayi = taban + yas_ek + kat_ek
    return {"taban": taban, "yas_ek": yas_ek, "kat_ek": kat_ek,
            "katsayi": katsayi, "prim": baz_prim * katsayi}


def prim_hesaplayici_ui(df, il, risk, mevcut_katsayi=1.30):
    bilgi_kutusu(
        "1. İli, bina yaşını ve kat sayısını girin.\n"
        "2. İlin risk segmentine göre **taban katsayı** belirlenir.\n"
        "3. Bina yaşı ve kat sayısı katsayıya küçük bir ek yapar.\n"
        "4. Sonuç, **mevcut katsayı** ile karşılaştırılır."
    )
    d = df[[il, risk]].dropna().copy()
    d["segment"] = segmente_cevir(d[risk])
    c1, c2, c3, c4 = st.columns(4)
    secilen = c1.selectbox("İl", sorted(d[il].astype(str).unique()),
                           help="Prim hesaplanacak il.")
    yas = c2.number_input("Bina yaşı (yıl)", 0, 100, 15, help="Binanın yapım yılından hesaplanan yaş.")
    kat = c3.number_input("Kat sayısı", 1, 60, 5, help="Zemin kat dahil toplam kat.")
    baz = c4.number_input("Baz prim (TL)", 1000, 1_000_000, 10_000, step=1000,
                          help="Katsayı uygulanmadan önceki yıllık prim. Örnek değerdir.")
    seg = int(d.loc[d[il].astype(str) == secilen, "segment"].iloc[0])
    s = prim_hesapla(seg, yas, kat, baz)
    mevcut_prim = baz * mevcut_katsayi

    m1, m2, m3 = st.columns(3)
    m1.metric("Risk segmenti", f"{seg} · {SEGMENT_ETIKET[seg]}")
    m2.metric("Önerilen katsayı", f"{s['katsayi']:.2f}",
              delta=f"{s['katsayi'] - mevcut_katsayi:+.2f} (mevcuta göre)", delta_color="inverse")
    m3.metric("Önerilen prim", f"{s['prim']:,.0f} TL",
              delta=f"{s['prim'] - mevcut_prim:+,.0f} TL", delta_color="inverse")
    with st.expander("🧮 Hesap adımları", expanded=True):
        st.markdown(
            f"- Taban katsayı (segment {seg}): **{s['taban']:.2f}**\n"
            f"- Bina yaşı ({yas} yıl) düzeltmesi: **{s['yas_ek']:+.2f}**\n"
            f"- Kat sayısı ({kat}) düzeltmesi: **{s['kat_ek']:+.2f}**\n"
            f"- Toplam katsayı: **{s['katsayi']:.2f}** → {baz:,.0f} × {s['katsayi']:.2f} = **{s['prim']:,.0f} TL**"
        )
    if s["katsayi"] > mevcut_katsayi:
        st.warning(f"{secilen} için mevcut katsayı ({mevcut_katsayi:.2f}) riskin altında kalıyor olabilir.")
    else:
        st.success(f"{secilen} için mevcut katsayı ({mevcut_katsayi:.2f}) önerilen düzeyi karşılıyor.")


# ---------------------------------------------------------------------------
# Mevcut vs önerilen prim
# ---------------------------------------------------------------------------
def mevcut_vs_onerilen_ui(df, il, risk, mevcut_katsayi=1.30):
    bilgi_kutusu(
        "Her ilin önerilen katsayısı (risk segmentinden) mevcut katsayı ile kıyaslanır. "
        "**Fark pozitifse** mevcut prim riskin altında kalıyor demektir."
    )
    d = df[[il, risk]].dropna().copy()
    d["Segment"] = segmente_cevir(d[risk])
    d["Önerilen katsayı"] = d["Segment"].map(SEGMENT_KATSAYI).astype(float)
    d["Mevcut katsayı"] = mevcut_katsayi
    d["Fark"] = (d["Önerilen katsayı"] - d["Mevcut katsayı"]).round(2)
    d["Durum"] = np.where(d["Fark"] > 0, "Riskin altında",
                          np.where(d["Fark"] < 0, "Riskin üstünde", "Uyumlu"))
    d = d.rename(columns={il: "İl"}).sort_values(["Fark", risk], ascending=False)
    alt = d[d["Fark"] > 0]

    c1, c2, c3 = st.columns(3)
    c1.metric("Riskin altında kalan il", len(alt))
    c2.metric("Ortalama gerekli artış", f"{alt['Fark'].mean():+.2f}" if len(alt) else "0.00")
    c3.metric("Riskin üstünde fiyatlanan il", int((d["Fark"] < 0).sum()))
    st.markdown(f"**Özet:** {len(d)} ilin **{len(alt)}** tanesinde mevcut katsayı "
                f"({mevcut_katsayi:.2f}) önerilen düzeyin altında. "
                "En yüksek farklar tablonun başında.")
    st.dataframe(d[["İl", "Segment", "Mevcut katsayı", "Önerilen katsayı", "Fark", "Durum"]],
                 hide_index=True, use_container_width=True)
    st.download_button("⬇️ Tabloyu CSV indir", d.to_csv(index=False).encode("utf-8-sig"),
                       "mevcut_vs_onerilen_prim.csv", "text/csv")


# ---------------------------------------------------------------------------
# İl profili: yönetici özeti, geçmiş olaylar, b-değeri
# ---------------------------------------------------------------------------
def il_yonetici_ozeti(df, il_adi, il, risk, nufus, deprem, mag, mevcut_katsayi=1.30):
    """İl seçilince otomatik yönetici özeti kartı."""
    satir = df[df[il].astype(str).str.strip() == str(il_adi)].iloc[0]
    seg = int(segmente_cevir(pd.Series([satir[risk]])).iloc[0])
    oneri = SEGMENT_KATSAYI[seg]
    durum = ("mevcut prim <b>riskin altında kalıyor olabilir</b>" if oneri > mevcut_katsayi
             else "mevcut prim <b>riskle uyumlu veya üstünde</b>")
    html = (
        f"<div style='border-left:5px solid {SEGMENT_RENK[seg]};padding:12px 18px;"
        f"background:rgba(127,127,127,0.12);border-radius:6px;line-height:1.7'>"
        f"<b>{il_adi} · Yönetici özeti</b><br>"
        f"• Risk segmenti <b>{seg} ({SEGMENT_ETIKET[seg]})</b>, skor {satir[risk]:.2f} "
        f"(ülke ortalaması {df[risk].mean():.2f}).<br>"
        f"• {int(satir[deprem]):,} kayıtlı deprem (ortalama il: {df[deprem].mean():,.0f}); "
        f"en büyük deprem <b>M{satir[mag]:.1f}</b>.<br>"
        f"• Önerilen katsayı <b>{oneri:.2f}</b>, mevcut {mevcut_katsayi:.2f}: {durum}.<br>"
        f"• Bu özet tahmin değildir; geçmiş sismik aktiviteye dayanır."
        f"</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def il_gecmis_olaylar(olaylar, il_adi, il_sutunu, yil_sutunu, mag_sutunu, ek_sutunlar=()):
    """Seçilen ilin yıllara göre deprem sayısı grafiği ve en büyük 10 depremi."""
    o = olaylar[olaylar[il_sutunu].astype(str) == str(il_adi)]
    if o.empty:
        st.info("Bu il için olay kaydı bulunamadı.")
        return
    st.markdown("**Yıllara göre deprem sayısı**")
    st.bar_chart(o.groupby(yil_sutunu).size())
    st.markdown("**En büyük 10 deprem**")
    kolonlar = [yil_sutunu, mag_sutunu, *ek_sutunlar]
    st.dataframe(o.nlargest(10, mag_sutunu)[kolonlar], hide_index=True, use_container_width=True)


def b_degeri(magnitudler, mc=None, aralik=0.1):
    """Aki-Utsu b-değeri. mc verilmezse en sık büyüklük (MAXC) kullanılır."""
    m = pd.to_numeric(pd.Series(magnitudler), errors="coerce").dropna().to_numpy()
    if m.size < 2:
        return np.nan, int(m.size), mc
    if mc is None:
        degerler, sayilar = np.unique(np.round(m, 1), return_counts=True)
        mc = float(degerler[np.argmax(sayilar)])
    m = m[m >= mc]
    if m.size < 2 or m.mean() <= mc - aralik / 2:
        return np.nan, int(m.size), mc
    return float(np.log10(np.e) / (m.mean() - (mc - aralik / 2))), int(m.size), mc


def b_degeri_karsilastirma(olaylar, il_sutunu, mag_sutunu, min_olay=30):
    """Özgün soru: b-değeri iller arasında farklı mı?"""
    bilgi_kutusu(
        "**b-değeri (Gutenberg-Richter):** küçük/büyük deprem oranını gösterir. "
        "Yaklaşık 1 normaldir; **düşük b** büyük depremlerin payının görece yüksek olduğunu düşündürür. "
        f"Yeterli veri için en az {min_olay} olay gerekir; daha azı gösterilmez. Bu bir tahmin değildir.",
        baslik="b-değeri nasıl okunur?")
    satirlar = []
    for ad, g in olaylar.groupby(il_sutunu):
        b, n, mc = b_degeri(g[mag_sutunu])
        if n >= min_olay and not np.isnan(b):
            satirlar.append({"İl": ad, "b-değeri": round(b, 2), "Olay sayısı": n, "Mc": mc})
    if not satirlar:
        st.info("b-değeri için yeterli olay sayısı yok.")
        return
    t = pd.DataFrame(satirlar).sort_values("b-değeri")
    st.bar_chart(t.set_index("İl")["b-değeri"])
    st.dataframe(t, hide_index=True, use_container_width=True)


# ---------------------------------------------------------------------------
# Model bilgisi
# ---------------------------------------------------------------------------
def model_bilgi_kutusu(eps_km=None, min_samples=None, silhouette=None, k=None):
    """DBSCAN parametreleri ve K-Means Silhouette skoru. Bilinmeyenler boş bırakılabilir."""
    with st.expander("🔬 Model bilgisi (DBSCAN / K-Means)"):
        if eps_km is not None and min_samples is not None:
            st.markdown(f"- **DBSCAN:** eps = {eps_km} km (haversine), min_samples = {min_samples}. "
                        "eps küçüldükçe bölgeler daha dar ve gürültü noktası daha çok olur.")
        if k is not None and silhouette is not None:
            yorum = ("güçlü" if silhouette > 0.5 else "orta" if silhouette > 0.25 else "zayıf")
            st.markdown(f"- **K-Means:** k = {k}, Silhouette = {silhouette:.2f} ({yorum} ayrışma).")
        st.caption("Silhouette −1 ile 1 arasındadır; 1'e yaklaştıkça segmentler birbirinden net ayrışır.")


# ---------------------------------------------------------------------------
# "En Yüksek Riskli N İl" grafiği (okunur renkler + şehir adları)
# ---------------------------------------------------------------------------
def en_yuksek_riskli_grafik(df, il, risk, deprem=None, n=30, tema="beyaz"):
    """
    En yüksek riskli n ili çubuk grafik olarak çizer; il adları çubukların altında görünür.
    tema="beyaz": beyaz zemin + koyu yazı (haritadaki beyaz kartla uyumlu)
    tema="koyu" : koyu zemin + beyaz yazı
    """
    import plotly.express as px

    kolonlar = [il, risk] + ([deprem] if deprem else [])
    d = df[kolonlar].dropna(subset=[risk]).copy()
    d[il] = d[il].astype(str)
    sirala = [risk] + ([deprem] if deprem else [])
    d = d.sort_values(sirala, ascending=False).head(n)
    sira = d[il].tolist()

    beyaz = tema == "beyaz"
    yazi = "#1b2437" if beyaz else "#ffffff"
    izgara = "#e5e7eb" if beyaz else "rgba(255,255,255,0.15)"
    zemin = "#ffffff" if beyaz else "rgba(0,0,0,0)"

    fig = px.bar(
        d, x=il, y=risk, color=risk, range_color=(1, 5),
        color_continuous_scale="Turbo",
        hover_data={deprem: True} if deprem else None,
        category_orders={il: sira},
        labels={il: "İl", risk: "Risk skoru"},
        title=f"En Yüksek Riskli {len(d)} İl",
    )
    fig.update_xaxes(type="category", tickangle=-45, automargin=True,
                     tickfont=dict(color=yazi, size=12), title_font=dict(color=yazi),
                     showgrid=False, linecolor=izgara)
    fig.update_yaxes(title_text="Risk skoru", tickfont=dict(color=yazi),
                     title_font=dict(color=yazi), gridcolor=izgara, rangemode="tozero")
    fig.update_layout(
        paper_bgcolor=zemin, plot_bgcolor=zemin,
        font=dict(color=yazi), title_font=dict(color=yazi, size=20),
        coloraxis_colorbar=dict(title="Risk", tickfont=dict(color=yazi),
                                title_font=dict(color=yazi)),
        height=560, margin=dict(l=40, r=20, t=60, b=40), bargap=0.25,
    )
    return fig


def en_yuksek_riskli_ui(df, il, risk, deprem=None, n=30, tema="beyaz"):
    """Grafiği çizer. theme=None, Streamlit'in kendi koyu temasının renkleri ezmesini engeller."""
    st.plotly_chart(en_yuksek_riskli_grafik(df, il, risk, deprem, n, tema),
                    use_container_width=True, theme=None)


# ---------------------------------------------------------------------------
# Sidebar: akıllı sütun seçimi (yanlış sütun seçilemesin, sonuç hep düzgün çıksın)
# ---------------------------------------------------------------------------
_AD_IPUCLARI = {
    "il": ["il", "il_adi", "il_ad", "sehir", "şehir", "province", "city"],
    "risk": ["risk_skoru", "risk_segment", "segment", "risk", "skor"],
    "nufus": ["nufus", "nüfus", "population", "pop"],
    "deprem": ["deprem_sayisi", "deprem_say", "event_count", "count", "sayi"],
    "mag": ["maks_mag", "max_mag", "maks_buyukluk", "mag", "magnitude"],
}


def _ad_bul(ipuclari, havuz, kullanilan):
    for ip in ipuclari:                      # önce tam eşleşme
        for c in havuz:
            if c not in kullanilan and c.lower() == ip:
                return c
    for ip in ipuclari:                      # sonra içerme
        for c in havuz:
            if c not in kullanilan and ip in c.lower():
                return c
    return None


def sutun_tahmin(df):
    """Her rol (il, risk, nufus, deprem, mag) için en olası sütunu bulur."""
    metin = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])]
    sayisal = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
    kul, sec = set(), {}

    # İl: metin sütunu; önce ad, sonra ~81 farklı değer, sonra ilk metin sütunu
    il = next((c for c in metin if c.lower() in _AD_IPUCLARI["il"]), None)
    if il is None:
        il = next((c for c in metin if 70 <= df[c].nunique() <= 90), None)
    if il is None and metin:
        il = metin[0]
    sec["il"] = il
    kul.add(il)

    def aralik(c):
        s = df[c].dropna()
        return (s.min(), s.max()) if len(s) else (np.nan, np.nan)

    sec["risk"] = (_ad_bul(_AD_IPUCLARI["risk"], sayisal, kul)
                   or next((c for c in sayisal if c not in kul
                            and aralik(c)[0] >= 1 and aralik(c)[1] <= 5), None))
    kul.add(sec["risk"])
    sec["mag"] = (_ad_bul(_AD_IPUCLARI["mag"], sayisal, kul)
                  or next((c for c in sayisal if c not in kul
                           and 3 <= aralik(c)[1] <= 10), None))
    kul.add(sec["mag"])
    sec["nufus"] = (_ad_bul(_AD_IPUCLARI["nufus"], sayisal, kul)
                    or next((c for c in sayisal if c not in kul and aralik(c)[1] >= 1e5), None))
    kul.add(sec["nufus"])
    sec["deprem"] = (_ad_bul(_AD_IPUCLARI["deprem"], sayisal, kul)
                     or next((c for c in sayisal if c not in kul), None))
    return sec


def sidebar_sutun_secimi(df, mevcut_varsayilan=1.30):
    """
    Soldaki sütun seçicilerinin yerine geçer. Döndürür:
        il, risk, nufus, deprem, mag, mevcut_katsayi
    - İl yalnızca METİN sütunlarından, diğerleri yalnızca SAYISAL sütunlardan seçilir.
    - Varsayılanlar sütun adına ve değer aralığına göre otomatik bulunur.
    - Seçim değiştikçe yan panelde anlık doğrulama, önizleme ve katsayı yorumu çıkar.
    """
    sb = st.sidebar
    tahmin = sutun_tahmin(df)
    metin = [c for c in df.columns if not pd.api.types.is_numeric_dtype(df[c])] or list(df.columns)
    sayisal = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])] or list(df.columns)
    imza = abs(hash(tuple(df.columns))) % 10_000   # veri değişince eski seçim kalıntısı olmasın

    def sec(etiket, anahtar, havuz, yardim):
        idx = havuz.index(tahmin[anahtar]) if tahmin.get(anahtar) in havuz else 0
        return sb.selectbox(etiket, havuz, index=idx, key=f"sec_{anahtar}_{imza}", help=yardim)

    sb.caption("Otomatik bulundu. Yanlışsa buradan değiştirin.")
    il = sec("İl sütunu", "il", metin, SIDEBAR_HELP["il"] + " Yalnızca metin sütunları listelenir.")
    risk = sec("Risk skoru / segment (1-5)", "risk", sayisal, SIDEBAR_HELP["risk"])
    nufus = sec("Nüfus", "nufus", sayisal, SIDEBAR_HELP["nufus"])
    deprem = sec("Deprem sayısı", "deprem", sayisal, SIDEBAR_HELP["deprem"])
    mag = sec("Maks. büyüklük", "mag", sayisal, SIDEBAR_HELP["mag"])

    # Anlık doğrulama
    uyari = []
    if len({il, risk, nufus, deprem, mag}) < 5:
        uyari.append("Aynı sütun birden fazla alanda seçili.")
    if not pd.api.types.is_numeric_dtype(df[il]) and df[il].duplicated().any():
        uyari.append(f"`{il}` sütununda tekrar eden değer var; her il tek satır olmalı.")
    if pd.api.types.is_numeric_dtype(df[il]):
        uyari.append(f"`{il}` sayısal; il adı içeren metin sütunu seçin.")
    if pd.api.types.is_numeric_dtype(df[risk]) and not df[risk].dropna().between(1, 5).all():
        uyari.append(f"`{risk}` değerleri 1-5 aralığında değil.")
    if pd.api.types.is_numeric_dtype(df[mag]) and df[mag].max() > 10:
        uyari.append(f"`{mag}` büyüklük için fazla yüksek (>10); doğru sütun mu?")
    if pd.api.types.is_numeric_dtype(df[nufus]) and df[nufus].max() < 1000:
        uyari.append(f"`{nufus}` nüfus için çok küçük; doğru sütun mu?")
    if uyari:
        for u in uyari:
            sb.warning(u)
    else:
        sb.success(f"Seçimler uyumlu · {df[il].nunique()} il")

    with sb.expander("Seçimin önizlemesi"):
        onizleme = df[[il, risk, nufus, deprem, mag]].head(5).copy()
        onizleme.columns = ["İl", "Risk", "Nüfus", "Deprem sayısı", "Maks. büyüklük"][:onizleme.shape[1]]
        st.dataframe(onizleme, hide_index=True, use_container_width=True)

    sb.markdown("### Prim varsayımları")
    katsayi = sb.number_input("Mevcut (varsayılan) prim katsayısı", 1.00, 2.00,
                              float(mevcut_varsayilan), 0.05, format="%.2f",
                              help=SIDEBAR_HELP["katsayi"])
    altinda = [s for s, k in SEGMENT_KATSAYI.items() if k > katsayi + 1e-9]
    if altinda:
        sb.caption(f"Önerilen katsayılar: 1 → 1,00 … 5 → 1,60. Bu katsayıyla segment "
                   f"{', '.join(map(str, altinda))} illeri **riskin altında** sayılır.")
    else:
        sb.caption("Bu katsayıyla hiçbir segment riskin altında kalmaz.")
    return il, risk, nufus, deprem, mag, katsayi


# ---------------------------------------------------------------------------
# İl seçimi (sidebar) + il detay paneli
# ---------------------------------------------------------------------------
SEC_YOK = "— İl seçin —"
_TR_ALFABE = "abcçdefgğhıijklmnoöprsştuüvyz"


def _norm(s):
    """İl adlarını eşleştirmek için: büyük/küçük harf, Türkçe karakter ve boşluk farklarını siler."""
    s = str(s).replace("İ", "I").replace("ı", "i")
    s = unicodedata.normalize("NFKD", s)
    return "".join(ch for ch in s if not unicodedata.combining(ch)).lower().strip()


def _tr_anahtar(s):
    """Türkçe alfabe sırası (Ç, Ğ, İ, Ö, Ş, Ü doğru yerde)."""
    s = str(s).replace("İ", "i").replace("I", "ı").lower()
    return [(_TR_ALFABE.index(ch) if ch in _TR_ALFABE else 100 + ord(ch)) for ch in s]


def il_listesi(df, il):
    """Verideki illerin Türkçe alfabe sırasıyla listesi (81 il)."""
    return sorted(df[il].dropna().astype(str).str.strip().unique(), key=_tr_anahtar)


def sidebar_il_secimi(df, il, anahtar="sec_il_detay", kap=None):
    """
    Sol panele 'İl seç' listesi koyar; tıklayınca tüm iller (81) alfabetik gelir,
    yazarak da aranabilir. Seçilen ili döndürür; seçim yoksa None.
    """
    iller = il_listesi(df, il)
    imza = abs(hash(tuple(iller))) % 10_000
    sb = kap if kap is not None else st.sidebar
    sb.markdown("### İl seç")
    secim = sb.selectbox(f"İl ({len(iller)})", [SEC_YOK] + iller, key=f"{anahtar}_{imza}",
                         help="Bir il seçince ana sayfada o ilin deprem geçmişi, şiddet dağılımı, "
                              "eğilimi ve prim önerisi görünür. Listede yazarak arama yapabilirsiniz.")
    if secim == SEC_YOK:
        sb.caption("Bir il seçince detaylar **İl risk profili** sekmesinde açılır.")
        return None
    return secim


def _olay_hazirla(olaylar):
    """Tek tek deprem tablosunu standart sütunlara çevirir: _il, _mag, _yil, _der, _tarih."""
    if olaylar is None or len(olaylar) == 0:
        return None
    kol = {str(c).lower(): c for c in olaylar.columns}

    def bul(tam, icerir=()):
        for t in tam:
            if t in kol:
                return kol[t]
        for ic in icerir:
            for k, c in kol.items():
                if ic in k:
                    return c
        return None

    il_c = bul(["il", "il_adi", "il_ad", "province", "sehir", "şehir", "city"])
    mag_c = bul(["mag", "magnitude", "buyukluk", "büyüklük"], ["mag"])
    der_c = bul(["derinlik", "depth", "depth_km", "derinlik_km"], ["derin", "depth"])
    yil_c = bul(["yil", "yıl", "year"])
    tar_c = bul(["tarih", "date", "time", "zaman", "datetime", "origin_time", "tarih_saat"],
                ["tarih", "date", "time"])
    if il_c is None or mag_c is None:
        return None

    out = pd.DataFrame(index=olaylar.index)
    out["_il"] = olaylar[il_c].map(_norm)
    out["_mag"] = pd.to_numeric(olaylar[mag_c], errors="coerce")
    tarih = pd.to_datetime(olaylar[tar_c], errors="coerce", utc=True) if tar_c else None
    if yil_c is not None:
        out["_yil"] = pd.to_numeric(olaylar[yil_c], errors="coerce")
    elif tarih is not None:
        out["_yil"] = tarih.dt.year
    else:
        out["_yil"] = np.nan
    out["_der"] = pd.to_numeric(olaylar[der_c], errors="coerce") if der_c else np.nan
    if tarih is not None:
        out["_tarih"] = tarih.dt.strftime("%Y-%m-%d")
    else:
        out["_tarih"] = out["_yil"].astype("Int64").astype(str)
    return out


def il_detay_paneli(df, secilen_il, il, risk, nufus, deprem, mag, mevcut_katsayi=1.30, olaylar=None):
    """
    Seçilen ilin tam profili: özet kartı, göstergeler, ülke ortalamasıyla kıyas,
    deprem geçmişi, şiddet dağılımı, son 10 yıl eğilimi, en büyük depremler, b-değeri.
    olaylar: tek tek depremlerin tablosu (il, büyüklük, yıl/tarih sütunlu). Yoksa özet kısmı gösterilir.
    """
    if not secilen_il:
        st.info("👈 Soldaki **İl seç** listesinden bir il seçin. Deprem geçmişi, şiddet dağılımı, "
                "eğilim ve prim önerisi burada görünür.")
        return

    maske = (df[il].astype(str).str.strip() == str(secilen_il)).to_numpy()
    if not maske.any():
        st.warning(f"{secilen_il} veride bulunamadı.")
        return
    poz = int(np.flatnonzero(maske)[0])
    satir = df.iloc[poz]
    seg = int(segmente_cevir(pd.Series([satir[risk]])).iloc[0])
    sira = int(df[risk].rank(ascending=False, method="min").iloc[poz])

    st.subheader(f"📍 {secilen_il} · deprem profili")
    bilgi_kutusu(
        "Bu panel seçtiğiniz ilin **geçmiş** sismik aktivitesini özetler. Segment, tüm illerle "
        "kıyaslanarak belirlenir. Hiçbir bölüm gelecekteki bir depremi tahmin etmez.",
        baslik="Bu panel nasıl okunur?")
    il_yonetici_ozeti(df, secilen_il, il, risk, nufus, deprem, mag, mevcut_katsayi)

    # --- Göstergeler
    c = st.columns(5)
    c[0].metric("Risk segmenti", f"{seg} · {SEGMENT_ETIKET[seg]}")
    c[1].metric("Risk sırası", f"{sira} / {len(df)}", help="1 = en yüksek riskli il")
    c[2].metric("Deprem sayısı", f"{satir[deprem]:,.0f}",
                delta=f"{satir[deprem] - df[deprem].mean():+,.0f} (ort.)", delta_color="off")
    c[3].metric("Maks. büyüklük", f"M{satir[mag]:.1f}")
    kisi_basi = satir[deprem] / satir[nufus] * 1e5 if pd.notna(satir[nufus]) and satir[nufus] > 0 else np.nan
    c[4].metric("100 bin kişiye deprem", f"{kisi_basi:,.1f}" if pd.notna(kisi_basi) else "-",
                help="Deprem sayısı / nüfus × 100.000")

    # --- Ülke ortalamasıyla kıyas
    gosterge = [("Risk skoru", risk, "{:.2f}"), ("Deprem sayısı", deprem, "{:,.0f}"),
                ("Maks. büyüklük", mag, "{:.1f}"), ("Nüfus", nufus, "{:,.0f}")]
    satirlar = []
    for ad, kol, bicim in gosterge:
        v, ort = satir[kol], df[kol].mean()
        satirlar.append({"Gösterge": ad, "İl": bicim.format(v), "Ülke ortalaması": bicim.format(ort),
                         "Fark": f"{(v - ort) / ort * 100:+.0f}%" if ort else "-"})
    with st.expander("⚖️ Ülke ortalamasıyla kıyas", expanded=True):
        st.dataframe(pd.DataFrame(satirlar), hide_index=True, use_container_width=True)

    # --- Deprem geçmişi (tek tek olay tablosu gerekir)
    o_tum = _olay_hazirla(olaylar)
    if o_tum is None:
        st.info("Deprem geçmişi, şiddet dağılımı ve eğilim için tek tek deprem tablosu gerekir. "
                "`olaylar=` parametresine il, büyüklük ve yıl/tarih sütunlu tabloyu verin.")
        return
    o = o_tum[o_tum["_il"] == _norm(secilen_il)]
    if o.empty:
        st.info(f"{secilen_il} için olay kaydı bulunamadı (il adları eşleşmiyor olabilir).")
        return

    st.markdown("#### Deprem geçmişi")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Kayıtlı olay", f"{len(o):,}")
    m2.metric("M≥5 sayısı", int((o["_mag"] >= 5).sum()))
    m3.metric("M≥6 sayısı", int((o["_mag"] >= 6).sum()))
    der = o["_der"].mean()
    m4.metric("Ortalama derinlik", f"{der:.1f} km" if pd.notna(der) else "-")

    oy = o.dropna(subset=["_yil"]).copy()
    oy["_yil"] = oy["_yil"].astype(int)
    sek = st.tabs(["📅 Yıllara göre", "📊 Şiddet dağılımı", "📈 Son 10 yıl", "🏆 En büyük 10", "📐 b-değeri"])

    with sek[0]:
        if oy.empty:
            st.info("Yıl/tarih bilgisi olmadığı için yıllık grafik çizilemiyor.")
        else:
            st.markdown("**Yıllara göre deprem sayısı**")
            st.bar_chart(oy.groupby("_yil").size())
            st.markdown("**Yıllık en büyük deprem (M)**")
            st.line_chart(oy.groupby("_yil")["_mag"].max())
            st.caption("6 Şubat 2023 sonrası kayıtlar artçıları içerebilir; sayılar o yıl için şişmiş olabilir.")

    with sek[1]:
        etiket = ["<3", "3-3,9", "4-4,9", "5-5,9", "6-6,9", "7+"]
        kutu = pd.cut(o["_mag"], bins=[-np.inf, 3, 4, 5, 6, 7, np.inf], labels=etiket, right=False)
        st.bar_chart(kutu.value_counts().reindex(etiket).fillna(0))
        st.caption("Büyüklük aralıklarına göre deprem sayısı. Büyük depremler az, küçükler çoktur; "
                   "sağ taraftaki sütunlar ilin en şiddetli geçmiş olaylarını gösterir.")

    with sek[2]:
        son = o_tum["_yil"].max()
        if oy.empty or pd.isna(son):
            st.info("Yıl bilgisi olmadığı için eğilim hesaplanamıyor.")
        else:
            son = int(son)
            yillar = list(range(son - 9, son + 1))
            sayim = oy[oy["_yil"].between(son - 9, son)].groupby("_yil").size().reindex(yillar, fill_value=0)
            st.bar_chart(sayim)
            ort = sayim.mean()
            if ort == 0:
                st.info(f"{son - 9}-{son} arasında bu il için kayıt yok.")
            else:
                egim = float(np.polyfit(range(10), sayim.to_numpy(dtype=float), 1)[0])
                oran = egim / ort
                yorum = "artış eğilimi" if oran > 0.05 else "azalış eğilimi" if oran < -0.05 else "belirgin bir eğilim yok"
                st.markdown(f"{son - 9}-{son} arasında yıllık ortalama **{ort:.1f}** deprem; doğrusal eğim "
                            f"**{egim:+.1f} deprem/yıl** → **{yorum}**.")
                st.caption("Bu, geçmişin özetidir; gelecekte deprem olup olmayacağını söylemez.")

    with sek[3]:
        t = o.nlargest(10, "_mag")[["_tarih", "_mag", "_der"]].rename(
            columns={"_tarih": "Tarih / Yıl", "_mag": "Büyüklük", "_der": "Derinlik (km)"})
        if t["Derinlik (km)"].isna().all():
            t = t.drop(columns="Derinlik (km)")
        st.dataframe(t, hide_index=True, use_container_width=True)
        indir = o[["_tarih", "_mag", "_der"]].rename(
            columns={"_tarih": "tarih_yil", "_mag": "buyukluk", "_der": "derinlik_km"})
        st.download_button("⬇️ Bu ilin tüm depremlerini CSV indir", indir.to_csv(index=False).encode("utf-8-sig"),
                           f"{_norm(secilen_il).replace(' ', '_')}_depremler.csv", "text/csv")

    with sek[4]:
        b, n, _ = b_degeri(o["_mag"])
        b_ulke, _, _ = b_degeri(o_tum["_mag"])
        if np.isnan(b) or n < 30:
            st.info("b-değeri için bu ilde yeterli olay yok (en az 30 gerekir).")
        else:
            k1, k2 = st.columns(2)
            k1.metric(f"{secilen_il} b-değeri", f"{b:.2f}", help=f"{n} olaya dayanır")
            k2.metric("Türkiye geneli", f"{b_ulke:.2f}" if not np.isnan(b_ulke) else "-")
            st.caption("Yaklaşık 1 normaldir. Düşük b, büyük depremlerin payının görece yüksek olduğunu "
                       "düşündürür. Tahmin değildir.")
