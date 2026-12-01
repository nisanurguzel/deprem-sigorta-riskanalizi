# 02_Kod - Veri Ön İşleme, Analiz ve Modelleme Kodları

Bu klasör, **P7 - Deprem Verisiyle Sigorta Risk Segmentasyonu (G07 Grubu)** projesi kapsamında veri temizleme, mekânsal eşleştirme, sismik parametre hesaplamaları (b-değeri), makine öğrenmesi tabanlı risk segmentasyonu ve görselleştirme süreçlerini yürüten Python betiklerini ve Jupyter Notebook dosyalarını içermektedir.

## Klasör İçeriği ve İş Akışı

* **Veri Ön İşleme ve Mekânsal Eşleştirme (`01_veri_hazirlama`)**: USGS deprem verilerinin filtrelenmesi, Türkiye 81 il GeoJSON sınırları ile nokta-poligon eşleştirmesi yapılması ve TÜİK nüfus verilerinin entegre edilmesi.
* **Sismik Parametre ve Öznitelik Mühendisliği (`02_ozellik_muhendisligi`)**: İl bazlı deprem sıklığı, ortalama/maksimum büyüklük, derinlik istatistikleri ve Gutenberg-Richter $b$-değeri hesaplamaları.
* **Risk Segmentasyonu ve Kümeleme (`03_modelleme`)**: K-Means ve DBSCAN algoritmaları kullanılarak illerin 1–5 arası risk segmentlerine ayrılması, kümeleme performans metriklerinin (Silhouette skoru vb.) değerlendirilmesi ve eğitilen modelin (`model.joblib`) dışa aktarılması.
* **Görselleştirme ve Aktüeryal Analiz (`04_gorsellestirme`)**: Türkiye il bazlı risk haritalarının (`risk_haritasi_v2.png`), $b$-değeri grafiklerinin (`b_degeri.png`) üretilmesi ve segmentlere göre sigorta prim katsayılarının simüle edilmesi.

## Kullanılan Temel Kütüphaneler

* **Veri İşleme:** `pandas`, `numpy`
* **Mekânsal Analiz:** `geopandas`, `shapely`
* **Makine Öğrenmesi:** `scikit-learn`, `joblib`
* **Görselleştirme:** `matplotlib`, `seaborn`
