"""PiXeL v5 · 04 · rev4 (inceleme-11): dış ≈ −3 stop (dis_guc 0.45), ekran 4.0, panel sızması 16 W.
04 · "İlk selamı / ekran verir." — boş fuaye, şafak, kapıya karşı totem.
Revizyon 2 (inceleme-7, not 5–6): ceviz dikey paneller (gölge derzli), 60×120 bej honlanmış
taş karolar, profilli cam kapı + hafif yansıma, odak dışı dış mekân (ağaç/bina silueti),
ürün kalitesinde totem (alüminyum çerçeve, modül ekleri, vida/fren), ekran ışığı zeminde havuz.

Çalıştır:  /home/user/skills/.venv-blender/bin/python sahne_04_ilk_selam.py -- x=540 y=675 ornek=64 cikti=/yol.png
Bütün geometri, malzeme, ışık ve kamera bu betikte; betik baştan çalışınca aynı kare çıkar.
Ölçek (metre) referans fotoğraflardan tahmindir (3d-referans tablosu); ürün özelliği değildir.
"""
import math
import os
import sys

sys.path.insert(0, "/home/user/skills/plugins/sanal-reklam-ajansi/skills/cgi-render/scripts")
import pxlib as px  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Varyantlar (look-dev): safak=0 sabah güneşi (A) · safak=1 mavi saat, güneşsiz (B) ·
# safak=2 mavi saat + ufuktan ilk sıcak güneş (C, stil kilidi önerisi; varsayılan)
A = px.arg({"x": 540, "y": 675, "ornek": 64, "cikti": f"{KOK}/deneme/04_deneme.png",
            "blend": "", "poz": 0.0, "sis": 0.0035, "gunes": 2.5, "ekran": 4.0, "mm": 50.0,
            "bakis": "AgX - Medium High Contrast", "cam_x": 0.0, "cam_z": 0.85, "tilt": 0.0,
            "totem_don": -35.0, "tx": 0.8, "ty": 3.6, "cam_y": -1.6, "kove": 0.0, "zemin_puruz": 0.55, "dis_guc": 0.45, "safak": 2, "portal": 14.0, "maske": 0.25, "bolge": "", "kapi_dx": 0.4, "agac": 0,
            "takviye": 0.0, "yay": 160.0, "havuz": 25.0, "panel_isik": 16.0, "panel_yay": 40.0, "kontur": 6.0})

px.sifirla()
px.cycles(ornek=A["ornek"], x=A["x"], y=A["y"], clamp_dolayli=6.0, sekme=(10, 4, 6, 8, 2))
px.renk_yonetimi(bakis=A["bakis"], pozlama=A["poz"])
px.dunya("#000000", 0.0)

# --- Malzemeler --------------------------------------------------------------------------------
karo_m = px.mat_traverten("karo_tas", renk1="#B5A68E", renk2="#C9BCA6", koyu="#A2927A",
                          puruz=A["zemin_puruz"], gozenek=0.45, dolgulu=True, yon="X",
                          rastgele=3.0, tohum=1.0, bant=0.5)
ceviz = px.mat_ceviz("ceviz_panel", acik="#6E472A", koyu="#1C1009", puruz=0.42)
kirectasi = px.mat_tas("kirectasi", renk1="#9C9384", renk2="#AFA796", damar="#8A8273",
                       damar_yogun=0.15, olcek=1.5, puruz=0.55, karo=(1.2, 0.8), derz="#5D574D",
                       derz_gen=0.0015, tohum=7.0)
