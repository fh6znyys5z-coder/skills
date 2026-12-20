"""PiXeL Ad sanal ofis çekirdeği: ajan dosyalarını okur, olay kaydından durumları çıkarır.

Yalnızca Python standart kütüphanesi kullanılır.
Olay kaydı biçimi (`ajans-hafiza/ofis/olaylar.jsonl`, satır başına bir JSON):
    {"zaman": "...", "olay": "basla|bitir|hata", "ajan": "metin-yazari",
     "gorev": "...", "proje": "...", "id": "...", "ozet": "...", "ayrinti": "..."}
Kaydı eklentideki `scripts/ofis_durum.py` (Claude Code hook'u veya elle) yazar.
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

# Bilinen ajanlar için oda görünümü. Listede olmayan yeni bir ajan (agents/*.md) eklenirse
# otomatik olarak kendi odasını alır; burası yalnızca isim, simge ve rengi güzelleştirir.
ODA_BILGISI = {
    "ajans-muduru": {"baslik": "Ajans Müdürü", "rol": "Kreatif Direktör", "simge": "👔", "renk": "#8B5CF6"},
    "strateji-arastirmaci": {"baslik": "Strateji & Trend", "rol": "Araştırmacı", "simge": "🔭", "renk": "#22D3EE"},
    "metin-yazari": {"baslik": "Metin Yazarı", "rol": "Copywriter", "simge": "✍️", "renk": "#EC4899"},
    "grafik-tasarimci": {"baslik": "Grafik Tasarımcı", "rol": "Tasarım", "simge": "🎨", "renk": "#F59E0B"},
    "video-editoru": {"baslik": "Video Editörü", "rol": "Kurgu", "simge": "🎞️", "renk": "#2FBF71"},
    "ai-video-uretmeni": {"baslik": "Yapay Zeka Video", "rol": "AI Video Direktörü", "simge": "🤖", "renk": "#1F7BFF"},
    "sinematik-prompt-yazari": {"baslik": "Sinematik Prompt Yazarı", "rol": "Prompt Sanatçısı", "simge": "🎬", "renk": "#F43F5E"},
}
YEDEK_RENKLER = ["#14B8A6", "#A855F7", "#EAB308", "#0EA5E9", "#F97316", "#84CC16"]
DURUMLAR = ("bosta", "calisiyor", "bitti", "hata")


def _simdi() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def _zaman(metin: str | None) -> dt.datetime | None:
    if not metin:
        return None
    try:
        z = dt.datetime.fromisoformat(metin.replace("Z", "+00:00"))
    except ValueError:
        return None
    return z if z.tzinfo else z.replace(tzinfo=dt.timezone.utc)


def _on_bilgi(metin: str) -> dict:
    """Basit YAML ön bilgisi (yalnızca `anahtar: değer` satırları)."""
    if not metin.startswith("---"):
        return {}
    bilgi = {}
    for satir in metin.split("\n")[1:]:
        if satir.strip() == "---":
            break
        if ":" in satir:
            k, v = satir.split(":", 1)
            bilgi[k.strip()] = v.strip()
    return bilgi


def _baslik_uret(ad: str) -> str:
    return " ".join(p.capitalize() for p in ad.replace("_", "-").split("-") if p)


def ajanlari_oku(klasor: Path) -> list[dict]:
    ajanlar = []
    for i, yol in enumerate(sorted(Path(klasor).glob("*.md"))):
        bilgi = _on_bilgi(yol.read_text(encoding="utf-8"))
        ad = bilgi.get("name") or yol.stem
        oda = ODA_BILGISI.get(ad, {})
        ajanlar.append({
            "ad": ad,
            "baslik": oda.get("baslik") or _baslik_uret(ad),
            "rol": oda.get("rol", "Uzman"),
            "simge": oda.get("simge", "🧑‍💻"),
            "renk": oda.get("renk") or YEDEK_RENKLER[i % len(YEDEK_RENKLER)],
            "aciklama": bilgi.get("description", ""),
            "araclar": [a.strip() for a in bilgi.get("tools", "").split(",") if a.strip()],
        })
    sira = list(ODA_BILGISI)
    ajanlar.sort(key=lambda a: (sira.index(a["ad"]) if a["ad"] in sira else len(sira), a["ad"]))
    return ajanlar


def olaylari_oku(dosya: Path) -> list[dict]:
    olaylar = []
    try:
        satirlar = Path(dosya).read_text(encoding="utf-8").splitlines()
    except OSError:
        return olaylar
    for satir in satirlar:
        try:
            olay = json.loads(satir)
        except ValueError:
            continue  # yarım yazılmış satır vb.
        if isinstance(olay, dict) and olay.get("ajan") and olay.get("olay") in ("basla", "bitir", "hata"):
            olaylar.append(olay)
    return olaylar


def gorevleri_cikar(olaylar: list[dict]) -> dict[str, list[dict]]:
    """Olaylardan ajan başına görev listesi (eskiden yeniye) üretir."""
    gorevler: dict[str, list[dict]] = {}
    for o in olaylar:
        liste = gorevler.setdefault(o["ajan"], [])
        if o["olay"] == "basla":
            liste.append({"id": o.get("id"), "gorev": o.get("gorev", ""), "proje": o.get("proje"),
                          "ayrinti": o.get("ayrinti"), "baslangic": o.get("zaman"), "bitis": None,
                          "durum": "calisiyor", "ozet": None})
            continue
        acik = [g for g in liste if g["durum"] == "calisiyor"]
        hedef = None
        if o.get("id"):
            hedef = next((g for g in acik if g["id"] == o["id"]), None)
            if hedef is None:  # zaten kapanmış (ör. önce SubagentStop geldi): yalnızca özeti tamamla
                kapali = next((g for g in liste if g["id"] == o["id"]), None)
                if kapali and o.get("ozet") and not kapali["ozet"]:
                    kapali["ozet"] = o["ozet"]
                if kapali:
                    continue
        if hedef is None and acik:
            hedef = acik[0]
        if hedef is None:
            if liste and o.get("ozet") and not liste[-1]["ozet"]:
                liste[-1]["ozet"] = o["ozet"]
            continue
        hedef["durum"] = "bitti" if o["olay"] == "bitir" else "hata"
        hedef["bitis"] = o.get("zaman")
        hedef["ozet"] = o.get("ozet") or hedef["ozet"]
        if o.get("id") and not hedef["id"]:
            hedef["id"] = o["id"]
    return gorevler


def ofis_durumu(ajan_klasoru: Path, hafiza: Path, *, bitti_dk: float = 60, zaman_asimi_dk: float = 180,
                simdi: dt.datetime | None = None) -> dict:
    """Arayüzün gösterdiği tüm durumu tek sözlük olarak döndürür."""
    simdi = simdi or _simdi()
    olay_dosyasi = Path(hafiza) / "ofis" / "olaylar.jsonl"
    olaylar = olaylari_oku(olay_dosyasi)
    gorevler = gorevleri_cikar(olaylar)
    ajanlar = ajanlari_oku(ajan_klasoru)
    bilinen = {a["ad"] for a in ajanlar}

    for ajan in ajanlar:
        liste = gorevler.get(ajan["ad"], [])
        for g in liste:  # oturum kapandıysa sonsuza kadar "çalışıyor" görünmesin
            bas = _zaman(g["baslangic"])
            if g["durum"] == "calisiyor" and bas and (simdi - bas).total_seconds() > zaman_asimi_dk * 60:
                g["durum"] = "zaman-asimi"
        acik = [g for g in liste if g["durum"] == "calisiyor"]
        son = acik[-1] if acik else (liste[-1] if liste else None)
        if acik:
            durum = "calisiyor"
        elif son and son["durum"] in ("bitti", "hata"):
            bit = _zaman(son["bitis"])
            taze = bit is None or (simdi - bit).total_seconds() <= bitti_dk * 60
            durum = son["durum"] if taze else "bosta"
        else:
            durum = "bosta"
        ajan.update({
            "durum": durum,
            "son_gorev": son,
            "paralel": len(acik),
            "tamamlanan": sum(1 for g in liste if g["durum"] == "bitti"),
            "gecmis": list(reversed(liste[-12:])),
        })

    sayac = {d: sum(1 for a in ajanlar if a["durum"] == d) for d in DURUMLAR}
    akis = [o for o in reversed(olaylar[-200:])][:25]
    return {
        "ofis": "PiXeL Ad",
        "guncelleme": simdi.isoformat(timespec="seconds"),
        "hafiza": str(Path(hafiza).resolve()),
        "kayit_var": olay_dosyasi.exists(),
        "ajanlar": ajanlar,
        "sayac": sayac,
        "akis": akis,
        "bilinmeyen_ajanlar": sorted({o["ajan"] for o in olaylar} - bilinen),
    }


def olay_yaz(hafiza: Path, olay: dict) -> None:
    """Demo ve testler için: eklentideki ofis_durum.py ile aynı biçimde olay ekler."""
    yol = Path(hafiza) / "ofis" / "olaylar.jsonl"
    yol.parent.mkdir(parents=True, exist_ok=True)
    olay = {"zaman": _simdi().astimezone().isoformat(timespec="seconds"), **olay}
    with yol.open("a", encoding="utf-8") as f:
        f.write(json.dumps(olay, ensure_ascii=False) + "\n")
