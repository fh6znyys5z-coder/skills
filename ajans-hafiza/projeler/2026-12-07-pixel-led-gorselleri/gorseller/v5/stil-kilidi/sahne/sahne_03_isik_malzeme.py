"""PiXeL v5 · 03 · "Işık da bir / malzemedir." — mimarın malzeme panosu: taş, meşe, fırçalanmış
metal ve bir LED modülü, koyu taş kaide üstünde. Modülün camgöbeği ışığı taşa ve meşeye düşer.

Çalıştır:  /home/user/skills/.venv-blender/bin/python sahne_03_isik_malzeme.py -- x=540 y=675 ornek=64 cikti=/yol.png
Ölçüler modelleme tahminidir (numune boyutu), ürün özelliği değildir.
"""
import math
import os
import sys

sys.path.insert(0, "/home/user/skills/plugins/sanal-reklam-ajansi/skills/cgi-render/scripts")
import pxlib as px  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = px.arg({"x": 540, "y": 675, "ornek": 64, "cikti": f"{KOK}/deneme/03_deneme.png",
            "blend": "", "poz": 0.0, "modul": 1.6, "softbox": 0.9, "mm": 85.0, "f": 5.6,
            "bakis": "AgX - Medium High Contrast", "cam_az": 14.0, "cam_z": 1.62,
            "cam_d": 1.7, "mod_don": 12.0, "yaslanma": 45.0, "takviye": 40.0, "maske": 1.0, "kontur": 3.0, "sis": 0.0035, "shift": 0.115, "fon": 0.45, "bolge": ""})

px.sifirla()
px.cycles(ornek=A["ornek"], x=A["x"], y=A["y"], clamp_dolayli=8.0, sekme=(12, 5, 6, 8, 2))
px.renk_yonetimi(bakis=A["bakis"], pozlama=A["poz"])
px.dunya("#000000", 0.0)

H = 0.95  # kaide üst yüzeyi

# --- Malzemeler -------------------------------------------------------------------------------
bazalt = px.mat_tas("bazalt_kaide", renk1="#141518", renk2="#1C1D21", damar="#2A2B30",
                    damar_yogun=0.25, olcek=4.0, puruz=0.42, tohum=2.0)
duvar = px.mat_beton("duvar_siva", renk1="#0E0F12", renk2="#15161A", olcek=1.2, puruz=0.9,
                     delik=0.15)
mermer = px.mat_tas("mermer_numune", renk1="#D9D6D0", renk2="#ECEAE6", damar="#77726D",
                    damar_yogun=0.7, olcek=2.2, cilali=True, puruz=0.12, tohum=5.0,
                    damar_gen=0.05, hale=0.25)
traverten = px.mat_tas("traverten", renk1="#C4B396", renk2="#D6C8AE", damar="#9C8A70",
                       damar_yogun=0.15, olcek=4.0, puruz=0.6, tohum=11.0, gozenek=1.6,
                       bant=0.7)
mese = px.mat_ahsap("mese_numune", acik="#D4B07F", koyu="#7E5832", olcek=2.0, puruz=0.48,
                    yon="X", kaplama=0.1, tohum=3.0)
alu = px.mat_firca_metal("alu_numune", "#C4C8CE", 0.24, 0.8, yon="Z")

# --- Mekân: koyu müze nişi ----------------------------------------------------------------------
px.kutu("zemin", (8, 8, 0.1), (0, 0, -0.05), mat=px.mat_basit("zemin_m", "#0B0B0C", 0.6), pah=0)
px.kutu("arka_duvar", (8, 0.2, 4), (0, 1.3, 0), mat=duvar, pah=0, taban=True)
px.kutu("kaide", (1.5, 0.55, H), (0, 0.15, 0), mat=bazalt, pah=0.004, seg=4, taban=True)

# --- Numuneler: malzeme panosu --------------------------------------------------------------
# Modül arkada hafif geriye yaslı durur, yüzü kameraya; taş, meşe ve metal numuneler önünde
# yelpaze gibi üst üste yatar: modülün ışığı üst yüzlerine (taş gözeneği, meşe damarı) düşer.
icerik = f"{KOK}/icerik/modul-desen.png"
MOD = (0.10, 0.22, H + 0.09)
px.led_modul("modul", gen=0.25, yuk=0.25, kalinlik=0.022, icerik=icerik, px=(64, 64),
             guc=A["modul"], maske=A["maske"], takviye=A["takviye"], konum=MOD, don=(-A["yaslanma"], 0, A["mod_don"]))
px.kutu("mermer", (0.24, 0.16, 0.02), (-0.24, 0.10, H), (0, 0, -8), mermer, pah=0.0015,
        seg=3, taban=True)
px.kutu("traverten", (0.22, 0.16, 0.03), (-0.04, -0.08, H), (0, 0, 14), traverten,
        pah=0.002, taban=True)
px.kutu("mese", (0.34, 0.09, 0.022), (0.04, -0.03, H + 0.03), (0, 0, -16), mese, pah=0.0015,
        seg=3, taban=True)
px.kutu("bazalt_karo", (0.16, 0.16, 0.02), (0.26, -0.10, H), (0, 0, -24),
        px.mat_tas("bazalt_karo_m", renk1="#2A2B2E", renk2="#36373B", damar="#4A4B50",
                   damar_yogun=0.1, olcek=10.0, puruz=0.6, tohum=9.0), pah=0.0015, taban=True)
px.silindir("alu_cubuk", 0.009, 0.30, (-0.02, -0.17, H + 0.009), (0, 90, 8), alu, 40, 0.0005)

# --- Işık ------------------------------------------------------------------------------------
# tek yumuşak tepe ışığı (softbox), hafif önde; müze vitrini düşüşü
px.alan_isigi("softbox", (-0.05, 0.75, H + 0.9), (-0.05, 0.0, H), guc=A["softbox"],
              boyut=(1.2, 0.5), k=4300, yayilma=70)
# arka-sağ ince kontur: numune kenarlarını ayırır (siluet)
if A["kontur"] > 0:
    px.alan_isigi("kontur", (0.9, 0.9, H + 0.5), (0.0, 0.1, H + 0.1), guc=A["kontur"],
                  boyut=(0.15, 0.8), k=4800, yayilma=40)
# fon ışığı: modülün arkasında duvara düşen yumuşak, soğuk-gri hale (siyah boşluk yerine ton)
if A["fon"] > 0:
    px.alan_isigi("fon", (0.15, 0.8, H + 0.05), (0.15, 1.2, H + 0.12), guc=A["fon"],
                  boyut=(0.4, 0.4), k=6500, yayilma=90)
if A["sis"] > 0:
    px.sis("sis", (3, 3, 2.5), (0, 0, 1.25), yogunluk=A["sis"], anizotropi=0.4)

# --- Kamera: 85 mm, kaide yüksekliğinin biraz üstünde, 3/4 -----------------------------------
az = math.radians(A["cam_az"])
hedef = (0.03, 0.03, H + 0.06)
kam = (hedef[0] + math.sin(az) * A["cam_d"], hedef[1] - math.cos(az) * A["cam_d"], A["cam_z"])
px.kamera(kam, hedef, mm=A["mm"], fstop=A["f"], odak=(0.02, 0.0, H + 0.04), kaydirma=(0.0, A["shift"]))

BOLGE = tuple(float(v) for v in A["bolge"].split(",")) if A["bolge"] else None
px.render(A["cikti"], blend=A["blend"] or None, bolge=BOLGE)