tavan = px.mat_basit("tavan", "#2A2826", 0.85)
cerceve = px.mat_firca_metal("kapi_cerceve", "#3A3C40", 0.35, 0.4, yon="Z")
cam = px.mat_cam("kapi_cam", "#DDE6E4")
dis = px.mat_emisyon("dis_mekan", "#FFE7C4", A["dis_guc"])
# dış mekân gökyüzü: yukarı doğru açılan gradyan (düz beyaz dikdörtgen CG gibi durur)
_m, _nt = dis, dis.node_tree
_e = [n for n in _nt.nodes if n.type == "EMISSION"][0]
_tc = px.D(_nt, "ShaderNodeTexCoord", -800, 0)
_sep = px.D(_nt, "ShaderNodeSeparateXYZ", -600, 0)
px.B(_nt, (_tc, "UV"), (_sep, "Vector"))
_cr = px.D(_nt, "ShaderNodeValToRGB", -400, 0)
_cr.color_ramp.elements[0].position = 0.27 if A["safak"] == 2 else 0.25
_cr.color_ramp.elements[0].color = px.hex_lin({0: "#C9B9A0", 1: "#3A5A8C", 2: "#F0A860"}[A["safak"]])
_cr.color_ramp.elements[1].position = 0.42 if A["safak"] == 2 else 0.75
_cr.color_ramp.elements[1].color = px.hex_lin({0: "#FFF1DC", 1: "#9DB8DE", 2: "#6F93C8"}[A["safak"]])
px.B(_nt, (_sep, "Y"), (_cr, "Fac"))
px.B(_nt, (_cr, "Color"), (_e, "Color"))
paspas = px.mat_basit("paspas", "#151515", 0.95)

# --- Mekân ------------------------------------------------------------------------------------
Y_ARKA = 7.6
# zemin: 60×120 karolar (uzun kenar X), 3 mm derz; görünür alanın dışı düz koyu taban
px.karo_zemin("karo", -3.05, 5.45, -1.8, Y_ARKA, karo=(1.2, 0.6), derz=0.003, mat=karo_m,
              derz_mat=px.mat_basit("derz", "#6A5F51", 0.9))
px.kutu("zemin_alt", (14, 18, 0.1), (0.5, 4.0, -0.13), mat=px.mat_basit("zemin_alt_m", "#0A0A0A", 0.9), pah=0)
px.kutu("tavan", (12, 11.9, 0.1), (0.5, 1.95, 3.45), mat=tavan, pah=0)
# arka duvar: sol ceviz (başlık zemini), kapı boşluğu x∈[0.05, 2.05], sağ kireçtaşı
# sol: ceviz dikey paneller, 25 mm gölge derzi (gerçek geometri, derz dibi siyah)
KX = A["kapi_dx"]  # kapı açıklığının x kayması (totem sol kenarı kapı kasasını örtsün)
px.panel_duvar("ceviz_duvar", -3.05, 0.55 + KX, 0.0, 3.4, Y_ARKA, panel=0.6, derz=0.025,
               derinlik=0.03, mat=ceviz, arka_mat=px.mat_basit("derz_dip", "#040303", 0.9))
px.kutu("arka_ust", (2.3, 0.3, 0.9), (1.6 + KX, Y_ARKA + 0.15, 2.5), mat=px.mat_basit("kapi_ustu", "#141210", 0.8), pah=0.002, taban=True)
px.kutu("arka_sag", (3.4, 0.3, 3.4), (4.3, Y_ARKA + 0.15, 0), mat=kirectasi, pah=0.002,
        taban=True)
