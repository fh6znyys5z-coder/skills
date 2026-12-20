"""PiXeL Ad sanal ofis testleri. Çalıştırma: `python3 -m unittest discover -s tests` (pytest de olur)."""
import datetime as dt
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
DEPO = KOK.parents[1]
sys.path.insert(0, str(KOK))
import ofis  # noqa: E402
import server  # noqa: E402

AJANLAR = DEPO / "plugins" / "sanal-reklam-ajansi" / "agents"
OFIS_DURUM = DEPO / "plugins" / "sanal-reklam-ajansi" / "skills" / "reklam-ajansi" / "scripts" / "ofis_durum.py"


def zaman(dk_once: float) -> str:
    return (dt.datetime.now(dt.timezone.utc) - dt.timedelta(minutes=dk_once)).isoformat()


class Yardimci(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.hafiza = Path(self.tmp.name) / "ajans-hafiza"
        self.hafiza.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def olaylar(self, *olaylar):
        yol = self.hafiza / "ofis" / "olaylar.jsonl"
        yol.parent.mkdir(parents=True, exist_ok=True)
        with yol.open("a", encoding="utf-8") as f:
            for o in olaylar:
                f.write(json.dumps(o, ensure_ascii=False) + "\n")

    def durum(self, **k):
        return {a["ad"]: a for a in ofis.ofis_durumu(AJANLAR, self.hafiza, **k)["ajanlar"]}


class AjanOkuma(Yardimci):
    def test_eklentideki_tum_ajanlar_oda_alir(self):
        adlar = [a["ad"] for a in ofis.ajanlari_oku(AJANLAR)]
        self.assertEqual(adlar[0], "ajans-muduru")
        self.assertEqual(set(adlar), {p.stem for p in AJANLAR.glob("*.md")})

    def test_yeni_ajan_otomatik_oda_alir(self):
        klasor = Path(self.tmp.name) / "agents"
        klasor.mkdir()
        (klasor / "sinematik-prompt-yazari.md").write_text(
            "---\nname: sinematik-prompt-yazari\ndescription: Sinematik prompt yazar.\ntools: Read, Write\n---\nGövde",
            encoding="utf-8")
        (klasor / "ses-tasarimcisi.md").write_text("---\nname: ses-tasarimcisi\ndescription: Ses.\n---\n", encoding="utf-8")
        ajanlar = {a["ad"]: a for a in ofis.ajanlari_oku(klasor)}
        self.assertEqual(ajanlar["sinematik-prompt-yazari"]["baslik"], "Sinematik Prompt Yazarı")
        self.assertEqual(ajanlar["sinematik-prompt-yazari"]["araclar"], ["Read", "Write"])
        self.assertEqual(ajanlar["ses-tasarimcisi"]["baslik"], "Ses Tasarimcisi")
        self.assertRegex(ajanlar["ses-tasarimcisi"]["renk"], r"^#[0-9A-F]{6}$")


class DurumCikarma(Yardimci):
    def test_kayit_yoksa_herkes_bosta(self):
        veri = ofis.ofis_durumu(AJANLAR, self.hafiza)
        self.assertFalse(veri["kayit_var"])
        self.assertTrue(all(a["durum"] == "bosta" for a in veri["ajanlar"]))

    def test_basla_bitir_ve_bitti_suresi(self):
        self.olaylar(
            {"zaman": zaman(10), "olay": "basla", "ajan": "metin-yazari", "id": "a", "gorev": "Sloganlar", "proje": "p1"},
            {"zaman": zaman(5), "olay": "basla", "ajan": "grafik-tasarimci", "id": "b", "gorev": "Afiş"},
            {"zaman": zaman(2), "olay": "bitir", "ajan": "metin-yazari", "id": "a", "ozet": "5 slogan"},
            {"zaman": zaman(120), "olay": "basla", "ajan": "video-editoru", "gorev": "Kurgu"},
            {"zaman": zaman(100), "olay": "bitir", "ajan": "video-editoru"},
        )
        d = self.durum()
        self.assertEqual(d["metin-yazari"]["durum"], "bitti")
        self.assertEqual(d["metin-yazari"]["son_gorev"]["ozet"], "5 slogan")
        self.assertEqual(d["metin-yazari"]["son_gorev"]["proje"], "p1")
        self.assertEqual(d["grafik-tasarimci"]["durum"], "calisiyor")
        self.assertEqual(d["grafik-tasarimci"]["son_gorev"]["gorev"], "Afiş")
        self.assertEqual(d["video-editoru"]["durum"], "bosta")  # 60 dk'dan eski "bitti"
        self.assertEqual(d["video-editoru"]["son_gorev"]["gorev"], "Kurgu")
        self.assertEqual(d["ajans-muduru"]["durum"], "bosta")

    def test_paralel_gorevler_ve_once_subagentstop(self):
        self.olaylar(
            {"zaman": zaman(3), "olay": "basla", "ajan": "grafik-tasarimci", "id": "x", "gorev": "Gönderi"},
            {"zaman": zaman(3), "olay": "basla", "ajan": "grafik-tasarimci", "id": "y", "gorev": "Story"},
            {"zaman": zaman(2), "olay": "bitir", "ajan": "grafik-tasarimci", "ozet": "SubagentStop"},
        )
        d = self.durum()["grafik-tasarimci"]
        self.assertEqual((d["durum"], d["paralel"]), ("calisiyor", 1))
        self.olaylar({"zaman": zaman(1), "olay": "bitir", "ajan": "grafik-tasarimci", "id": "x", "ozet": "geç"},
                     {"zaman": zaman(1), "olay": "bitir", "ajan": "grafik-tasarimci", "id": "y", "ozet": "bitti"})
        d = self.durum()["grafik-tasarimci"]
        self.assertEqual(d["durum"], "bitti")
        self.assertEqual(d["tamamlanan"], 2)

    def test_hata_ve_zaman_asimi(self):
        self.olaylar(
            {"zaman": zaman(4), "olay": "basla", "ajan": "ai-video-uretmeni", "id": "h", "gorev": "Prompt"},
            {"zaman": zaman(3), "olay": "hata", "ajan": "ai-video-uretmeni", "id": "h", "ozet": "API yok"},
            {"zaman": zaman(400), "olay": "basla", "ajan": "strateji-arastirmaci", "gorev": "Unutulmuş"},
        )
        d = self.durum()
        self.assertEqual(d["ai-video-uretmeni"]["durum"], "hata")
        self.assertEqual(d["strateji-arastirmaci"]["durum"], "bosta")
        self.assertEqual(d["strateji-arastirmaci"]["son_gorev"]["durum"], "zaman-asimi")

    def test_bozuk_satir_atlanir_bilinmeyen_ajan_raporlanir(self):
        yol = self.hafiza / "ofis" / "olaylar.jsonl"
        yol.parent.mkdir(parents=True)
        yol.write_text('{"olay": "basla", "ajan": "metin-yazari", "gorev": "x"}\n{yarim\n'
                       '{"olay": "basla", "ajan": "hayalet", "gorev": "y"}\n', encoding="utf-8")
        veri = ofis.ofis_durumu(AJANLAR, self.hafiza)
        self.assertEqual(veri["bilinmeyen_ajanlar"], ["hayalet"])
        self.assertEqual(veri["sayac"]["calisiyor"], 1)


class Hook(Yardimci):
    def calistir(self, girdi, *argv):
        return subprocess.run([sys.executable, str(OFIS_DURUM), *argv], input=json.dumps(girdi),
                              capture_output=True, text=True, cwd=self.tmp.name, timeout=20)

    def test_hook_akisi_ofise_yansir(self):
        ortak = {"cwd": self.tmp.name, "tool_name": "Agent", "tool_use_id": "toolu_1"}
        arac = {"subagent_type": "sanal-reklam-ajansi:metin-yazari", "description": "Kış sloganları",
                "prompt": "Proje: ajans-hafiza/projeler/2026-12-20-kis/ brief'ini oku ve slogan yaz."}
        r = self.calistir({**ortak, "hook_event_name": "PreToolUse", "tool_input": arac}, "hook")
        self.assertEqual((r.returncode, r.stdout), (0, ""))
        d = self.durum()["metin-yazari"]
        self.assertEqual(d["durum"], "calisiyor")
        self.assertEqual(d["son_gorev"]["gorev"], "Kış sloganları")
        self.assertEqual(d["son_gorev"]["proje"], "2026-12-20-kis")

        self.calistir({**ortak, "hook_event_name": "SubagentStop", "agent_type": "sanal-reklam-ajansi:metin-yazari",
                       "last_assistant_message": "5 slogan yazdım"}, "hook")
        self.calistir({**ortak, "hook_event_name": "PostToolUse", "tool_input": arac,
                       "tool_response": {"content": [{"type": "text", "text": "Bitti"}]}}, "hook")
        d = self.durum()["metin-yazari"]
        self.assertEqual(d["durum"], "bitti")
        self.assertEqual(d["tamamlanan"], 1)
        self.assertEqual(d["son_gorev"]["ozet"], "5 slogan yazdım")

    def test_alt_klasorden_ve_arka_plan_ajani(self):
        alt = self.hafiza / "projeler" / "p1"
        alt.mkdir(parents=True)
        ortak = {"cwd": str(alt), "tool_name": "Agent", "tool_use_id": "toolu_bg"}
        arac = {"subagent_type": "sanal-reklam-ajansi:strateji-arastirmaci", "description": "Trend taraması"}
        self.calistir({**ortak, "hook_event_name": "PreToolUse", "tool_input": arac}, "hook")
        # bayraksız otomatik arka plan: PostToolUse hemen gelir, ajan hâlâ çalışıyordur
        self.calistir({**ortak, "hook_event_name": "PostToolUse", "tool_input": arac,
                       "tool_response": {"status": "async_launched", "content": [
                           {"type": "text", "text": "Async agent launched successfully."}]}}, "hook")
        self.assertEqual(self.durum()["strateji-arastirmaci"]["durum"], "calisiyor")
        self.calistir({"cwd": str(self.hafiza), "hook_event_name": "SubagentStop",
                       "agent_type": "sanal-reklam-ajansi:strateji-arastirmaci",
                       "last_assistant_message": "Rapor hazır"}, "hook")
        d = self.durum()["strateji-arastirmaci"]
        self.assertEqual((d["durum"], d["son_gorev"]["ozet"]), ("bitti", "Rapor hazır"))

    def test_hook_baska_ajanlari_ve_bozuk_girdiyi_yok_sayar(self):
        self.calistir({"cwd": self.tmp.name, "hook_event_name": "PreToolUse",
                       "tool_input": {"subagent_type": "Explore", "description": "kod ara"}}, "hook")
        self.assertFalse((self.hafiza / "ofis").exists())
        r = subprocess.run([sys.executable, str(OFIS_DURUM), "hook"], input="bozuk", capture_output=True,
                           text=True, cwd=self.tmp.name, timeout=20)
        self.assertEqual(r.returncode, 0)

    def test_hafiza_yoksa_hook_yazmaz(self):
        with tempfile.TemporaryDirectory() as bos:
            alt = Path(bos) / "alt"
            alt.mkdir()
            self.calistir({"cwd": str(alt), "hook_event_name": "PreToolUse",
                           "tool_input": {"subagent_type": "sanal-reklam-ajansi:metin-yazari"}}, "hook")
            self.assertEqual([p.name for p in Path(bos).rglob("*")], ["alt"])

    def test_elle_kayit(self):
        r = subprocess.run([sys.executable, str(OFIS_DURUM), "basla", "--ajan", "ajans-muduru", "--gorev", "Plan",
                            "--hafiza", str(self.hafiza)], capture_output=True, text=True, timeout=20)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.durum()["ajans-muduru"]["durum"], "calisiyor")


class Sunucu(Yardimci):
    def test_api_ve_statik(self):
        self.olaylar({"zaman": zaman(1), "olay": "basla", "ajan": "metin-yazari", "gorev": "<b>x</b>"})
        ayar = server.argparse.Namespace(ajanlar=str(AJANLAR), hafiza=str(self.hafiza), bitti_dk=60,
                                         zaman_asimi_dk=180, demo=False, ayrintili=False)
        srv = server.ThreadingHTTPServer(("127.0.0.1", 0), server.isleyici_olustur(ayar))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            taban = f"http://127.0.0.1:{srv.server_address[1]}"
            veri = json.load(urllib.request.urlopen(taban + "/api/ofis"))
            self.assertEqual(veri["sayac"]["calisiyor"], 1)
            html = urllib.request.urlopen(taban + "/").read().decode()
            self.assertIn("PiXeL", html)
            for yol in ("/app.js", "/styles.css"):
                self.assertEqual(urllib.request.urlopen(taban + yol).status, 200)
            with self.assertRaises(urllib.error.HTTPError):
                urllib.request.urlopen(taban + "/api/yok")
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
