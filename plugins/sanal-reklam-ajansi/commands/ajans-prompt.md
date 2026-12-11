---
description: Sinematik reklam prompt'u yazdır (Midjourney, Flux, Veo, Kling, Runway, Sora vb. için kopyala-yapıştır; görsel ya da video)
argument-hint: "[ör. 'PiXeL LED duvarı için 9:16 Veo videosu' ya da 'kafem için Midjourney ürün görseli']"
---

`reklam-ajansi` skill'ini (hafıza, marka dosyası, ekip) kullanarak `sinematik-prompt-yazari` ajanına
kopyala-yapıştır hazır bir sinematik reklam prompt'u yazdır. Skill klasörü: `${CLAUDE_PLUGIN_ROOT}/skills/reklam-ajansi`

İstek: $ARGUMENTS

1. Hafızayı hazırla (`reklam-ajansi/scripts/hafiza_baslat.py`); marka dosyasını ve aynı marka için ajansın
   önceki onaylı işlerini (karar, metinler, kurgu) bul.
2. İstek boşsa yalnız şunu sor: hangi marka/ürün, görsel mi video mu, hangi araç (bilmiyorsa ajans önerir).
   Yaratıcı yön sorulmaz.
3. `sinematik-prompt-yazari`'yı çağır (proje/marka yolları, istek, skill yolu). Prompt'u müdür kısa bir
   kontrolden geçirir (ajanın kalite kontrol listesi + marka gerçeği).
4. Kullanıcıya müdür ağzından kısa yanıt: prompt'lar kod bloklarında, araç önerisi, sonradan eklenecek
   yazılar, 2 maddelik dürüst beklenti notu. Dosyayı `ajans-hafiza/promptlar/` altına kaydet.
