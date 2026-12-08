"""PiXeL v5 · 04 · "İlk selamı / ekran verir." — boş fuaye, sabah ışığı, kapıya karşı totem.

Çalıştır:  /home/user/skills/.venv-blender/bin/python sahne_04_ilk_selam.py -- x=540 y=675 ornek=64 cikti=/yol.png
Bütün geometri, malzeme, ışık ve kamera bu betikte; betik baştan çalışınca aynı kare çıkar.
Ölçek (metre) referans fotoğraflardan tahmindir (3d-referans tablosu); ürün özelliği değildir.
"""
import os
import sys

sys.path.insert(0, "/home/user/skills/plugins/sanal-reklam-ajansi/skills/cgi-render/scripts")
import pxlib as px  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Varyantlar (look-dev): safak=0 sabah güneşi (A) · safak=1 mavi saat, güneşsiz (B) ·
# safak=2 mavi saat + ufuktan ilk sıcak güneş (C, stil kilidi önerisi; varsayılan)
A = px.arg({"x": 540, "y": 675, "ornek": 64, "cikti": f"{KOK}/deneme/04_deneme.png",
            "blend": "", "poz": 0.0, "sis": 0.009, "gunes": 2.5, "ekran": 2.5, "mm": 50.0,
            "bakis": "AgX - Medium High Contrast", "cam_x": 0.0, "cam_z": 0.85, "tilt": 0.0,
            "totem_don": -35.0, "tx": 0.8, "ty": 3.6, "cam_y": -1.6, "kove": 0.0, "zemin_puruz": 0.55, "dis_guc": 10.0, "safak": 2, "portal": 35.0, "maske": 0.25, "bolge": ""})

px.sifirla()
px.cycles(ornek=A["ornek"], x=A["x"], y=A["y"], clamp_dolayli=6.0, sekme=(10, 4, 6, 8, 2))
px.renk_yonetimi(bakis=A["bakis"], pozlama=A["poz"])
px.dunya("#000000", 0.0)

# --- Malzemeler --------------------------------------------------------------------------------
mermer = px.mat_tas("mermer_zemin", renk1="#A59A89", renk2="#B9AF9E", damar="#7E7466",
                    damar_yogun=0.45, olcek=0.9, cilali=True, karo=(1.2, 0.6), derz="#6E6253",
                    derz_gen=0.0015, tohum=3.0, puruz=A["zemin_puruz"], gren_k=0.03)
ceviz = px.mat_ahsap("ceviz_panel", acik="#4A3322", koyu="#24170F", olcek=0.8, puruz=0.42,
                     yon="Z", kaplama=0.15, panel=(0.6, 3.0), derz="#070504", tohum=1.0)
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
px.kutu("zemin", (12, 16, 0.1), (0.5, 4.0, -0.05), mat=mermer, pah=0)
px.kutu("tavan", (12, 11.9, 0.1), (0.5, 1.95, 3.45), mat=tavan, pah=0)
# arka duvar: sol ceviz (başlık zemini), kapı boşluğu x∈[0.05, 2.05], sağ kireçtaşı
px.kutu("arka_sol", (5.6, 0.3, 3.4), (-2.2, Y_ARKA + 0.15, 0), mat=ceviz, pah=0.002, taban=True)
px.kutu("arka_ust", (2.0, 0.3, 0.9), (1.6, Y_ARKA + 0.15, 2.5), mat=ceviz, pah=0.002, taban=True)
px.kutu("arka_sag", (3.4, 0.3, 3.4), (4.3, Y_ARKA + 0.15, 0), mat=kirectasi, pah=0.002,
        taban=True)
px.kutu("sol_duvar", (0.3, 12, 3.4), (-3.2, 1.6, 0), mat=ceviz, pah=0, taban=True)
px.kutu("sag_duvar", (0.3, 12, 3.4), (5.6, 1.6, 0), mat=kirectasi, pah=0, taban=True)
# kapı: iki kanat, ince alüminyum kasa, cam
for i, x0 in enumerate((0.6, 1.6)):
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
px.kutu("paspas", (2.2, 1.2, 0.012), (1.6, Y_ARKA - 0.75, 0), mat=paspas, pah=0.004, taban=True)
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

# --- Totem ------------------------------------------------------------------------------------
icerik = f"{KOK}/icerik/totem-hosgeldiniz.png"
px.led_totem("totem", (A["tx"], A["ty"], 0), don_z=A["totem_don"], icerik=icerik, px=(256, 768),
             guc=A["ekran"], maske=A["maske"])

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
    px.alan_isigi("kapi_dolgu", (1.6, Y_ARKA - 0.05, 1.25), (1.6, 0.0, 1.0), guc=A["portal"],
                  boyut=(2.0, 2.5), k={0: 5600, 1: 11000, 2: 9000}[A["safak"]])
# pratik: sol ceviz duvarı ve arka duvarı yalayan sönük sıcak tavan kovesi (2700 K)
if A["kove"] > 0:
    px.alan_isigi("kove_sol", (-2.95, 2.5, 3.35), (-3.05, 2.5, 0.0), guc=A["kove"],
                  boyut=(0.06, 9.0), k=2700, yayilma=60)
    px.alan_isigi("kove_arka", (-3.2, Y_ARKA - 0.25, 3.35), (-3.2, Y_ARKA, 0.0), guc=A["kove"] * 0.6,
                  boyut=(3.6, 0.06), k=2700, yayilma=60)

# --- Kamera -----------------------------------------------------------------------------------
px.kamera_duz((A["cam_x"], A["cam_y"], A["cam_z"]), 0.0, A["tilt"], mm=A["mm"], fstop=4.0,
              odak=(A["tx"], A["ty"], 1.2))

blend = A["blend"] or None
BOLGE = tuple(float(v) for v in A["bolge"].split(",")) if A["bolge"] else None
px.render(A["cikti"], blend=blend, bolge=BOLGE)
