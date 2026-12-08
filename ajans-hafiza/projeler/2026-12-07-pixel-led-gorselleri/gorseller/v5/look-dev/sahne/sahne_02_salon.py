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
            "isik": "A", "poz": 0.0, "sis": 0.0028, "ekran": 2.2, "takviye": 130.0,
            "kove": 0.0, "aplik": 1.2, "mm": 28.0, "cam_z": 1.8, "cam_y": -13.9, "fstop": 1.4, "ust_tan": 0.54,
            "kontur": 300.0, "mum_adet": 3,
            "saft": 30.0, "mum": 1, "avize": 0, "bolge": "", "tohum": 3,
            # inceleme-12 (Reels salonu da bu değerleri kullanır; notlar.md):
            "dolgu": 320.0, "dolgu_k": 5000, "saft_renk": "#D6DCE4", "hali_b": "#4A4B4F",
            "plat_gen": 9.2, "plat_on": -1.5, "kenar": 8.0, "kenar_renk": "#DCE6F5",
            "truss_yan": 1, "truss_kontur": 450.0, "mum_isik": 1.2, "votive": 1, "votive_em": 0.7,
            "on_sira": 4, "on_kaydir": -0.5, "pus_on": -5.0, "pus_aniz": 0.22,
            # 02-K (müşteri: "konser alanı belli değil"): konser=1 -> masa/mum yok, ayakta kalabalık,
            # yükseltilmiş sahne, moving-head huzmeleri. konser=0 eski gala salonunu verir.
            "konser": 1, "mh": 6, "mh_guc": 2500.0, "mh_aci": 6.0, "sanatci": 1, "telefon": 1,
            "kisi_sheen": 1.0, "takviye_doy": 0.55, "kalabalik_on": -4.0})
# 02-K: konser modunda değişen salon değerleri (argümanla verilenler ezilmez; notlar.md "02-K")
KONSER = {"cam_z": 3.0, "cam_y": -14.5, "ust_tan": 0.50, "plat_gen": 13.0, "plat_on": -2.0,
          "pus_on": -1.0, "pus_aniz": 0.35, "sis": 0.0024, "dolgu": 0.0, "aplik": 0.0, "saft_renk": "",
          "saft": 45.0, "takviye": 500.0, "fstop": 2.0, "mh_guc": 120000.0}
_verilen = {t.partition("=")[0] for t in sys.argv[sys.argv.index("--") + 1:]} if "--" in sys.argv else set()
if A["konser"]:
    A.update({k: v for k, v in KONSER.items() if k not in _verilen})
# inceleme-8 revizyonu: kamera 4,5 m ileri (ön iki sıra kadraj dışı), f/2.8 odak ekranda; yere değen
# örtü etekleri, banket sandalye silueti, masada tealight; pus 0.0035 + ekran yönünden alçak şaft
# ışıkları; avize = 3 kısa kristal küme; ekran 70 cm'lik etekli platformda, yan perde + truss; kove 0.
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
GEN, TAVAN = (26.0, 9.5) if A["konser"] else (26.0, 7.0)   # 02-K: konser salonu 9,5 m
Y_SAHNE = 0.0                   # sahne arka duvarı
Y_KAM = A["cam_y"]
SUT, SAT, HG = 18, 10, (0.6 if A["konser"] else 0.5)   # LED duvar: 9 x 5 m (02-K: 10,8 x 6 m)
PLATFORM = 1.2 if A["konser"] else 0.8   # 02-K: konser sahnesi 1,2 m
EKRAN_ALT = PLATFORM + 0.06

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
              B=px.renk(A["hali_b"]))   # inceleme-12: nötr gri (eski #34475E mavi-gri)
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
m_ortu = kadife("masa_ortusu", "#2E2F34", 0.8, 0.3)   # inceleme-9: düşük sheen (ekranı ayna gibi yansıtmasın)
m_perde = kadife("siyah_kadife", "#08080A", 0.9, 0.5)
m_dosem = kadife("doseme", "#6B6259", 0.85, 0.6)
m_cerceve = px.mat_basit("sandalye_cerceve", "#141416", 0.35, metal=0.9)
m_ceviz = px.mat_ahsap("ceviz", acik="#4A3322", koyu="#24170F", olcek=0.8, puruz=0.42, yon="Z",
                       kaplama=0.15, panel=(0.6, 4.2), derz="#070504", tohum=2.0)
