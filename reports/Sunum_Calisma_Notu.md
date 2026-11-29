# Sunum çalışma notu

**Amaç:** Klasik görüntü işlemede hücre saymak ve yöntemleri kontrollü karşılaştırmak.
Derin öğrenme yok. Bu çalışma kod düzenlemesidir; yeni bir kör deney değildir.

1. **Veri:** TIFF boyutu, türü, aralığı ve histogram. Tamsayı görüntüyü kontrolsüz
   uint8'e indirgemem; önce float32 ölçeklerim.
2. **Seçim:** Seed=29051. Önce 5 doğrulama, sonra 10 geliştirme; testte üç beşli.
   Arada beş kare için indeks farkı en az 6.
3. **Referans:** 01/TRA'da farklı pozitif ID sayısı. Kimlikler 2 ve 9 ise sayı 2;
   maksimum etiket 9 veya ikili bağlı bileşen sayısı değil.
4. **Baseline:** Özgün yoğunluk → Otsu → 8-komşu etiket → alan≥80 → sayım.
5. **Karşılaştırma:** Dört yoğunluk; Gaussian 3/5, median, keskinleştirme;
   üç eşik; dört morfoloji, iki SE ve farklı işlem sıraları.
6. **Deney:** 28 ayar aynı 10 geliştirme karesinde. Parent ve Δ MAE neyin
   değiştiğini ve hataya etkisini açıklar.
7. **Doğrulama:** E10/E12/E26 aynı beş karede. MAE önce; sonra RMSE/süre/karmaşıklık.
8. **Kilit:** Eski 15 test tahminini ve kilit kaydını korurum. GitHub commit'i
   doğrulanmadan test gerçeklerini açmam.
9. **Bağımsız test:** Başlangıç yönteminin MAE’si 5,33, E10’un MAE’si 4,40 hücreydi.
   Başlangıç yöntemi ortalama 4,27 eksik, E10 ise 4,00 fazla saydı. Tam isabet
   2/15’ten 1/15’e düştü. Üç test bloğunu ayrı eksenlerde gösterdim.

| Aday | Doğrulama MAE | RMSE | Özgün ortalama süre |
|---|---:|---:|---:|
| E10 | 2,2 | 2,793 | 43,55 ms |
| E12 | 6,4 | 7,014 | 135,71 ms |
| E26 | 2,8 | 3,162 | 239,44 ms |

**E10:** p1–p99,5 stretching → simetrik 3×3 keskinleştirme → Otsu → etiket/alan≥80.
Morfoloji ve watershed denenmiştir; nihai yöntemde doğrulama seçmediği için yoktur.

**Süre:** Disk/grafik hariç tam zincir. Bir ısınma, üç tekrarın medyanı, kareler
üzerinde ortalama. Yeni süreler doğal değişebilir; eski tabloların üzerine yazılmadı.

**Kod akışı:** data okur/seçer; preprocessing yoğunluğu işler; segmentation
maske/etiket üretir; morphology maskeyi düzeltir; experiments kısa zinciri kurar;
evaluation metrikleri ve test kapısını yönetir; visualization çizer. Görüntü işleyen
fonksiyon CSV yazmaz. Notebook Data, Experiments ve diğer sınıfların metotlarını çağırır. Her sınıf kendi adını taşıyan dosyadadır.

**Sınırlama:** t015'te sayı 23 olsa bile silik hücre kaybı ve fazla parçalama
birbirini dengeleyebilir. Doğru toplam, doğru segmentasyon kanıtı değildir. TRA
merkez kontrolü IoU/Dice veya kaçırılan hücre sayısı değildir. Beş kare boşluk tam
istatistiksel bağımsızlık sağlamaz.

**Refaktör:** 325 görüntü–yöntem çalıştırmasındaki 1.625 ara dizi eskiyle
karşılaştırıldı. Maskeler, etiketler ve sayılar değişmedi. Önceki kilit ve
sayısal dosyalar korundu. Test referansları daha sonra, GitHub’daki `3873354`
commit’i doğrulanınca açıldı.

Hazırlıkta yapay zekâ desteği kullanıldı. Yapılmamış kişisel katkı iddia etmem;
kendi anlayabildiğim işlemleri, incelediğim kodu ve gerçek kontrolleri anlatırım.