px.kutu("sol_duvar", (0.3, 12, 3.4), (-3.2, 1.6, 0), mat=px.mat_basit("sol_duvar_m", "#120D09", 0.7), pah=0, taban=True)
px.kutu("sag_duvar", (0.3, 12, 3.4), (5.6, 1.6, 0), mat=kirectasi, pah=0, taban=True)
# kapı: iki kanat, ince alüminyum kasa, cam
for i, x0 in enumerate((0.6 + KX, 1.6 + KX)):
    xc = x0 + 0.5
    px.kutu(f"kanat{i}_sol", (0.05, 0.06, 2.5), (x0 + 0.025, Y_ARKA, 0), mat=cerceve, pah=0.002,
            taban=True)
    px.kutu(f"kanat{i}_sag", (0.05, 0.06, 2.5), (x0 + 0.975, Y_ARKA, 0), mat=cerceve, pah=0.002,
            taban=True)
    px.kutu(f"kanat{i}_ust", (1.0, 0.06, 0.06), (xc, Y_ARKA, 2.44), mat=cerceve, pah=0.002,
            taban=True)
    px.kutu(f"kanat{i}_alt", (1.0, 0.06, 0.12), (xc, Y_ARKA, 0.0), mat=cerceve, pah=0.002,
            taban=True)
    px.kutu(f"kanat{i}_kol", (0.03, 0.05, 0.6), (x0 + (0.9 if i == 0 else 0.1), Y_ARKA - 0.06,
                                                  0.85), mat=cerceve, pah=0.005, taban=True)
    g = px.kutu(f"kanat{i}_cam", (0.9, 0.012, 2.32), (xc, Y_ARKA, 0.12), mat=cam, pah=0,
                taban=True)
    g.visible_shadow = False
# kapı kasası (dış profil 80×100 mm) ve cam çıtaları: kasa profili kadrajda okunur
for _n, _b, _k in (("kasa_sol", (0.08, 0.10, 2.56), (0.56 + KX, Y_ARKA, 0)),
                   ("kasa_sag", (0.08, 0.10, 2.56), (2.64 + KX, Y_ARKA, 0)),
                   ("kasa_ust", (2.16, 0.10, 0.08), (1.6 + KX, Y_ARKA, 2.5))):
    px.kutu(_n, _b, _k, mat=cerceve, pah=0.003, seg=2, taban=True)
for i, x0 in enumerate((0.6 + KX, 1.6 + KX)):
    for _n, _b, _k in (("cita_sol", (0.012, 0.02, 2.32), (x0 + 0.056, Y_ARKA - 0.012, 0.12)),
                       ("cita_sag", (0.012, 0.02, 2.32), (x0 + 0.944, Y_ARKA - 0.012, 0.12)),
                       ("cita_ust", (0.9, 0.02, 0.012), (x0 + 0.5, Y_ARKA - 0.012, 2.404))):
        px.kutu(f"kanat{i}_{_n}", _b, _k, mat=cerceve, pah=0.001, taban=True)
px.kutu("paspas", (2.2, 1.2, 0.012), (1.6 + KX, Y_ARKA - 0.75, 0), mat=paspas, pah=0.004, taban=True)
# dış mekân: aşırı pozlanmış sabah (yalnız kapıdan görünür)
d = px.duzlem("dis", 30, 14, (1.0, Y_ARKA + 8, 4), (90, 0, 0), dis)
d.visible_shadow = False
# balkon korkuluğu (referans: kapının dışında metal korkuluk) — siluet
_kor = px.mat_toz_boya("korkuluk", "#1A1A1C", 0.5)
px.kutu("korkuluk_ust", (6.0, 0.05, 0.04), (1.6, Y_ARKA + 1.6, 1.05), mat=_kor, pah=0.003)
px.kutu("korkuluk_alt", (6.0, 0.04, 0.03), (1.6, Y_ARKA + 1.6, 0.12), mat=_kor, pah=0.003)
for _i in range(40):
    px.kutu(f"korkuluk_{_i}", (0.016, 0.016, 0.95), (-1.4 + _i * 0.15, Y_ARKA + 1.6, 0.12), mat=_kor,
            pah=0, taban=True)
# uzak tepe silueti (bulanık, pus)
_tepe = px.mat_emisyon("tepe", {0: "#C9BBA6", 1: "#2E4A72", 2: "#1A2438"}[A["safak"]],
                       A["dis_guc"] * (0.12 if A["safak"] == 2 else 0.45))
px.duzlem("tepe", 30, 2.2, (-1.0, Y_ARKA + 7.5, 1.0 - (0.75 if A["safak"] == 2 else 0.0)), (90, 0, -4), _tepe).visible_shadow = False
px.kutu("dis_zemin", (30, 8, 0.1), (1.0, Y_ARKA + 4.2, -0.05),
        mat=px.mat_basit("dis_zemin_m", "#8A8070", 0.8), pah=0)