m_tas = px.mat_tas("pilaster", renk1="#A8A49C", renk2="#BAB5AC", damar="#8C877E",
                   damar_yogun=0.35, olcek=1.2, cilali=True, puruz=0.3, tohum=4.0)
m_tavan = px.mat_basit("tavan", "#8D8A86", 0.85)
m_siyah = px.mat_basit("perde", "#050506", 0.95)
if A["konser"]:   # 02-K: konser salonu kara kutu (siyah boyalı duvar/tavan, mat)
    m_ceviz = m_tas = px.mat_basit("konser_duvar", "#0A0A0C", 0.9)
    m_tavan = px.mat_basit("konser_tavan", "#060607", 0.95)
    m_hali = px.mat_basit("konser_zemin", "#141416", 0.7)   # siyah boyalı beton/epoksi
m_kristal = px.mat_basit("kristal", "#E8ECF2", 0.04, metal=1.0)
m_sahne = px.mat_toz_boya("sahne", "#0B0B0D", 0.6)
m_kasa = px.mat_toz_boya("kabin_kasa", "#0E0F12", 0.5)
icerik = f"{KOK}/icerik/salon-acilis.png"
m_led = px.mat_led("sahne_led", icerik, SUT * 48, SAT * 48, guc=A["ekran"], maske=0.0,
                   kaplama=0.0, maske_puruz=0.7)

# --- Mekân --------------------------------------------------------------------------------------
px.kutu("zemin", (GEN, 40, 0.1), (0, -16, -0.05), mat=m_hali, pah=0)
if A["konser"]:
    A["kove"] = 0.0
px.kutu("tavan", (GEN, 40, 0.2), (0, -16, TAVAN + 0.1), mat=m_tavan, pah=0)
px.kutu("sahne_duvar", (GEN, 0.2, TAVAN), (0, Y_SAHNE + 0.3, 0), mat=m_siyah, pah=0, taban=True)
px.kutu("arka_duvar", (GEN, 0.2, TAVAN), (0, -25.0, 0), mat=m_ceviz, pah=0, taban=True)
# sahne platformu (70 cm) + önünde yere değen siyah kumaş etek (dikey yumuşak kıvrımlar)
# inceleme-12: platform ekran genişliğinde (9,2 m), ön kenar y=-1,5 -> karede yalnız platform boyunca kenar ışığı
PG, PON = A["plat_gen"], Y_SAHNE + A["plat_on"]
px.kutu("sahne", (PG, -A["plat_on"], PLATFORM), (0, Y_SAHNE + A["plat_on"] / 2, 0), mat=m_sahne, pah=0.01,
        taban=True)



def serit_yonu(ob, yon):
    """Uzun alan ışığı (kove şeridi): ışık yönü `yon`, uzun kenar (size_y) dünya Y ekseninde kalsın.
    _bak'ın track_quat'ı şeridi düşeye çevirebiliyordu."""
    from mathutils import Matrix, Vector
    d = Vector(yon).normalized()
    zl = -d
    yl = Vector((0, 1, 0))
    yl = (yl - zl * yl.dot(zl)).normalized()
    xl = yl.cross(zl)
    ob.rotation_euler = Matrix((xl, yl, zl)).transposed().to_euler()

