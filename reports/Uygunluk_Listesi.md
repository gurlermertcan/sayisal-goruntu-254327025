# Yönerge uygunluk listesi — sadeleştirme sonrası

Özgün deneyler 18.11.2026, bağımsız değerlendirme 29.11.2026 tarihinde yürütüldü.
CSV ve JSON dosyaları `artifacts/` altındadır.

| Koşul | Durum / kanıt |
|---|---|
| Resmî eğitim arşivi, doğru bit derinliği | `src/Data.py`, `data_provenance.json` |
| Seed=29051; 10/5/15; önce doğrulama; zaman boşlukları | selected_frames.csv; deterministik seçim testi |
| Farklı pozitif TRA kimliklerini sayma | development_references.csv; kimlik testi |
| Baseline ve bütün geliştirme karelerinin görsel incelemesi | E01; reports/figures/development_review_1/2.png |
| Özgün dahil dört yoğunluk, histogramlar | E01/E04/E05/E06; Şekil 2 |
| İki Gaussian, median, konvolüsyon, filtresiz | E04/E07/E08/E09/E10 |
| Sabit/Otsu/adaptif eşik | E07/E11/E12 |
| Dört morfoloji, SE 3/5, farklı sıralar | E13–E19; Şekil 3 |
| Temas ayırma ve marker uzaklığı | E21–E28; mevcut watershed deneyleri |
| ≥10 deney, ≥3 aday, aynı 5 doğrulama | 28 deney; E10/E12/E26; validation_results.csv |
| Nihai yöntem/parametreler ve 15 test tahmini | final_pipeline.json ve test_predictions_locked.csv aynen korundu |
| Eski kilit ve çalışma geçmişi | artifacts/refactor/original_lock_manifest.json; before_refactor.zip |
| Aynı ara maskeler/etiketler/sayılar | 325 çalıştırma; 1.625 dizi; array_comparison.json |
| Aynı sayısal kayıtlar | 19 CSV/JSON kaydı bayt düzeyinde korundu; numeric_comparison.json |
| Sade modüller; notebook'ta kopya kaynak yok | src/ yedi iş modülü; main.ipynb bunları içe aktarır |
| Jupyter/Colab arayüzü | Bu ortamda doğrulanmadı; hücreler Python içinde ayrı yürütüldü |
| GitHub'a ilk ayrı kilit commit'i | `3873354` GitHub API’sinde referanslar açılmadan önce doğrulandı |
| Test gerçekleri ve test metrikleri | `test_results.csv` ve `test_metrics.csv` |
| Gerçek ve iki tahminin zaman grafiği, test örnekleri | `figure5_temporal.png` ve `figure6_test_examples.png` |
| 6–8 içerik sayfası rapor | `reports/pdf/Teknik_Rapor.pdf` |
| Beş tablo ve altı şekil | Nihai PDF’de Tablo 1–5 ve Şekil 1–6 |
| Veri ve gömülü görüntüler GitHub'a gitmesin | .gitignore; çıktı temizleme; uzak commit paylaşım kontrolü |
| Ayrı ikinci test commit'i | Test sonuçları ve erişim kaydı kilit commit’inden sonraki commit’te |
| STIX'e kendiliğinden yükleme | Yapılmadı |

İsteğe bağlı olup eklenmeyenler: geometrik dönüşüm, histogram matching,
K-means, bölge büyütme ve bireysel hücre takibi. Piksel IoU/Dice iddiası yoktur.
