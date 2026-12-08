"""PiXeL v5 · 01 · "Ekran boşsa / duvardır." (inceleme-8 revizyonu) — mavi saatte anıtsal brüt beton duvar; duvarın orta
bölümü kalıp ızgarasını izleyerek LED kabinlerine dönüşüyor. Kabinlerin çoğu sönük, sağ üstte birkaç
marka hücresi yanık: duvar içerik bekliyor.

Fikir (yazısız): Betonun kalıp deliği ızgarası (0,5 m) ile LED kabin ızgarası aynı ritim. Beton
kenarda derzlerle kabin boyutunda karolara bölünüyor, birkaç karo yerinden çıkmış, içeride sönük
ekran. Boş ekran duvardır; yanık birkaç hücre bunu ayırt ettiriyor.

Çalıştır (tek komut, son kalite de buradan):
  PY=/home/user/skills/.venv-blender/bin/python
  $PY sahne_01_duvar.py -- x=540 y=675 ornek=48 cikti=/yol.png isik=A
  $PY sahne_01_duvar.py -- x=1080 y=1350 ornek=192 cikti=../ham/pixel-v5-01-ham16.png blend=sahne_01_duvar.blend
  (Tek çağrı 10 dk'yı geçerse: bolge=0,1,0.5,1 ve bolge=0,1,0,0.5 ile iki yarı, sonra convert -append)
Ölçüler modelleme tahminidir; ürün özelliği değildir.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ld_yardim as ly  # noqa: E402
px = ly.px

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = px.arg({"x": 540, "y": 675, "ornek": 48, "cikti": f"{KOK}/deneme/01.png", "blend": "",
            "isik": "A", "poz": 0.0, "sis": 0.0025, "gok": 1.6, "yan": 14.0, "lamba": 700.0, "ekran": 1.6,
            "takviye": 700.0, "siyirma": 20000.0, "sx": -15.0, "sy": -2.2, "saci": 75.0, "cam_z": 1.6, "mesafe": 16.0, "bolge": "",
            "tohum": 7, "delik": 1})
# inceleme-8 revizyonu: aplik dizisi kalktı -> sol üstten tek sıyırma ışığı (duvara ~10°, 4300 K);
# sağ altta sıcak sokak lambası kalır. Yanık küme 16 hücre, ışığı çıkıntılı karolara düşer.
# Kalıp delikleri gerçek geometri (Ø29 mm, 9 mm derin), derzler ve kabin aralıkları kadife siyah.

px.sifirla()
px.cycles(ornek=A["ornek"], x=A["x"], y=A["y"], clamp_dolayli=6.0, sekme=(10, 4, 6, 4, 2))
px.renk_yonetimi(bakis="AgX - Medium High Contrast", pozlama=A["poz"])
ly.dunya_gradyan(alt="#141B2A", ufuk="#3C5A8E", ust="#0B1428", guc=A["gok"], yan=A["yan"],
                 yan_yon=(-0.9, 0.35, 0.25), yan_us=6.0)

# --- Malzemeler --------------------------------------------------------------------------------
SUT, SAT, HG = 20, 14, 0.5            # kabin ızgarası (0,5 m = kalıp deliği adımı)
X0, Z0 = -SUT * HG / 2, 3.5           # ekran alanının sol alt köşesi (başlık rezervinin üstü)
X1, Z1 = X0 + SUT * HG, Z0 + SAT * HG
CX, CZ, RX, RZ = 0.0, (Z0 + Z1) / 2, 5.2, 3.6   # dönüşüm elipsi
# kalıp panelleri 2,0 x 1,0 m: 0,5 m delik/kabin ızgarasının katı (incelemedeki 1,8 x 0,9 m bu
# ızgarayla kafiyelenmiyor; panel derzi delik sırasını kesmesin diye 0,5'in katı seçildi)
beton = ly.beton_kalip("beton", ton1="#626466", ton2="#717375", puruz=0.6, islak=0.2,
                       panel=(2.0, 1.0), panel_ton=0.08, derz_gen=0.003, leke=0.0,
                       delik_r=0.015, delik_geo=bool(A["delik"]),
                       izgara=(CX, CZ, RX * 1.05, RZ * 1.1))
kasa = px.mat_basit("kabin_kasa", "#040405", 0.8)      # kadife siyah derz (yüzeyden koyu)
m_delik = px.mat_basit("delik_ici", "#2E2D2A", 0.92)
ic = px.mat_basit("girinti", "#050506", 0.9)
# ıslak ama ayna değil (pürüz 0.25), birikintiler yalnız sağ altta (pürüz 0.15)
zemin = ly.islak_tas("zemin", ton1="#1E1F22", ton2="#27282C", birikinti=0.55, puruz=0.25,
                     bolge_x=2.0, birikinti_puruz=0.15)
icerik = f"{KOK}/icerik/duvar-bekliyor.png"
led = px.mat_led("duvar_led", icerik, SUT * 32, SAT * 32, guc=A["ekran"], maske=0.0,
                 kaplama=0.0, maske_puruz=0.7, siyah="#030304")
# yanık küme (icerik: satır 4–8, sütun 29–33) bu kabinlere düşer: daima ekran
KUME = {(i, j) for i in range(14, 17) for j in range(9, 12)}

# --- Duvar --------------------------------------------------------------------------------------
W_TOP, DUV_H, DER = 44.0, 11.5, 0.6
px.kutu("duvar_sol", (W_TOP / 2 + X0, DER, DUV_H), ((X0 - W_TOP / 2) / 2, DER / 2, 0), mat=beton,
        pah=0.004, taban=True)
px.kutu("duvar_sag", (W_TOP / 2 - X1, DER, DUV_H), ((X1 + W_TOP / 2) / 2, DER / 2, 0), mat=beton,
        pah=0.004, taban=True)
px.kutu("duvar_alt", (X1 - X0, DER, Z0), (0, DER / 2, 0), mat=beton, pah=0.004, taban=True)
px.kutu("duvar_ust", (X1 - X0, DER, DUV_H - Z1), (0, DER / 2, Z1), mat=beton, pah=0.004, taban=True)
px.kutu("girinti", (X1 - X0, 0.05, Z1 - Z0), (0, 0.32, Z0), mat=ic, pah=0, taban=True)
px.kutu("parapet", (W_TOP, DER + 0.06, 0.12), (0, DER / 2 - 0.03, DUV_H), mat=beton, pah=0.006,
        taban=True)
# ölçek: duvarın sağ altında girintili çelik servis kapısı (2,1 m)
celik = px.mat_toz_boya("kapi", "#1B1C1F", 0.55)
px.kutu("kapi_bosluk", (1.1, 0.2, 2.2), (5.25, -0.05, 0), mat=ic, pah=0, taban=True)
px.kutu("kapi", (1.0, 0.04, 2.1), (5.25, -0.12, 0), mat=celik, pah=0.003, taban=True)
px.kutu("kapi_kol", (0.02, 0.04, 0.16), (4.87, -0.16, 1.0), mat=px.mat_firca_metal("kol"),
        pah=0.004, taban=True)

# --- Dönüşüm: beton karolar -> LED kabinleri ------------------------------------------------------
# elipsin içi ekran; kenar bandında beton karolar kabin boyunda kesilmiş ve kademeli olarak öne
# çıkmış (yerinden sökülüyor); dışında çizik ızgara betonun içinde sönerek kaybolur (shader).
rnd = random.Random(A["tohum"])
kabin_say = karo_say = 0
DELIKLER = []
for i in range(SUT):
    for j in range(SAT):
        x = X0 + (i + 0.5) * HG
        z = Z0 + (j + 0.5) * HG
        q = math.hypot((x - CX) / RX, (z - CZ) / RZ) + (rnd.random() - 0.5) * 0.3
        if q < 0.86 or (i, j) in KUME:
            u0, u1 = i / SUT, (i + 1) / SUT
            v0, v1 = j / SAT, (j + 1) / SAT
            ly.led_kabin(f"kabin_{i}_{j}", led, x, z, HG - 0.0015, HG - 0.0015, (u0, u1, v0, v1),
                         kasa=kasa, derinlik=0.3, kenar=0.0015, pah=0.0008)
            kabin_say += 1
        else:
            cik = max(0.0, 1.12 - q) * 0.45 * (0.5 + rnd.random())   # elipse yaklaştıkça öne
            px.kutu(f"karo_{i}_{j}", (HG - 0.004, 0.3, HG - 0.004),
                    (x, 0.15 - cik, z - HG / 2 + 0.002), mat=beton, pah=0.004, taban=True)
            DELIKLER.append((x, -cik, z))
            karo_say += 1
# monolit duvardaki delikler (kadrajın görünen kısmı; ekran alanı ve kapı hariç)
for kx in range(-18, 18):
    for kz in range(0, 23):
        x, z = (kx + 0.5) * HG, (kz + 0.5) * HG
        if X0 < x < X1 and Z0 < z < Z1:
            continue
        if 4.6 < x < 5.9 and z < 2.3:
            continue
        DELIKLER.append((x, 0.0, z))
if A["delik"]:
    kol_d = ly.delik_geometri("delik", "delik_kaynak", r=0.015, derin=0.009, mat=m_delik)
    ly.gizle_kaynak(kol_d)
    for n_, (x, y, z) in enumerate(DELIKLER):
        ly.ornek(f"d_{n_}", kol_d, (x, y, z))
print(f"[01] kabin {kabin_say} · beton karo {karo_say} · delik {len(DELIKLER)}")

# --- Zemin --------------------------------------------------------------------------------------
px.kutu("zemin", (60, 40, 0.1), (0, -18, -0.05), mat=zemin, pah=0)
px.kutu("bordur", (W_TOP, 0.3, 0.06), (0, -0.15, 0), mat=px.mat_tas("bordur_m", "#3A3B3F",
        "#45464A", "#55565A", 0.1, 3.0, 0.5), pah=0.008, taban=True)

# --- Işık ---------------------------------------------------------------------------------------
# yanık hücrelerin çevreye düşen ışığı: önlerinde görünmez alan ışığı (ekran yönünde jelatinli softbox)
LX, LZ = X0 + 31.5 * 0.25 + 0.125, Z1 - 6.5 * 0.25
if A["takviye"] > 0:
    # kümenin önünde, yüzeye çok yakın, geniş açılı: komşu çıkıntılı karoların yan yüzlerine düşer
    ob = px.alan_isigi("ekran_takviye", (LX, -0.04, LZ), (LX, -5.0, LZ - 0.4), guc=A["takviye"],
                       boyut=(1.25, 1.25), renk_="#2A9CF0", yayilma=178)
    ob.visible_glossy = False
# tek sıyırma ışığı: sol üstte, kadraj dışında bir projektör; duvara ~10° ile yatarak soldan sağa
# düşen bir gradyan ve öne çıkmış karoların aşağı-sağa uzun gölgelerini üretir (4300 K)
if A["siyirma"] > 0:
    px.spot("siyirma", (A["sx"], A["sy"], 12.5), (-1.5, 0.0, 7.5), guc=A["siyirma"], aci=A["saci"],
            yumusak=1.0, r=0.3, k=4500)
if A["lamba"] > 0:
    # sağdan alçak lamba: kapının önüne ve ıslak zemine sıcak havuz
    px.spot("lamba", (9.0, -6.0, 4.5), (5.2, -2.0, 0.0), guc=A["lamba"] * 1.5, aci=60,
            yumusak=1.0, r=0.4, k=2700)
if A["sis"] > 0:
    px.sis("pus", (34, 24, 14), (0, -10, 7), yogunluk=A["sis"], anizotropi=0.5, gurultu=0.5,
           gurultu_olcek=0.15)

# --- Kamera: 35 mm, göz hizası, cephe tam karşıdan; dikeyler düz (shift) -------------------------
alt_tan = -0.30   # kadrajın alt kenarı: kameradan ~5 m ötedeki zemin
kaydir = (alt_tan + 18 / 35) / (36 / 35)
px.kamera_duz((0.0, -A["mesafe"], A["cam_z"]), 0.0, 0.0, mm=35, kaydirma_y=kaydir, fstop=5.6,
              odak=A["mesafe"])

BOLGE = tuple(float(v) for v in A["bolge"].split(",")) if A["bolge"] else None
px.render(A["cikti"], blend=A["blend"] or None, bolge=BOLGE)
