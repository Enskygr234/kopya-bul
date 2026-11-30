"""İçeriği birebir aynı olan dosyaları bulur. Hiçbir dosyayı silmez ya da değiştirmez.

Önce boyuta, sonra dosyanın ilk 64 KB'ına, en son tamamına bakar; böylece
dosyaların çoğunu baştan sona okumak gerekmez.
"""
import argparse
import hashlib
import json
import os
import re
import stat
import sys
from collections import defaultdict
from pathlib import Path

PARCA = 64 * 1024
BIRIMLER = {"": 1, "B": 1, "KB": 1024, "MB": 1024 ** 2, "GB": 1024 ** 3}


def boyut_coz(metin):
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*(B|KB|MB|GB)?", metin.strip(), re.I | re.A)
    if not m:
        raise argparse.ArgumentTypeError(f"geçersiz boyut: {metin} (örnek: 500KB, 10MB)")
    return int(float(m.group(1).replace(",", ".")) * BIRIMLER[(m.group(2) or "").upper()])


def boyut_yaz(b):
    for birim in ("B", "KB", "MB", "GB"):
        if b < 1024 or birim == "GB":
            return f"{b:.0f} {birim}" if birim == "B" else f"{b:.1f} {birim}".replace(".", ",")
        b /= 1024


def ozet(yol, sinir=None):
    h = hashlib.sha256()
    with open(yol, "rb") as f:
        if sinir:
            h.update(f.read(sinir))
        else:
            while parca := f.read(1024 * 1024):
                h.update(parca)
    return h.digest()


def uyar(hata):
    print(f"Okunamadı: {hata}", file=sys.stderr)


def dosyalari_gez(klasorler, en_az):
    """(yol, boyut) verir. Kısayol bağlarını ve aynı dosyanın sabit bağlarını atlar."""
    gorulen = set()
    for klasor in klasorler:
        for kok, _, adlar in os.walk(klasor, onerror=uyar):
            for ad in adlar:
                yol = Path(kok) / ad
                try:
                    b = os.stat(yol, follow_symlinks=False)
                except OSError as hata:
                    uyar(hata)
                    continue
                if not stat.S_ISREG(b.st_mode) or b.st_size < max(1, en_az):
                    continue
                kimlik = (b.st_dev, b.st_ino) if b.st_ino else os.path.realpath(yol)
                if kimlik not in gorulen:
                    gorulen.add(kimlik)
                    yield yol, b.st_size


def grupla(yollar, anahtar):
    gruplar = defaultdict(list)
    for yol in yollar:
        try:
            gruplar[anahtar(yol)].append(yol)
        except OSError as hata:
            uyar(hata)
    return [g for g in gruplar.values() if len(g) > 1]


def kopya_bul(klasorler, en_az=1):
    """[(boyut, [yollar])] döndürür; en çok yer kaplayan kopyalar başta."""
    boyutlar = defaultdict(list)
    for yol, boyut in dosyalari_gez(klasorler, en_az):
        boyutlar[boyut].append(yol)
    sonuc = []
    for boyut, yollar in boyutlar.items():
        if len(yollar) < 2:
            continue
        for aday in grupla(yollar, lambda y: ozet(y, PARCA)):
            gruplar = [aday] if boyut <= PARCA else grupla(aday, ozet)
            sonuc += [(boyut, sorted(g, key=str)) for g in gruplar]
    sonuc.sort(key=lambda x: (-x[0] * (len(x[1]) - 1), str(x[1][0])))
    return sonuc


def main(argv=None):
    for akis in (sys.stdout, sys.stderr):
        if hasattr(akis, "reconfigure"):
            akis.reconfigure(encoding="utf-8", errors="replace")
    a = argparse.ArgumentParser(description="Birebir aynı dosyaları bulur. Hiçbir şeyi silmez.")
    a.add_argument("klasor", nargs="+", type=Path, help="aranacak klasör(ler)")
    a.add_argument("--en-az", type=boyut_coz, default=1, metavar="BOYUT",
                   help="bundan küçük dosyaları atla (örnek: 1MB)")
    a.add_argument("--json", action="store_true", help="sonucu JSON olarak yaz")
    s = a.parse_args(argv)
    for k in s.klasor:
        if not k.is_dir():
            a.error(f"klasör bulunamadı: {k}")

    gruplar = kopya_bul(s.klasor, s.en_az)
    fazla = sum(b * (len(y) - 1) for b, y in gruplar)
    if s.json:
        print(json.dumps({"fazla_bayt": fazla,
                          "gruplar": [{"boyut": b, "dosyalar": [str(x) for x in y]} for b, y in gruplar]},
                         ensure_ascii=False, indent=2))
        return 0
    if not gruplar:
        print("Kopya dosya bulunamadı.")
        return 0
    for i, (boyut, yollar) in enumerate(gruplar, 1):
        print(f"{i}. {len(yollar)} aynı dosya, her biri {boyut_yaz(boyut)}")
        for yol in yollar:
            print(f"   {yol}")
        print()
    print(f"{len(gruplar)} grup bulundu. Kopyalar {boyut_yaz(fazla)} fazladan yer kaplıyor.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
