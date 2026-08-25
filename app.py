import os
import re
import urllib.parse
import webbrowser
import threading
import time
from flask import Flask, render_template, request, jsonify, Response, stream_with_context
import requests
from downloader import get_tiktok_video_info

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app = Flask(
    __name__, 
    static_folder=os.path.join(BASE_DIR, 'static'), 
    template_folder=os.path.join(BASE_DIR, 'templates')
)

def clean_filename(filename: str, default: str = "tiktok_video") -> str:
    """Geçersiz dosya adı karakterlerini temizler."""
    if not filename:
        return default
    cleaned = re.sub(r'[\\/*?:"<>|]', "", filename)
    cleaned = cleaned.strip()[:60]
    return cleaned if cleaned else default

@app.errorhandler(Exception)
def handle_exception(e):
    """Herhangi bir sunucu hatasında her zaman JSON döner."""
    return jsonify({
        'success': False,
        'error': f'Sunucu hatası: {str(e)}'
    }), 500

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/analyze', methods=['POST'])
@app.route('/analyze', methods=['POST'])
def analyze():
    """TikTok video bağlantısını analiz eder ve indirme linklerini döner."""
    data = request.get_json(silent=True) or {}
    url = data.get('url', '').strip()
    
    if not url:
        return jsonify({
            'success': False,
            'error': 'Lütfen bir TikTok bağlantısı girin.'
        }), 400
        
    result = get_tiktok_video_info(url)
    if result.get('success'):
        return jsonify(result)
    else:
        return jsonify(result), 400

@app.route('/api/download')
@app.route('/download')
def download_proxy():
    """
    CORS ve CDN kısıtlamalarını aşmak için videoyu/sesi 
    sunucu üzerinden kullanıcıya dosya (attachment) olarak akıtır.
    """
    target_url = request.args.get('url', '').strip()
    raw_filename = request.args.get('filename', 'tiktok_video')
    file_type = request.args.get('type', 'mp4').lower()
    
    if not target_url:
        return "İndirilecek URL belirtilmedi.", 400
        
    safe_name = clean_filename(raw_filename)
    extension = 'mp4'
    content_type = 'video/mp4'
    
    if file_type == 'mp3':
        extension = 'mp3'
        content_type = 'audio/mpeg'
    elif file_type in ['jpg', 'jpeg', 'image']:
        extension = 'jpg'
        content_type = 'image/jpeg'
        
    final_filename = f"{safe_name}.{extension}"
    # Header için ASCII güvenli isim ve UTF-8 formatı
    encoded_filename = urllib.parse.quote(final_filename)
    
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
        'Referer': 'https://www.tiktok.com/'
    }
    
    try:
        req = requests.get(target_url, headers=headers, stream=True, timeout=30)
        if req.status_code != 200:
            return f"Kaynak sunucudan dosya alınamadı (HTTP {req.status_code})", 502
            
        def generate():
            for chunk in req.iter_content(chunk_size=8192):
                if chunk:
                    yield chunk

        response_headers = {
            'Content-Type': req.headers.get('Content-Type', content_type),
            'Content-Disposition': f'attachment; filename="{safe_name}.{extension}"; filename*=UTF-8\'\'{encoded_filename}'
        }
        
        if 'Content-Length' in req.headers:
            response_headers['Content-Length'] = req.headers['Content-Length']
            
        return Response(stream_with_context(generate()), headers=response_headers)
    except Exception as e:
        return f"İndirme sırasında hata oluştu: {str(e)}", 500

@app.route('/api/ping')
def ping():
    return jsonify({'status': 'ok', 'message': 'TikTok Downloader Aktif!'})

def open_browser():
    time.sleep(1.2)
    webbrowser.open('http://127.0.0.1:5000')

if __name__ == '__main__':
    print("=====================================================")
    print(" TikTok Filgransiz Video Indirici Baslatiliyor...")
    print(" Web Arayuzu: http://127.0.0.1:5000")
    print("=====================================================")
    # Tarayiciyi otomatik ac
    threading.Thread(target=open_browser, daemon=True).start()
    app.run(host='127.0.0.1', port=5000, debug=False)
