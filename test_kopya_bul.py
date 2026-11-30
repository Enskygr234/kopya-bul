import argparse
import contextlib
import io
import json
import os
import tempfile
import unittest
from pathlib import Path

import kopya_bul as kb


class Testler(unittest.TestCase):
    def setUp(self):
        gecici = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(gecici.cleanup)
        self.k = Path(gecici.name)

    def yaz(self, ad, veri):
        yol = self.k / ad
        yol.parent.mkdir(parents=True, exist_ok=True)
        yol.write_bytes(veri)
        return yol

    def adlar(self, **k):
        return [[y.name for y in yollar] for _, yollar in kb.kopya_bul([self.k], **k)]

    def test_alt_klasordeki_kopyayi_bulur(self):
        self.yaz("a.txt", b"kar")
        self.yaz("alt/b.txt", b"kar")
        self.yaz("c.txt", b"buz")  # aynı boyut, farklı içerik
        self.assertEqual(self.adlar(), [["a.txt", "b.txt"]])

    def test_yalnizca_sonu_farkli_buyuk_dosyalar_kopya_degil(self):
        bas = b"x" * (kb.PARCA + 10)
        self.yaz("a", bas + b"1")
        self.yaz("b", bas + b"2")
        self.yaz("c", bas + b"1")
        self.assertEqual(self.adlar(), [["a", "c"]])

    def test_bos_ve_kucuk_dosyalar_atlanir(self):
        for ad in ("a", "b"):
            self.yaz(ad, b"")
            self.yaz(ad + "2", b"12345")
        self.assertEqual(self.adlar(), [["a2", "b2"]])
        self.assertEqual(self.adlar(en_az=6), [])

    def test_cok_yer_kaplayan_basta(self):
        for ad in ("k1", "k2"):
            self.yaz(ad, b"1")
        for ad in ("b1", "b2"):
            self.yaz(ad, b"2" * 500)
        self.assertEqual(self.adlar(), [["b1", "b2"], ["k1", "k2"]])

    def test_ayni_klasor_iki_kez_verilirse_kopya_sayilmaz(self):
        self.yaz("a", b"tek")
        self.assertEqual(kb.kopya_bul([self.k, self.k]), [])

    def test_sabit_bag_kopya_sayilmaz(self):
        a = self.yaz("a", b"tek")
        try:
            os.link(a, self.k / "b")
        except OSError:
            self.skipTest("sabit bağ desteklenmiyor")
        self.assertEqual(self.adlar(), [])

    def test_boyut(self):
        self.assertEqual(kb.boyut_coz("10"), 10)
        self.assertEqual(kb.boyut_coz("1,5 kb"), 1536)
        self.assertEqual(kb.boyut_coz("2MB"), 2 * 1024 ** 2)
        with self.assertRaises(argparse.ArgumentTypeError):
            kb.boyut_coz("çok")
        self.assertEqual(kb.boyut_yaz(1536), "1,5 KB")

    def test_json_ve_dosyalar_yerinde(self):
        self.yaz("a", b"kar")
        self.yaz("b", b"kar")
        cikti = io.StringIO()
        with contextlib.redirect_stdout(cikti):
            self.assertEqual(kb.main([str(self.k), "--json"]), 0)
        veri = json.loads(cikti.getvalue())
        self.assertEqual(veri["fazla_bayt"], 3)
        self.assertEqual(len(veri["gruplar"][0]["dosyalar"]), 2)
        self.assertEqual(sorted(p.name for p in self.k.iterdir()), ["a", "b"])


if __name__ == "__main__":
    unittest.main()
