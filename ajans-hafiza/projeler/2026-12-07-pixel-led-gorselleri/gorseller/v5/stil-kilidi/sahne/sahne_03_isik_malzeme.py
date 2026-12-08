"""PiXeL v5 · 03 · "Işık da bir / malzemedir." — revizyon 2 (inceleme-7, notlar 1–4).

Mimarın malzeme sırası: koyu honlanmış taş plinth üstünde aynı formatta dört numune
(20×20×2 cm; soldan sağa traverten · meşe · mermer · bazalt) ve sıranın beşinci "numunesi" olarak
25×25 cm SMD LED modülü (sağ arkada, 45° geriye yaslı). Modülün camgöbeği ışığı numunelerin üst
yüzünü sıyırır ve sola doğru düşerek sıcak sıyırma ışığına geçer: ışık da sıradaki bir malzemedir.

Çalıştır:  /home/user/skills/.venv-blender/bin/python sahne_03_isik_malzeme.py -- x=540 y=675 ornek=64 cikti=/yol.png
Ölçüler modelleme tahminidir (numune ve modül boyutu brief'ten), ürün özelliği değildir.
"""
import math
import os
import sys

sys.path.insert(0, "/home/user/skills/plugins/sanal-reklam-ajansi/skills/cgi-render/scripts")
import pxlib as px  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = px.arg({"x": 540, "y": 675, "ornek": 64, "cikti": f"{KOK}/deneme/03r_deneme.png",
            "blend": "", "poz": 0.0, "bakis": "AgX - Medium High Contrast",
            "modul": 1.0, "takviye": 150.0, "sicak": 9.0, "sicak_k": 3100, "ust": 0.25,
            "fon": 1.5, "on": 0.8, "kontur": 2.5, "sis": 0.0025,
            "mm": 100.0, "f": 5.6, "yuks": 21.0, "az": 3.0, "mesafe": 3.95, "shift": 0.1,
            "sx": -0.045, "mod_z": -18.0, "yaslanma": 45.0, "bolge": "", "cekirdek": 0})

px.sifirla()
px.cycles(ornek=A["ornek"], x=A["x"], y=A["y"], clamp_dolayli=8.0, sekme=(12, 5, 6, 8, 2),
          cekirdek=A["cekirdek"])
px.renk_yonetimi(bakis=A["bakis"], pozlama=A["poz"])
px.dunya("#000000", 0.0)

H = 0.90          # plinth üst yüzü
T = 0.02          # numune kalınlığı
S = 0.20          # numune kenarı

# --- Malzemeler --------------------------------------------------------------------------------
plinth_m = px.mat_bazalt("plinth_tas", taban="#24262A", acik="#2C2E33", puruz=0.45, tohum=7.0,
                         olcek=0.8, parilti=0.25)
duvar_m = px.mat_siva("arka_siva", renk1="#0F1114", renk2="#181A1E", olcek=1.0, puruz=0.85)
trav = px.mat_traverten("traverten", tohum=3.0, yon="X")
mese = px.mat_mese("mese", acik="#C98B62", koyu="#87533A", tohum=2.0, yon="X")
mermer = px.mat_mermer("mermer", tohum=2.6)
bazalt = px.mat_bazalt("bazalt", puruz=0.55, tohum=4.0)

# --- Mekân: koyu sıva niş, plinth ---------------------------------------------------------------
px.kutu("zemin", (8, 8, 0.1), (0, 0, -0.05), mat=px.mat_basit("zemin_m", "#08080A", 0.7), pah=0)
px.kutu("arka_duvar", (8, 0.2, 4), (0, 0.95, 0), mat=duvar_m, pah=0, taban=True)
px.kutu("plinth", (1.50, 0.62, H), (0.02, 0.03, 0), mat=plinth_m, pah=0.003, seg=4, taban=True)

# --- Sıra: dört numune + modül, hafif çapraz kademeli dizi -------------------------------------
ADIM_X, ADIM_Y = 0.212, 0.02
X0, Y0 = -0.40, -0.12
numuneler = [("n1_traverten", trav), ("n2_mese", mese), ("n3_mermer", mermer),
             ("n4_bazalt", bazalt)]
for i, (ad, mt) in enumerate(numuneler):
    px.kutu(ad, (S, S, T), (X0 + i * ADIM_X, Y0 + i * ADIM_Y, H), (0, 0, 0), mt, pah=0.001,
            seg=3, taban=True)

# Modül: 45° geriye yaslı; arka-alt gövde kenarı plinthe basar, arkasında görünmez siyah takoz.
icerik = f"{KOK}/icerik/modul-smd-24.png"
yas = math.radians(A["yaslanma"])
GOVDE = 0.018
# en alçak nokta: gövde arka-alt kenarı (yerel y = govde+0.002, z = -0.125)
zc = H + (0.125 * math.cos(yas) + (GOVDE + 0.002) * math.sin(yas))
MX, MY = X0 + 3 * ADIM_X + 0.10, Y0 + 3 * ADIM_Y + 0.25
kok = px.bos("modul_kok", (MX, MY, 0), (0, 0, A["mod_z"]))
mod = px.led_modul_pro("modul", gen=0.25, yuk=0.25, govde=GOVDE, cerceve=0.0035,
                       icerik=icerik, px=(24, 24), guc=A["modul"], konum=(0, 0, zc),
                       don=(-A["yaslanma"], 0, 0), takviye=A["takviye"],
                       takviye_renk="#22C6E6")
