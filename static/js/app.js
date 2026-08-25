document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('downloadForm');
    const input = document.getElementById('tiktokUrl');
    const pasteBtn = document.getElementById('pasteBtn');
    const clearBtn = document.getElementById('clearBtn');
    const submitBtn = document.getElementById('submitBtn');
    const btnText = submitBtn.querySelector('.btn-text');
    const btnLoader = submitBtn.querySelector('.btn-loader');
    
    const statusContainer = document.getElementById('statusContainer');
    const statusMessage = document.getElementById('statusMessage');
    
    const resultCard = document.getElementById('resultCard');
    const videoPreviewContainer = document.getElementById('videoPreviewContainer');
    const videoPlayer = document.getElementById('videoPlayer');
    const imageGalleryContainer = document.getElementById('imageGalleryContainer');
    
    const authorAvatar = document.getElementById('authorAvatar');
    const authorName = document.getElementById('authorName');
    const authorUsername = document.getElementById('authorUsername');
    const videoTitle = document.getElementById('videoTitle');
    
    const statLikes = document.getElementById('statLikes');
    const statComments = document.getElementById('statComments');
    const statShares = document.getElementById('statShares');
    const statViews = document.getElementById('statViews');
    
    const btnDownloadHD = document.getElementById('btnDownloadHD');
    const btnDownloadSD = document.getElementById('btnDownloadSD');
    const btnDownloadAudio = document.getElementById('btnDownloadAudio');
    const audioTitle = document.getElementById('audioTitle');
    const btnDownloadCover = document.getElementById('btnDownloadCover');
    
    const toast = document.getElementById('toast');

    // Panodan Yapıştır Butonu
    pasteBtn.addEventListener('click', async () => {
        try {
            const text = await navigator.clipboard.readText();
            if (text) {
                input.value = text.trim();
                toggleClearBtn();
                showToast('📋 Bağlantı panodan yapıştırıldı!');
                // Otomatik analizi başlat
                form.dispatchEvent(new Event('submit'));
            }
        } catch (err) {
            showToast('⚠️ Pano erişim izni verilmedi. Lütfen elle yapıştırın.');
            input.focus();
        }
    });

    // Temizle Butonu
    input.addEventListener('input', toggleClearBtn);
    clearBtn.addEventListener('click', () => {
        input.value = '';
        toggleClearBtn();
        input.focus();
        hideResults();
        hideStatus();
    });

    function toggleClearBtn() {
        clearBtn.style.display = input.value.trim().length > 0 ? 'block' : 'none';
    }

    // Form Gönderimi (Video Analiz)
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        const url = input.value.trim();

        if (!url) {
            showStatus('Lütfen bir TikTok bağlantısı girin.', 'error');
            return;
        }

        setLoading(true);
        hideStatus();
        hideResults();

        try {
            const response = await fetch('/api/analyze', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                },
                body: JSON.stringify({ url })
            });

            let data;
            const contentType = response.headers.get('content-type') || '';
            
            if (contentType.includes('application/json')) {
                data = await response.json();
            } else {
                const rawText = await response.text();
                console.warn('Sunucudan JSON olmayan yanıt geldi:', rawText);
                throw new Error('Bağlantı doğrulanamadı. Lütfen geçerli ve herkese açık bir TikTok video bağlantısı girin.');
            }

            if (!response.ok || !data.success) {
                throw new Error(data.error || 'Video bilgileri alınamadı. TikTok hesabı gizli veya video silinmiş olabilir.');
            }

            renderResults(data);
            showToast('✨ Video başarıyla ayrıştırıldı!');
        } catch (error) {
            console.error('Fetch Error:', error);
            showStatus(error.message || 'Bağlantı analiz edilirken bir hata oluştu.', 'error');
        } finally {
            setLoading(false);
        }
    });

    // Sonuçları Ekrana Basma
    function renderResults(data) {
        const titleSafe = (data.title || 'tiktok_video').replace(/[\W_]+/g, '_').substring(0, 40);

        // Yazar Bilgileri
        authorName.textContent = data.author?.name || 'TikTok Kullanıcısı';
        authorUsername.textContent = data.author?.username || '';
        authorAvatar.src = data.author?.avatar || '/static/favicon.svg';
        videoTitle.textContent = data.title || 'TikTok Video';

        // İstatistikler
        statLikes.textContent = data.stats?.likes || '0';
        statComments.textContent = data.stats?.comments || '0';
        statShares.textContent = data.stats?.shares || '0';
        statViews.textContent = data.stats?.views || '0';

        const downloads = data.downloads || {};

        // Medya Önizleme (Video veya Fotoğraf Galerisi)
        if (data.is_image_post && downloads.images && downloads.images.length > 0) {
            videoPreviewContainer.style.display = 'none';
            imageGalleryContainer.style.display = 'grid';
            imageGalleryContainer.innerHTML = '';

            downloads.images.forEach((imgUrl, index) => {
                const item = document.createElement('div');
                item.className = 'gallery-item';
                const proxyImgUrl = `/api/download?url=${encodeURIComponent(imgUrl)}&filename=${titleSafe}_img_${index + 1}&type=jpg`;
                
                item.innerHTML = `
                    <img src="${imgUrl}" alt="Slayt ${index + 1}" loading="lazy">
                    <a href="${proxyImgUrl}" class="gallery-item-btn" download>İndir #${index + 1}</a>
                `;
                imageGalleryContainer.appendChild(item);
            });
        } else {
            imageGalleryContainer.style.display = 'none';
            videoPreviewContainer.style.display = 'block';

            // Video oynatıcı
            const videoUrl = downloads.video_hd || downloads.video_sd;
            if (videoUrl) {
                videoPlayer.src = videoUrl;
                if (data.cover) {
                    videoPlayer.poster = data.cover;
                }
            }
        }

        // İndirme Butonları Linklerini Ayarla (Proxy Akışı)
        // HD Video
        if (downloads.video_hd) {
            btnDownloadHD.style.display = 'flex';
            btnDownloadHD.href = `/api/download?url=${encodeURIComponent(downloads.video_hd)}&filename=${titleSafe}_filgransiz_HD&type=mp4`;
        } else {
            btnDownloadHD.style.display = 'none';
        }

        // Standart Video
        if (downloads.video_sd) {
            btnDownloadSD.style.display = 'flex';
            btnDownloadSD.href = `/api/download?url=${encodeURIComponent(downloads.video_sd)}&filename=${titleSafe}_filgransiz_SD&type=mp4`;
        } else {
            btnDownloadSD.style.display = 'none';
        }

        // Ses / Müzik
        if (downloads.music) {
            btnDownloadAudio.style.display = 'flex';
            btnDownloadAudio.href = `/api/download?url=${encodeURIComponent(downloads.music)}&filename=${titleSafe}_audio&type=mp3`;
            audioTitle.textContent = downloads.music_title || 'Orijinal Ses';
        } else {
            btnDownloadAudio.style.display = 'none';
        }

        // Kapak Resmi
        if (data.cover) {
            btnDownloadCover.style.display = 'flex';
            btnDownloadCover.href = `/api/download?url=${encodeURIComponent(data.cover)}&filename=${titleSafe}_cover&type=jpg`;
        } else {
            btnDownloadCover.style.display = 'none';
        }

        // İndirme butonlarına tıklama geri bildirimi
        [btnDownloadHD, btnDownloadSD, btnDownloadAudio, btnDownloadCover].forEach(btn => {
            btn.onclick = () => {
                showToast('🚀 İndirme başlatılıyor...');
            };
        });

        // Kartı görünür yap ve kaydır
        resultCard.style.display = 'block';
        resultCard.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    // Yüklenme Durumu
    function setLoading(isLoading) {
        submitBtn.disabled = isLoading;
        input.disabled = isLoading;
        pasteBtn.disabled = isLoading;
        btnText.style.display = isLoading ? 'none' : 'flex';
        btnLoader.style.display = isLoading ? 'flex' : 'none';
    }

    // Durum / Hata Gösterme
    function showStatus(message, type = 'info') {
        statusMessage.textContent = message;
        statusMessage.className = `status-card ${type}`;
        statusContainer.style.display = 'block';
    }

    function hideStatus() {
        statusContainer.style.display = 'none';
    }

    function hideResults() {
        resultCard.style.display = 'none';
        videoPlayer.pause();
        videoPlayer.removeAttribute('src');
    }

    // Toast Bildirimi
    let toastTimeout;
    function showToast(msg) {
        toast.textContent = msg;
        toast.classList.add('show');
        clearTimeout(toastTimeout);
        toastTimeout = setTimeout(() => {
            toast.classList.remove('show');
        }, 3000);
    }
});
