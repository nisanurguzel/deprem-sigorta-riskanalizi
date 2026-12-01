# 03_Model - Eğitilmiş Makine Öğrenmesi Modelleri ve Kümeleme Çıktıları

Bu klasör, **P7 - Deprem Verisiyle Sigorta Risk Segmentasyonu (G07 Grubu)** projesi kapsamında Türkiye'deki 81 ilin sismik ve demografik özelliklerine göre risk segmentlerine ayrılmasını sağlayan eğitilmiş makine öğrenmesi modelini ve kümeleme algoritmalarının karşılaştırmalı sonuç raporlarını içermektedir.

## Klasör İçeriği

* **`model.joblib`**: 81 ilin sismik aktivite metrikleri üzerinden eğitilen, illeri 1 (Çok Düşük Risk) ile 5 (Çok Yüksek / Kritik Risk) arasında beş farklı risk segmentine ayıran kaydedilmiş K-Means kümeleme modeli.
* **`kmeans_risk_segmentasyonu.md`**: Ana model olarak seçilen K-Means algoritmasının hiperparametre ayarları, küme merkezleri, Silhouette skoru değerlendirmeleri ve 81 ilin segmentlere dağılım özeti.
* **`dbscan_sonuclari.md`**: Yoğunluk tabanlı kümeleme (DBSCAN) algoritması ile gerçekleştirilen alternatif segmentasyon denemelerinin sonuçları, aykırı değer (gürültü) tespiti ve K-Means modeli ile karşılaştırmalı analizi.

## Model Özeti ve Kullanım

* **Algoritma:** K-Means Kümeleme ($k = 5$)
* **Çıktı:** Her il için `1` ile `5` arasında aktüeryal risk segmenti skoru ve buna karşılık gelen `1.00` – `1.60` aralığındaki sigorta prim katsayısı önerisi.
* **Yükleme:** Eğitilmiş model Python ortamında `joblib.load("model.joblib")` komutu ile doğrudan yüklenerek yeni veri gözlemleri üzerinde tahminleme yapmak için kullanılabilir.
