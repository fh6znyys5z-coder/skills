# Araçlar

**Son güncelleme: 2026-12-07** (strateji-arastirmaci, gelişim döngüsü #1)

Güven etiketi: **[teyitli]** = birden çok bağımsız/resmi kaynak · **[doğrulanmadı]** = tek veya
çelişkili ikincil kaynak. Bu döngüde sayfalar açılamadı (oturum ağ kısıtı); bilgiler arama
özetlerinden. Fiyatlar USD ve sık değişiyor — kullanmadan önce satıcının fiyat sayfasına bak.

## Ajansın kendi ortamındaki araçlar
- ffmpeg — kurgu, format, altyazı, ses (video-editoru)
- HTML/CSS → PNG/PDF (Playwright/Chromium) — tasarım çıktısı (grafik-tasarimci)
- Python: Pillow, matplotlib — görsel üretim/varyasyon

## Yapay zeka video modelleri
Her biri için: güçlü yan · sınır · süre/çözünürlük · erişim (web / API) · ajansta API anahtarı var mı?
- **OpenAI Sora — ESKİDİ / KAPANDI.** 24 Mar 2026'da kapatma duyuruldu; web/uygulama 26 Nis 2026'da kapandı, API 24 Eyl 2026'da sonlandırıldı (yardım sayfasına göre). Kullanma, önerme. ChatGPT görsel üretimi devam ediyor. [teyitli] (https://www.axios.com/2026/03/24/openai-discontinue-sora-video-app, https://www.cbsnews.com/news/sora-ai-openai-discontinues, https://help.openai.com/en/articles/20001152-sora-discontinuation)
- **Google Gemini Omni (Flash)** — I/O 2026'da (19 May 2026) duyuruldu; metin+görsel+ses+video girdiden video üretir/düzenler. **YouTube Shorts ve YouTube Create'te ücretsiz** (Remix/üretim), Gemini app ve Flow'da ücretli abonelikle. Klip ~10 sn (doğrulanmadı). API'de ücretsiz katman yok; fiyat token veya ~$0.10/sn 720p (çelişkili). → Ajans için en ucuz deneme yolu: müşteri/ajans YouTube hesabıyla Shorts içinde. [teyitli: lansman ve ücretsiz Shorts erişimi] (https://9to5google.com/2026/05/19/gemini-omni-create-anything-model-video/, https://www.androidauthority.com/google-gemini-omni-video-model-youtube-shorts-3668469/)
- **Google Veo 3.1** — sesli video, 720p/1080p/4K. Gemini API'de ücretsiz katman yok; ~$0.40/sn (1080p, sesli), $0.60/sn 4K; Fast ~$0.10–0.15/sn, Lite ~$0.05–0.08/sn. Veo 3.1 *Preview* API modelleri 22 Eki 2026'dan itibaren kapanıyor, Google Omni Flash'a yönlendiriyor. Flow uygulamasında günlük 50 ücretsiz kredi bildiriliyor. [teyitli: ücretsiz API yok · doğrulanmadı: kesin fiyat ve Flow kredisi] (https://geotoolbox.ai/blog/gemini-api-pricing, https://voyager.so/resources/models/veo-3-1, https://benchlm.ai/blog/posts/ai-video-generation-models)
- **Kling (Kuaishou)** — 3.0 (Şub 2026) en iyi fiyat/performans olarak anılıyor; 4.0 Flash önizleme 28 Eyl 2026, Kling 4.0 Ekim 2026'da global (tek kaynak). Ücretsiz katman: günlük ~66 kredi, eski model (2.6), 720p, filigranlı (çelişkili). API 3.0: ~$0.084/sn 720p sessiz – $0.168/sn 1080p sesli; 4.0 API fiyatı yayımlanmamış. Üçüncü taraf (fal, Kie, Atlas) daha ucuz. → Ücretsiz katman yalnızca test; filigran nedeniyle teslim için ücretli plan. [teyitli: 3.0 · doğrulanmadı: 4.0 ve kredi sayısı] (https://en.wikipedia.org/wiki/Kling_AI, https://www.modellix.ai/blog/kling-3-0-cost, https://kie.ai/kling-3-0)
- **Runway Gen-4.5** — hâlâ amiral model (Ara 2025); 2–10 sn, 720p, sessiz. Ücretsiz: 125 tek seferlik kredi; Standard $12/ay (yıllık) / $15, Pro $28/$35, Max $76/$95. API mevcut. → Kısa, kontrollü sinematik plan için; ses yok, kurguda eklenir. [teyitli: çoklu kaynak] (https://en.wikipedia.org/wiki/Runway_(company), https://aitoolsbakery.com/blog/runway-pricing/)
- **Luma (Ray3 ailesi, Dream Machine)** — güncel sürüm adı çelişkili (Ray3.14 / Ray3.2); plan fiyatları ve ücretsiz katman varlığı çelişkili. [doğrulanmadı] (https://ai.codigital.co.jp/en/guides/ai-video-generation-comparison/, https://dupple.com/learn/best-ai-video-generators)
- **Pika (2.2/2.5)** — Standard ~$10/ay ticari kullanım İÇERMİYOR; ticari lisans Pro (~$35/ay) ile (kaynaklar çelişkili). → Müşteri işi için ücretsiz/ucuz Pika kullanma. [doğrulanmadı] (https://softwarethug.com/posts/top-ai-video-generation-platforms-pricing/)
- **Hailuo / MiniMax** — H3 (29 Tem 2026): 5–15 sn, 2K'ya kadar, sesli, ~$0.13/sn; H3 Max (2 Eyl 2026): sessiz, 480p–768p, $0.05–0.08/sn. Tüketici planı ~$9.99'dan. → Ucuz ve sesli; düşük bütçeli kafe/klinik için aday. [doğrulanmadı: tek kaynak] (https://en.wikipedia.org/wiki/MiniMax_(company), https://ai.codigital.co.jp/en/guides/ai-video-generation-comparison/)
- **ByteDance Seedance 2.5 (Dreamina)** — 31 Tem 2026 Dreamina'da yayında; 30 sn'ye kadar klip, 50'ye kadar referans girdi; çözünürlük 720p/1080p (çelişkili). Dreamina günlük sınırlı ücretsiz kredi; API BytePlus ModelArk (7 Ağu 2026) ve fal/OpenRouter (~$0.10/sn 480p, ~$0.23/sn 720p). Canva'nın yeni video üretimi de Seedance 2.5 kullanıyor. → Uzun tek plan (dikiş azaltma) gereken işlerde aday. [teyitli: yayın ve Dreamina erişimi · doğrulanmadı: API fiyatı] (https://www.prnewswire.com/news-releases/dreamina-launches-seedance-2-5--the-tool-of-ai-video-generation-that-reduces-clip-stitching-visual-drift-and-rework-302841204.html, https://fal.ai/seedance-2.5)
- Genel: AI videolara yazı ürettirilmez (ders #4); gerçekçi kişi içeren AI sahnelerinde platformda AI beyanı işaretlenir (bkz. trendler.md).

## Yapay zeka görsel modelleri
- **Bing Image Creator (Microsoft)** — ücretsiz, Microsoft hesabıyla. Modeller: Microsoft'un MAI-Image ailesi (MAI-Image-1 Eki 2025; daha yeni MAI-Image-2e / 2.5-Flash bildiriliyor) + GPT-4o, DALL-E 3. Günlük ~15 hızlı üretim, sonra yavaş mod (sayılar çelişkili). Ticari kullanım her görsel için garanti değil. → Konsept/moodboard ve arka plan için; logo, yazı ve marka ürününü burada üretme. [teyitli: ücretsiz ve MAI-Image-1 · doğrulanmadı: yeni model adları ve kota] (https://en.wikipedia.org/wiki/Microsoft_AI, https://thatpainter.com/bing-ai-image-generator-generate-ai-images-for-free/)
- **Microsoft Designer** — Bing Image Creator'ın düzenleme/yerleşim tamamlayıcısı (arka plan değiştirme, büyütme, metin). Ücretsiz. [doğrulanmadı] (https://queststudio.io/blog/microsoft-bing-ai-image-generator)
- **ChatGPT görsel üretimi** — Sora kapandıktan sonra da devam ediyor. [teyitli] (https://www.cbsnews.com/news/sora-ai-openai-discontinues)
- **Canva (Magic Media, Magic Layers)** — 24 Kas 2026: Canva MCP ile ChatGPT ve Claude içinden briften düzenlenebilir, markaya uygun video üretimi (arka planda Seedance 2.5), görsel üretim/düzenleme ve "Magic Layers" (görseli katmanlara ayırma). Bazı pazarlarda. Magic Media video klipleri ~4 sn, Canva AI video ~8 sn; ücretsiz planda üst seviye video aracı yok. 19 Kas 2026: üretken AI'yı kapatma ayarı. [teyitli: Canva newsroom · doğrulanmadı: klip süreleri] (https://www.canva.com/newsroom/news/canva-mcp-video-generation/, https://fluxnote.io/guides/canva-ai-video-generator-review)

## Video düzenleme uygulamaları
- **CapCut** — Mart/Nisan 2026'da fiyat yapısı değişti: Standard ~$9.99/ay, Pro ~$19.99/ay (1.200 AI kredisi, 1 TB). Ücretsiz planda AI araçları ve 1080p+ dışa aktarım büyük ölçüde kısıtlandı (kaynaklar çelişkili). Ücretsiz planın ticari lisansı belirsiz/kısıtlı. → Müşteri işi CapCut ücretsizle teslim edilmez; ffmpeg veya Edits kullan. [doğrulanmadı] (https://pixflow.net/blog/capcut-2026-update/, https://socialrails.com/blog/capcut-pricing-guide, https://bigvu.tv/blog/capcut-free-vs-pro-what-2026s-restructure-gives-you/)
- **Instagram Edits** — ücretsiz; filigransız dışa aktarım, altyazı stilleri, toplu altyazı düzenleme, hız eğrileri, carousel (iOS önce), masaüstü sürüm duyuruldu. → Müşteri tarafında ücretsiz düzenleme önerisi. [doğrulanmadı: özellik tarihleri] (https://en.wikipedia.org/wiki/Edits_(app), https://embedsocial.com/blog/new-instagram-features-2026/)
- **YouTube Create + Shorts düzenleyici** — Gemini Omni ile sohbetli düzenleme asistanı (Eyl 2026). [teyitli] (https://www.socialmediatoday.com/news/youtube-presents-new-ai-and-engagement-features-at-made-on-2026/)

## Ses / seslendirme
- **Meta Sound Collection** — işletme hesapları için telifsiz müzik; Instagram'da güvenli müzik kaynağı. [teyitli] (https://ssmapps.com/instagram-copyright-music-rules-2026/)
- **YouTube Audio Library** — YouTube için telifsiz müzik. [doğrulanmadı: bu döngüde araştırılmadı]
- Sesli AI video modelleri (Veo 3.1, Hailuo H3, Kling 3.0 sesli) sahne sesi üretir; Türkçe seslendirme kalitesi bu döngüde test edilmedi. [doğrulanmadı]
- Türkçe TTS/seslendirme araçları (ElevenLabs vb.) bu döngüde araştırılmadı — sonraki döngüye.

## API erişimi
Ajansın şu an erişebildiği servisler: (yok — kullanıcı anahtar eklediğinde buraya yazılır)
- Not: Bu çalışma ortamında birçok dış alan adı (techcrunch.com, help.openai.com, magichour.ai) ağ kısıtıyla engelli; API kullanımı için ilgili alan adlarının ortam ağ ayarlarında izinli olması gerekir.