def etek(ad, w, h, konum, mat, dalga=0.025, adim=0.22, don_z=0.0):
    """Dikey kıvrımlı kumaş etek/perde (ön yüz -Y): sinüs profilli şerit."""
    import bmesh
    me = bpy.data.meshes.new(ad)
    bm = bmesh.new()
    n = max(8, int(w / adim * 8))
    alt, ust = [], []
    for k in range(n + 1):
        x = -w / 2 + w * k / n
        y = dalga * math.sin(2 * math.pi * x / adim)
        alt.append(bm.verts.new((x, y + dalga * 0.6, 0.0)))   # tabanda hafif açılma
        ust.append(bm.verts.new((x, y, h)))
    for k in range(n):
        bm.faces.new((alt[k], alt[k + 1], ust[k + 1], ust[k]))
    bm.to_mesh(me)
    bm.free()
    for p_ in me.polygons:
        p_.use_smooth = True
    ob = bpy.data.objects.new(ad, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    ob.location = konum
    ob.rotation_euler = (0, 0, math.radians(don_z))
    return ob


import bpy  # noqa: E402
# inceleme-12: etek ayrı malzeme (parlamasız mat siyah kadife: sheen yok), ışıklardan hariç (aşağıda)
m_etek = kadife("etek_kadife", "#040405", 1.0, 0.0)
o_etek = etek("sahne_etek", PG, PLATFORM - 0.03, (0, PON + 0.005, 0), m_etek, 0.015, 0.18)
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
        o = px.alan_isigi(f"kove_{sx}", (sx * 4.95, -14, TAVAN - 0.45), (sx * 4.0, -14, TAVAN),
                          guc=30.0 * A["kove"] * 28, boyut=(0.05, 28.0), k=2700, yayilma=90)
        serit_yonu(o, (-sx * 0.95, 0.0, 0.45))
# spot gövdeleri (sönük): tavanda koyu halkalar
for k in range(10):
    for sx in (-1, 1):
        px.silindir(f"spot_{sx}_{k}", 0.07, 0.02, (sx * 8.5, Y_SAHNE - 3 - k * 3.0, TAVAN - 0.01),
                    mat=m_siyah, seg=20)
# avize: sarkıt halkası (yağmur çizgisi) kaldırıldı. Kısa kristal küme seçeneği avize=1 ile açılır;
# varsayılan kapalı: küme üst raya (logo bölgesi) düşüyor ve #3D8EFF kontrastını bozuyordu
kol_av = ly.koleksiyon("kristal")
s0 = px.silindir("kristal_parca", 0.012, 0.16, (0, 0, -0.08), mat=m_kristal, seg=6, pah=0)
ly.koleksiyona_tasi(s0, kol_av)
ly.gizle_kaynak(kol_av)
for n_, av_y in enumerate((-5.0, -9.5, -14.0) if A["avize"] else ()):
    for k in range(160):
        r_ = 0.75 * math.sqrt(rnd.random())
        a_ = rnd.random() * 2 * math.pi
        derin = 0.25 + 0.55 * (1 - (r_ / 0.75) ** 2)       # ortası daha uzun: damla formu
        ly.ornek(f"kr_{n_}_{k}", kol_av, (r_ * math.cos(a_), av_y + r_ * math.sin(a_),
                                         TAVAN - 0.35 - rnd.random() * derin))
    px.silindir(f"avize_tavan_{n_}", 0.8, 0.04, (0, av_y, TAVAN - 0.3), mat=m_kristal, seg=48)

# --- LED duvar --------------------------------------------------------------------------------
X0 = -SUT * HG / 2
for i in range(SUT):
    for j in range(SAT):
        ly.led_kabin(f"kabin_{i}_{j}", m_led, X0 + (i + 0.5) * HG, EKRAN_ALT + (j + 0.5) * HG,
                     HG - 0.0015, HG - 0.0015, (i / SUT, (i + 1) / SUT, j / SAT, (j + 1) / SAT),
                     kasa=m_kasa, derinlik=0.1, y=Y_SAHNE - 0.2)
# ekran platformda: alt kayıt profili, iki yanda siyah kadife masking, üstte truss silueti
px.kutu("ekran_alt_profil", (SUT * HG + 0.04, 0.16, EKRAN_ALT - PLATFORM),
        (0, Y_SAHNE - 0.17, PLATFORM), mat=m_sahne, pah=0.003, taban=True)
EW = SUT * HG
for sx in (-1, 1):
    etek(f"masking_{sx}", 2.4, TAVAN, (sx * (EW / 2 + 1.25), Y_SAHNE - 0.35, 0.0),
         m_perde, 0.05, 0.3)
TZ = EKRAN_ALT + SAT * HG + (0.6 if A["truss_yan"] else 0.9)   # inceleme-12: kiriş tavana gömülmesin
# inceleme-12: truss alüminyum (ışığı yakalasın); iki yanda yerden yükselen 40 cm kare kule (goal post)
m_truss = px.mat_basit("truss_al", "#AEB3BA", 0.32, metal=1.0) if A["truss_yan"] else m_sahne
TX = EW / 2 + 0.35                                   # kule ekseni (kordlar 4,65–5,05 m)
KL = 2 * TX + 0.4 if A["truss_yan"] else EW + 5.0     # kiriş boyu
for dz in (0.0, 0.4):
    for dy in (0.0, 0.4):
        px.silindir(f"truss_k_{dz}_{dy}", 0.024, KL, (0, Y_SAHNE - 0.6 - dy, TZ + dz),
                    (0, 90, 0), mat=m_truss, seg=12)
for k in range(int(KL / 0.4)):
    x = -KL / 2 + k * 0.4
    for dy in (0.0, 0.4):
        o = px.silindir(f"truss_d_{k}_{dy}", 0.01, 0.57, (x + 0.2, Y_SAHNE - 0.6 - dy, TZ + 0.2),
                        (0, 45 if k % 2 else -45, 0), mat=m_truss, seg=8)
if A["truss_yan"]:
    KH = TZ + 0.4                                    # kule boyu: yerden kirişin üstüne
    for sx in (-1, 1):
        cx = sx * TX
        for ox in (-0.2, 0.2):
            for dy in (0.0, 0.4):
                px.silindir(f"kule_k_{sx}_{ox}_{dy}", 0.024, KH, (cx + ox, Y_SAHNE - 0.6 - dy, KH / 2),
                            mat=m_truss, seg=12)
        px.kutu(f"kule_taban_{sx}", (0.6, 0.6, 0.012), (cx, Y_SAHNE - 0.8, 0), mat=m_sahne, pah=0.002,
                taban=True)
        for k in range(int(KH / 0.4)):
            z = k * 0.4 + 0.2
            ang = 45 if k % 2 else -45
            for dy in (0.0, 0.4):        # ön ve arka yüz çaprazları (X yönünde)
                px.silindir(f"kule_d_{sx}_{k}_{dy}", 0.01, 0.57, (cx, Y_SAHNE - 0.6 - dy, z),
                            (0, ang, 0), mat=m_truss, seg=8)
            for ox in (-0.2, 0.2):       # yan yüz çaprazları (Y yönünde)
                px.silindir(f"kule_y_{sx}_{k}_{ox}", 0.01, 0.57, (cx + ox, Y_SAHNE - 0.8, z),
                            (ang, 0, 0), mat=m_truss, seg=8)
for sx in (-1, 1):
    px.silindir(f"truss_zincir_{sx}", 0.008, TAVAN - TZ, (sx * EW / 2, Y_SAHNE - 0.8,
                (TAVAN + TZ) / 2), mat=m_sahne, seg=6)
# inceleme-9: salonun rengi ekrandan gelsin — takviye ışığı içeriğin ortalama rengi (düz mavi değil)
_doy = A["takviye_doy"] if A["konser"] else 0.25   # 02-K: ekran ışığı camgöbeği/mor taşısın
EKRAN_RENK = tuple(_doy * c + (1 - _doy) for c in px.ortalama_renk(icerik)[0])   # neredeyse nötr: renk şaftlardan ve ekran yüzeyinden gelsin, filtre hissi olmasın
print(f"[02] ekran ortalama renk {EKRAN_RENK}")
# inceleme-9 not 3: sahne okunur olsun — platformun ön kenarında ekran ışığını yakalayan fırçalı
# alüminyum burun profili (ince ışık çizgisi) + truss'a arkadan/üstten 3 kontur ışığı
px.kutu("sahne_burun", (PG, 0.05, 0.03), (0, PON - 0.02, PLATFORM - 0.03),
        mat=px.mat_basit("burun_al", "#D5D9DF", 0.08, metal=1.0), pah=0.008, seg=4, taban=True)
# burun profilinin altında sahne basamak ışığı şeridi (etkinlik sahnelerinde standart): ince, sönük
# inceleme-12: kesintisiz sahne kenarı ışığı (eteğin önünde, burnun altında; yalnız platform boyu)
o_serit = px.kutu("sahne_serit", (PG, 0.01, 0.012), (0, PON - 0.032, PLATFORM - 0.046),
                  mat=px.mat_emisyon("serit", A["kenar_renk"], A["kenar"]), pah=0, taban=True)
o_serit.visible_diffuse = o_serit.visible_glossy = False   # yönlü kenar ışığı: eteği yıkamaz
if A["kontur"] > 0:
    for n_, sx in enumerate((-EW / 2 + 0.6, 0.0, EW / 2 - 0.6)):
        if A["truss_yan"]:   # inceleme-12: önden-üstten dar kontur: alüminyum kordlarda parlak çizgi
            o = px.spot(f"truss_kontur_{n_}", (sx, Y_SAHNE - 3.0, TAVAN - 0.1), (sx, Y_SAHNE - 0.8, TZ + 0.2),
                        guc=A["kontur"], aci=18, yumusak=0.5, r=0.05, k=7000)
        else:
            o = px.spot(f"truss_kontur_{n_}", (sx, Y_SAHNE - 0.05, TAVAN - 0.08), (sx, Y_SAHNE - 1.6, TZ - 0.4),
                        guc=A["kontur"], aci=28, yumusak=0.6, r=0.1, k=7000)
        o.visible_glossy = True
if A["truss_yan"] and A["truss_kontur"] > 0:
    # kulelere arka-yandan 3 kontur (alt/orta/üst): alüminyum kordların dış-ön kenarı parlar
    for sx in (-1, 1):
        for n_, z in enumerate((1.4, 3.4, 5.4)):
            o = px.spot(f"kule_kontur_{sx}_{n_}", (sx * (TX + 1.2), Y_SAHNE - 0.5, z + 0.5),
                        (sx * TX, Y_SAHNE - 0.8, z), guc=A["truss_kontur"], aci=22, yumusak=0.5,
                        r=0.05, k=6500)
if A["takviye"] > 0:
    ob = px.alan_isigi("ekran_takviye", (0, Y_SAHNE - 0.25, EKRAN_ALT + SAT * HG / 2),
                       (0, -20, EKRAN_ALT + SAT * HG / 2 - 1.0), guc=A["takviye"],
                       boyut=(SUT * HG, SAT * HG), renk_=EKRAN_RENK, yayilma=150)
    ob.visible_glossy = False
# açılış anı: ekran yönünden alçak, dar açılı, görünmez alan ışıkları -> sandalye sırtlarında mavi
# kontur ve sıralar arasında pusta görünür şaftlar
if A["saft"] > 0:
    # şaftlar ekranın o bölgesindeki renkte: solda mavi, ortada camgöbeği, sağda mor
    for n_, (sx, rk) in enumerate(((-3.2, "#2F6FF0"), (0.0, "#22C6E6"), (3.2, "#8457EA"))):
        ob = px.alan_isigi(f"saft_{n_}", (sx, Y_SAHNE - 0.4, EKRAN_ALT + 0.5),
                           (sx * 1.6, -20.0, 0.7), guc=A["saft"], boyut=(2.4, 0.5),
                           renk_=A["saft_renk"] or rk, yayilma=22)   # inceleme-12: nötr pus
        ob.visible_glossy = False

# --- Masa ve sandalye (örnekleme) -----------------------------------------------------------------
KONSER_MOD = bool(A["konser"])
if KONSER_MOD:   # 02-K: masa/mum yok; mobilya kaynağı yine kurulur ama örneklenmez
    A["on_sira"], A["mum"] = -2, 0
kol_s = ly.koleksiyon("sandalye")
parca = []


def boru(ad, noktalar, r, mat):
    """Nokta listesinden bükülmüş boru (eğri + bevel): banket sandalye çerçevesi."""
    cu = bpy.data.curves.new(ad, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(noktalar) - 1)
    for k, (x, y, z) in enumerate(noktalar):
        sp.points[k].co = (x, y, z, 1)
    ob = bpy.data.objects.new(ad, cu)
    bpy.context.scene.collection.objects.link(ob)
    cu.materials.append(mat)
    return ob


# oturak: döşemeli minder + ince çerçeve
parca.append(px.kutu("s_oturak", (0.44, 0.43, 0.06), (0, 0.01, 0.43), mat=m_dosem, pah=0.022,
                     taban=True))
# sırt: kemerli üst, sırt minderi ile kemer arasında tutamak boşluğu (siluet bunu okutur)
ARK = [(-0.215 + 0.43 * k / 16, -0.235 - 0.006 * math.sin(math.pi * k / 16),
        0.93 + 0.045 * math.sin(math.pi * k / 16)) for k in range(17)]
cer = [(-0.215, -0.20, 0.0), (-0.215, -0.215, 0.45)] + ARK + [(0.215, -0.215, 0.45),
                                                                (0.215, -0.20, 0.0)]
parca.append(boru("s_cerceve_arka", cer, 0.0105, m_cerceve))
parca.append(boru("s_ayak_on_sol", [(-0.21, 0.205, 0.0), (-0.205, 0.2, 0.44)], 0.0105, m_cerceve))
parca.append(boru("s_ayak_on_sag", [(0.21, 0.205, 0.0), (0.205, 0.2, 0.44)], 0.0105, m_cerceve))
parca.append(boru("s_yan_sol", [(-0.212, -0.215, 0.44), (-0.205, 0.2, 0.44)], 0.009, m_cerceve))
parca.append(boru("s_yan_sag", [(0.212, -0.215, 0.44), (0.205, 0.2, 0.44)], 0.009, m_cerceve))
sirt = px.kutu("s_sirt", (0.41, 0.05, 0.34), (0, -0.215, 0.5), (-6, 0, 0), mat=m_dosem, pah=0.02,
               taban=True)
parca.append(sirt)
for p_ in parca:
    ly.koleksiyona_tasi(p_, kol_s)
ly.gizle_kaynak(kol_s)
kol_m = ly.koleksiyon("masa")


def ortu(ad, w, d, h, mat, dalga=0.015, adet=7):
    """Masa örtüsü: yuvarlatılmış dikdörtgen etek, yere değen hafif açılma, masa başına ~7 düşük
    frekanslı dikey dalga (1–2 cm); üstte kapak."""
    import bmesh
    me = bpy.data.meshes.new(ad)
    bm = bmesh.new()
    cevre = []
    n = 160
    P = 2 * (w + d)
    for k in range(n):
        t = P * k / n
        if t < w:
            x, y, nx, ny = -w / 2 + t, -d / 2, 0, -1
        elif t < w + d:
            x, y, nx, ny = w / 2, -d / 2 + (t - w), 1, 0
        elif t < 2 * w + d:
            x, y, nx, ny = w / 2 - (t - w - d), d / 2, 0, 1
        else:
            x, y, nx, ny = -w / 2, d / 2 - (t - 2 * w - d), -1, 0
        cevre.append((x, y, nx, ny, t))
    kat = []
    for z, acil in ((h, 0.0), (h * 0.6, 0.004), (h * 0.25, 0.012), (0.0, 0.03)):
        hal = []
        for x, y, nx, ny, t in cevre:
            dd = acil + dalga * (z < h) * (1 - z / h) * 1.6 * math.sin(2 * math.pi * t / (P / (adet * 2.4)))
            hal.append(bm.verts.new((x + nx * dd, y + ny * dd, z)))
        kat.append(hal)
    for a_, b_ in zip(kat[:-1], kat[1:]):
        for k in range(n):
            bm.faces.new((a_[k], a_[(k + 1) % n], b_[(k + 1) % n], b_[k]))
    bm.faces.new(kat[0])
    bm.to_mesh(me)
    bm.free()
    for p_ in me.polygons:
        p_.use_smooth = True
    ob = bpy.data.objects.new(ad, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    mod = ob.modifiers.new("yumusat", "SUBSURF")
    mod.levels = mod.render_levels = 1
    return ob


mp = [ortu("m_ortu", 1.82, 0.5, 0.75, m_ortu)]
m_mum_cam = px.mat_cam("mum_cam", "#F4F1EA", puruz=0.15)
if A["votive"]:
    # inceleme-12: buzlu kehribar votive (Ø6 cm, 7 cm): içindeki tealight ışığıyla kor gibi parlar
    m_mum_cam = px.mat_cam("mum_votive", "#F6C07A", puruz=0.5)
    _p = m_mum_cam.node_tree.nodes["Principled BSDF"] if "Principled BSDF" in m_mum_cam.node_tree.nodes else \
        [n for n in m_mum_cam.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0]
    _p.inputs["Emission Color"].default_value = px.renk("#FF9A3C")
    _p.inputs["Emission Strength"].default_value = A["votive_em"]
m_alev = px.mat_emisyon("alev", "#FF9A3C", 9.0)   # en parlak nokta ekran kalsın
# inceleme-12: votive'ler sandalye sırtlarının ARASINDA (sırtlar ±0,6'da; eski -0,55/0,15/0,62 sırtın arkasında
# kalıyordu) -> masa başına 6 (votive dizisi), kameradan görünür
MUM_X = (-0.85, -0.51, -0.17, 0.17, 0.51, 0.85) if A["votive"] else (-0.55, 0.15, 0.62)
for k, x in enumerate(MUM_X):
    if not A["mum"] or (not A["votive"] and A["mum_adet"] < 3 and k == 1):
        continue
    mp.append(px.silindir(f"m_mum_{k}", 0.03 if A["votive"] else 0.022, 0.07 if A["votive"] else 0.035,
                          (x, 0.08, 0.768 + (0.017 if A["votive"] else 0)), mat=m_mum_cam, seg=20, pah=0.002))
    if A["mum_isik"] > 0:   # tealight örtüye sıcak havuz düşürür (örnekli koleksiyonda: her masada)
        mp.append(px.nokta_isik(f"m_isik_{k}", (x, 0.08, 0.79), guc=A["mum_isik"], r=0.01, k=1900))
    mp.append(px.silindir(f"m_alev_{k}", 0.005, 0.016, (x, 0.08, 0.79), mat=m_alev, seg=8, pah=0))
for k in range(3):
    mp.append(px.silindir(f"m_sise_{k}", 0.032, 0.21, (-0.45 + k * 0.6, 0.15, 0.855),
                          mat=px.mat_cam(f"sise_cam_{k}", "#EEF3F6"), seg=20, pah=0.004))
for p_ in mp:
    ly.koleksiyona_tasi(p_, kol_m)
ly.gizle_kaynak(kol_m)
# sınıf düzeni: ortada 3 masalık blok, iki yanda koridor ve yan bloklar; kamera orta bloğun
# arkasında (ön planda sandalye sırtları siluet olarak okunur)
say = 0
on_sira, on_r, sira_nesne = [], None, []
xs = [-1.9, 0.0, 1.9] + [sx * (4.75 + t * 1.9) for sx in (-1, 1) for t in range(5)]
for r_ in range(0 if KONSER_MOD else 13):
    y = Y_SAHNE - 6.0 - r_ * 1.35   # sahne önünde boş pist: platform sandalyelerin üstünden okunur
    # inceleme-12: kameraya en yakın kurulan sıra `on_kaydir` kadar yaklaşır (araya 1,85 m'lik geçit):
    # votive dizisi başlık bandının (y 852–1052) altına, alt üçte bire düşer; ondan yakını kurulmaz
    if A["on_sira"] >= 0 and r_ == A["on_sira"]:
        y += A["on_kaydir"]
    if A["on_sira"] >= 0 and r_ > A["on_sira"]:
        continue
    if y - 0.8 < Y_KAM:          # kameranın arkasındaki sıralar kurulmaz
        continue
    if on_r is None or r_ > on_r:
        on_r = r_
        sira_nesne.append([])
        on_sira = sira_nesne[-1]
    for x in xs:
        if abs(x) + 0.95 > GEN / 2 - 0.6:
            continue
        on_sira.append(ly.ornek(f"masa_{r_}_{x}", kol_m, (x, y, 0)))
        for c in (-0.6, 0.0, 0.6):
            on_sira.append(ly.ornek(f"sand_{r_}_{x}_{c}", kol_s,
                     (x + c + rnd.uniform(-0.03, 0.03), y - 0.55 + rnd.uniform(-0.04, 0.04), 0),
                     rnd.uniform(-4, 4)))
            say += 1
print(f"[02] sandalye {say}")
# inceleme-9: kameraya en yakın sıra ekran takviyesini ve şaftları almaz -> yalnız mum ışığı ve
# kontur; f/1.4'te bokeh siluet olur (ön masada parlayan örtü kalmaz, başlık rezervi sakin)
# inceleme-9 (KK: başlık 2. satırı 2,1:1): şaftlar masa/sandalyeye hiç düşmez (yalnız pusta
# görünür); takviye en yakın 3 sırayı aydınlatmaz -> başlık bölgesindeki örtüler koyu kalır
yakin = [o for sira in sira_nesne[-3:] for o in sira]
hepsi = [o for sira in sira_nesne for o in sira]
if KONSER_MOD:
    import konser_kalabalik as kk   # 02-K: kalabalık, sanatçı, moving-head (ayrı modül)
    hepsi = kk.kur(A, px, ly, rnd, dict(Y_SAHNE=Y_SAHNE, Y_KAM=Y_KAM, GEN=GEN, TAVAN=TAVAN,
                                        PLATFORM=PLATFORM, EW=EW, TZ=TZ, PON=PON, PG=PG,
                                        EKRAN_ALT=EKRAN_ALT, EKRAN_UST=EKRAN_ALT + SAT * HG))
if "ekran_takviye" in bpy.data.objects:
    px.isik_haric(bpy.data.objects["ekran_takviye"], yakin)
for ad_ in [o.name for o in bpy.data.objects if o.type == "LIGHT" and o.name not in ("saft_0", "saft_1", "saft_2", "ekran_takviye")
            and not o.name.startswith(("m_isik", "mh_"))]:
    px.isik_haric(bpy.data.objects[ad_], [o_etek])
if "ekran_takviye" in bpy.data.objects:   # takviye zaten yakın sıraları hariç tutuyor: eteği de ekle
    _col = bpy.data.objects["ekran_takviye"].light_linking.receiver_collection
    _col.objects.link(o_etek)
    for _co in _col.collection_objects:
        _co.light_linking.link_state = "EXCLUDE"
for ad_ in ["saft_0", "saft_1", "saft_2"] + [o.name for o in bpy.data.objects if o.type == "LIGHT" and o.name.startswith("mh_")]:
    # 02-K: moving-head huzmeleri de yalnız pusta görünür (kalabalıkta sıcak nokta/patlama yok)
    if ad_ in bpy.data.objects:
        px.isik_haric(bpy.data.objects[ad_], hepsi + [o_etek])

# inceleme-12: salon dolgusu nötr (house light %5): pus ve mobilya nötr griye otursun, renk ekrandan
if A["dolgu"] > 0:
    # salonun arka tavanından sahneye doğru yumuşak dolgu: sandalye sırtları ve örtü önleri nötr gri okunur,
    # siyah etek (ışıktan hariç) bunlardan ayrışır
    _d = px.alan_isigi("salon_dolgu", (0, -15.5, TAVAN - 0.3), (0, -6.0, 0.0), guc=A["dolgu"], boyut=(18.0, 3.0),
                       k=A["dolgu_k"], yayilma=90)
    px.isik_haric(_d, [o_etek] + yakin)   # en yakın 3 sıra (başlık bandı) siluet kalır

# --- Pus -----------------------------------------------------------------------------------------
if A["sis"] > 0:
    # inceleme-12: pus yalnız seyirci alanında (y <= pus_on); pistte pus yok -> platform eteği siyah okunur,
    # ekranın alt kenarı gri perdeye gömülmez
    _py0, _py1 = -25.5, A["pus_on"]
    px.sis("pus", (GEN - 0.5, _py1 - _py0, TAVAN - 0.1), (0, (_py0 + _py1) / 2, TAVAN / 2), yogunluk=A["sis"],
           anizotropi=A["pus_aniz"], gurultu=0.45, gurultu_olcek=0.25)

# --- Kamera: 28 mm, salonun arka-orta noktası, 1,8 m; dikeyler düz, ekran üst üçte birde ---------
# inceleme-9: kamera 3 m ileri, 0,4 m aşağı; ekran kadrajda aynı yerde kalsın diye üst kenar tanjantı
ust_tan = A["ust_tan"]
kaydir = (ust_tan - 18 / A["mm"]) / (36 / A["mm"])
px.kamera_duz((0.0, Y_KAM, A["cam_z"]), 0.0, 0.0, mm=A["mm"], kaydirma_y=kaydir,
              fstop=A["fstop"], odak=abs(Y_KAM - (Y_SAHNE - 0.2)))   # odak ekranda

BOLGE = tuple(float(v) for v in A["bolge"].split(",")) if A["bolge"] else None
px.render(A["cikti"], blend=A["blend"] or None, bolge=BOLGE)
