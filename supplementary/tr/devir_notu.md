# Devir notu — pair10_teamCluster, üye B (M40), 2026-12-02 16:10

Bu not, ders sonrası yeni bir oturumda işe kaldığımız yerden devam etmek için yazıldı. Yeni oturumda önce bunu,
sonra `AGENTS.md`, `REPORT.md`, `DECISIONS.md` ve `supplementary/orchestration/mailbox/` dosyalarını okut.

## 1. Durum (16:10 itibarıyla)
- Depo: GitHub `main` dalı; her şey commit + push edildi. Adım 1 zip'i: `pair10_teamCluster.zip` (111 dosya,
  11 ajan raporu, tüm ön kontroller ok). Adım 1 yüklemesini M40 yapar (UZEM: `I2AI2627F_Assg5_somc-1_part1`).
- Modül çalışıyor: parser (canlı sayfa), solver (hedef sırası, yük sınırı, istenen seçmeliler kesin, senaryolar,
  güz/bahar otomatik), CLI, etkileşimli araç (`tool/ders_sec`), web arayüzü (krem/lacivert v3), bağımsız doğrulayıcı.
- Testler: `tests_students/run_all.py` 11/11 PASS (T1–T8), doğrulayıcı self-test 0 failed, mutasyon testi 8/8.
- Dosya sınırları: REPORT 203/250, TESTS 78/150, DECISIONS 72/100 satır (her satır ≤ 120 karakter).

## 2. Nasıl çalıştırılır
- Tek tık: kök klasörde `baslat.bat` (Windows) veya `./baslat.sh` (macOS/Linux) -> .venv kurar, bağımlılıkları
  yükler, sunucuyu açar, tarayıcıda http://127.0.0.1:8000/ açılır. Port değiştirmek: `PORT=8050`.
- Elle: `supplementary/` içinde `python -m web.server --port 8000`; CLI: `python -m module.cli --profile ...`.
- Kontroller: `python -m tests_students.run_all`, `python validator/selftest.py`, `sh supplementary/tools/check_limits.sh`,
  zip: kökte `python supplementary/tools/make_zip.py --dry-run` / `--build`.

## 3. Adım 2'de yapılacaklar (part 2 PDF)
1. Baseline: her test öğrencisi için öğrencinin isteklerini kullanmayan basit bir seçim (ör. aynı derslerin ders kodu
   sırasıyla ilk çakışmasız şube kombinasyonu). İki seçimi de kendi hedefimizle puanla.
2. `TESTS.md`: her bloğun `Selection:` satırının altına `Baseline:` ve `Scores:` satırları (150 satır sınırı!).
3. `REPORT.md` > Checks: modül baseline'a göre ne kazandırıyor, ne zaman hiçbir şey kazandırmıyor.
4. `REPORT.md`: `## Other topics`'ten hemen önce `## After the class` bölümü (ders sonrası ne eklendi, neden labda
   olmadı, ne değişti). DİKKAT: `make_zip.py` şu an tam 13 başlık bekliyor; 14. başlık için kontrol güncellenmeli.
5. `DECISIONS.md`: ders sonrası ne kadar ek süre harcandığı ve neden.
6. İş bitince her oturuma: `Read @agent-interview.md and follow it. Stage: end of work.` -> raporlar
   `agent-reports/final/` içine; `in-class/` raporlarına dokunma.
7. Son yükleme: adım 1'de yüklemeyen üye (M79), tüm klasörün zip'ini `I2AI2627F_Assg5_somc-1_part2`'ye yükler.

## 4. Yapı ve sahiplik
- M79 (üye A): `supplementary/module/` (parser, cli), `contracts/`, `examples/`, `mutation/`, `AGENTS.md`, `CLAUDE.md`.
- M40 (üye B): `REPORT.md`, `DECISIONS.md`, `TESTS.md`, `validator/`, `tool/`, `tests_students/`, `web/` (v3),
  `module/solver.py` backend değişiklikleri (ders içinde M40'a devredildi), `tools/make_zip.py`.
- İletişim: `supplementary/orchestration/mailbox/from-a.md` ve `from-b.md` (her şef sadece kendi dosyasına yazar).
- Görev tanımları `supplementary/briefs/`, sonuç raporları `supplementary/handoffs/`.

## 5. Bilinen sınırlar ve açık noktalar
- Müfredat seçenekleri 2024/2021 sabit (M40 kabul etti). Eski (2021) ders kodları eşlenmiyor.
- Logo `web/static/assets/esoguLogo.png` depoda ama zip'e girmez (zip'te görsel yasak); zip'te "ESOGU" yazısı görünür.
- `private_words.txt` (git'e girmez) sadece M40 bilgisayarında; zip'i bu bilgisayarda oluşturmak en güvenlisi.
- Web arayüzü tarayıcıda M40 tarafından denendi; telefon görünümü ve yazdırma elle denenmedi.

## 6. Ders içinde kullanılan ajan yapısı (kısaca)
- chief-b (bu oturum, Claude Opus 5.5) + Windows Terminal panelleri b-audit, b-validator, b-tests (Opus 5.5 medium)
  + oturum içi alt ajanlar (validator/tool/test düzeltmeleri, backend, UI v3: Sonnet 5.5 tasarım ve mantık,
  Opus 5.5 inceleme). Ayrıntı: `agent-reports/in-class/` ve `supplementary/orchestration/README.md`.
