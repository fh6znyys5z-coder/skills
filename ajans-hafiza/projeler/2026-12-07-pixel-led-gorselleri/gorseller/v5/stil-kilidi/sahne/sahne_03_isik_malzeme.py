"""PiXeL v5 · 03 · "Işık da bir / malzemedir." — revizyon 4 (inceleme-11): malzeme + ışık turu.
rev4: sıcak sıyırma kapalı (sicak=0); mermer düz ve plinthe oturuk (egim 0, z ofseti 0, y -0,09),
albedo #E8E4DC, gri damar (tohum 7.3, yogun 2.2), pürüz 0,06 + cila 1,0 -> modül hücreleri yansır;
modül takviyesi numunelerden çıkarıldı (bazalttaki yuvarlak leke); bazalt fırçalı anizotropik
(mat_bazalt_firca), sağdan yayınık tarama ışığı; mermere sönük nötr 6000 K tepe.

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
            "modul": 1.6, "takviye": 22.0, "sicak": 0.0, "notr": 0.3, "m_cam": 0.0, "b_isik": 2.0, "kontur": 2.0, "fon": 0.8, "sis": 0.0025,
            "mm": 100.0, "f": 4.0, "yuks": 20.0, "az": -6.0, "mesafe": 1.8, "sx": -0.19,
            "sy": 0.13, "mod_z": -8.0, "yaslanma": 45.0, "mermer_egim": 0.0, "havuz": 2.0, "bolge": "", "cekirdek": 0,
            "m_tohum": 7.3, "m_olcek": 1.0, "m_y": -0.09, "b_p0": 0.6, "b_spec": 0.15})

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
# rev4 (inceleme-11): kırık beyaz sıcak albedo, gri damar + dallanma + gri bulut, cila 0,07
mermer = px.mat_mermer("mermer", taban="#E8E4DC", bulut="#B9B5AE", damar="#55534F", hale_renk="#A8A49D",
                        altin="#8E8B86", tohum=A["m_tohum"], olcek=A["m_olcek"], puruz=0.06, kaplama=1.0,
                        yogun=2.2, sss=0.08)


def mat_bazalt_firca(ad):
    """Fırçalı bazalt (rev4): koyu gri taş, yüz ve kenar aynı; yerel X yönünde ince fırça çizgileri
    (uzatılmış gürültü -> tümsek + pürüz), anizotropik parlama; zımpara taneciği yok."""
    m, nt = px._yeni_malzeme(ad)
    v = px._vk(nt, (1, 1, 1), 0, -1900, 0, (4.0, 1.3, 2.2))
    vf = px._vk(nt, (3.0, 900.0, 900.0), 0, -1900, -500, (4.0, 1.3, 2.2))
    fc = px._gur(nt, vf, 1.0, 3, 0.6, 0, -1100, -500)
    fc2 = px._gur(nt, px._vk(nt, (1.2, 140.0, 140.0), 0, -1900, -800), 1.0, 2, 0.5, 0, -1100, -800)
    bk = px._gur(nt, v, 9.0, 4, 0.55, 0, -1100, 300)
    c = px._karis(nt, px._mr(nt, bk.outputs["Fac"], 0.35, 0.7, 0.0, 1.0), "#1F2124", "#292B2F", -800, 300)
    c = px._karis(nt, px._mr(nt, fc.outputs["Fac"], 0.3, 0.7, 0.0, 0.6), c, "#3A3C41", -600, 300)
    pr = px._mr(nt, fc.outputs["Fac"], 0.2, 0.8, A["b_p0"], A["b_p0"] + 0.22, -600, -300)
    pr = px._math(nt, "ADD", pr, px._math(nt, "MULTIPLY", px._math(nt, "SUBTRACT", fc2.outputs["Fac"], 0.5), 0.12))
    h = px._math(nt, "ADD", fc.outputs["Fac"], px._math(nt, "MULTIPLY", fc2.outputs["Fac"], 0.5), -400, -600)
    n = px._tumsek(nt, h, 0.6, 0.0006, None, -200, -600)
    tg = px.D(nt, "ShaderNodeTangent", -200, -900, direction_type="RADIAL", axis="X")
    p = px._bsdf(nt, c, pr, n, x=200, Anisotropic=0.5, Specular_IOR_Level=A["b_spec"])
    nt.links.new(tg.outputs[0], p.inputs["Tangent"])
    return m


bazalt = mat_bazalt_firca("bazalt")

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
px.kutu("n_mermer", (0.20, 0.20, 0.02), (-0.03, A["m_y"], H + 0.1 * math.sin(math.radians(_mt))),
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
# rev4: modül takviyesi numunelere düşmez (bazalttaki yuvarlak leke); onların yerine:
_mer, _baz = bpy.data.objects["n_mermer"], bpy.data.objects["n_bazalt"]
_mod_hepsi = [o for o in bpy.data.objects if o.type == "MESH" and (o.name.startswith("modul") or o.name == "takoz")]
px.isik_haric(bpy.data.objects["modul_takviye"], [_mer, _baz])
# bazalt: modül yönünden (sağdan) sıyıran ince uzun kaynak -> sağ kenardan sola sönen gradyan
if A["b_isik"] > 0:
    px.alan_isigi("bazalt_tarama", (-0.06, 0.10, H + 0.16), (-0.30, 0.20, H + 0.10), guc=A["b_isik"],
                  boyut=(0.03, 0.22), renk_="#22C6E6", yayilma=40)
    bpy.data.objects["bazalt_tarama"].visible_glossy = False  # yalnız yayınık gradyan, metal parlaması değil
    px.isik_haric(bpy.data.objects["bazalt_tarama"], _mod_hepsi + [bpy.data.objects["plinth"], _mer])
# mermer: nötr tepe softbox (gri ton) + modül yönünden sönük camgöbeği
if A["notr"] > 0:
    px.alan_isigi("mermer_notr", (-0.25, -0.35, H + 0.75), (-0.03, -0.05, H), guc=A["notr"],
                  boyut=(0.6, 0.4), k=6000, yayilma=60)
    bpy.data.objects["mermer_notr"].visible_glossy = False
    px.isik_haric(bpy.data.objects["mermer_notr"], _mod_hepsi + [bpy.data.objects["plinth"], _baz])
if A["m_cam"] > 0:
    px.alan_isigi("mermer_cam", (0.02, 0.07, H + 0.15), (-0.03, -0.05, H), guc=A["m_cam"],
                  boyut=(0.22, 0.15), renk_="#22C6E6", yayilma=90)
    bpy.data.objects["mermer_cam"].visible_glossy = False
    px.isik_haric(bpy.data.objects["mermer_cam"], _mod_hepsi + [bpy.data.objects["plinth"], _baz])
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
