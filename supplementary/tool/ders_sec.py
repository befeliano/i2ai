"""Student-facing course picker: asks questions in Turkish, so nobody writes JSON by hand.

Run from supplementary/:
    python -m tool.ders_sec                       # interactive
    python -m tool.ders_sec --profile FILE.json   # no questions (contract v1.2 profile)
Options: --hedef 1|2|3 (objective preset, default 1), --url LINK, --out-dir DIR.
Exit codes: 0 valid selection, 1 validator found violations, 2 bad input, 3 page unreachable,
4 no valid selection.
All logic is in tool/core.py; this file only asks and prints.
"""
import argparse
import json
import sys

from tool import core


def _setup_io():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    if not sys.stdin.isatty():
        try:
            sys.stdin.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass


def ask(question, parse, tt=None):
    """Ask until `parse(answer)` returns no error. '?' prints the course list (code questions)."""
    while True:
        try:
            answer = input(question + " ")
        except EOFError:
            print("\nGirdi bitti, çıkılıyor.")
            raise SystemExit(2)
        if not sys.stdin.isatty():
            print(answer)            # show piped answers so a transcript is readable
        if answer.strip() == "?" and tt is not None:
            print("\n".join(core.course_list(tt)))
            continue
        value, err = parse(answer)
        if err is None:
            return value
        for line in err.splitlines():
            print("  ! " + line)


def ask_electives(tt):
    return ask("Hangi gruptan kaç ders? (örn. 1=1, 4=2; Enter = hiç):", lambda a: core.parse_electives(a, tt))


def interview(tt):
    print("Ders seçimi — sayfa: %s" % tt.get("source_url", ""))
    print("Her soruda Enter = varsayılan / boş. Ders kodu sorularında '?' = sayfadaki dersler.\n")
    year = ask("Sınıfınız (1-4, YL, Dk):", core.parse_year)
    curriculum = ask("2021 müfredatında mısınız? (e/H):", core.parse_curriculum_2021)
    gpa = ask("Genel not ortalamanız (örn. 2.85; Enter = yok):", core.parse_gpa)
    retakes = ask("Alttan alacağınız (kaldığınız) dersler, kodlar (Enter = yok):",
                  lambda a: core.parse_codes(a, tt), tt)

    def passed_parse(a):
        codes, err = core.parse_codes(a, tt, allow_off_page=True)
        if err is None:
            off = core.off_page_codes(a, tt)
            if off:
                print("  (bu dönem sayfada yok, önemsiz: %s)" % ", ".join(off))
            both = set(codes) & set(retakes)
            if both:
                return None, "Hem geçtim hem alttan olamaz: %s" % ", ".join(sorted(both))
        return codes, err
    passed = ask("Geçtiğiniz / almak istemediğiniz dersler, kodlar (Enter = yok):", passed_parse, tt)
    busy = ask("Dolu olduğunuz saatler (örn. Cum 13-18, Pzt 9-12; Enter = yok):", core.parse_busy)
    avoid = ask("Almak istemediğiniz hocalar, virgülle (isimden parça olur; Enter = yok):",
                lambda a: core.parse_instructors(a, tt))
    want = ask("Özellikle istediğiniz dersler, kodlar (Enter = yok):", lambda a: core.parse_codes(a, tt), tt)
    print("\nSeçmeli gruplar (bu dönem sayfada açılan dersleriyle):")
    print("\n".join(core.group_lines(tt)))
    electives = ask_electives(tt)
    print("\nHedef:")
    for k, (label, order) in sorted(core.OBJECTIVES.items()):
        print("  %s) %s  [%s]" % (k, label, " > ".join(order)))
    preset = ask("Seçiminiz (Enter = 1):", core.parse_objective)
    profile = core.build_profile(year, curriculum, gpa, retakes, passed, busy, avoid, want, electives)
    return core.add_extra_for_wanted(profile, tt), preset


def main(argv=None):
    _setup_io()
    ap = argparse.ArgumentParser(prog="python -m tool.ders_sec", description="Ders seçim aracı")
    ap.add_argument("--profile", help="soru sormadan bu profil JSON dosyasını kullan")
    ap.add_argument("--hedef", default=None, choices=sorted(core.OBJECTIVES), help="1 AKTS, 2 tercih, 3 sıkışık")
    ap.add_argument("--url", default=core.DEFAULT_URL)
    ap.add_argument("--out-dir", default=core.OUT_DIR)
    args = ap.parse_args(argv)

    print("Sayfa okunuyor...")
    try:
        tt = core.load_timetable(args.url)
    except Exception as exc:  # network or page layout
        print("Hata: sayfa okunamadı (%s: %s)" % (type(exc).__name__, exc), file=sys.stderr)
        return 3
    if not tt.get("courses"):
        print("Hata: sayfada ders bulunamadı.", file=sys.stderr)
        return 3

    if args.profile:
        try:
            with open(args.profile, encoding="utf-8") as fh:
                raw = json.load(fh)
        except (OSError, ValueError) as exc:
            print("Hata: profil okunamadı: %s" % exc, file=sys.stderr)
            return 2
        errs = core.check_profile(raw, tt) if isinstance(raw, dict) and "year" in raw else ["year alanı yok"]
        if errs:
            print("Hata: profil geçersiz:\n  " + "\n  ".join(errs), file=sys.stderr)
            return 2
        profile = core.add_extra_for_wanted(core.canonical_profile(raw, tt), tt)
        preset = args.hedef or "1"
    else:
        profile, preset = interview(tt)
        if args.hedef:
            preset = args.hedef

    print("\nEn iyi seçim aranıyor...")
    result = core.solve(tt, profile, preset)
    while core.no_compulsory_hint(result, profile):   # drill B3
        print("\nUyarı: " + core.NO_COMPULSORY_WARNING)
        print("Seçmeli gruplar:")
        print("\n".join(core.group_lines(tt)))
        if args.profile or not ask("Seçmeli sorusuna dönmek ister misiniz? (E/h):", core.parse_yes):
            break
        profile["electives"] = ask_electives(tt)
        print("\nEn iyi seçim aranıyor...")
        result = core.solve(tt, profile, preset)
    report = None
    if result.get("feasible"):
        try:
            report = core.verify(result, profile, args.url)
        except Exception as exc:
            print("Uyarı: doğrulayıcı çalışmadı (%s: %s)" % (type(exc).__name__, exc), file=sys.stderr)
    print()
    print(core.render(result, profile, report, preset))
    p_path, s_path = core.save(profile, result, report, args.out_dir)
    print("\nKaydedildi:\n  %s\n  %s" % (p_path, s_path))
    if not result.get("feasible"):
        return 4
    return 0 if report and report["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
