#!/usr/bin/env python3
"""Sanal ofis için ajan durum kaydı.

Her olay `ajans-hafiza/ofis/olaylar.jsonl` dosyasına bir satır olarak eklenir. PiXeL Ad
sanal ofisi (`apps/pixel-ad-ofis`) bu dosyayı okuyup her ajanın odasında durumunu
(boşta / çalışıyor / bitti) ve son görevini gösterir.

Kullanım:
    # Elle (ör. koordinatör bir rolü kendisi üstlendiğinde):
    python3 ofis_durum.py basla --ajan metin-yazari --gorev "Kış kampanyası sloganları" \
        [--proje 2026-12-20-kis-kampanyasi] [--hafiza ajans-hafiza]
    python3 ofis_durum.py bitir --ajan metin-yazari [--ozet "5 slogan, 2 seçildi"]
    python3 ofis_durum.py hata  --ajan metin-yazari [--ozet "neden"]
    python3 ofis_durum.py goster [--hafiza ajans-hafiza]

    # Claude Code hook'u olarak (hooks/hooks.json bunu otomatik çağırır, girdi stdin'den):
    python3 ofis_durum.py hook

Hook modu hiçbir zaman hata koduyla çıkmaz ve hiçbir şey yazdırmaz: ofis kaydı
ajanların çalışmasını asla engellememeli. `ajans-hafiza/` klasörü yoksa hiçbir şey yazmaz.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

EKLENTI = "sanal-reklam-ajansi"
AJAN_KLASORU = Path(__file__).resolve().parents[3] / "agents"
MAKS_METIN = 240


def simdi() -> str:
    return dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec="seconds")


def olay_dosyasi(hafiza: Path) -> Path:
    return hafiza / "ofis" / "olaylar.jsonl"


def kisalt(metin, n: int = MAKS_METIN) -> str:
    metin = " ".join(str(metin or "").split())
    return metin if len(metin) <= n else metin[: n - 1] + "…"


def yaz(hafiza: Path, olay: dict) -> None:
    yol = olay_dosyasi(hafiza)
    yol.parent.mkdir(parents=True, exist_ok=True)
    olay = {"zaman": simdi(), **{k: v for k, v in olay.items() if v not in (None, "")}}
    with yol.open("a", encoding="utf-8") as f:
        f.write(json.dumps(olay, ensure_ascii=False) + "\n")


def bilinen_ajanlar() -> set[str]:
    try:
        return {p.stem for p in AJAN_KLASORU.glob("*.md")}
    except OSError:
        return set()


def ajan_adi(alt_tip: str) -> str | None:
    """`sanal-reklam-ajansi:metin-yazari` → `metin-yazari`; bu ajansın ajanı değilse None."""
    if not alt_tip:
        return None
    if alt_tip.startswith(EKLENTI + ":"):
        return alt_tip.split(":", 1)[1]
    return alt_tip if alt_tip in bilinen_ajanlar() else None


def proje_bul(metin: str) -> str | None:
    m = re.search(r"projeler/([\w.\-]+)", metin or "")
    return m.group(1) if m else None


def yanit_metni(yanit) -> str:
    if isinstance(yanit, str):
        return yanit
    if isinstance(yanit, dict):
        for anahtar in ("content", "result", "text", "output"):
            if anahtar in yanit:
                return yanit_metni(yanit[anahtar])
        return ""
    if isinstance(yanit, list):
        return " ".join(yanit_metni(x) for x in yanit)
    return ""


def hafiza_bul(girdi: dict) -> Path | None:
    """Ajans hafızasını bulur. Claude o an `ajans-hafiza/` ya da bir alt klasörüne geçmiş
    olabilir, bu yüzden cwd'den ve proje kökünden yukarı doğru aranır."""
    if os.environ.get("AJANS_HAFIZA"):
        yol = Path(os.environ["AJANS_HAFIZA"]).expanduser()
        return yol if yol.is_dir() else None
    baslangiclar = [girdi.get("cwd"), os.environ.get("CLAUDE_PROJECT_DIR")]
    for bas in filter(None, baslangiclar):
        yol = Path(bas).expanduser().resolve()
        for klasor in (yol, *yol.parents):
            if klasor.name == "ajans-hafiza" and klasor.is_dir():
                return klasor
            if (klasor / "ajans-hafiza").is_dir():
                return klasor / "ajans-hafiza"
    return None


