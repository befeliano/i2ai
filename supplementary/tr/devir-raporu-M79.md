# Devir raporu — M79 (üye A) — 2026-12-02 16:06, ders sonu

Bu dosya **M79'un (üye A)** devir raporudur. M40 kendi devir raporunu ayrıca yazar. Amaç: dersten sonra yeni
bir oturumda işi kaldığı yerden almak. Kodda değişiklik yok; Part 2 Step 1'den beri modül dondurulmuş durumda.

## 1. Nerede kaldık
- Part 1 teslimi: zip'i M40 oluşturup UZEM `I2AI2627F_Assg5_somc-1_part1`'e yükler (16:23). Part 2 final zip'ini
  **M79** yükler (`I2AI2627F_Assg5_somc-1_part2`).
- `agent-reports/in-class/`: 11 rapor. M40: `claude-code`, `-2`, `-3`, `-4`. M79: `-5` chief-a (soru-cevaplar
  bunda), `-6` a-parser, `-7` a-solver, `-8` a-cli, `-9` web-server, `-10` web-ui, `-11` reviewer.
  **Bu raporlara dokunulmaz.**
- Son durum (16:05, commit 1c6f95a): run_all 11/11 PASS, validator selftest 32/0, sv_check 13/13 (budamalı =
  tam arama), mutasyon 7/8 + M2'yi run_all yakalıyor, make_zip ön kontrolü temiz (111 dosya).
- Web: `cd supplementary && ../.venv/bin/python -m web.server --port 8000` → http://127.0.0.1:8000/
  (API v1.2: senaryolar, link ile yükleme; UI v3 M40'ın ajanlarında).

## 2. Oturumları yeniden açma (otomatik)
- Şef oturum: proje klasöründe `claude -r` ile M79'un şef oturumu seçilir (ya da yeni oturum açılıp önce bu
  dosya, `AGENTS.md`, `supplementary/orchestration/mailbox/from-a.md` ve `from-b.md` okutulur).
- İşçiler: `bash supplementary/orchestration/resume_a_agents.sh` → tmux `a-agents` içinde a-parser, a-solver,
  a-cli (pencere 0), web-server, web-ui (pencere 1), reviewer (pencere 2) kendi bağlamlarıyla açılır.
  Bağlanmak: `tmux -L a-agents attach`.
- Kurallar aynı: işçiler git kullanmaz, soruları şefe yollar; şef M79'a sorar, commit ve push eder.
  Mailbox: `supplementary/orchestration/mailbox/from-a.md` (yalnızca ekleme, saat `date` ile).

## 3. Part 2 Step 2 — dersten sonra yapılacaklar (PDF'e göre)
1. **Baseline:** Her test öğrencisi (T1–T8) için öğrencinin isteklerini kullanmayan basit bir seçim. Örnek:
   aynı dersler için kod sırasıyla ilk çakışmasız şube kombinasyonu. İki seçim **kendi hedefimizle** puanlanır
   (lexicographic: floor, ects, prefs, compact).
   - Öneri: `supplementary/module/baseline.py` (M79/a-solver) + `run_all.py`'ye baseline skoru (M40).
2. **TESTS.md** (M40): her blokta `Selection` satırının altına `Baseline:` ve `Scores:` satırları.
3. **REPORT.md** (M40): `## Checks` altında modülün baseline'a göre kazancı ve kazanç olmadığı durum;
   `## Other topics`'ten hemen önce yeni bölüm `## After the class` (ne eklendi, neden derste olmadı, ne değişti).
   Satır sınırları: REPORT 250, TESTS 150, DECISIONS 100, satır başına 120 karakter.
4. **DECISIONS.md** (M40): dersten sonra ne kadar ek süre harcandı ve neden.
5. **Ders sonu raporları aynen kalır.** İş bitince her oturuma (ya da şefe):
   `Read @agent-interview.md and follow it. Stage: end of work.` → `agent-reports/final/`.
6. **Final yükleme (M79):** tüm proje klasörünün zip'i (`python supplementary/tools/make_zip.py --build`),
   içinde `agent-reports/in-class/` ve `agent-reports/final/`.

## 4. Açık kalanlar (geliştirme yasağı kalkınca; Part 2'de değerlendirilir)
- Bağımsız inceleme (`supplementary/handoffs/review.md`) M40'ın dosyalarında: Sources'a Nunito / sayfa renkleri /
  logo; AI use tablosuna eksik ajanlar; Input'ta "course packages" = seçmeli grup; DECISIONS satır 38 biçimi;
  eski sayılar (selftest 32, mutasyon 15 çalıştırma, senaryo varsayılan 3 / en çok 5).
- Arayüzde "yerleştirilemedi" nedenleri, notlar ve ihlaller İngilizce görünüyor (app.js).
- Güz sayfasında T2 profili 400 veriyor (tekrar dersi o dönem yok); uyarıya çevrilebilir.
- Senaryolar: k ≥ 2 senaryo, önceki senaryoların seçmeli kümesinin alt kümesi olmayan en iyi seçim (64c72ca);
  DECISIONS satırı M40'tan istendi.
- Canlı sayfa bazen bağlantıyı kesiyor (ConnectionReset); sunumdan önce run_all bir kez çalıştırılmalı.
- `supplementary/tools/private_words.txt` (git'e girmez) M79 tarafından yerelde oluşturulmalı: zip isim kontrolü.
- `/private/tmp/claude-501/fresh-i2ai` temiz kurulum klonu hâlâ duruyor; M79 isterse elle siler.

## 5. Kapanış
- Kapatılmadan önce: bu dosya ve `resume_a_agents.sh` push edildi; tüm iş origin/main'de.
- Kapanınca kaybolan: oturumların konuşma bağlamı (işçiler `claude -r` ile geri gelir), 8000 portundaki yerel
  web sunucusu, şef oturumun geçici klasöründeki yardımcı betikler.
