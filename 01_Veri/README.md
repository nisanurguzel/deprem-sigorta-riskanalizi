# 01_Veri - Proje Veri Setleri ve Veri Sözlüğü

Bu klasör, **P7 - Deprem Verisiyle Sigorta Risk Segmentasyonu (G07 Grubu)** projesi kapsamında kullanılan temizlenmiş veri setlerini, il bazlı hesaplanan sismik ve demografik özellikleri, model çıktılarını ve veri sözlüğünü içermektedir.

## Klasör İçeriği

* **`deprem_temiz.csv`**: USGS kaynağından elde edilen ve aykırı/eksik değerlerden arındırılarak analize hazır hale getirilen tarihsel deprem kayıtları veri seti.
* **`il_ozellikleri_nufus.csv`**: Türkiye'deki 81 ilin GeoJSON sınır verileri, TÜİK nüfus istatistikleri ve mekânsal deprem yoğunluğu özniteliklerini içeren birleştirilmiş tablo.
* **`il_risk_skorlari.csv`**: K-Means kümeleme algoritması sonucunda 81 il için hesaplanan 1–5 arası risk segmenti skorları ve sismik aktivite metrikleri.
* **`veri_sozlugu.xlsx`**: Veri setlerindeki tüm değişkenlerin açıklamalarını (`Veri_Sozlugu`), 5 risk segmentine ait aktüeryal prim katsayılarını (`Prim_Katsayisi_Tablosu`) ve örnek tarife senaryolarını (`Tarife_Senaryolari`) içeren çok sekmeli Excel dokümanı.
* **`risk_haritasi_v2.png`**: Türkiye geneli il bazlı deprem risk segmentasyonu ve sismik dağılım görselleştirmesi.
