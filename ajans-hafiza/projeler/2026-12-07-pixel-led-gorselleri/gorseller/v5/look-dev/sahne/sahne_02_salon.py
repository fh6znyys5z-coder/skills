"""PiXeL v5 · 02 · "Salon kararır, / ekran başlar." — referans balo salonu türünün yeniden kurgusu:
genel ışık ~%5'e inmiş, sahne LED duvarı açılış anında; pusta ekran ışığı sandalye sırtlarından
geçiyor, masalarda ve halıda mavi ışık.

Fikir (yazısız): salonun bütün ışığı söndü, tek ışık kaynağı ekran. Tavan kovesi ve aplikler
sönmeye yakın sıcak; mekânın rengini artık ekran belirliyor.

Çalıştır (tek komut):
  PY=/home/user/skills/.venv-blender/bin/python
  $PY sahne_02_salon.py -- x=540 y=675 ornek=48 cikti=/yol.png isik=A
  $PY sahne_02_salon.py -- x=1080 y=1350 ornek=160 cikti=../ham/pixel-v5-02-ham16.png blend=sahne_02_salon.blend
Ölçüler modelleme tahminidir (referans: sahne-led-duvar.jpg; sandalye oturağı ~45 cm, kapı ~2,1 m).
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ld_yardim as ly  # noqa: E402
px = ly.px

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = px.arg({"x": 540, "y": 675, "ornek": 48, "cikti": f"{KOK}/deneme/02.png", "blend": "",
            "isik": "A", "poz": 0.0, "sis": 0.003, "ekran": 2.2, "takviye": 1800.0,
            "kove": 1.0, "aplik": 1.0, "mm": 28.0, "cam_z": 2.2, "bolge": "", "tohum": 3})
# isik: A = pus 0.003, kove/aplik %5 · B = daha yoğun pus (ışın), kove kapalı ·
#       C = sıcak kove biraz daha açık (kontrast), pus 0.0025
if A["isik"] == "B":
    A["sis"], A["kove"] = max(A["sis"], 0.006), 0.0
elif A["isik"] == "C":
    A["sis"], A["kove"], A["aplik"] = 0.0025, 3.0, 2.0

px.sifirla()
px.cycles(ornek=A["ornek"], x=A["x"], y=A["y"], clamp_dolayli=5.0, sekme=(10, 4, 4, 4, 2))
px.renk_yonetimi(bakis="AgX - Medium High Contrast", pozlama=A["poz"])
px.dunya("#000000", 0.0)
rnd = random.Random(A["tohum"])

# --- Ölçüler ------------------------------------------------------------------------------------
GEN, TAVAN = 26.0, 7.0          # salon genişliği, tavan yüksekliği
Y_SAHNE = 0.0                   # sahne arka duvarı
Y_KAM = -22.0
SUT, SAT, HG = 18, 10, 0.5      # LED duvar: 9 x 5 m
EKRAN_ALT = 0.95

# --- Malzemeler ---------------------------------------------------------------------------------
def kadife(ad, renk, puruz=0.8, parlak=0.9, plise=0.0):
    """Ezik kadife masa örtüsü / döşeme: sheen + kırışık tümseği (yön değiştiren parlaklık)."""
    m, nt = px._yeni_malzeme(ad)
    v = px._koord(nt, olcek=(1, 1, 1))
    n = px.D(nt, "ShaderNodeTexNoise", -700, 0, Scale=7.0, Detail=6.0, Roughness=0.65,
             Distortion=1.5)
    nt.links.new(v, n.inputs["Vector"])
    cr = px.D(nt, "ShaderNodeMapRange", -450, 150, To_Min=0.75, To_Max=1.15)
    px.B(nt, (n, "Fac"), (cr, "Value"))
    mx = px.D(nt, "ShaderNodeMix", -250, 150, data_type="RGBA", blend_type="MULTIPLY",
              A=px.renk(renk))
    mx.inputs["Factor"].default_value = 1.0
    cc = px.D(nt, "ShaderNodeCombineColor", -350, 0)
    for k in ("Red", "Green", "Blue"):
        px.B(nt, (cr, "Result"), (cc, k))
    px.B(nt, (cc, "Color"), (mx, "B"))
    p = px.D(nt, "ShaderNodeBsdfPrincipled", 0, 0, Roughness=puruz, Sheen_Weight=parlak,
             Sheen_Roughness=0.35)
    px.B(nt, (mx, "Result"), (p, "Base Color"))
    b = px.D(nt, "ShaderNodeBump", -200, -250, Strength=0.35, Distance=0.004)
    px.B(nt, (n, "Fac"), (b, "Height"))
    if plise > 0:
        # sarkan örtünün dikey pliseleri: X boyunca düzensiz dalga (yalnız alt etekte etkili)
        wv = px.D(nt, "ShaderNodeTexWave", -450, -450, Scale=9.0, Distortion=2.5, Detail=2.0)
        wv.wave_type = "BANDS"
        wv.bands_direction = "X"
        nt.links.new(v, wv.inputs["Vector"])
        b2 = px.D(nt, "ShaderNodeBump", -50, -450, Strength=plise, Distance=0.02)
        px.B(nt, (wv, "Fac"), (b2, "Height"))
        px.B(nt, (b, "Normal"), (b2, "Normal"))
        b = b2
    px.B(nt, (b, "Normal"), (p, "Normal"))
    px._cikis(nt, p, 300)
    return m


def hali(ad="hali"):
    """Referanstaki gibi bej zemin üstünde mavi-gri dalgalı desenli halı (sheen, tüy greni)."""
    m, nt = px._yeni_malzeme(ad)
    g = px.D(nt, "ShaderNodeNewGeometry", -1200, 0)
    mp = px.D(nt, "ShaderNodeMapping", -1000, 0)
    mp.inputs["Scale"].default_value = (0.35, 1.6, 1.0)
    px.B(nt, (g, "Position"), (mp, "Vector"))
    w = px.D(nt, "ShaderNodeTexWave", -800, 100, Scale=1.6, Distortion=9.0, Detail=4.0,
             Detail_Scale=1.5)
    w.wave_type = "BANDS"
    w.bands_direction = "Y"
    px.B(nt, (mp, "Vector"), (w, "Vector"))
    n = px.D(nt, "ShaderNodeTexNoise", -800, -150, Scale=2.0, Detail=4.0)
    px.B(nt, (mp, "Vector"), (n, "Vector"))
    t = px.D(nt, "ShaderNodeMapRange", -600, 100, From_Min=0.62, From_Max=0.7, clamp=True)
    px.B(nt, (w, "Fac"), (t, "Value"))
    t2 = px._math(nt, "MULTIPLY", t.outputs["Result"],
                  px.D(nt, "ShaderNodeMapRange", -600, -150, From_Min=0.4, From_Max=0.55,
                       clamp=True).outputs["Result"], -450, 0)
    mr = t2.node.inputs[1].links[0].from_node
    px.B(nt, (n, "Fac"), (mr, "Value"))
    mx = px.D(nt, "ShaderNodeMix", -300, 100, data_type="RGBA", A=px.renk("#6E6758"),
              B=px.renk("#34475E"))
    nt.links.new(t2, mx.inputs["Factor"])
    tuy = px.D(nt, "ShaderNodeTexNoise", -800, -400, Scale=900.0, Detail=1.0)
    px.B(nt, (g, "Position"), (tuy, "Vector"))
    ov = px.D(nt, "ShaderNodeMix", -100, 100, data_type="RGBA", blend_type="OVERLAY")
    ov.inputs["Factor"].default_value = 0.25
    px.B(nt, (mx, "Result"), (ov, "A"))
    px.B(nt, (tuy, "Color"), (ov, "B"))
    p = px.D(nt, "ShaderNodeBsdfPrincipled", 150, 0, Roughness=0.95, Sheen_Weight=0.6,
             Sheen_Roughness=0.5)
    p.inputs["Specular IOR Level"].default_value = 0.2
    px.B(nt, (ov, "Result"), (p, "Base Color"))
    b = px.D(nt, "ShaderNodeBump", -100, -300, Strength=0.25, Distance=0.002)
    px.B(nt, (tuy, "Fac"), (b, "Height"))
    px.B(nt, (b, "Normal"), (p, "Normal"))
    px._cikis(nt, p, 400)
    return m


m_hali = hali()
m_ortu = kadife("masa_ortusu", "#5E6066", 0.75, 1.0, plise=0.6)
m_dosem = kadife("doseme", "#6B6259", 0.85, 0.6)
m_cerceve = px.mat_basit("sandalye_cerceve", "#141416", 0.35, metal=0.9)
m_ceviz = px.mat_ahsap("ceviz", acik="#4A3322", koyu="#24170F", olcek=0.8, puruz=0.42, yon="Z",
                       kaplama=0.15, panel=(0.6, 4.2), derz="#070504", tohum=2.0)
m_tas = px.mat_tas("pilaster", renk1="#A8A49C", renk2="#BAB5AC", damar="#8C877E",
                   damar_yogun=0.35, olcek=1.2, cilali=True, puruz=0.3, tohum=4.0)
m_tavan = px.mat_basit("tavan", "#8D8A86", 0.85)
m_siyah = px.mat_basit("perde", "#050506", 0.95)
m_kristal = px.mat_basit("kristal", "#E8ECF2", 0.04, metal=1.0)
m_sahne = px.mat_toz_boya("sahne", "#0B0B0D", 0.6)
m_kasa = px.mat_toz_boya("kabin_kasa", "#0E0F12", 0.5)
icerik = f"{KOK}/icerik/salon-acilis.png"
m_led = px.mat_led("sahne_led", icerik, SUT * 48, SAT * 48, guc=A["ekran"], maske=0.0,
                   kaplama=0.0, maske_puruz=0.7)

# --- Mekân --------------------------------------------------------------------------------------
px.kutu("zemin", (GEN, 40, 0.1), (0, -16, -0.05), mat=m_hali, pah=0)
px.kutu("tavan", (GEN, 40, 0.2), (0, -16, TAVAN + 0.1), mat=m_tavan, pah=0)
px.kutu("sahne_duvar", (GEN, 0.2, TAVAN), (0, Y_SAHNE + 0.3, 0), mat=m_siyah, pah=0, taban=True)
px.kutu("arka_duvar", (GEN, 0.2, TAVAN), (0, Y_KAM - 3.0, 0), mat=m_ceviz, pah=0, taban=True)
# sahne platformu
px.kutu("sahne", (14.0, 3.0, 0.6), (0, Y_SAHNE - 1.3, 0), mat=m_sahne, pah=0.01, taban=True)
# yan duvarlar: ceviz dikey paneller + açık taş pilasterler (referans), aplikler
for sx in (-1, 1):
    px.kutu(f"yan_{sx}", (0.2, 40, TAVAN), (sx * GEN / 2, -16, 0), mat=m_ceviz, pah=0, taban=True)
    for k in range(6):
        y = Y_SAHNE - 2.5 - k * 4.2
        px.kutu(f"pilaster_{sx}_{k}", (0.25, 0.9, TAVAN - 1.0), (sx * (GEN / 2 - 0.12), y, 0),
                mat=m_tas, pah=0.006, taban=True)
        ap = px.mat_emisyon(f"aplik_{sx}_{k}", "#FFB070", 6.0 * A["aplik"])
        px.kutu(f"aplik_{sx}_{k}", (0.08, 0.14, 0.5), (sx * (GEN / 2 - 0.3), y - 1.0, 2.3), mat=ap,
                pah=0.01, taban=True)
# tavan: merkezi kaset (girinti) + kovede gizli sıcak şerit (%5'e kısılmış)
px.kutu("kaset_kenar_sol", (2.0, 30, 0.5), (-6.0, -14, TAVAN - 0.5), mat=m_tavan, pah=0.01,
        taban=True)
px.kutu("kaset_kenar_sag", (2.0, 30, 0.5), (6.0, -14, TAVAN - 0.5), mat=m_tavan, pah=0.01,
        taban=True)
if A["kove"] > 0:
    for sx in (-1, 1):
        px.alan_isigi(f"kove_{sx}", (sx * 4.95, -14, TAVAN - 0.45), (sx * 4.0, -14, TAVAN),
                      guc=30.0 * A["kove"] * 28, boyut=(0.05, 28.0), k=2700, yayilma=90)
# spot gövdeleri (sönük): tavanda koyu halkalar
for k in range(10):
    for sx in (-1, 1):
        px.silindir(f"spot_{sx}_{k}", 0.07, 0.02, (sx * 8.5, Y_SAHNE - 3 - k * 3.0, TAVAN - 0.01),
                    mat=m_siyah, seg=20)
# avize: oval halka üstünde kristal sarkıtlar (örnekleme ile)
kol_av = ly.koleksiyon("sarkit")
s0 = px.silindir("sarkit_tel", 0.006, 1.0, (0, 0, -0.5), mat=m_kristal, seg=8, pah=0)
ly.koleksiyona_tasi(s0, kol_av)
ly.gizle_kaynak(kol_av)
for av_y in (-9.0, -18.0):
    for k in range(110):
        a = 2 * math.pi * k / 110
        for r_ in (1.0, 0.86):
            ly.ornek(f"sk_{av_y}_{k}_{r_}", kol_av,
                     (5.0 * r_ * math.cos(a), av_y + 2.2 * r_ * math.sin(a),
                      TAVAN - 0.4 - rnd.random() * 0.5))

# --- LED duvar --------------------------------------------------------------------------------
X0 = -SUT * HG / 2
for i in range(SUT):
    for j in range(SAT):
        ly.led_kabin(f"kabin_{i}_{j}", m_led, X0 + (i + 0.5) * HG, EKRAN_ALT + (j + 0.5) * HG,
                     HG - 0.0015, HG - 0.0015, (i / SUT, (i + 1) / SUT, j / SAT, (j + 1) / SAT),
                     kasa=m_kasa, derinlik=0.1, y=Y_SAHNE - 0.2)
# ekranı taşıyan siyah iskele + yan hoparlör kuleleri (referans)
px.kutu("ekran_alt_etek", (SUT * HG, 0.1, EKRAN_ALT - 0.6), (0, Y_SAHNE - 0.15, 0.6), mat=m_siyah,
        pah=0.002, taban=True)
for sx in (-1, 1):
    px.kutu(f"hoparlor_{sx}", (0.6, 0.5, 1.4), (sx * 6.3, Y_SAHNE - 1.2, 2.2), mat=m_sahne,
            pah=0.01, taban=True)
    px.silindir(f"hoparlor_ayak_{sx}", 0.03, 1.6, (sx * 6.3, Y_SAHNE - 1.2, 1.4), mat=m_cerceve)
if A["takviye"] > 0:
    ob = px.alan_isigi("ekran_takviye", (0, Y_SAHNE - 0.25, EKRAN_ALT + SAT * HG / 2),
                       (0, -20, EKRAN_ALT + SAT * HG / 2 - 1.0), guc=A["takviye"],
                       boyut=(SUT * HG, SAT * HG), renk_="#3E7BF0", yayilma=150)
    ob.visible_glossy = False

# --- Masa ve sandalye (örnekleme) -----------------------------------------------------------------
kol_s = ly.koleksiyon("sandalye")
parca = []
# oturak döşemesi + çerçeve
parca.append(px.kutu("s_oturak", (0.44, 0.44, 0.07), (0, 0, 0.42), mat=m_dosem, pah=0.02,
                     taban=True))
parca.append(px.kutu("s_oturak_c", (0.45, 0.45, 0.025), (0, 0, 0.4), mat=m_cerceve, pah=0.006,
                     taban=True))
# sırt: çerçeve (ön yüzü sahneye, sandalye +Y'ye bakar; sırt -Y tarafında, hafif geride eğik)
parca.append(px.kutu("s_sirt", (0.42, 0.06, 0.5), (0, -0.21, 0.5), (-8, 0, 0), mat=m_dosem,
                     pah=0.02, taban=True))
parca.append(px.kutu("s_sirt_c", (0.44, 0.03, 0.54), (0, -0.25, 0.49), (-8, 0, 0), mat=m_cerceve,
                     pah=0.008, taban=True))
parca.append(px.kutu("s_tutamak", (0.12, 0.035, 0.03), (0, -0.265, 0.96), (-8, 0, 0),
                     mat=m_siyah, pah=0.008, taban=True))
for lx, ly_ in ((-0.2, 0.2), (0.2, 0.2), (-0.2, -0.2), (0.2, -0.2)):
    parca.append(px.silindir(f"s_ayak_{lx}_{ly_}", 0.011, 0.42, (lx, ly_, 0.21), mat=m_cerceve,
                             seg=10, pah=0))
for p_ in parca:
    ly.koleksiyona_tasi(p_, kol_s)
ly.gizle_kaynak(kol_s)
kol_m = ly.koleksiyon("masa")
mp = [px.kutu("m_ortu", (1.82, 0.5, 0.74), (0, 0, 0), mat=m_ortu, pah=0.03, seg=4, taban=True),
      px.kutu("m_ust", (1.84, 0.52, 0.02), (0, 0, 0.74), mat=m_ortu, pah=0.008, taban=True)]
for k in range(3):  # not defteri (bej kağıt) — referanstaki masa düzeni
    mp.append(px.kutu(f"m_defter_{k}", (0.21, 0.29, 0.006), (-0.6 + k * 0.6, 0.0, 0.76),
                      (0, 0, rnd.uniform(-4, 4)), mat=px.mat_basit(f"kagit_{k}", "#D8D2C4", 0.8),
                      pah=0.001, taban=True))
    mp.append(px.silindir(f"m_sise_{k}", 0.032, 0.21, (-0.45 + k * 0.6, 0.12, 0.865),
                          mat=px.mat_cam(f"sise_cam_{k}", "#EEF3F6"), seg=20, pah=0.004))
for p_ in mp:
    ly.koleksiyona_tasi(p_, kol_m)
ly.gizle_kaynak(kol_m)
# sınıf düzeni: ortada 3 masalık blok, iki yanda koridor ve yan bloklar; kamera orta bloğun
# arkasında (ön planda sandalye sırtları siluet olarak okunur)
say = 0
xs = [-1.9, 0.0, 1.9] + [sx * (4.75 + t * 1.9) for sx in (-1, 1) for t in range(5)]
for r_ in range(13):
    y = Y_SAHNE - 4.2 - r_ * 1.35
    for x in xs:
        if abs(x) + 0.95 > GEN / 2 - 0.6:
            continue
        ly.ornek(f"masa_{r_}_{x}", kol_m, (x, y, 0))
        for c in (-0.6, 0.0, 0.6):
            ly.ornek(f"sand_{r_}_{x}_{c}", kol_s,
                     (x + c + rnd.uniform(-0.03, 0.03), y - 0.55 + rnd.uniform(-0.04, 0.04), 0),
                     rnd.uniform(-4, 4))
            say += 1
print(f"[02] sandalye {say}")

# --- Pus -----------------------------------------------------------------------------------------
if A["sis"] > 0:
    px.sis("pus", (GEN - 0.5, 26, TAVAN - 0.1), (0, -12.5, TAVAN / 2), yogunluk=A["sis"],
           anizotropi=0.55, gurultu=0.45, gurultu_olcek=0.25)

# --- Kamera: 28 mm, salonun arka-orta noktası, 1,8 m; dikeyler düz, ekran üst üçte birde ---------
ust_tan = 0.459
kaydir = (ust_tan - 18 / A["mm"]) / (36 / A["mm"])
px.kamera_duz((0.0, Y_KAM, A["cam_z"]), 0.0, 0.0, mm=A["mm"], kaydirma_y=kaydir, fstop=4.0,
              odak=abs(Y_KAM - Y_SAHNE) * 0.55)

BOLGE = tuple(float(v) for v in A["bolge"].split(",")) if A["bolge"] else None
px.render(A["cikti"], blend=A["blend"] or None, bolge=BOLGE)
