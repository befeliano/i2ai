# Modül nasıl çalışır — M79 için sunum notu (Türkçe)

Bu not, sunumda "kodu siz anlıyor musunuz?" sorusuna hazırlık içindir. Satır numaraları
`supplementary/module/solver.py` (commit 98a09a9 sonrası) içindir.

## 1. Boru hattı (pipeline) tek cümlede
Sayfa linki → `parser.parse(url)` (canlı HTML → JSON sözlük) → `solver.solve(timetable, profile, objective)`
(seçim + açıklama) → `cli.py` (ekrana tablo / JSON dosyası). Efe'nin doğrulayıcısı çıktıyı sayfayı
**kendi okuyucusuyla** yeniden okuyarak bağımsız denetler.

## 2. Ayrıştırıcı (parser.py) neyi okur?
- Sayfadaki her ders kutusu bir `div.course-card`; bilgiler `data-*` niteliklerinde (kod-şube, gün,
  başlangıç saati, süre, derslik, hoca, sınıf, seçmeli grubu).
- ECTS, kredi, yarıyıl, zorunlu/seçmeli, T+U → kutunun gizli ipucu (tooltip) tablosundan, iki müfredat
  (2021, 2024) için ayrı ayrı.
- Tuzaklar: `-P1/-P2` aynı şubenin iki saati (birleştirilir); küçük harfli `data-*` metninde bozuk "İ"
  (görünen metin kullanılır); `*` kodu iki farklı ders (`*@1`, `*@3`); bir ders 15:30'da başlar.
- Kanıt: Efe'nin b-audit ajanı sayfayı ayrı yöntemle okudu → 78 kutuda 0 fark.

## 3. Çözücü: problemi "slot"lara çevirmek (`build_model`, satır 111–322)
Öğrencinin alabileceği her şey bir **slot** (yuva) olur; her slotun **seçenekleri** = o dersin izin
verilen şubeleri (`Option`: ders + şube + tüm saatleri).
1. **Alttan dersler** (satır 204): `retake` slotu — boş bırakılamaz (kesin kısıt).
2. **Kendi yılın zorunluları** (satır 224): müfredatta `yarıyıl == 2·sınıf` olan zorunlu dersler.
   Aynı müfredat grubundaki dersler (ör. Atatürk II ve özel şubesi) **tek slot** = "biri alınır".
   Alttan alınan dersin grubundakiler eklenmez (iki kez alınmasın).
3. **Seçmeliler** (satır 271): öğrencinin istediği her grup için, gruptaki her ders ayrı slot; grup
   başına en fazla N tane (`caps`).
4. **İstenen/ekstra dersler** (satır 301): isteğe bağlı slot; lisansüstü olanlar düşük öncelikli.
- Şube elenmesi (`options_for`, satır 172): istenmeyen hoca (rotasyon dahil, TBD hiç eşleşmez),
  müsait olunmayan saat, saati olmayan şube. Elenen her şubenin nedeni kaydedilir → çıktıdaki
  "Not placed" açıklamaları buradan gelir.
- Yük (ECTS) hesabı (`load_of`, satır 142): kendi müfredatın ECTS'si → diğer müfredatın ECTS'si → T+U
  saati → haftalık ders saati. Sınır: 30 ECTS, gpa ≥ 3.00 ise 45.

## 4. Arama: dal-sınır (branch and bound) derinlik öncelikli arama (`search`, satır 360–441)
- Slotları sırayla gezer; her slotta ya bir şube seçer ya da (alttan ders değilse) slotu boş bırakır
  (satır 437). Bu, bir **kısıt sağlama problemi (CSP)** üzerinde geri izlemeli (backtracking) aramadır:
  değişken = slot, değer = şube ya da "boş", kısıtlar = çakışma yok, yük ≤ sınır, grup kotası.
- Kısıt kontrolleri seçerken yapılır (satır 414–417): yük sınırı aşılıyorsa ya da seçilen saatlerden
  biriyle çakışıyorsa o şube denenmez (ileri kontrol değil, anında eleme).
- **Hedef = sözlük sıralı (lexicographic) bir demet** (`_key`, satır 342): `floor` açıksa önce
  yerleşen zorunlu sayısı, sonra hedef sırası: `ects`, `prefs`, `compact` (= −gün, −boşluk). Python
  demetleri soldan sağa karşılaştırdığı için "önce ECTS, eşitse tercih, eşitse az gün" bedavaya gelir.
  Hedef sırasını değiştirmek = demetin sırasını değiştirmek → "When the objective changes" bölümü.
- **Budama** (satır 407): `bound(i)` kalan slotların her birinden "en iyi ihtimali" toplayarak bir üst
  sınır hesaplar (ECTS için en yüksek ECTS'li şube, gün için şimdiki gün sayısı, boşluk 0). Bu sınır
  **iyimserdir (admissible)**: gerçek sonuç hiçbir zaman ondan iyi olamaz. Üst sınır bile şimdiye
  kadarki en iyiden kötüyse o dal kesilir. A*'daki "asla abartmayan sezgisel" fikrinin aynısı.
- **Kesinlik kanıtı**: `prune=False` ile tam arama yapılabilir; `data/raw/sv_check.py` 13 profilde budamalı
  ve tam aramanın aynı sonucu verdiğini gösterdi. Yani bulunan seçim gerçekten en iyisidir (yerel
  arama / genetik algoritma gibi yaklaşık bir yöntem değil).
- **Eşitlik bozma** (satır 397–399): hedef demeti eşitse 17:00 sonrası dersi az olan, o da eşitse kod-şube
  sırası küçük olan → aynı girdi her zaman aynı çıktıyı verir.

## 5. Neden "floor" (önce zorunlular)?
Sıra harfiyen uygulanırsa "önce az gün" hedefi "hiç ders alma" (0 gün) cevabını en iyi bulur. Floor,
önce yerleşen zorunlu/alttan/seçmeli sayısını en büyütür, sonra hedef sırasını uygular. `--no-floor` ile
harfiyen sıra da denenebilir (sunumda iyi bir örnek: 3 ders, 2 gün).

## 6. Çıktının açıklanması (`_why_not`, satır 445)
Yerleşmeyen her slot için her şubesine bakar: seçilen hangi saatle çakışıyor, yük sınırını mı aşıyor,
yoksa sığıyor ama hedefi mi düşürüyor. Öğrenci "neden bu ders yok?" sorusunun cevabını görür.

## 7. Büyüklük
78 kutu, öğrenci başına ~8–12 slot, slot başına 1–3 şube: kaba kuvvet bile birkaç bin yaprak; budama ile
saniyenin altında. Bu yüzden yaklaşık yöntem yerine kesin arama seçildi.

## 8. Sunumda gelebilecek sorular ve kısa cevaplar
- *Neden ağırlıklı toplam değil?* Ağırlıkların gerekçesi yok; sözlük sıra tek cümleyle savunulur:
  "ders kaybetmek kötü bir haftadan pahalı".
- *Sonucun en iyi olduğunu nereden biliyorsunuz?* Tam arama ile karşılaştırma (sv_check) + Efe'nin
  bağımsız doğrulayıcısı geçerliliği, mutasyon testi denetimin gücünü gösterir.
- *Sayfa değişirse?* Her çalıştırmada canlı okunur; yapı değişirse ayrıştırıcı sayıları (`--summary`)
  ve doğrulayıcı farkı yakalar.
- *Hangi YZ kavramları?* CSP (değişken/değer/kısıt), geri izleme, dal-sınır budaması (admissible
  sınır), sözlük sıralı çok amaçlı optimizasyon; ajan tarafında orchestrator–workers ve generator–critic.