# odak dışı dış mekân: ağaç ve bina siluetleri (şafakta karşı ışık; gölge düşürmezler)
import bpy  # noqa: E402
_agac = px.mat_basit("agac", "#1C2A26", 0.8)
_bina = px.mat_basit("bina", "#2B3240", 0.7)
_pencere = px.mat_emisyon("pencere", "#FFC27A", 3.0)
def _kure(ad, r, konum, mat):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=konum)
    o = bpy.context.active_object
    o.name = ad
    o.data.materials.append(mat)
    o.visible_shadow = False
    return o
_agaclar = [(3.2, 11.0, 2.7, 0.75), (3.75, 11.4, 3.2, 0.6), (2.75, 11.5, 3.3, 0.5), (0.95, 11.2, 3.0, 0.6)]
for _i, (_x, _y, _z, _r) in enumerate(_agaclar if A["agac"] else []):
    # taç: küçük kürelerden düzensiz küme (yaprak kütlesi siluetinin kenarı tırtıklı olsun)
    import random as _rnd
    _rnd.seed(11 + _i)
    for _j in range(14):
        _a, _b = _rnd.uniform(0, 6.283), _rnd.uniform(-1.2, 1.2)
        _rr = _r * _rnd.uniform(0.3, 0.55)
        _d = _r * _rnd.uniform(0.2, 0.75)
        _kure(f"agac_tac{_i}_{_j}", _rr, (_x + _d * math.cos(_a), _y + _d * math.sin(_a) * 0.6,
                                         _z + _d * 0.6 * _b), _agac)
for _i, (_x, _y, _h) in enumerate([(3.3, 11.1, 2.2), (0.95, 11.2, 2.5)] if A["agac"] else []):
    px.silindir(f"agac_govde{_i}", 0.11, _h, (_x, _y, _h / 2), mat=_agac).visible_shadow = False
