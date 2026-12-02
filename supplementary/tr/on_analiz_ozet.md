# Ön analiz özeti (Türkçe) — üye B, 2026-12-02

- Çıktı bir web sitesi değil; bilgisayarda çalışan bir modül/araç (link + öğrenci girdisi -> ders kodu ve şube).
- Sayfa genetik algoritmayla üretilmiş hazır bir ders programı: oda/saat atanmış. Biz yalnızca öğrenci için
  hangi dersin hangi şubesini alacağını seçiyoruz.
- Veri: 78 kart, 56 ders kodu. Her kartta data-* öznitelikleri (kod-şube, sınıf, gün, saat, süre, hoca) ve
  tooltip'te iki müfredat (2021/2024) için zorunlu/seçmeli, grup, yarıyıl, AKTS.
- Zorluklar: Calculus II şubesi iki oturumlu (P1+P2), `*` kodlu ders, Türkçe büyük/küçük harf (İ/i),
  özel şubeler (Türk Dili II Özel), TBD ve dönüşümlü hocalar, dakikalı başlangıç (15:30).
- Kararlar: lisansüstü dersler veride tutulur, düşük öncelikli; tek kalan alt sınıf dersi kesin yerleşir.
- Önemli bulgu: 6 durumda tek kalan ders, kendi sınıfının tüm zorunlularıyla çakışmasız sığmıyor
  (ör. 2. sınıf + Calculus II). Hangi dersin feda edileceği hedef (objective) kararı: open_questions.md Q8.
- Açık sorular ve seçenekler: supplementary/analysis/open_questions.md. Ajan planı: agent_plan.md.