def arka_planda_mi(arac: dict, yanit) -> bool:
    """Agent çağrısı arka planda mı başladı? O zaman PostToolUse hemen gelir ama ajan
    sürüyordur; bitişi SubagentStop kaydeder. Claude Code ajanları bayrak olmadan da
    arka plana alabildiği için yanıt da incelenir."""
    if arac.get("run_in_background"):
        return True
    if isinstance(yanit, dict):
        durum = str(yanit.get("status", "")).lower()
        if "async" in durum or "background" in durum or yanit.get("isAsync") or yanit.get("outputFile"):
            return True
    metin = yanit_metni(yanit).lower()
    return "async agent launched" in metin or "working in the background" in metin


def hook(girdi: dict) -> None:
    hafiza = hafiza_bul(girdi)
    if hafiza is None:
        return
    olay_adi = girdi.get("hook_event_name", "")
    arac = girdi.get("tool_input") or {}
    kimlik = girdi.get("tool_use_id")

    if olay_adi == "SubagentStop":
        ajan = ajan_adi(girdi.get("agent_type", ""))
        if ajan:
            yaz(hafiza, {"olay": "bitir", "ajan": ajan, "kaynak": "hook",
                         "ozet": kisalt(girdi.get("last_assistant_message") or "")})
        return

    ajan = ajan_adi(arac.get("subagent_type", ""))
    if not ajan:
        return
    if olay_adi == "PreToolUse":
        istem = arac.get("prompt", "")
        yaz(hafiza, {
            "olay": "basla", "ajan": ajan, "id": kimlik, "kaynak": "hook",
            "gorev": kisalt(arac.get("description") or (istem.splitlines() or [""])[0]),
            "ayrinti": kisalt(istem, 400),
            "proje": proje_bul(istem),
        })
    elif olay_adi == "PostToolUse":
        if arka_planda_mi(arac, girdi.get("tool_response")):
            return  # arka planda sürüyor; bitişi SubagentStop kaydeder
        yaz(hafiza, {"olay": "bitir", "ajan": ajan, "id": kimlik, "kaynak": "hook",
                     "ozet": kisalt(yanit_metni(girdi.get("tool_response")))})
    elif olay_adi == "PostToolUseFailure":
        yaz(hafiza, {"olay": "hata", "ajan": ajan, "id": kimlik, "kaynak": "hook",
                     "ozet": kisalt(girdi.get("error") or "")})


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "hook":
        try:
            hook(json.load(sys.stdin))
        except Exception:  # hook ajanları asla durdurmamalı
            pass
        sys.exit(0)

    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("komut", choices=["basla", "bitir", "hata", "goster"])
    p.add_argument("--ajan")
    p.add_argument("--gorev")
    p.add_argument("--proje")
    p.add_argument("--ozet")
    p.add_argument("--hafiza", default="ajans-hafiza")
    a = p.parse_args()
    hafiza = Path(a.hafiza)

    if a.komut == "goster":
        yol = olay_dosyasi(hafiza)
        print(yol.read_text(encoding="utf-8") if yol.exists() else f"Henüz kayıt yok: {yol}")
        return
    if not a.ajan:
        p.error("--ajan gerekli")
    if a.komut == "basla" and not a.gorev:
        p.error("basla için --gorev gerekli")
    yaz(hafiza, {"olay": a.komut, "ajan": a.ajan, "gorev": kisalt(a.gorev), "proje": a.proje,
                 "ozet": kisalt(a.ozet), "kaynak": "elle"})
    print(f"Kaydedildi: {a.ajan} → {a.komut}")


if __name__ == "__main__":
    main()
