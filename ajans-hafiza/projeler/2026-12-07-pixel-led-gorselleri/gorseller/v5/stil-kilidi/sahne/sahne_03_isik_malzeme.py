"""PiXeL v5 · 03 · "Işık da bir / malzemedir." — revizyon 3 (inceleme-9).

Kahraman: 25×25 cm SMD LED modülü (64×64 LED), koyu taş plinth üstünde 45° geriye yaslı, kadrajın
%45–50'si. Önünde, ışığının içinde yarım daire yelpazede iki numune: cilalı Calacatta mermer (yüzünde
modülün piksel yansıması) ve fırçalı bazalt. Modülün camgöbeği ışığı plinthe ≥ 25 cm'lik havuz olarak
düşer. Fikir: ışık da sıradaki malzeme.

Çalıştır:  /home/user/skills/.venv-blender/bin/python sahne_03_isik_malzeme.py -- x=540 y=675 ornek=64 cikti=/yol.png
Ölçüler modelleme tahminidir, ürün özelliği değildir. (Revizyon 2 betiği: notlar.md'de.)
"""
import math
import os
import sys

sys.path.insert(0, "/home/user/skills/plugins/sanal-reklam-ajansi/skills/cgi-render/scripts")
import pxlib as px  # noqa: E402
import bpy  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = px.arg({"x": 540, "y": 675, "ornek": 64, "cikti": f"{KOK}/deneme/03r3_deneme.png",
            "blend": "", "poz": 0.0, "bakis": "AgX - Medium High Contrast",
            "modul": 1.6, "takviye": 22.0, "sicak": 1.2, "kontur": 2.0, "fon": 0.8, "sis": 0.0025,
            "mm": 100.0, "f": 4.0, "yuks": 20.0, "az": -6.0, "mesafe": 1.8, "sx": -0.19,
            "sy": 0.13, "mod_z": -8.0, "yaslanma": 45.0, "mermer_egim": 4.0, "havuz": 2.0, "bolge": "", "cekirdek": 0})

px.sifirla()
px.cycles(ornek=A["ornek"], x=A["x"], y=A["y"], clamp_dolayli=8.0, sekme=(12, 5, 8, 8, 2),
          cekirdek=A["cekirdek"])
px.renk_yonetimi(bakis=A["bakis"], pozlama=A["poz"])
px.dunya("#000000", 0.0)

H = 0.90
# --- Malzemeler --------------------------------------------------------------------------------
plinth_m = px.mat_bazalt("plinth_tas", taban="#1E2023", acik="#26282C", puruz=0.42, tohum=7.0,
                         olcek=0.8, parilti=0.25)
duvar_m = px.mat_siva("arka_siva", renk1="#0F1114", renk2="#181A1E", olcek=1.0, puruz=0.85)
mermer = px.mat_mermer("mermer", taban="#CDC9C2", bulut="#AFA9A0", tohum=2.6, olcek=1.8, puruz=0.035,
                        kaplama=1.0)
bazalt = px.mat_bazalt("bazalt", taban="#1C1E21", acik="#2A2C31", puruz=0.7, tohum=4.0, parilti=0.45)

# --- Mekân --------------------------------------------------------------------------------------
px.kutu("zemin", (8, 8, 0.1), (0, 0, -0.05), mat=px.mat_basit("zemin_m", "#08080A", 0.7), pah=0)
px.kutu("arka_duvar", (8, 0.2, 4), (0, 1.1, 0), mat=duvar_m, pah=0, taban=True)
px.kutu("plinth", (1.6, 0.9, H), (0.0, 0.05, 0), mat=plinth_m, pah=0.003, seg=4, taban=True)

# --- Modül (kahraman) ---------------------------------------------------------------------------
icerik = f"{KOK}/icerik/modul-64.png"
yas = math.radians(A["yaslanma"])
GOVDE = 0.018
zc = H + (0.125 * math.cos(yas) + (GOVDE + 0.002) * math.sin(yas))
MX, MY = 0.0, 0.12
kok = px.bos("modul_kok", (MX, MY, 0), (0, 0, A["mod_z"]))
mod = px.led_modul_pro("modul", gen=0.25, yuk=0.25, govde=GOVDE, cerceve=0.0035, icerik=icerik,
                       px=(64, 64), guc=A["modul"], konum=(0, 0, zc), don=(-A["yaslanma"], 0, 0),
                       takviye=A["takviye"], takviye_renk="#22C6E6", takviye_yayilma=160)
mod.parent = kok
# yüz: kesintisiz görüntü okuması için paket difüzörü geniş (hale), RGB üçlüsü yalnız 2× kırpımda
_yuz = bpy.data.objects["modul_yuz"]
_yuz.data.materials.clear()
_yuz.data.materials.append(px.mat_led_smd("modul_smd64", icerik, 64, 64, guc=A["modul"],
                                          paket=0.95, nokta=0.09, hale=0.93))
