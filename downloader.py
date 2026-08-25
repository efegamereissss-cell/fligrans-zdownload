import re
import json
import urllib.parse
import requests

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'en-US,en;q=0.9,tr;q=0.8',
}

def extract_tiktok_url(text: str) -> str:
    """Verilen metin içindeki TikTok bağlantısını ayıklar."""
    if not text:
        return ""
    text = text.strip()
    match = re.search(r'https?://(?:www\.|vm\.|vt\.|t\.)?tiktok\.com/[^\s]+', text)
    if match:
        return match.group(0).split('?')[0] if 'vm.tiktok.com' not in match.group(0) else match.group(0)
    return text

def format_number(num) -> str:
    """Sayıları K/M formatında okunabilir yapar."""
    try:
        n = int(num)
        if n >= 1_000_000:
            return f"{n / 1_000_000:.1f}M"
        elif n >= 1_000:
            return f"{n / 1_000:.1f}K"
        return str(n)
    except (ValueError, TypeError):
        return "0"

def fetch_with_tikwm(url: str) -> dict:
    """TikWM API kullanarak filgransız video ve detayları çeker."""
    api_url = "https://www.tikwm.com/api/"
    data = {
        'url': url,
        'hd': '1'
    }
    
    response = requests.post(api_url, data=data, headers=HEADERS, timeout=12)
    if response.status_code != 200:
        raise Exception(f"TikWM sunucusu yanıt vermedi (HTTP {response.status_code})")
    
    res = response.json()
    if res.get('code') != 0 or not res.get('data'):
        raise Exception(res.get('msg') or "Video bulunamadı veya link geçersiz.")
    
    d = res['data']
    
    # Başlık & Yazar
    title = d.get('title') or "TikTok Video"
    author_info = d.get('author') or {}
    author_name = author_info.get('nickname') or author_info.get('unique_id') or "TikTok Kullanıcısı"
    author_avatar = author_info.get('avatar') or ""
    author_username = author_info.get('unique_id') or ""
    
    # İndirme Linkleri
    base_tikwm = "https://www.tikwm.com"
    
    def normalize_url(u):
        if not u:
            return ""
        if u.startswith('/'):
            return base_tikwm + u
        return u

    watermark_free_hd = normalize_url(d.get('hdplay'))
    watermark_free_sd = normalize_url(d.get('play'))
    watermarked_video = normalize_url(d.get('wmplay'))
    music_url = normalize_url(d.get('music'))
    music_title = d.get('music_info', {}).get('title') or "Orijinal Ses"
    music_author = d.get('music_info', {}).get('author') or author_name
    cover_url = normalize_url(d.get('cover'))
    
    # Fotoğraf galerisi / slayt kontrolü
    images = []
    if d.get('images'):
        for img in d['images']:
            images.append(normalize_url(img))
    
    # İstatistikler
    stats = {
        'likes': format_number(d.get('digg_count', 0)),
        'comments': format_number(d.get('comment_count', 0)),
        'shares': format_number(d.get('share_count', 0)),
        'views': format_number(d.get('play_count', 0)),
        'duration': f"{d.get('duration', 0)}s" if d.get('duration') else ""
    }
    
    return {
        'success': True,
        'engine': 'tikwm',
        'is_image_post': len(images) > 0,
        'title': title,
        'author': {
            'name': author_name,
            'username': f"@{author_username}" if author_username else "",
            'avatar': author_avatar
        },
        'cover': cover_url,
        'downloads': {
            'video_hd': watermark_free_hd or watermark_free_sd,
            'video_sd': watermark_free_sd,
            'video_wm': watermarked_video,
            'music': music_url,
            'music_title': f"{music_author} - {music_title}",
            'images': images
        },
        'stats': stats
    }

def fetch_with_ssstik(url: str) -> dict:
    """SSSTik scraper motoru (Yedek)."""
    s = requests.Session()
    r = s.get('https://ssstik.io/en', headers=HEADERS, timeout=10)
    tt_match = re.search(r'data-tt=["\']([^"\']+)["\']', r.text) or re.search(r's_tt\s*=\s*["\']([^"\']+)["\']', r.text)
    tt = tt_match.group(1) if tt_match else ""
    
    post_data = {
        'id': url,
        'locale': 'en',
        'tt': tt
    }
    
    res = s.post('https://ssstik.io/abc?url=dl', data=post_data, headers={
        **HEADERS,
        'HX-Request': 'true',
        'HX-Trigger': '_gcaptcha_pt',
        'HX-Target': 'target',
        'HX-Current-URL': 'https://ssstik.io/en',
        'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8'
    }, timeout=12)
    
    if res.status_code != 200:
        raise Exception("SSSTik motorundan yanıt alınamadı.")
    
    text = res.text
    # Video indirme linklerini çıkart
    video_links = re.findall(r'href=["\'](https?://[^"\']+)["\'][^>]*class=["\'][^"\']*without_watermark[^"\']*["\']', text)
    if not video_links:
        video_links = re.findall(r'href=["\'](https?://tikcdn\.io/ssstik/[^"\']+)["\']', text)
        
    music_link = ""
    music_match = re.search(r'href=["\'](https?://[^"\']+)["\'][^>]*class=["\'][^"\']*music[^"\']*["\']', text)
    if music_match:
        music_link = music_match.group(1)
        
    title_match = re.search(r'<p[^>]*class=["\']maintext[^"\']*["\']>([^<]+)</p>', text)
    title = title_match.group(1).strip() if title_match else "TikTok Video"
    
    if not video_links and not music_link:
        raise Exception("SSSTik üzerinden video ayrıştırılamadı.")
        
    video_hd = video_links[0] if video_links else ""
    video_sd = video_links[1] if len(video_links) > 1 else video_hd
    
    return {
        'success': True,
        'engine': 'ssstik',
        'is_image_post': False,
        'title': title,
        'author': {
            'name': 'TikTok Kullanıcısı',
            'username': '',
            'avatar': ''
        },
        'cover': '',
        'downloads': {
            'video_hd': video_hd,
            'video_sd': video_sd,
            'video_wm': '',
            'music': music_link,
            'music_title': 'TikTok Orijinal Ses',
            'images': []
        },
        'stats': {
            'likes': '0', 'comments': '0', 'shares': '0', 'views': '0', 'duration': ''
        }
    }

def get_tiktok_video_info(raw_url: str) -> dict:
    """Verilen TikTok linkinden video bilgilerini ve filgransız indirme linklerini getirir."""
    clean_url = extract_tiktok_url(raw_url)
    if not clean_url or not ('tiktok.com' in clean_url):
        return {
            'success': False,
            'error': 'Lütfen geçerli bir TikTok video bağlantısı girin. (Örn: https://vm.tiktok.com/... veya https://www.tiktok.com/@.../video/...)'
        }
    
    errors = []
    
    # 1. Öncelikli motor: TikWM (HD + Meta veriler)
    try:
        return fetch_with_tikwm(clean_url)
    except Exception as e:
        errors.append(f"TikWM Motoru: {str(e)}")
    
    # 2. Yedek motor: SSSTik
    try:
        return fetch_with_ssstik(clean_url)
    except Exception as e:
        errors.append(f"SSSTik Motoru: {str(e)}")
        
    return {
        'success': False,
        'error': f"Video bilgileri alınamadı. TikTok hesabı gizli veya video silinmiş olabilir. Hata: {'; '.join(errors)}"
    }
