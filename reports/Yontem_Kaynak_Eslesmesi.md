# Ders, ödev ve ek yöntem ayrımı

Hocanın 21 bölümlük DOCX yönergesi ve istenen ders kaynaklarının ilgili bölümleri
20.11.2026 tarihinde yeniden incelendi; sadeleştirme 22.11.2026'da tamamlandı.
Bir yöntemin derste anılması, bütün uygulama ayrıntılarının işlendiği anlamına gelmez.

## 1. Ders kaynaklarında işlenenler

| Yöntem / ilke | Kaynak | Uygulama |
|---|---|---|
| Gri görüntü, bit derinliği, histogram, ROI | Ders 01 §3,7,8; Hafta 02 §2 | TIFF, float32 ölçekleme, istatistik ve histogram |
| Contrast stretching | Hafta 02 §7; Lect02 s16–19 | p1–p99,5: min–max ilkesinin uç değerlere daha dayanıklı seçeneği |
| Histogram eşitleme | Hafta 02 §8; Lect02 s24–39 | E05 global CDF dönüşümü |
| Yerel yoğunluk/eşik ilkesi | Hafta 03 §4; Hafta 05 §8,18; Lect02 s49–50 | Yerel fikir derste var; CLAHE clip ayrıntılarının işlendiği iddia edilmez |
| Komşuluk, bağlı bileşen | Hafta 03 §5; Lect03; Hafta 07 §15 | 8-komşu etiket, alan süzme |
| Gaussian/ağırlıklı filtre, median | Hafta 03 §8–10; Hafta 05 §2; Lect04 s8–14 | Gaussian 3/5, sigma=1; median 3 |
| Konvolüsyon/Laplasyen/keskinleştirme | Hafta 03 §8,11; Hafta 05 §2–4; Lect04 s15–28 | Simetrik 3×3, float aritmetik, sınır ve kırpma açık |
| Sabit ve Otsu eşikleme | Hafta 05 §7,15–16; Hafta 07 §3 | E07/E11 ve Otsu deneyleri |
| Erosion/dilation/opening/closing | Hafta 07 §7–11 | E13–E19; eliptik SE 3/5; iki sıra |
| Delik doldurma | Hafta 07 §14 | E20 ve devamı; binary_fill_holes |

Lect04'te eş katsayılı 1/9 çekirdek, başlığına rağmen box filtresidir; kod gerçek
Gaussian kullanır. Simetrik keskinleştirme çekirdeğinde korelasyon ve konvolüsyon
aynı sonucu verir. Negatif yanıtlar erken uint8'e çevrilmez.

## 2. Ödevin ayrıca zorunlu tuttuğu karşılaştırmalar

| Ödev koşulu | Korunan karşılık |
|---|---|
| Özgün dahil ≥3 yoğunluk seçeneği | Özgün/stretching/eşitleme/CLAHE: dört seçenek |
| İki Gaussian, median/alternatif, keskinleştirme, filtresiz | E04, E07–E10 |
| Sabit/Otsu/adaptif veya klasik üçüncü yöntem | E07/E11/E12; yerel 101 pencere ve offset −0,02 |
| Dört morfoloji, iki SE, farklı sıra | E13–E19; 3/5; opening→closing / closing→opening |
| Temas eden hücre ayırma incelemesi | E21–E28 ve marker uzaklığı duyarlılığı |
| ≥10 deney, ≥3 tam aday, tüm geliştirme kareleri | 28×10; E10/E12/E26 |
| Aynı 5 doğrulamada MAE/RMSE/süre | Eski doğrulama tablosu, seçim sırası ve E10 |
| Seed, ayrım, tahmin kilidi ve GitHub sırası | 29051, 10/5/15; eski kilit korunur, test kapısı sürer |
| Beş tablo, altı şekil | Düzen korunur; test gerçekleri ve Şekil 6 hâlâ GitHub aşamasını bekler |

CLAHE adıyla tek başına zorunlu değildir; seçilmiş bir yoğunluk alternatifidir.
Üçüncü segmentasyon için mevcut adaptif yöntem korunmuştur. Derste ayrıntılarının
tam uygulanmadığı gerekçesiyle zorunlu karşılaştırmalar kaldırılmadı.

## 3. İsteğe bağlı ek yöntemler

Distance transform + marker watershed izin verilen ek ayırma yöntemidir; her
pipeline için zorunlu değildir. Hafta 07 §3'te sezgisi anılır; ayrıntılı kod
işlendiği iddia edilmez. Mevcut E20→E21 geliştirme MAE'si 5,3→3,2 olduğundan
ve temas ayırma karşılaştırmasını sağladığından korunur. Marker uzaklıkları
8/12/16/20 değişmedi. Nihai E10 watershed kullanmaz.

Histogram matching ve geometrik dönüşümler derslerde işlenir ama bu ödevde
zorunlu değildir; kullanılmadı ve refaktörde eklenmedi. K-means, bölge büyütme,
yeni ileri modeller veya bireysel hücre takibi eklenmedi. Derin öğrenme ve hazır
dedektörler yönerge gereği kullanılmıyor.

## Bilimsel ve iş akışı incelemesi

Sayım hesaplarında bu düzenleme nedeniyle düzeltilecek hata saptanmadı. Hata
iptali, silik hücre kaybı, fazla parçalama, küçük örneklem ve zamansal korelasyon
sınırlamaları korunarak açıklandı. TRA merkezi arka planda olabilir; bu tek
başına kaçırılmış hücre değildir. Piksel IoU/Dice başarısı iddia edilmez.

Önceki GitHub kapısının yalnız dalın en son commit'ini kabul etmesi bir iş akışı
kısıtıydı. İlk kilit commit'i uzak dalın geçmişinde kaldığı sürece sonraki
değerlendirme commitleri artık kabul edilir. Bu değişiklik algoritmayı veya
sayım sonuçlarını değiştirmez. Referansa erişim girişimi okumadan önce kaydedilir.
