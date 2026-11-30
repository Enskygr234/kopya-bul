# Kopya Bul

Adları farklı olsa bile içeriği birebir aynı olan dosyaları bulur ve ne kadar fazladan yer kapladıklarını gösterir. **Hiçbir dosyayı silmez ya da değiştirmez.** Python 3.9 ya da üstü yeterli, ek paket gerekmez.

## Kullanım

`kopya_bul.py` dosyasını indir ve bulunduğu klasörde bir terminal aç:

```bash
# Klasörü alt klasörleriyle birlikte tara
python kopya_bul.py "C:/Users/Ben/Pictures"

# Birden fazla klasörü tara, 1 MB'tan küçük dosyaları atla
python kopya_bul.py Resimler Yedek --en-az 1MB

# Sonucu JSON olarak kaydet
python kopya_bul.py Resimler --json > sonuc.json
```

Çıktı şuna benzer:

```
1. 2 aynı dosya, her biri 3,4 MB
   Resimler/tatil.jpg
   Yedek/IMG_2041.jpg

1 grup bulundu. Kopyalar 3,4 MB fazladan yer kaplıyor.
```

## Nasıl çalışıyor?

1. Dosyaları boyutlarına göre gruplar. Boyutu farklı olan dosyalar kopya olamaz.
2. Boyutu aynı olanların ilk 64 KB'ını SHA-256 ile karşılaştırır.
3. Hâlâ aynı görünen büyük dosyaların tamamını karşılaştırır.

Böylece çoğu dosyayı baştan sona okumak gerekmez. Boş dosyalar ve sembolik bağlantılar atlanır. Diskte aynı veriyi paylaşan sabit bağlantılar kopya sayılmaz. Bir dosyayı silmeden önce ona gerçekten ihtiyacın olmadığından emin ol; bazı programlar aynı dosyadan birden fazla kullanır.

## Testler

```bash
python -m unittest
```

Testler her gönderimde GitHub Actions'ta da çalışır.

## Lisans

[MIT](LICENSE)
