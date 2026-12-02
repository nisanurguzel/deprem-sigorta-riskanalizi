"""
arayuz_ekleri.py
Deprem Verisiyle Sigorta Risk Segmentasyonu (P7 / G07) için hafif arayüz eklentileri.

Mevcut app.py'ye dokunmadan, yanına koyup ihtiyaç duyulan yerde çağrılır:
    import arayuz_ekleri as ek

Varsayılan sütun adları ekran görüntüsündeki seçimlerdir:
    il, risk_skoru, nufus, deprem_sayisi, maks_mag
"""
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
    """İl seçilince otomatik yönetici özeti kartı (imza özellik)."""
    satir = df[df[il].astype(str) == str(il_adi)].iloc[0]
    seg = int(segmente_cevir(pd.Series([satir[risk]])).iloc[0])
    oneri = SEGMENT_KATSAYI[seg]
    ort_deprem, ort_risk = df[deprem].mean(), df[risk].mean()
    durum = ("mevcut prim **riskin altında kalıyor olabilir**" if oneri > mevcut_katsayi
             else "mevcut prim **riskle uyumlu veya üstünde**")
    st.markdown(
        f"<div style='border-left:5px solid {SEGMENT_RENK[seg]};padding:10px 16px;"
        f"background:rgba(255,255,255,0.05);border-radius:6px'>",
        unsafe_allow_html=True)
    st.markdown(
        f"**{il_adi} · Yönetici özeti**\n\n"
        f"- Risk segmenti **{seg} ({SEGMENT_ETIKET[seg]})**, skor {satir[risk]:.2f} "
        f"(ülke ortalaması {ort_risk:.2f}).\n"
        f"- {int(satir[deprem]):,} kayıtlı deprem; ortalama il {ort_deprem:,.0f}. "
        f"En büyük deprem **M{satir[mag]:.1f}**.\n"
        f"- Önerilen katsayı **{oneri:.2f}**, mevcut {mevcut_katsayi:.2f}: {durum}.\n"
        f"- Bu özet tahmin değildir; geçmiş sismik aktiviteye dayanır.")
    st.markdown("</div>", unsafe_allow_html=True)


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
