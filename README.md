# 🚀 TikDown — TikTok Filgransız MP4 & MP3 İndirme Web Sitesi

TikTok videolarını **filigransız (watermark-free)**, **HD kalitede MP4**, **MP3 ses**, **kapak resmi** ve **fotoğraf slaytları** olarak tek tıkla indirmenizi sağlayan modern web uygulaması.

---

## ✨ Özellikler

- 🎬 **Filgransız HD MP4 İndirme:** TikTok logosu ve kullanıcı adı filigranı olmadan orijinal kalitede video.
- 🎵 **MP3 Orijinal Ses:** Videodaki müziği/ses kaydını ayrı olarak indirebilme.
- 🖼️ **HD Kapak Resmi:** Videonun yüksek çözünürlüklü kapak görselini kaydetme.
- 📸 **TikTok Fotoğraf Galerisi Desteği:** Slayt paylaşımlarındaki fotoğrafları tek tek indirebilme.
- 📋 **Panodan Tek Tıkla Yapıştır:** Bağlantıyı kopyalayıp tek butonla yapıştırma ve otomatik getirme.
- 👁️ **Anında Önizleme Oynatıcısı:** Videoyu indirmeden önce tarayıcıda izleyebilme ve beğeni/yorum istatistiklerini görme.
- 🛡️ **Güvenli Proxy İndirme:** Tarayıcı engellerini ve CDN kısıtlamalarını aşarak dosyayı doğrudan bilgisayara kaydeder.
- 📱 **Mobil & Masaüstü Uyumlu:** Modern neon karanlık mod tasarımı ile her cihazda kusursuz deneyim.

---

## 💻 Nasıl Çalıştırılır?

### Yöntem 1: Tek Tıkla Başlatma (En Kolay)
Klasör içindeki `run.bat` dosyasına çift tıklayın. Gerekli kütüphaneler kontrol edilecek ve varsayılan internet tarayıcınızda `http://127.0.0.1:5000` adresi otomatik olarak açılacaktır.

### Yöntem 2: Terminal / Komut Satırı ile
1. Terminalde proje dizinine gidin:
   ```bash
   cd C:\Users\eserh\.gemini\antigravity\scratch\tiktok_downloader
   ```
2. Uygulamayı başlatın:
   ```bash
   python app.py
   ```
3. Tarayıcınızda açın:
   ```
   http://127.0.0.1:5000
   ```

---

## 📁 Proje Dosya Ağacı

```
tiktok_downloader/
├── app.py                     # Flask sunucusu ve API rotaları (/api/analyze, /api/download)
├── downloader.py              # TikTok filgransız video çözümleme motorları (TikWM, SSSTik vb.)
├── requirements.txt           # Bağımlılıklar (Flask, Requests)
├── run.bat                    # Tek tıkla başlatma batch scripti
├── README.md                  # Kullanım ve kurulum kılavuzu
├── static/
│   ├── css/
│   │   └── style.css          # Modern cam/neon koyu tema tasarımı
│   ├── js/
│   │   └── app.js             # İstemci tarafı panodan yapıştırma, analiz ve indirme
│   └── favicon.svg            # TikTok temalı SVG logo
└── templates/
    └── index.html             # Ana sayfa HTML arayüzü
```
