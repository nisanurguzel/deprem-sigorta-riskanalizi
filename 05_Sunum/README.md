# 05_Sunum - Proje Sunum Dosyası ve İçerik Akışı

Bu klasör, **P7 - Deprem Verisiyle Sigorta Risk Segmentasyonu (G07 Grubu)** projesinin yönetici ve jüri değerlendirmesi için hazırlanan sunum dosyasını içermektedir.

## Klasör İçeriği

* **`G07_Sunum.pptx` (veya `G07_Sunum.pdf`)**: Projenin problem tanımını, veri mimarisini (USGS, GeoJSON, TÜİK), makine öğrenmesi tabanlı K-Means risk segmentasyonu bulgularını, **Gaziantep, Hatay ve Kahramanmaraş** vaka analizini ve 1.00–1.60 aralığındaki aktüeryal sigorta prim katsayısı önerilerini özetleyen sunum dosyası.

## Sunum Akışı ve Öne Çıkan Başlıklar

1. **Problem Tanımı ve Amaç:** Geleneksel statik deprem haritaları yerine veri odaklı, dinamik sigorta risk fiyatlaması ihtiyacı.
2. **Veri Kaynakları ve Ön İşleme:** 81 il ölçeğinde sismik kayıtlar, mekânsal sınır verileri ve nüfus yoğunluğu entegrasyonu.
3. **Modelleme ve Risk Segmentasyonu:** K-Means ($k=5$) ve DBSCAN karşılaştırması, Silhouette skoru değerlendirmesi ve illerin 5 risk grubuna ayrılması.
4. **Bölgesel Vaka Analizi (Gaziantep, Hatay, Kahramanmaraş):** Yüksek sismik aktiviteye sahip illerin risk profili ve hasar maruziyeti incelemesi.
5. **Aktüeryal Politika ve Prim Katsayıları:** Risk skorlarına göre belirlenen `1.00` – `1.60` baz prim katsayıları ve reasürans stratejisi.
