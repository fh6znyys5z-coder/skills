"""PiXeL v5 · 05 · "Yer seçimi / tasarımdır." — koyu stüdyoda mat beyaz mimari maket (1:25):
vitrinli bir cephe + sağda iç mekân kesiti. Maketteki tek renkli ve ışıklı öğe LED ekran; ekranın
sağ üst köşesindeki kabinler patlatılmış hâlde yerine oturmak üzere havada, ince kesikli kılavuz
çizgileri yuvalarına bağlıyor (rakamsız). Sokaktaki iki soyut maket figüründen ekrana bakış çizgileri.

Fikir (yazısız): ekran bir eşya gibi asılmıyor, cepheye, bakış açısına ve sokağa göre tasarlanıyor.

Çalıştır (tek komut):
  PY=/home/user/skills/.venv-blender/bin/python
  $PY sahne_05_maket.py -- x=540 y=675 ornek=48 cikti=/yol.png isik=A
  $PY sahne_05_maket.py -- x=1080 y=1350 ornek=192 cikti=../ham/pixel-v5-05-ham16.png blend=sahne_05_maket.blend
Ölçüler (maket ölçeğinde metre) modelleme içindir; ürün özelliği değildir.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ld_yardim as ly  # noqa: E402
px = ly.px
from mathutils import Vector  # noqa: E402
import bpy  # noqa: E402

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = px.arg({"x": 540, "y": 675, "ornek": 48, "cikti": f"{KOK}/deneme/05.png", "blend": "",
            "isik": "A", "poz": 0.0, "ekran": 2.2, "takviye": 6.0, "anahtar": 12.0, "kaydir": 0.06, "hx": -0.15,
            "mm": 100.0, "aci": 35.0, "azimut": 32.0, "mesafe": 4.0, "bakis": 1, "fstop": 5.6,
            "sis": 0.0, "bolge": "", "tohum": 5})
# isik: A = sol üstten büyük yumuşak softbox (nötr) + arka kontur · B = yalnız ekran + çok zayıf
#       tepe dolgusu (ekran anahtar ışık) · C = A + alçak sıcak yan ışık (masaya uzun gölge)

px.sifirla()
px.cycles(ornek=A["ornek"], x=A["x"], y=A["y"], clamp_dolayli=6.0, sekme=(10, 5, 4, 6, 1))
px.renk_yonetimi(bakis="AgX - Medium High Contrast", pozlama=A["poz"])
px.dunya("#000000", 0.0)
rnd = random.Random(A["tohum"])
O = 1 / 25.0                                   # ölçek: 1 m -> 4 cm


def karton(ad="maket_karton", renk="#E6E3DC"):
    """Mat maket kartonu/köpük levha: hafif kağıt lifi, çok hafif yüzey altı saçılımı."""
    m, nt = px._yeni_malzeme(ad)
    v = px._koord(nt, olcek=(1, 1, 1))
    n = px.D(nt, "ShaderNodeTexNoise", -700, 0, Scale=900.0, Detail=3.0, Roughness=0.6)
    nt.links.new(v, n.inputs["Vector"])
    n2 = px.D(nt, "ShaderNodeTexNoise", -700, -200, Scale=40.0, Detail=3.0)
    nt.links.new(v, n2.inputs["Vector"])
    cr = px.D(nt, "ShaderNodeMapRange", -450, 100, To_Min=0.94, To_Max=1.0)
    px.B(nt, (n2, "Fac"), (cr, "Value"))
    cc = px.D(nt, "ShaderNodeCombineColor", -300, 100)
    for k in ("Red", "Green", "Blue"):
        px.B(nt, (cr, "Result"), (cc, k))
    mx = px.D(nt, "ShaderNodeMix", -150, 150, data_type="RGBA", blend_type="MULTIPLY",
              A=px.renk(renk))
    mx.inputs["Factor"].default_value = 1.0
    px.B(nt, (cc, "Color"), (mx, "B"))
    p = px.D(nt, "ShaderNodeBsdfPrincipled", 100, 0, Roughness=0.78, Subsurface_Weight=0.08,
             Subsurface_Scale=0.002)
    p.inputs["Specular IOR Level"].default_value = 0.3
    px.B(nt, (mx, "Result"), (p, "Base Color"))
    b = px.D(nt, "ShaderNodeBump", -150, -250, Strength=0.08, Distance=0.0002)
    px.B(nt, (n, "Fac"), (b, "Height"))
    px.B(nt, (b, "Normal"), (p, "Normal"))
    px._cikis(nt, p, 400)
    return m


m_k = karton()
m_k2 = karton("maket_karton_gri", "#C9C6BF")      # sokak/kaldırım: bir ton koyu karton
m_ic = karton("maket_ic", "#DAD7D0")
m_masa = px.mat_basit("masa", "#0B0C10", 0.65)
m_fon = px.mat_basit("fon", "#07080C", 0.9)
m_asetat = px.mat_cam("asetat", "#F2F4F4", puruz=0.08)
m_kasa = px.mat_toz_boya("kabin_kasa", "#0E0F12", 0.5)
m_cizgi = px.mat_basit("kilavuz", "#C8D0DC", 0.6, emisyon="#C8D0DC", emisyon_guc=0.6)
m_bakis = px.mat_basit("bakis", "#9FB4D0", 0.6, emisyon="#9FB4D0", emisyon_guc=0.25)

# --- Stüdyo: masa + sonsuz fon -------------------------------------------------------------------
px.kutu("masa", (6, 6, 0.05), (0, 0.8, -0.025), mat=m_masa, pah=0)
px.kutu("fon", (6, 0.05, 3), (0, 2.2, 0), mat=m_fon, pah=0, taban=True)

# --- Maket tabanı --------------------------------------------------------------------------------
TB = (0.64, 0.46, 0.018)
px.kutu("taban", TB, (0, 0.06, 0), mat=m_k, pah=0.0012, taban=True)
Z = TB[2]
# sokak (bir ton koyu) ve kaldırım (yükseltili)
px.kutu("sokak", (0.64, 0.12, 0.0015), (0, -0.11, Z), mat=m_k2, pah=0.0004, taban=True)
px.kutu("kaldirim", (0.64, 0.08, 0.006), (0, -0.01, Z), mat=m_k, pah=0.0006, taban=True)
# yaya geçidi çizgileri (gravür: hafif gri)
for k in range(6):
    px.kutu(f"gecit_{k}", (0.01, 0.1, 0.0004), (0.17 + k * 0.02, -0.11, Z + 0.0015), mat=m_k,
            pah=0, taban=True)

# --- Bina: vitrinli cephe (ön yüz -Y, y = -0.02), sağda iç mekân kesiti ----------------------------
BX, BY, BH = 0.34, 0.26, 0.30         # 8,5 m cephe, 6,5 m derinlik, 7,5 m yükseklik (1:25)
Y0 = 0.03                              # cephe düzlemi
Z1 = Z + 0.006
DUV = 0.006                             # duvar (köpük levha) kalınlığı
x0, x1 = -BX / 2, BX / 2
# arka ve sol duvar, döşeme, kat döşemesi; çatı yalnız sol yarıda (kesit açıklığı)
px.kutu("b_sol", (DUV, BY, BH), (x0 + DUV / 2, Y0 + BY / 2, Z1), mat=m_k, pah=0.0006, taban=True)
px.kutu("b_arka", (BX, DUV, BH), (0, Y0 + BY - DUV / 2, Z1), mat=m_k, pah=0.0006, taban=True)
px.kutu("b_doseme", (BX, BY, 0.004), (0, Y0 + BY / 2, Z1), mat=m_ic, pah=0.0004, taban=True)
px.kutu("b_kat", (BX - DUV, BY - DUV, 0.006), (DUV / 2, Y0 + BY / 2, Z1 + 0.15), mat=m_k,
        pah=0.0005, taban=True)
px.kutu("b_cati", (BX * 0.55, BY, 0.008), (x0 + BX * 0.275, Y0 + BY / 2, Z1 + BH), mat=m_k,
        pah=0.0006, taban=True)
# sağ yan: kesit — yalnız üst kat kesit kenarı ve kolon; iç mekân görünür
px.kutu("b_sag_kolon_on", (DUV, DUV * 2, BH), (x1 - DUV / 2, Y0 + DUV, Z1), mat=m_k, pah=0.0005,
        taban=True)
px.kutu("b_sag_kolon_arka", (DUV, DUV * 2, BH), (x1 - DUV / 2, Y0 + BY - DUV, Z1), mat=m_k,
        pah=0.0005, taban=True)
# iç mekân: zemin katta tezgâh, raf duvarı, merdiven; üst katta bölme
px.kutu("i_tezgah", (0.09, 0.03, 0.036), (0.06, Y0 + 0.16, Z1 + 0.004), mat=m_ic, pah=0.0006,
        taban=True)
px.kutu("i_raf", (0.2, 0.012, 0.11), (0.0, Y0 + BY - 0.014, Z1 + 0.004), mat=m_ic, pah=0.0005,
        taban=True)
for k in range(9):
    px.kutu(f"i_basamak_{k}", (0.04, 0.012, 0.0165 * (k + 1)),
            (x0 + 0.03, Y0 + 0.06 + k * 0.012, Z1 + 0.004), mat=m_ic, pah=0.0003, taban=True)
px.kutu("i_bolme", (DUV, 0.14, BH - 0.156), (0.05, Y0 + BY - 0.07, Z1 + 0.156), mat=m_ic,
        pah=0.0005, taban=True)
# cephe: zemin katta geniş vitrin (asetat), üst katta ekran duvarı
px.kutu("c_zemin_sol", (0.035, DUV, 0.15), (x0 + 0.0175, Y0, Z1), mat=m_k, pah=0.0005, taban=True)
px.kutu("c_zemin_sag", (0.035, DUV, 0.15), (x1 - 0.0175, Y0, Z1), mat=m_k, pah=0.0005, taban=True)
px.kutu("c_kiris", (BX, DUV, 0.02), (0, Y0, Z1 + 0.13), mat=m_k, pah=0.0005, taban=True)
vit = px.kutu("c_vitrin", (BX - 0.07, 0.0015, 0.124), (0, Y0 + 0.002, Z1 + 0.004), mat=m_asetat,
              pah=0, taban=True)
vit.visible_shadow = False
px.kutu("c_kapi_kayit", (0.003, 0.003, 0.124), (0.07, Y0 - 0.001, Z1 + 0.004), mat=m_k, pah=0,
        taban=True)
# üst kat cephe: ekran boşluğu çevresi (ekran alanı 10x6 kabin = 5 x 3 m -> 0,20 x 0,12)
SUT, SAT, HG = 10, 6, 0.5 * O
EW, EH = SUT * HG, SAT * HG
EZ0 = Z1 + 0.165
px.kutu("c_ust_sol", ((BX - EW) / 2, DUV, BH - 0.15), (x0 + (BX - EW) / 4, Y0, Z1 + 0.15),
        mat=m_k, pah=0.0005, taban=True)
px.kutu("c_ust_sag", ((BX - EW) / 2, DUV, BH - 0.15), (x1 - (BX - EW) / 4, Y0, Z1 + 0.15),
        mat=m_k, pah=0.0005, taban=True)
px.kutu("c_ekran_alt", (EW, DUV, EZ0 - (Z1 + 0.15)), (0, Y0, Z1 + 0.15), mat=m_k, pah=0.0004,
        taban=True)
px.kutu("c_ekran_ust", (EW, DUV, Z1 + BH - (EZ0 + EH)), (0, Y0, EZ0 + EH), mat=m_k, pah=0.0004,
        taban=True)
px.kutu("c_ekran_arka", (EW, 0.002, EH), (0, Y0 + 0.004, EZ0), mat=m_kasa, pah=0, taban=True)
# komşu bina (solda, tek katlı; başlık rezervine yükselmesin) ve köşede ağaçlar
px.kutu("komsu", (0.13, 0.3, 0.16), (x0 - 0.067, Y0 + 0.15, Z1), mat=m_k, pah=0.0008, taban=True)
for k in range(2):
    px.kutu(f"komsu_pencere_{k}", (0.045, 0.002, 0.09),
            (x0 - 0.1 + (k % 2) * 0.065, Y0 - 0.001, Z1 + 0.03),
            mat=m_k2, pah=0, taban=True)
for k, (tx, ty) in enumerate([(0.22, 0.01), (-0.27, 0.01), (0.26, 0.2)]):
    px.silindir(f"agac_govde_{k}", 0.0016, 0.07, (tx, ty, Z + 0.006 + 0.035), mat=m_k, seg=8)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.032,
                                          location=(tx, ty, Z + 0.006 + 0.09))
    o = bpy.context.active_object
    o.name = f"agac_{k}"
    o.data.materials.append(m_k)
    for p_ in o.data.polygons:
        p_.use_smooth = False   # maket ağacı: fasetli köpük top

# soyut maket figürleri (yüzsüz, 1,75 m -> 7 cm)
def figur(ad, x, y, don=0.0):
    k = px.bos(ad, (x, y, Z + 0.006), (0, 0, don))
    g = px.silindir(ad + "_g", 0.0085, 0.042, (0, 0, 0.049), mat=m_k, seg=16, pah=0.002, ebeveyn=k)
    g.scale = (1.0, 0.62, 1.0)  # gövde: omuz genişliği > derinlik
    px.silindir(ad + "_b1", 0.0032, 0.03, (-0.0038, 0, 0.015), mat=m_k, seg=10, pah=0.001,
                ebeveyn=k)
    px.silindir(ad + "_b2", 0.0032, 0.03, (0.0038, 0, 0.015), mat=m_k, seg=10, pah=0.001,
                ebeveyn=k)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=0.0058,
                                         location=(x, y, Z + 0.006 + 0.0785))
    o = bpy.context.active_object
    o.data.materials.append(m_k)
    return Vector((x, y, Z + 0.006 + 0.068))


goz = [figur("figur_1", 0.1, -0.08, 10), figur("figur_2", -0.07, -0.13, -15)]

# --- LED ekran: kabinler; sağ üst köşedeki dördü patlatılmış ------------------------------------
icerik = f"{KOK}/icerik/cephe-adimlar.png"
m_led = px.mat_led("cephe_led", icerik, SUT * 64, SAT * 64, guc=A["ekran"], maske=0.0,
                   kaplama=0.15, maske_puruz=0.7)
PATLAK = {(9, 5): 1, (9, 4): 2, (8, 5): 3, (9, 3): 4}   # (sütun, satır alttan): sıra
X0E = -EW / 2


def kesikli(ad, p0, p1, mat, r=0.00035, cizgi=0.004, bosluk=0.003):
    """p0 -> p1 kesikli çizgi (ince silindirler)."""
    d = p1 - p0
    L = d.length
    n = d.normalized()
    t = 0.0
    k = 0
    while t < L:
        a = p0 + n * t
        b = p0 + n * min(t + cizgi, L)
        mid = (a + b) / 2
        o = px.silindir(f"{ad}_{k}", r, (b - a).length, tuple(mid), mat=mat, seg=6, pah=0)
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = n.to_track_quat("Z", "Y")
        t += cizgi + bosluk
        k += 1


for i in range(SUT):
    for j in range(SAT):
        cx = X0E + (i + 0.5) * HG
        cz = EZ0 + (j + 0.5) * HG
        uv = (i / SUT, (i + 1) / SUT, j / SAT, (j + 1) / SAT)
        s = PATLAK.get((i, j))
        if not s:
            ly.led_kabin(f"kabin_{i}_{j}", m_led, cx, cz, HG - 0.0002, HG - 0.0002, uv, kasa=m_kasa,
                         derinlik=0.004, y=Y0 - 0.0035, kenar=0.00016, pah=0.0001)
            continue
        # patlatılmış kabin: öne, yukarı ve sağa; hafif dönük
        off = Vector((0.06 + 0.045 * s, -0.03 - 0.008 * s, 0.06 + 0.06 * s))
        don = (rnd.uniform(-8, 8), rnd.uniform(-6, 6), rnd.uniform(-12, 12))
        yer = Vector((cx, Y0 - 0.0035, cz))
        ly.led_kabin(f"kabin_{i}_{j}", m_led, cx + off.x, cz + off.z, HG - 0.0002, HG - 0.0002, uv,
                     kasa=m_kasa, derinlik=0.004, y=Y0 - 0.0035 + off.y, don=don,
                     kenar=0.00016, pah=0.0001)
        for kx, kz in ((-1, -1), (1, 1)):   # iki köşeden yuvaya kılavuz çizgisi
            c = Vector((kx * HG / 2, 0, kz * HG / 2))
            kesikli(f"kil_{i}_{j}_{kx}", yer + c, yer + off + c, m_cizgi)
# bakış çizgileri: figürlerin göz hizasından ekranın merkezine
if A["bakis"]:
    hedef = Vector((0, Y0 - 0.004, EZ0 + EH / 2))
    for k, g in enumerate(goz):
        kesikli(f"bakis_{k}", g, hedef, m_bakis, r=0.00025, cizgi=0.003, bosluk=0.004)
if A["takviye"] > 0:
    ob = px.alan_isigi("ekran_takviye", (0, Y0 - 0.006, EZ0 + EH / 2), (0, -1.0, EZ0 + EH / 2 - 0.3),
                       guc=A["takviye"], boyut=(EW, EH), renk_="#3E7BF0", yayilma=160)
    ob.visible_glossy = False

# --- Işık ---------------------------------------------------------------------------------------
if A["isik"] in ("A", "C"):
    px.alan_isigi("anahtar", (-1.0, -1.1, 1.5), (0, 0, 0.1), guc=A["anahtar"], boyut=(1.4, 1.0),
                  k=5200)
    px.alan_isigi("kontur", (0.8, 1.4, 0.9), (0, 0, 0.15), guc=A["anahtar"] * 0.8,
                  boyut=(1.0, 0.3), k=6500)
else:
    px.alan_isigi("tepe", (0, 0, 1.6), (0, 0, 0), guc=A["anahtar"] * 0.25, boyut=(1.2, 1.2),
                  k=6000)
if A["isik"] == "C":
    px.spot("yan_sicak", (1.6, -0.4, 0.28), (0, 0.05, 0.05), guc=A["anahtar"] * 2.5, aci=20,
            yumusak=0.5, r=0.02, k=3000)

# --- Kamera: 100 mm, üstten 35°, sağ önden (aksonometriye yakın uzak perspektif) ----------------
az, el = math.radians(A["azimut"]), math.radians(A["aci"])
hedef = Vector((A["hx"], 0.02, 0.12))
konum = hedef + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el),
                        math.sin(el))) * A["mesafe"]
px.kamera(tuple(konum), tuple(hedef), mm=A["mm"], fstop=A["fstop"],
          odak=(0, Y0, EZ0 + EH / 2), kaydirma=(0.0, A["kaydir"]))

BOLGE = tuple(float(v) for v in A["bolge"].split(",")) if A["bolge"] else None
px.render(A["cikti"], blend=A["blend"] or None, bolge=BOLGE)