for _i, (_x0, _x1, _y, _h) in enumerate([(1.6, 7.6, 15.3, 1.6)]):
    _o = px.kutu(f"bina{_i}", (_x1 - _x0, 1.0, _h), ((_x0 + _x1) / 2, _y, 0), mat=_bina, pah=0,
                 taban=True)
    _o.visible_shadow = False
    for _c in range(int((_x1 - _x0) // 0.5)):
        if _c % 3 != 1:
            _w = px.duzlem(f"pencere{_i}_{_c}", 0.22, 0.3,
                           (_x0 + 0.3 + _c * 0.5, _y - 0.51, 0.95), (90, 0, 0), _pencere)
            _w.visible_shadow = False

# --- Totem ------------------------------------------------------------------------------------
icerik = f"{KOK}/icerik/totem-hosgeldiniz.png"
px.led_totem_pro("totem", (A["tx"], A["ty"], 0), don_z=A["totem_don"], icerik=icerik,
                 px=(256, 768), guc=A["ekran"], maske=A["maske"], ek=(4, 12), modul_sapma=0.025, piksel_sapma=0.08,
                 derinlik=0.055, cerceve_renk="#2B2E33", govde_renk="#1A1C20", govde_metal=0.85,
                 ek_gen=0.7,
                 takviye=A["takviye"], takviye_renk="#5A6CF0", takviye_hacim=False,
                 takviye_yayilma=A["yay"])

# --- Işık ---------------------------------------------------------------------------------------
if A["safak"] == 1:
    A["gunes"] = 0.0
if A["gunes"] > 0:
    px.gunes("gunes", (-0.2, -1.0, -0.50), guc=A["gunes"], aci=1.0,
             k=(2600 if A["safak"] == 2 else 4300))
if A["sis"] > 0:
    px.sis("sis", (8.0, 10.0, 3.4), (0.5, 3.0, 1.7), yogunluk=A["sis"], anizotropi=0.7,
           gurultu=0.6, gurultu_olcek=0.6)

# kapı açıklığından içeri yumuşak gökyüzü dolgusu (pencere portalı gibi): duvarlara düşük kontrastlı geçiş
if A["portal"] > 0:
    px.alan_isigi("kapi_dolgu", (1.6 + KX, Y_ARKA - 0.05, 1.25), (1.6 + KX, 0.0, 1.0), guc=A["portal"],
                  boyut=(2.0, 2.5), k={0: 5600, 1: 11000, 2: 9000}[A["safak"]])
# pratik: sol ceviz duvarı ve arka duvarı yalayan sönük sıcak tavan kovesi (2700 K)
if A["kove"] > 0:
    px.alan_isigi("kove_sol", (-2.95, 2.5, 3.35), (-3.05, 2.5, 0.0), guc=A["kove"],
                  boyut=(0.06, 9.0), k=2700, yayilma=60)
    px.alan_isigi("kove_arka", (-3.2, Y_ARKA - 0.25, 3.35), (-3.2, Y_ARKA, 0.0), guc=A["kove"] * 0.6,
                  boyut=(3.6, 0.06), k=2700, yayilma=60)

# ekranın zemine düşen havuzu: ekranın alt yarısından öne-aşağı bakan, kameraya görünmez yumuşak
# kaynak (renk: içerik ortalaması mavi-mor). Totem önünde ~1–1,5 m'de söner, güneş lekesine karışır.
if A["havuz"] > 0:
    _r = math.radians(A["totem_don"])
    def _yerel(x, y, z):
        return (A["tx"] + x * math.cos(_r) - y * math.sin(_r),
                A["ty"] + x * math.sin(_r) + y * math.cos(_r), z)
    _hv = px.alan_isigi("ekran_havuz", _yerel(0, -0.08, 0.75), _yerel(0, -1.0, 0.0),
                        guc=A["havuz"], boyut=(0.6, 0.5), renk_="#5A62F0", yayilma=130)
    _hv.visible_glossy = False

# kasa yan profili: kapı tarafından gelen dikey ince kontur -> 55 mm metal yan yüzde parlak şerit
_rr = math.radians(A["totem_don"])
# ayna yönü: yan yüz normali n=Rz(don)·(1,0), görüş v=kameraya; ışık r=2(n·v)n−v yönünde
_n = (math.cos(_rr), math.sin(_rr))
_v = (A["cam_x"] - A["tx"], A["cam_y"] - A["ty"])
_vl = math.hypot(*_v); _v = (_v[0] / _vl, _v[1] / _vl)
_d = _n[0] * _v[0] + _n[1] * _v[1]
_rx, _ry = 2 * _d * _n[0] - _v[0], 2 * _d * _n[1] - _v[1]
_kx, _ky = A["tx"] + 1.5 * _rx, A["ty"] + 1.5 * _ry
_kl = px.alan_isigi("kasa_kontur", (_kx, _ky, 1.3), (A["tx"], A["ty"], 1.2), guc=A["kontur"],
                    boyut=(0.08, 2.0), k=6500, yayilma=30)
# kapı ışığının yana sızması: kapı kasasının iç yüzünden ceviz panelleri yalayan sönük, soğuk ışık
if A["panel_isik"] > 0:
    _pi = px.alan_isigi("panel_sizma", (1.45, Y_ARKA - 1.4, 1.5), (0.45, Y_ARKA, 1.3),
                        guc=A["panel_isik"], boyut=(0.2, 1.6), renk_="#6C74F2", yayilma=A["panel_yay"])

# --- Kamera -----------------------------------------------------------------------------------
px.kamera_duz((A["cam_x"], A["cam_y"], A["cam_z"]), 0.0, A["tilt"], mm=A["mm"], fstop=4.0,
              odak=(A["tx"], A["ty"], 1.2))

blend = A["blend"] or None
BOLGE = tuple(float(v) for v in A["bolge"].split(",")) if A["bolge"] else None
px.render(A["cikti"], blend=blend, bolge=BOLGE)
