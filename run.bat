@echo off
title TikTok Filgransiz Video Indirici (TikDown)
color 0B
echo ===================================================
echo     TikTok Filgransiz Video Indirici Baslatiliyor
echo ===================================================
echo.
echo Gerekli paketler kontrol ediliyor...
python -m pip install -r requirements.txt --quiet
echo.
echo Sunucu calisiyor... Tarayiciniz otomatik acilacak!
echo.
echo Arayuz Adresi: http://127.0.0.1:5000
echo Kapatmak icin bu pencereyi kapatabilir veya Ctrl+C yapabilirsiniz.
echo ===================================================
echo.
python app.py
pause
