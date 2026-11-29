from pathlib import Path

import json
import os
from statistics import mean
from xml.sax.saxutils import escape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether
FONT_DIR = Path('C:/Windows/Fonts')
import matplotlib
FALLBACK = Path(matplotlib.get_data_path()) / 'fonts' / 'ttf'
regular = FONT_DIR / 'arial.ttf'
bold = FONT_DIR / 'arialbd.ttf'
pdfmetrics.registerFont(TTFont('Report', str(regular if regular.exists() else FALLBACK / 'DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont('ReportBold', str(bold if bold.exists() else FALLBACK / 'DejaVuSans-Bold.ttf')))
BODY = ParagraphStyle('Body', fontName='Report', fontSize=9.3, leading=13.7, spaceAfter=8, textColor=colors.HexColor('#243247'))
TITLE = ParagraphStyle('Title', parent=BODY, fontName='ReportBold', fontSize=18, leading=23, spaceAfter=14)
HEADING = ParagraphStyle('Heading', parent=BODY, fontName='ReportBold', fontSize=12, leading=16, spaceAfter=9)
SMALL = ParagraphStyle('Small', parent=BODY, fontSize=7.3, leading=10, spaceAfter=5)
CAPTION = ParagraphStyle('Caption', parent=SMALL, textColor=colors.HexColor('#4b5e75'))
TABLE = ParagraphStyle('Table', parent=BODY, fontSize=6.6, leading=8.8, spaceAfter=0)
WIDTH = A4[0] - 88
from src.Data import Data


class ReportGenerator:
    def __init__(self):
        self._data = Data()

    def create_development_error_figure(self, project_root):
        import matplotlib.pyplot as plt
        import numpy as np
        from scipy.ndimage import distance_transform_edt
        from src.Experiments import Experiments

        artifacts = project_root / 'artifacts'
        dataset = project_root / 'data' / 'Fluo-N2DH-GOWT1'
        frames = self._data.read_csv(artifacts / 'selected_frames.csv')
        configs = self._data.read_json(artifacts / 'experiment_configs.json')
        experiments = Experiments()
        cases = [
            ('t014.tif', 'E05', (3, 4), 'Birleşme'),
            ('t015.tif', 'E10', (2,), 'Parçalanma'),
            ('t014.tif', 'E02', (), 'Arka plan bileşenleri'),
        ]
        figure, axes = plt.subplots(3, 3, figsize=(8.4, 6.8), squeeze=False)
        try:
            for (filename, method, cell_ids, label), row_axes in zip(cases, axes):
                row = next(r for r in frames if r['group'] == 'development' and r['filename'] == filename)
                image = self._data.read_image(dataset, row)
                reference = self._data.read_development_labels(dataset, row)
                count, stages = experiments.run_pipeline(image, configs[method], True)
                prediction = stages[-1]
                if cell_ids:
                    relevant = np.isin(reference, cell_ids)
                    y, x = np.where(relevant)
                    crop = (slice(max(0, y.min()-20), y.max()+21),
                            slice(max(0, x.min()-20), x.max()+21))
                else:
                    far_from_labels = distance_transform_edt(reference == 0) > 90
                    y, x = np.where(far_from_labels & (prediction > 0))
                    center = len(y) // 2
                    crop = (slice(max(0, y[center]-40), y[center]+41),
                            slice(max(0, x[center]-55), x[center]+56))
                count_ref = self._data.count_positive_ids(reference)
                row_axes[0].imshow(image[crop], cmap='gray')
                row_axes[0].set_title(f'{label}\n{filename} · {method} · {count}/{count_ref}', fontsize=9)
                for axis, labels, title in zip(row_axes[1:], (reference, prediction), ('TRA kimlikleri', 'Tahmin etiketleri')):
                    crop_labels = labels[crop]
                    colors = np.random.default_rng(42).uniform(.25, 1, size=(int(crop_labels.max()) + 1, 3))
                    colors[0] = 0
                    axis.imshow(colors[crop_labels], interpolation='nearest')
                    axis.set_title(title, fontsize=9)
                for axis in row_axes:
                    axis.axis('off')
            figure.tight_layout()
            output = project_root / 'reports' / 'figures' / 'appendix_development_errors.png'
            output.parent.mkdir(parents=True, exist_ok=True)
            figure.savefig(output, dpi=180)
        finally:
            plt.close(figure)

    def p(self, text, style=BODY):
        return Paragraph(escape(str(text)).replace('\n', '<br/>'), style)

    def table(self, headers, rows, widths=None):
        values = [[self.p(x, TABLE) for x in headers]] + [[self.p(x, TABLE) for x in row] for row in rows]
        result = Table(values, colWidths=widths, repeatRows=1, hAlign='LEFT')
        result.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dce7f3')), ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f3f6fa')]), ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 5), ('RIGHTPADDING', (0, 0), (-1, -1), 5), ('TOPPADDING', (0, 0), (-1, -1), 4), ('BOTTOMPADDING', (0, 0), (-1, -1), 4), ('LINEBELOW', (0, 0), (-1, 0), 0.5, colors.HexColor('#869bb3'))]))
        return result

    def figure(self, filename, caption, figures_dir, width=WIDTH, max_height=330):
        from PIL import Image as PILImage
        path = figures_dir / filename
        with PILImage.open(path) as im:
            height = width * im.height / im.width
        if height > max_height:
            width = width * max_height / height
            height = max_height
        return [Image(str(path), width=width, height=height), self.p(caption, CAPTION), Spacer(1, 7)]

    def footer(self, canvas, doc):
        canvas.setStrokeColor(colors.HexColor('#c9d4e2'))
        canvas.line(44, 39, A4[0] - 44, 39)
        canvas.setFont('Report', 7)
        canvas.drawString(44, 26, 'Mert Can Gürler | 254327025 | Seed 29051')
        canvas.drawRightString(A4[0] - 44, 26, str(doc.page))

    def build_report(self, project_root):
        project_root = Path(project_root)
        artifacts_dir = project_root / 'artifacts'
        figures_dir = project_root / 'reports' / 'figures'
        final = json.loads((artifacts_dir / 'final_pipeline.json').read_text(encoding='utf-8'))
        experiments = self._data.read_csv(artifacts_dir / 'experiments.csv')
        exp = {r['experiment']: r for r in experiments}
        val = self._data.read_csv(artifacts_dir / 'validation_results.csv')
        frames = self._data.read_csv(artifacts_dir / 'selected_frames.csv')
        stats = self._data.read_csv(artifacts_dir / 'image_statistics.csv')
        refs = self._data.read_csv(artifacts_dir / 'development_references.csv')
        completed = (artifacts_dir / 'test_results.csv').exists()
        output = project_root / 'reports' / 'pdf'
        output.mkdir(exist_ok=True)
        filename = 'Teknik_Rapor.pdf' if completed else 'Teknik_Rapor_GitHub_Bekliyor.pdf'
        story = []

        def heading(title):
            story.append(self.p(title, HEADING))

        def paragraph(text, style=BODY):
            story.append(self.p(text, style))

        def newpage():
            story.append(PageBreak())
        story.append(self.p('Mikroskobik görüntülerde\nhücre segmentasyonu ve sayımı', TITLE))
        paragraph('Mert Can Gürler — 254327025\nYZM507 / Yüksek lisans ara sınav projesi — 18 Kasım 2026 (deney) / 20–22 Kasım 2026 (kod düzeni)')
        if not completed:
            paragraph('ARA RAPOR — GitHub kilit commit’i bekleniyor. Geliştirme ve doğrulama gerçek deney sonuçlarıdır. Test referansları henüz okunmadı; bu dosya tamamlanmış bağımsız test raporu değildir.', HEADING)
        heading('1. Giriş ve problem tanımı')
        paragraph('Amaç, klasik görüntü işleme adımlarıyla floresan mikroskopi görüntülerindeki hücreleri bölütlemek ve kare bazında saymaktır. Parlaklık farkları, koyu hücre içleri, silik hücreler ve yakın hücreler basit eşiklemeyi zorlaştırır. Derin öğrenme veya önceden eğitilmiş modeller kullanılmadı. Başarı sayım hatasıyla ölçüldü; piksel düzeyinde segmentasyon doğruluğu iddia edilmedi.')
        heading('2. Veri seti ve deneysel tasarım')
        paragraph('Cell Tracking Challenge Fluo-N2DH-GOWT1 eğitim arşivi kullanıldı [1,2]. İki sekansın her biri 92 kare içerir. İncelenen 15 geliştirme/doğrulama karesi 1024×1024, uint8 gri görüntüdür; min=0, görüntü maksimumları ' + str(min((int(r['maximum']) for r in stats))) + '–' + str(max((int(r['maximum']) for r in stats))) + '. Kod uint16 tamsayı girdisini de float32 üzerinden kayıpsız ölçekleme yoluyla işler. Resmî challenge test arşivi kullanılmadı.')
        paragraph('Tablo 1. Seed=29051 ile sabitlenen bütün görüntüler.', CAPTION)
        groups = []
        for group, label in [('development', 'Geliştirme / 01'), ('validation', 'Doğrulama / 01')]:
            groups.append([label, ', '.join((r['filename'] for r in frames if r['group'] == group))])
        for block in ('1', '2', '3'):
            groups.append(['Test / 02 / blok ' + block, ', '.join((r['filename'] for r in frames if r['group'] == 'test' and r['block'] == block))])
        story.append(self.table(['Grup', 'Dosyalar'], groups, [110, WIDTH - 110]))
        paragraph('Tablo 1’deki seçim algoritmadan önce yapıldı. Önce 5 doğrulama seçildi, sonra her doğrulama karesinden en az 6 indeks uzaktaki havuzdan 10 geliştirme karesi alındı. Böylece arada en az 5 seçilmemiş kare vardır. Test bloklarında da sonraki başlangıç−önceki bitiş ≥6 koşulu sağlandı. Seçim başarısız olursa aynı RNG akışından devam edilir; başarıya göre kare değiştirilmez.', SMALL)
        newpage()
        heading('2.1. Referanslar, ayrım ve ölçüm')
        paragraph('Geliştirme/doğrulama gerçek sayısı, 01_GT/TRA etiketlerindeki sıfır dışı benzersiz hücre kimliklerinin sayısıdır. Örneğin etiketler 2 ve 9 ise sayı 2’dir; maksimum etiket olan 9 değildir. Seçili 15 karenin TRA dosyaları bulundu. Referans sayıları ' + str(min((int(r['reference']) for r in refs))) + '–' + str(max((int(r['reference']) for r in refs))) + ' arasındadır. Bu işaretler tam hücre sınırı gerçeği olarak kullanılmadı. Her geliştirme karesi, TRA işaretleri ve iki yöntemin çıktısıyla görsel incelendi; kesin anotasyon tamlığı bağımsız uzmanla doğrulanmadı.')
        paragraph('02_GT/TRA içerikleri test tahmin aşamasında ZIP arşivinde kapalı tutuldu. Yalnız test görüntülerinden 15 otomatik tahmin üretildi. ' + ('GitHub kilit commit’i doğrulandıktan sonra test referansları ilk kez açıldı; sayısal değerlendirme kilitli tahminlerden hesaplandı.' if completed else 'Nihai kod, parametre ve tahminlerin GitHub’a ayrı commit ile yüklenmesi henüz tamamlanmadığından test gerçekleri ve performansı açıklanamaz.') + ' evaluate_test.py, uzak GitHub dalını ve kilit dosyalarının SHA-256 özetlerini doğrulamadan referans içeriğini okumaz.')
        heading('3. Yöntem ve pipeline tasarımı')
        story.extend(self.figure('figure1_pipeline.png', 'Şekil 1. Doğrulamada seçilen E10 akışı. Morfoloji ve watershed karşılaştırıldı; nihai zincire alınmadı.', max_height=235, figures_dir=figures_dir))
        paragraph('Şekil 1’deki E10, p1–p99,5 yüzdelikleri arasında contrast stretching uygular; aralık dışını [0,1]’e kırpar. Keskinleştirme çekirdeği [0 −1 0; −1 5 −1; 0 −1 0] ve yansıtmalı sınır kullanır. Çekirdek simetrik olduğu için konvolüsyon ve korelasyon sonucu aynıdır. Hesap float32’de yapılır; çıktı [0,1]’e kırpılır. Otsu 4096 histogram kutusuyla uygulanır; 8-komşulukta etiketlenen bölgelerden alanı 80 pikselden küçükler silinir.')
        paragraph('Baseline E01, özgün yoğunluk → Otsu → bağlı bileşen → alan≥80 → sayım zinciridir. Alan için 1, 80 ve 200 piksel yalnız geliştirmede karşılaştırıldı: MAE sırasıyla ' + exp['E02']['mae'] + ', ' + exp['E01']['mae'] + ' ve ' + exp['E03']['mae'] + '. 80 piksel baseline sabiti korundu. Tüm pipeline’lar bütün 10 geliştirme karesinde ölçüldü.')
        paragraph('Süre: bir ısınma ve üç tekrarın kare başına medyanı; kareler üzerinde ortalama, birim ms. Normalizasyondan hücre sayısına kadar işlem dahildir; disk okuma ve çizim hariçtir. OpenCV bir iş parçacığına ayarlandı. MAE birincil, RMSE ikincil seçim ölçütüdür; eşitlikte süre ve karmaşıklık dikkate alınır.', SMALL)
        newpage()
        heading('4. Yoğunluk dönüşümleri ve filtreler')
        story.extend(self.figure('figure2_intensity_histograms.png', 'Şekil 2. Aynı geliştirme karesi t014: özgün, p1–p99,5 stretching, global eşitleme (4096 kutu), CLAHE (64×64, clip=0,01). Histogramlar log frekans eksenindedir.', max_height=240, figures_dir=figures_dir))
        paragraph('Şekil 2’de görüntülenen histogramlar ön planın dağılımını nasıl değiştirdiğini gösterir. E01 özgün yoğunlukta MAE=' + exp['E01']['mae'] + ' iken yalnız stretching E04 ile ' + exp['E04']['mae'] + ' oldu. Global eşitleme E05, MAE=' + exp['E05']['mae'] + ' ile gürültü kaynaklı çok sayıda bölge oluşturdu. CLAHE E06 MAE=' + exp['E06']['mae'] + ' verdi. Görsel kontrastın artması hücre sayımını kendiliğinden iyileştirmedi. Histogram matching kullanılmadı; zorunlu değildi.')
        paragraph('Filtresiz stretching E04 MAE=' + exp['E04']['mae'] + '. Gaussian 3×3, σ=1 E07: ' + exp['E07']['mae'] + '; aynı σ ile 5×5 E08: ' + exp['E08']['mae'] + '. Yalnız pencere boyutu değiştirilerek geniş desteğin etkisi incelendi. Median 3×3 E09: ' + exp['E09']['mae'] + '. Keskinleştirme E10: ' + exp['E10']['mae'] + '. Bu veri seçkisinde keskinleştirme sayım hatasını azalttı; Gaussian ve median tek başına iyileşme sağlamadı.')
        paragraph('Keskinleştirme, zayıf sınırları ve küçük iç doku parçalarını birlikte belirginleştirir. Bu yüzden E10’un daha düşük sayım hatası, her bir biyolojik hücrenin doğru bölütlendiği anlamına gelmez. Görsel incelemede silik hücre kayıpları ve tek parlak hücrenin birden fazla parçaya ayrılması birlikte görülür; bu sınırlama nihai seçimden sonra saklanmadı.')
        heading('4.1. Parametrelerin gerekçesi')
        paragraph('p1–p99,5, az sayıdaki parlak uç değerin stretching aralığını belirlemesini sınırlayan açık bir başlangıç ayarıdır. Gaussian 3/5 ve eliptik morfoloji 3/5 boyutları derslerdeki yerel komşuluk yaklaşımını sınar. Adaptif eşik 101×101, offset=−0,02 yerel ortalamanın üzerinde parlaklık ister. Watershed marker uzaklığı 8/12/16/20 ile duyarlılık gösterir. Bunlar evrensel optimum parametreler değildir; yalnız kaydedilmiş geliştirme karşılaştırmalarıdır.')
        newpage()
        heading('4.2. Kontrollü deneylerin tam karşılaştırması')
        paragraph('Tablo 2. 28 gerçek konfigürasyonun 10 geliştirme karesindeki Count MAE değerleri. Δ, parent deneye göredir. S: p1–p99,5 stretching; HE: 4096-kutu eşitleme; C: CLAHE 64/0,01. op: opening, cl: closing, er: erosion, di: dilation.', CAPTION)
        rows = []
        for r in experiments:
            c = json.loads(r['parameters'])
            intensity = {'original': 'Özgün', 'stretch': 'S', 'equalize': 'HE', 'clahe': 'C'}[c['intensity']]
            filt = {'none': 'yok', 'gaussian': 'G', 'median': 'M', 'sharpen': 'Keskin'}[c['filter']]
            if filt != 'yok':
                filt += str(c['filter_size'])
            short = {'erosion': 'er', 'dilation': 'di', 'opening': 'op', 'closing': 'cl'}
            morph = '→'.join((short[x] for x in c['morphology'])) or 'yok'
            if morph != 'yok':
                morph += str(c['morph_size'])
            if c['fill_holes']:
                morph += '; delik'
            params = 'A≥' + str(c['min_area'])
            if c['watershed']:
                params += '; WS d=' + str(c['peak_distance'])
            if c['segmentation'] == 'fixed':
                params += '; T=.25'
            if c['segmentation'] == 'adaptive':
                params += '; B101, o=−.02'
            rows.append([r['experiment'], intensity, filt, c['segmentation'], morph, params, f"{float(r['mae']):.1f}", f"{float(r['mae_delta_vs_parent']):+.1f}"])
        story.append(self.table(['ID', 'Yoğunluk', 'Filtre', 'Segment.', 'Morfoloji', 'Parametre', 'MAE', 'Δ'], rows, [28, 58, 55, 48, 69, WIDTH - 338, 40, 40]))
        paragraph('Tablo 2’nin işlem sırası yoğunluk→filtre→segmentasyon→morfoloji→alan süzme→varsa watershed→alan süzme→sayım. Gaussian σ=1, eliptik SE, bir iterasyon ve 8-komşuluk kullanıldı. Tam çekirdek, parametre, parent ve işlem değişikliği CSV/JSON içinde kayıtlıdır. E22–E24 yalnız marker uzaklığını; E17 SE boyutunu; E19 işlem sırasını değiştirir.', SMALL)
        newpage()
        heading('4.3. Segmentasyon, morfoloji ve temas eden hücreler')
        story.extend(self.figure('figure3_segmentation_morphology.png', 'Şekil 3. t014 üzerinde segmentasyon/morfoloji. Başlıklarda eşik, filtre, SE boyutu, watershed ve marker uzaklığı; n tahmin edilen nesne sayısıdır. Kırmızı sınırlar ve sarı numaralar yalnız tespitleri gösterir.', max_height=375, figures_dir=figures_dir))
        paragraph('Şekil 3 ve Tablo 2 birlikte değerlendirildiğinde, Gaussian+stretch tabanında Otsu E07 MAE=' + exp['E07']['mae'] + ', sabit eşik 0,25 E11 MAE=' + exp['E11']['mae'] + ', yerel eşik E12 MAE=' + exp['E12']['mae'] + ' verdi. Sabit eşik bu seçkide Otsu’dan biraz daha iyi, yerel eşik daha kötüydü. Yerel eşik hem zayıf hücreleri hem de düzensiz arka planı etkileyebilir.')
        paragraph('Erosion E13 MAE=' + exp['E13']['mae'] + ', dilation E14 ' + exp['E14']['mae'] + ', opening E15 ' + exp['E15']['mae'] + ', closing E16 ' + exp['E16']['mae'] + '. Opening 5×5 E17, 3×3’ten daha fazla ayrıntı sildi. Opening→closing E18 ve closing→opening E19 aynı sonucu vermedi. Delik doldurma E20 sayım MAE’sini değiştirmedi; maske içini değiştirmek yeni nesne sayısı üretmeyebilir.')
        paragraph('Distance transform + watershed E21 MAE=' + exp['E21']['mae'] + ' ile E20’ye göre ' + f"{float(exp['E20']['mae']) - float(exp['E21']['mae']):.1f}" + ' hücre iyileşti. Marker uzaklığı küçülünce fazla parçalama, büyüyünce komşu hücreleri tek sayma riski artar. CLAHE+watershed E26 geliştirmede güçlüydü; fakat doğrulamada E10’u geçemedi. Temas eden hücre ayırma denenmiş olması, watershed’in her görüntüde doğru ayrım yaptığı anlamına gelmez.', SMALL)
        newpage()
        heading('5. Doğrulama ve nihai yöntem seçimi')
        paragraph('Adaylar geliştirmede üç aile içinden seçildi: global eşik/CC E10, adaptif eşik E12, watershed E26. Her ailede geliştirme MAE, RMSE ve ID sıralaması uygulandı. Aynı beş doğrulama karesi üç adayda da kullanıldı; doğrulama sonuçları görüldükten sonra yeni aday veya parametre eklenmedi.')
        paragraph('Tablo 3. Beş doğrulama karesinde gerçek sonuçlar.', CAPTION)
        story.append(self.table(['Aday', 'MAE', 'RMSE', 'Ort. süre (ms)', 'Seçim'], [[r['pipeline'], f"{float(r['mae']):.2f}", f"{float(r['rmse']):.3f}", f"{float(r['mean_time_ms']):.2f}", 'Nihai' if r['selected'] == 'True' else '—'] for r in val], [70, 70, 80, 130, WIDTH - 350]))
        paragraph('Tablo 3’te E10 MAE=2,2 ile E26’nın 2,8 ve E12’nin 6,4 değerlerinden düşüktür. RMSE=2,793 ve ortalama süre=43,55 ms’dir. MAE eşitliği oluşmadığından süre veya karmaşıklıkla karar değiştirilmedi. E10’un doğrulama bias’ı −1,8; tam doğru sayım oranı %20’dir. Bu değerler bağımsız test başarımı değildir.')
        story.extend(self.figure('figure4_stages.png', 'Şekil 4. t014 üzerinde E10’un aşamaları. Nihai yöntem morfoloji kullanmadığından bu aşama eşik maskesini korur. Sayım=20, geliştirme referansı=23.', max_height=305, figures_dir=figures_dir))
        paragraph('Şekil 4, sayının hangi ara görüntüden elde edildiğini gösterir. Nihai parametreler final_pipeline.json, test tahminleri test_predictions_locked.csv, dosya özetleri lock_manifest.json içinde sabittir. Test sonucuna göre elle hücre ekleme/silme veya parametre düzeltmesi yapılmaz.', SMALL)
        newpage()
        heading('6. Bağımsız test sonuçları ve kilit durumu')
        if completed:
            test = self._data.read_csv(artifacts_dir / 'test_results.csv')
            summaries = self._data.read_csv(artifacts_dir / 'test_metrics.csv')
            paragraph('Test referansları, GitHub kilit kaydı doğrulandıktan sonra ilk kez açıldı. Tahminler önceden kilitlenen CSV’den alındı; sonuçlara göre değiştirilmedi.')
            testrows = [[r['frame'], r['block'], r['reference'], r['baseline_prediction'], r['final_prediction'], r['baseline_absolute_error'], r['final_absolute_error']] for r in test]
        else:
            predictions = self._data.read_csv(artifacts_dir / 'test_predictions_locked.csv')
            paragraph('Bu bölüm tamamlanmayı bekliyor. 15 tahmin gerçek olarak üretildi; referans içerikleri okunmadı. GitHub repo adresi/erişimi ve ayrı kilit commit’i olmadan test metrikleri hesaplanamaz. Tablo 4 yalnız önceden kilitlenen tahminleri gösterir; “kapalı” bir gerçek sayı veya hata değeri değildir.')
            testrows = [[r['frame'], r['block'], 'kapalı', r['baseline_prediction'], r['final_prediction'], '—', '—'] for r in predictions]
        paragraph('Tablo 4. Test kareleri, iki yöntemin tahminleri ve değerlendirme durumu.', CAPTION)
        story.append(self.table(['Kare', 'Blok', 'Gerçek', 'Baseline', 'Nihai', '|B−G|', '|N−G|'], testrows, [48, 40, 75, 85, 80, 85, WIDTH - 413]))
        paragraph('Tablo 5. Baseline ve nihai yöntemin özet test metrikleri.', CAPTION)
        if completed:
            metricrows = [[r['method'], f"{float(r['mae']):.3f}", f"{float(r['rmse']):.3f}", f"{float(r['bias']):.3f}", f"{100 * float(r['exact_accuracy']):.1f}%", f"{float(r['mean_time_ms']):.2f}"] for r in summaries]
        else:
            metricrows = [[m, 'bekliyor', 'bekliyor', 'bekliyor', 'bekliyor', f"{mean((float(r[m + '_time_ms']) for r in predictions)):.2f}"] for m in ('baseline', 'final')]
        story.append(self.table(['Yöntem', 'MAE', 'RMSE', 'Bias', 'Exact', 'Süre ms'], metricrows, [75, 80, 80, 80, 90, WIDTH - 405]))
        if completed:
            bm = next((r for r in summaries if r['method'] == 'baseline'))
            fm = next((r for r in summaries if r['method'] == 'final'))
            difference = float(fm['mae']) - float(bm['mae'])
            paragraph(f"Tablo 5’te baseline MAE={float(bm['mae']):.3f}, nihai MAE={float(fm['mae']):.3f}; fark nihai−baseline={difference:+.3f}. Negatif fark hata azalması, pozitif fark hata artışıdır. Sonuç hangi yönde olursa olsun kilitli yöntem korunur. Zamanlar disk okuma ve çizim hariçtir.", SMALL)
        else:
            paragraph('Tablo 5’te süre tahmin aşamasında ölçülebildiği için mevcuttur. Diğer test metrikleri referans açılana kadar boş bırakılmıştır. Nihai yöntemin baseline’dan testte daha iyi olduğu henüz söylenemez. Zamanlar aynı ölçüm prosedürüyle, disk okuma ve çizim hariç hesaplandı.', SMALL)
        newpage()
        heading('6.1. Üç ayrı blokta zamansal analiz')
        story.extend(self.figure('figure5_temporal.png' if completed else 'temporal_predictions_only.png', 'Şekil 5. Üç ayrı beşli test bloğu. ' + ('Gerçek ve iki tahmin birlikte gösterilir.' if completed else 'Bu ara sürümde yalnız kilitli tahminler gösterilir; gerçek eğri GitHub aşamasından sonra eklenecektir.'), max_height=165, figures_dir=figures_dir))
        if completed:
            for block in (1, 2, 3):
                blockrows = [r for r in test if int(r['block']) == block]
                largest = max((abs(int(blockrows[i + 1]['final_prediction']) - int(blockrows[i]['final_prediction'])) for i in range(4)))
                actual_change = max((abs(int(blockrows[i + 1]['reference']) - int(blockrows[i]['reference'])) for i in range(4)))
                paragraph(f'Blok {block}: nihai tahminde en büyük ardışık değişim {largest}, referansta {actual_change} hücre. Tahmin sıçraması gerçek değişimi aşıyorsa, eşik/maskenin kararsızlığı olası açıklamadır; bu bir biyolojik bölünme kanıtı değildir.', SMALL)
            story.extend(self.figure('figure6_test_examples.png', 'Şekil 6. Testte en düşük, en yüksek ve ortanca sayım hatalı örnekler. Bunlar sayım hatasına göre seçildi; bağımsız segmentasyon kalitesi sıralaması değildir.', max_height=170, figures_dir=figures_dir))
        else:
            paragraph('Şekil 6 henüz üretilmedi: başarılı/hatalı bağımsız test örneklerini belirlemek için test referansı gerekir. Geliştirme örneği t015’te tahmin=23 ve gerçek=23 olmasına rağmen silik hücre kayıpları ile fazla parçalar birlikte görülebilir. Sayısal eşitlik biyolojik nesne eşleşmesini kanıtlamaz. Bütün geliştirme karşılaştırmaları özel teslimdeki development_review_1/2.png dosyalarındadır.', SMALL)
        heading('7. Tartışma ve sonuç')
        paragraph('Gerçek 28 kontrollü deney; yoğunluk, filtre, eşik ve morfoloji kararlarının etkisini ayrı ayrı gösterdi. Stretching, özgün baseline’a göre daha düşük hata verdi; global histogram eşitleme arka plan parçalarını artırdı. Keskinleştirme global eşik ailesinde en iyi geliştirme sonucunu verdi. Watershed bazı birleşik bölgelerde sayımı iyileştirdi; fakat doğrulamada daha basit E10 seçildi. Bu karar, kullanılan yöntem sayısını artırmanın tek başına başarı getirmediğini gösterir.')
        paragraph('En önemli sınırlama hata iptalidir: kaybolan silik hücreler ile fazla sayılan parçalar birbirini dengeleyebilir. t015’te doğru toplam sayı, doğru hücre tespitlerinin kanıtı değildir. TRA merkezinin arka plana düşmesi de tek başına kaçırılmış hücreyi kanıtlamaz; hücre içi koyu delikler bu tanısal testi etkiler. Gürültü, yoğunluk heterojenliği ve parlak hücre iç dokusu temel hata kaynaklarıdır.')
        paragraph('Örneklem 10 geliştirme ve 5 doğrulama karesiyle küçüktür; aynı sekanstaki kareler korelasyon taşır. Beş karelik aralık tam istatistiksel bağımsızlık sağlamaz. ' + ('02 sekansında ölçülen performans yalnız bu 15 seçili kareye aittir; başka mikroskopi verilerine genellenemez.' if completed else '02 sekansına genelleme, bağımsız test açılana kadar belirsizdir.') + ' Geometrik dönüşümler, histogram matching, K-means ve bireysel takip isteğe bağlı olduğu için kullanılmadı. Yapay zekâ desteği README’de açıklandı; yapılmamış kişisel katkı iddia edilmedi.', SMALL)
        newpage()
        heading('8. Kaynakça — sayfa sınırı dışında')
        for text in ['[1] Cell Tracking Challenge. 2D+Time Datasets; Fluo-N2DH-GOWT1 eğitim arşivi. https://celltrackingchallenge.net/2d-datasets/ ; https://data.celltrackingchallenge.net/training-datasets/Fluo-N2DH-GOWT1.zip (erişim: 18.11.2026).', '[2] Maška ve ark. (2014). A benchmark for comparison of cell tracking algorithms. Bioinformatics 30(11), 1609–1617. doi:10.1093/bioinformatics/btu080. Veri seti bağlamı; bu çalışmada challenge SEG/TRA başarı skoru kullanılmadı.', '[3] YZM507 ders kaynakları. Lect02: Intensity Transformation and Contrast Stretching; Lect03: Geometric Transformations; Lect04: Spatial Filtering Smoothing and Sharpening; 7. hafta morfoloji ders notları. Kullanıcının sağladığı yerel ders arşivi.', '[4] scikit-image belgeleri. Watershed segmentation. https://scikit-image.org/docs/stable/auto_examples/segmentation/plot_watershed.html ; feature.peak_local_max ve segmentation.watershed API belgeleri (erişim: 18.11.2026).', '[5] OpenCV belgeleri. Image filtering ve morphological transformations. https://docs.opencv.org/4.x/d4/d86/group__imgproc__filter.html (erişim: 18.11.2026).', '[6] Otsu, N. (1979). A Threshold Selection Method from Gray-Level Histograms. IEEE Transactions on Systems, Man, and Cybernetics, 9(1), 62–66. doi:10.1109/TSMC.1979.4310076.']:
            paragraph(text)
        heading('Ek A. Çalıştırma ve teslim durumu')
        paragraph('Kaynak kod ve CSV dosyaları aynı özel teslim paketindedir. Notebook’un GitHub sürümü görüntü çıktısı içermez; çalıştırılmış özel kopya ayrı tutulur. Veri seti GitHub’a yeniden dağıtılmaz. Orijinal görüntüler, referans maskeleri ve bunları içeren PDF/görseller yalnız özel ders teslimi içindir. Özel GitHub deposunda öğretim elemanına ayrıca erişim verilmelidir.')
        paragraph('Kod 20–22.11.2026 tarihlerinde sade modüllere ayrıldı. Özgün sayısal tablolar ve süreler değiştirilmedi; refaktör karşılaştırmaları artifacts/refactor altında kayıtlıdır. Deneyler Python 3.11 konsolunda çalıştırıldı. Notebook hücreleri aynı sırayla Python içinde ayrıca yürütüldü. Yerel soket bağlantısı kısıtı nedeniyle Jupyter çekirdeği başlatılamadı; gerçek Jupyter/Colab arayüzü bu oturumda doğrulanmış gibi sunulmaz.')
        if not completed:
            paragraph('Eksik zorunlu aşamalar: GitHub kilit commit’i, bağımsız test referanslarının açılması, test_results.csv/test_metrics.csv, Şekil 6’nın test örnekleri, Şekil 5’e gerçek eğri, tamamlanmış nihai PDF ve ayrı test değerlendirme commit’i. Ara raporda bu eksikler sonuç gibi sunulmamıştır.')
        self.create_development_error_figure(project_root)
        newpage()
        heading('Ek B. Geliştirme karelerinde üç hata örneği')
        story.extend(self.figure('appendix_development_errors.png', 'Şekil B1. Ham görüntü, TRA kimlikleri ve tahmin etiketleri. Başlıklardaki sayılar tam kare için tahmin / referanstır.', figures_dir=figures_dir, max_height=405))
        paragraph('Birleşme. t014’te E05’in 40 numaralı bileşeni, 3 ve 4 numaralı TRA kimlikleri dahil birden fazla referans bölgesine taşıyor. Karede 203/23 sayılması, bazı hücreler birleşirken başka bölgelerin fazla sayılabildiğini gösteriyor.', SMALL)
        paragraph('Parçalanma. t015’te E10’un 518 ve 540 numaralı iki bileşeni, 2 numaralı TRA bölgesiyle sırasıyla 92 ve 843 piksel örtüşüyor. Buna rağmen tam kare toplamı 23/23.', SMALL)
        paragraph('Arka plan bileşenleri. t014’te alan süzmesi olmadan E02 1003/23 sayıyor. Kırpılan bölgede TRA işareti bulunmazken çok sayıda küçük tahmin bileşeni görülüyor. TRA burada tanısal ipucu olarak kullanıldı. Maskeler tam piksel düzeyi doğruluk ölçümü olarak değerlendirilmedi.', SMALL)
        doc = SimpleDocTemplate(str(output / filename), pagesize=A4, rightMargin=44, leftMargin=44, topMargin=42, bottomMargin=51, title='Klasik Yöntemlerle Hücre Sayımı', author='Mert Can Gürler')
        doc.build(story, onFirstPage=self.footer, onLaterPages=self.footer)
        print(output / filename)
        return output / filename


if __name__ == "__main__":
    ReportGenerator().build_report(Path(__file__).resolve().parents[1])