zt = H + 0.085
yf = (GOVDE + 0.002) / math.cos(yas) + (zt - zc) * math.tan(yas)
tk = px.kutu("takoz", (0.14, 0.07, zt - H), (0, yf + 0.036, H),
             mat=px.mat_basit("takoz_m", "#050506", 0.8), pah=0.001, taban=True)
tk.parent = kok

# --- Numuneler: modülün önünde, ışığının içinde yarım daire yelpaze -------------------------------
# mermer, cilalı üst yüzü modülü yansıtacak mesafede (ayna açısı ≈ kamera yüksekliği)
# arka kenarı ~2,8 cm yükseltilmiş (gizli takoz): cilalı yüz modülün ayna açısına girer
_mt = A["mermer_egim"]
px.kutu("n_mermer", (0.20, 0.20, 0.02), (-0.03, -0.045, H + 0.1 * math.sin(math.radians(_mt))),
        (_mt, 0, -10), mermer, pah=0.001, seg=3, taban=True)
# bazalt: sol arkada yaslı, yüzü modüle dönük; arkasında (kameradan gizli) siyah takoz
from mathutils import Euler, Vector  # noqa: E402
_bx, _by, _eg, _bz = -0.25, 0.16, 50.0, 48.0
_e = math.radians(_eg)
_bm = px.kutu("n_bazalt", (0.20, 0.20, 0.02),
              (_bx, _by, H + 0.1 * math.sin(_e) + 0.01 * math.cos(_e)), (_eg, 0, _bz), bazalt,
              pah=0.001, seg=3)
_geri = -(Euler((_e, 0, math.radians(_bz))).to_matrix() @ Vector((0, 0, 1)))
_tz = 0.045
_t = Vector((_bx, _by, H + 0.1 * math.sin(_e))) + _geri * 0.03
_t += Vector((_geri.x, _geri.y, 0)).normalized() * (0.1 * math.cos(_e) - 0.035)
px.kutu("bazalt_takoz", (0.07, 0.06, _tz), (_t.x, _t.y, H), (0, 0, _bz),
        px.mat_basit("btakoz_m", "#050506", 0.8), pah=0.001, taban=True)

# --- Işık ---------------------------------------------------------------------------------------
# modül = anahtar. Sıcak yalnız sol arkadan ince sıyırma (mermer kenarı ve damar kabartısı), ≤ %15.
px.alan_isigi("sicak_siyirma", (-1.1, 0.15, H + 0.10), (-0.1, -0.15, H), guc=A["sicak"],
              boyut=(0.1, 0.3), k=3100, yayilma=50)
px.alan_isigi("kontur", (0.85, 0.75, H + 0.45), (0.05, 0.15, H + 0.12), guc=A["kontur"],
              boyut=(0.08, 0.5), k=5600, yayilma=35)
if A["fon"] > 0:
    px.alan_isigi("fon", (0.15, 0.7, H + 0.05), (0.15, 1.1, H + 0.35), guc=A["fon"],
                  boyut=(0.5, 0.3), renk_="#5FA9B8", yayilma=100)
_yuzler = [o for o in bpy.data.objects if o.name.startswith("modul_yuz")]
# modülün plinthe düşen camgöbeği havuzu (≥ 25 cm): yerel alan ışığı, mermer hariç (yansıma temiz kalsın)
if A["havuz"] > 0:
    px.alan_isigi("havuz", (MX - 0.10, MY - 0.02, H + 0.26), (MX - 0.20, MY - 0.10, H), guc=A["havuz"],
                  boyut=(0.20, 0.08), renk_="#22C6E6", yayilma=45)
    px.isik_haric(bpy.data.objects["havuz"], _yuzler + [bpy.data.objects["n_mermer"]])
px.isik_haric(bpy.data.objects["sicak_siyirma"], _yuzler + [bpy.data.objects["plinth"],
                                                  bpy.data.objects["bazalt_takoz"]])
px.isik_haric(bpy.data.objects["kontur"], _yuzler + [bpy.data.objects["plinth"]])
if A["sis"] > 0:
    px.sis("sis", (2.4, 2.2, 2.2), (0, 0.0, 1.1), yogunluk=A["sis"], anizotropi=0.45)

# --- Kamera: 100 mm, ~20°, f/4, odak modülün ön yüzünde ------------------------------------------
bpy.context.view_layer.update()
odak = mod.matrix_world @ px.Vector((0, -0.004, -0.03))
hedef = (MX, MY - 0.12, H + 0.07)
yk, az = math.radians(A["yuks"]), math.radians(A["az"])
kam = (hedef[0] + A["mesafe"] * math.cos(yk) * math.sin(az),
       hedef[1] - A["mesafe"] * math.cos(yk) * math.cos(az),
       hedef[2] + A["mesafe"] * math.sin(yk))
px.kamera(kam, hedef, mm=A["mm"], fstop=A["f"], odak=tuple(odak), kaydirma=(A["sx"], A["sy"]))

BOLGE = tuple(float(v) for v in A["bolge"].split(",")) if A["bolge"] else None
px.render(A["cikti"], blend=A["blend"] or None, bolge=BOLGE)