mod.parent = kok
# takoz: ön-üst kenarı modül arka yüzüne değer (plinth üstünde, modülün arkasında gizli)
zt = H + 0.085
# modül arka yüzü (yerel y = govde+.002) dünyada: y = g/cos(yas) + (z - zc)*tan(yas)  [Rx(-yas)]
yf = (GOVDE + 0.002) / math.cos(yas) + (zt - zc) * math.tan(yas)
tk = px.kutu("takoz", (0.14, 0.07, zt - H), (0, yf + 0.035 + 0.001, H),
             mat=px.mat_basit("takoz_m", "#050506", 0.8), pah=0.001, taban=True)
tk.parent = kok

# --- Işık -----------------------------------------------------------------------------------
# 1) Modülün kendi emisyonu + görünmez takviye (yukarıda, ekran yönünde): camgöbeği, sağdan sola düşer.
# 2) Sıcak sıyırma ışığı: solda, plinth seviyesine çok yakın, küçük kaynak -> traverten gözeneği
#    ve meşe damarı gölge atar. Sağa doğru zayıflar (modül ışığı ile ~40/60 dengesi).
px.alan_isigi("sicak_siyirma", (-1.55, -0.05, H + 0.11), (-0.2, 0.0, H), guc=A["sicak"],
              boyut=(0.12, 0.35), k=A["sicak_k"], yayilma=60)
# 3) Çok sönük üst dolgu: plinth ön pahını ve numune kenarlarını çizer, siyahları kırmaz.
if A["ust"] > 0:
    px.alan_isigi("ust_dolgu", (0.0, -0.6, H + 1.4), (0.0, 0.0, H), guc=A["ust"],
                  boyut=(1.6, 0.5), k=5200, yayilma=50)
# 4) Plinth ön yüzü: üstten sıyıran sönük galeri ışığı (ön pah çizgisi + aşağı doğru sönen ton)
if A["on"] > 0:
    # kaynak plinth üst düzleminin ALTINDA: üst yüzü aydınlatamaz, yalnız ön yüzde aşağı sönen ton
    px.alan_isigi("on_yuz", (0.0, -1.3, H - 0.06), (0.0, -0.28, H - 0.30), guc=A["on"],
                  boyut=(1.8, 0.1), k=4800, yayilma=40)
# 5) Kontur: sağ arkadan ince şerit; modülün alüminyum kasasını ve gövde kalınlığını çizer.
if A["kontur"] > 0:
    px.alan_isigi("kontur", (0.95, 0.75, H + 0.40), (0.45, 0.25, H + 0.10), guc=A["kontur"],
                  boyut=(0.08, 0.5), k=5600, yayilma=35)
if A["fon"] > 0:
    # modülün duvara sekmesi: arka duvarda alçak, camgöbeği-gri, yumuşak hale
    px.alan_isigi("fon", (0.30, 0.55, H + 0.05), (0.30, 0.95, H + 0.30), guc=A["fon"],
                  boyut=(0.5, 0.3), renk_="#5FA9B8", yayilma=100)
# Modül yüzü (LED + maske) set ışıklarını almaz: kadife siyah sıcak ışıkta kahverengiye dönmesin.
import bpy  # noqa: E402
_yuz = [o for o in bpy.data.objects if o.name.startswith("modul_yuz")]
for _ad in ("sicak_siyirma", "on_yuz", "ust_dolgu", "kontur"):
    if _ad in bpy.data.objects:
        px.isik_haric(bpy.data.objects[_ad], _yuz)
# Sıcak sıyırma ışığına kaşe (cutter): plinth üst yüzünü değil yalnız numuneleri sıyırır;
# plinth üstünü yalnız modülün camgöbeği düşüşü aydınlatır.
px.isik_haric(bpy.data.objects["sicak_siyirma"], [bpy.data.objects["plinth"]])
if A["sis"] > 0:
    px.sis("sis", (3, 2.4, 2.6), (0, 0.0, 1.3), yogunluk=A["sis"], anizotropi=0.45)

# --- Kamera: 100 mm, ~21° yukarıdan, f/5.6, odak modülün ön (alt) kenarında --------------------
hedef = (0.0 + A["sx"], 0.0, H + 0.03)
yk, az = math.radians(A["yuks"]), math.radians(A["az"])
kam = (hedef[0] + A["mesafe"] * math.cos(yk) * math.sin(az),
       hedef[1] - A["mesafe"] * math.cos(yk) * math.cos(az),
       hedef[2] + A["mesafe"] * math.sin(yk))
import bpy  # noqa: E402
bpy.context.view_layer.update()
on_kenar = mod.matrix_world @ px.Vector((0, -0.004, -0.125))
px.kamera(kam, hedef, mm=A["mm"], fstop=A["f"], odak=tuple(on_kenar), kaydirma=(0.0, A["shift"]))

BOLGE = tuple(float(v) for v in A["bolge"].split(",")) if A["bolge"] else None
px.render(A["cikti"], blend=A["blend"] or None, bolge=BOLGE)
