import unittest
import json
from downloader import get_tiktok_video_info, extract_tiktok_url
from app import app

class TestTikTokDownloader(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_url_extraction(self):
        sample = "Check this out: https://vm.tiktok.com/ZMhdN6Y8E/ cool video!"
        extracted = extract_tiktok_url(sample)
        self.assertTrue('vm.tiktok.com' in extracted)

    def test_video_info_live(self):
        test_url = "https://vm.tiktok.com/ZMhdN6Y8E/"
        result = get_tiktok_video_info(test_url)
        self.assertTrue(result.get('success'))
        self.assertEqual(result.get('engine'), 'tikwm')
        self.assertTrue(bool(result.get('downloads', {}).get('video_hd') or result.get('downloads', {}).get('video_sd')))
        self.assertTrue(bool(result.get('downloads', {}).get('music')))

    def test_api_analyze_endpoint(self):
        res = self.app.post('/api/analyze', 
                            data=json.dumps({'url': 'https://vm.tiktok.com/ZMhdN6Y8E/'}),
                            content_type='application/json')
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data.get('success'))
        self.assertTrue('downloads' in data)

    def test_proxy_download(self):
        # Önce analiz et
        res = self.app.post('/api/analyze', 
                            data=json.dumps({'url': 'https://vm.tiktok.com/ZMhdN6Y8E/'}),
                            content_type='application/json')
        data = json.loads(res.data)
        music_url = data['downloads'].get('music')
        if music_url:
            dl_res = self.app.get(f'/api/download?url={music_url}&filename=test_music&type=mp3')
            self.assertEqual(dl_res.status_code, 200)
            self.assertIn('attachment', dl_res.headers.get('Content-Disposition', ''))

    def test_ping_endpoint(self):
        res = self.app.get('/api/ping')
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertEqual(data.get('status'), 'ok')

if __name__ == '__main__':
    unittest.main()
