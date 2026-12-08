"""PiXeL v5 · Reels "Pikselden sahneye" (PX-06) — tek plan, f1–360, 30 fps, 1080×1920.

Fikir (yazısız): film logonun tek bir pikselinden (X harfinin orta noktası, P0) başlar; kamera
log-mesafe sürücüsüyle geri çekilir, kabinler halka halka yerine kilitlenip duvarı kurar, salon
kararır ve ekran açılır; içerik piksel piksel logoya döner (son kart eşleşen geçişi).

Zaman çizelgesi: reels/kurgu.md (kare numaraları ve ses olayları kilitli: f10, f31/39/47/55,
f106/121/136, f166–190, f196, f256–270, f271). Sahne 02 plate sahnesinden (look-dev/sahne/
sahne_02_salon.py) türetildi: aynı salon, aynı 18×10 kabinlik 9×5 m LED duvar, f270'te aynı kamera.
Kurgu.md'nin 6×3,5 m duvarı ve 14 m varış mesafesi buna göre ölçeklendi (3d notu).

Çalıştır:
  PY=/home/user/skills/.venv-blender/bin/python
  # animatik (270×480 / 8 örnek, tüm kareler, var olan kare atlanır):
  $PY sahne_reels.py -- mod=animatik
  # parça parça son render (1080×1920, 160 örnek, hareket bulanıklığı + pus):
  $PY sahne_reels.py -- mod=son bas=1 son=90
  # tek kare (süre ölçümü / KK):
  $PY sahne_reels.py -- mod=son kare=150 cikti=/yol/k150.png
Ölçüler modelleme tahminidir; hiçbir yazıda teknik değer olarak kullanılmaz. 3D görselleştirmedir.
"""
import math
import os
import random
import sys

sys.path.insert(0, "/home/user/skills/ajans-hafiza/projeler/2026-12-07-pixel-led-gorselleri/"
                   "gorseller/v5/look-dev/sahne")
import ld_yardim as ly  # noqa: E402
import bpy  # noqa: E402
px = ly.px
M = px._math

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # .../v5/reels
A = px.arg({"mod": "animatik", "x": 0, "y": 0, "ornek": 0, "bas": 1, "son": 360, "adim": 1,
            "kare": 0, "cikti": "", "klasor": "", "blend": "", "sis": -1.0, "bulanik": -1,
            "tohum": 3, "avize": 0, "mum": 1})
ANIMATIK = A["mod"] == "animatik"
if ANIMATIK:
    X, Y, ORNEK = A["x"] or 270, A["y"] or 480, A["ornek"] or 8
    SIS = 0.0 if A["sis"] < 0 else A["sis"]
    BULANIK = A["bulanik"] == 1
    KLASOR = A["klasor"] or f"{KOK}/animatik"
else:
    X, Y, ORNEK = A["x"] or 1080, A["y"] or 1920, A["ornek"] or 160
    SIS = 0.0035 if A["sis"] < 0 else A["sis"]
    BULANIK = A["bulanik"] != 0
    KLASOR = A["klasor"] or f"{KOK}/render"

px.sifirla()
if ANIMATIK:
    c = px.cycles(ornek=ORNEK, x=X, y=Y, clamp_dolayli=5.0, sekme=(2, 1, 1, 2, 0),
                  hareket_bulaniklik=BULANIK)
    c.use_adaptive_sampling = False
    try:
        c.denoising_prefilter = "FAST"
        c.denoising_quality = "BALANCED"
    except Exception:
        pass
    sc = bpy.context.scene
    sc.render.use_simplify = True
    sc.render.simplify_subdivision_render = 0
    sc.render.image_settings.color_depth = "8"
else:
    c = px.cycles(ornek=ORNEK, x=X, y=Y, clamp_dolayli=5.0, sekme=(10, 4, 4, 4, 2),
                  hareket_bulaniklik=BULANIK)
sc = bpy.context.scene
sc.render.motion_blur_shutter = 0.5
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, 360
px.renk_yonetimi(bakis="AgX - Medium High Contrast")
px.dunya("#000000", 0.0)
rnd = random.Random(A["tohum"])

# ================= 02 plate sahnesinden (sahne_02_salon.py) aynen alınan salon ==================
# --- Ölçüler ------------------------------------------------------------------------------------
GEN, TAVAN = 26.0, 7.0          # salon genişliği, tavan yüksekliği
Y_SAHNE = 0.0                   # sahne arka duvarı
Y_KAM = -17.5                   # 02 plate kamerası (f270 varış)
A_CAMZ = 2.2
SUT, SAT, HG = 18, 10, 0.5      # LED duvar: 9 x 5 m
PLATFORM = 0.7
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
m_ortu = kadife("masa_ortusu", "#5E6066", 0.75, 1.0)
m_perde = kadife("siyah_kadife", "#08080A", 0.9, 0.5)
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
# --- Mekân --------------------------------------------------------------------------------------
px.kutu("zemin", (GEN, 40, 0.1), (0, -16, -0.05), mat=m_hali, pah=0)
px.kutu("tavan", (GEN, 40, 0.2), (0, -16, TAVAN + 0.1), mat=m_tavan, pah=0)
px.kutu("sahne_duvar", (GEN, 0.2, TAVAN), (0, Y_SAHNE + 0.3, 0), mat=m_siyah, pah=0, taban=True)
px.kutu("arka_duvar", (GEN, 0.2, TAVAN), (0, -25.0, 0), mat=m_ceviz, pah=0, taban=True)
# sahne platformu (70 cm) + önünde yere değen siyah kumaş etek (dikey yumuşak kıvrımlar)
px.kutu("sahne", (12.0, 2.6, PLATFORM), (0, Y_SAHNE - 1.3, 0), mat=m_sahne, pah=0.01, taban=True)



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
etek("sahne_etek", 12.0, PLATFORM, (0, Y_SAHNE - 2.63, 0), m_perde, 0.02, 0.18)
# yan duvarlar: ceviz dikey paneller + açık taş pilasterler (referans), aplikler
for sx in (-1, 1):
    px.kutu(f"yan_{sx}", (0.2, 40, TAVAN), (sx * GEN / 2, -16, 0), mat=m_ceviz, pah=0, taban=True)
    for k in range(6):
        y = Y_SAHNE - 2.5 - k * 4.2
        px.kutu(f"pilaster_{sx}_{k}", (0.25, 0.9, TAVAN - 1.0), (sx * (GEN / 2 - 0.12), y, 0),
                mat=m_tas, pah=0.006, taban=True)
        ap = px.mat_emisyon(f"aplik_{sx}_{k}", "#FFB070", 24.0)   # anahtarlı: %40 -> f190 02 değeri
        px.kutu(f"aplik_{sx}_{k}", (0.08, 0.14, 0.5), (sx * (GEN / 2 - 0.3), y - 1.0, 2.3), mat=ap,
                pah=0.01, taban=True)
# tavan: merkezi kaset (girinti) + kovede gizli sıcak şerit (%5'e kısılmış)
px.kutu("kaset_kenar_sol", (2.0, 30, 0.5), (-6.0, -14, TAVAN - 0.5), mat=m_tavan, pah=0.01,
        taban=True)
px.kutu("kaset_kenar_sag", (2.0, 30, 0.5), (6.0, -14, TAVAN - 0.5), mat=m_tavan, pah=0.01,
        taban=True)
# kove ışıkları: aşağıda anahtarlı (REELS — salon ışıkları)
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


# =================================================================================================
# REELS — animasyon yardımcıları
# =================================================================================================
def _fcurves(idb):
    """Blender 4.4+ katmanlı eylem (slotted action) ile eski API arasında fcurve listesi."""
    ad = idb.animation_data
    act = ad.action
    try:
        return act.fcurves
    except AttributeError:
        from bpy_extras import anim_utils
        return anim_utils.action_get_channelbag_for_slot(act, ad.action_slot).fcurves


def anahtar(sahip, yol, kareler, indeks=-1, idb=None):
    """kareler: [(kare, değer, geçiş)] — geçiş bu anahtardan sonraki parçanın eğrisi:
    'B' Bezier (auto clamped) · 'L' doğrusal · 'C' sabit · 'GI'/'GO'/'GIO' quad ease in/out/in-out ·
    'SI'/'SO'/'SIO' sinüs ease. idb: anahtarın yazıldığı ID (düğüm değerleri için node_tree)."""
    for f, v, _ in kareler:
        if indeks >= 0:
            getattr(sahip, yol)[indeks] = v
            sahip.keyframe_insert(yol, index=indeks, frame=f)
        else:
            setattr(sahip, yol, v)
            sahip.keyframe_insert(yol, frame=f)
    idb = idb or sahip.id_data
    yol_tam = sahip.path_from_id(yol) if hasattr(sahip, "path_from_id") and sahip != idb else yol
    for fc in _fcurves(idb):
        if fc.data_path != yol_tam or (indeks >= 0 and fc.array_index != indeks):
            continue
        tablo = {f: g for f, _, g in kareler}
        for kp in fc.keyframe_points:
            g = tablo.get(int(round(kp.co[0])), "B")
            kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
            if g == "B":
                kp.interpolation = "BEZIER"
            elif g == "L":
                kp.interpolation = "LINEAR"
            elif g == "C":
                kp.interpolation = "CONSTANT"
            else:
                kp.interpolation = "SINE" if g.startswith("S") else "QUAD"
                kp.easing = {"I": "EASE_IN", "O": "EASE_OUT", "IO": "EASE_IN_OUT"}[g[1:]]
        fc.update()
        return fc
    return None


def deger(nt, ad, v0, x=-2000, y=0):
    """Anahtarlanabilir değer düğümü (shader içi animasyon kanalı)."""
    n = px.D(nt, "ShaderNodeValue", x, y)
    n.name = n.label = ad
    n.outputs[0].default_value = v0
    return n


def dkey(nt, ad, kareler):
    n = nt.nodes[ad]
    return anahtar(n.outputs[0], "default_value", kareler, idb=nt)


def lt(nt, a, b):
    return M(nt, "LESS_THAN", a, b)


def gt(nt, a, b):
    return M(nt, "GREATER_THAN", a, b)


def esit(nt, a, hedef):
    return lt(nt, M(nt, "ABSOLUTE", M(nt, "SUBTRACT", a, float(hedef))), 0.5)


def carp(nt, *ler):
    o = ler[0]
    for b in ler[1:]:
        o = M(nt, "MULTIPLY", o, b)
    return o


def topla(nt, *ler):
    o = ler[0]
    for b in ler[1:]:
        o = M(nt, "ADD", o, b)
    return o


def rgb_olc(nt, renk_s, olc):
    """renk (soket ya da HEX) × skaler -> renk soketi."""
    mx = px.D(nt, "ShaderNodeMix", 0, 0, data_type="RGBA", blend_type="MULTIPLY")
    mx.inputs["Factor"].default_value = 1.0
    if isinstance(renk_s, str):
        mx.inputs["A"].default_value = px.renk(renk_s)
    else:
        nt.links.new(renk_s, mx.inputs["A"])
    cc = px.D(nt, "ShaderNodeCombineColor", 0, 0)
    for k in ("Red", "Green", "Blue"):
        nt.links.new(olc, cc.inputs[k])
    nt.links.new(cc.outputs[0], mx.inputs["B"])
    return mx.outputs["Result"]


def rgb_topla(nt, *ler):
    o = ler[0]
    for b in ler[1:]:
        mx = px.D(nt, "ShaderNodeMix", 0, 0, data_type="RGBA", blend_type="ADD")
        mx.inputs["Factor"].default_value = 1.0
        nt.links.new(o, mx.inputs["A"])
        nt.links.new(b, mx.inputs["B"])
        o = mx.outputs["Result"]
    return o


# =================================================================================================
# REELS — LED duvar: 18 × 10 kabin (0,5 m), kabin başına 128 × 128 piksel (adım 3,9 mm)
# =================================================================================================
NPX = 128
NX, NY = SUT * NPX, SAT * NPX
W, H = SUT * HG, SAT * HG
EA = EKRAN_ALT
Y_KABIN = Y_SAHNE - 0.2
YF = Y_KABIN - 0.0008                      # LED yüzü düzlemi
# P0: bitiş logosunun X harfinin orta noktası (logo-pixel-acik.svg: rect x=258 y=64.5, 18 px;
# içerikte logo 820 px genişlik, 1920×1080 tuvalin ortasında). Nokta merkezi kabin derzine denk
# geliyor; makro kadrajda alttaki (henüz gelmemiş) kabinin boşluğu görünmesin diye 12 piksel
# (4,7 cm) yukarı — hâlâ X noktasının içinde (nokta ±15 piksel).
_ol = 820.0 / 577.0
_cx = 960 - 410 + (258 + 9) * _ol
_cy = 540 - 147 * _ol / 2 + (64.5 + 9) * _ol
I0 = int(_cx / 1920 * NX)
J0 = int((1 - _cy / 1080) * NY)
J0 += 12
P0X = ((I0 + 0.5) / NX - 0.5) * W
P0Z = EA + (J0 + 0.5) / NY * H
CI, CJ = I0 // NPX, J0 // NPX              # P0 kabini (halka 0)
LOGO_X0, LOGO_Y0, LOGO_ADIM = 550.0, 540 - 147 * _ol / 2, 21.5 * _ol   # logo nokta ızgarası (tuval px)
print(f"[reels] P0 piksel ({I0},{J0})  dünya x={P0X:.4f} z={P0Z:.4f}  kabin ({CI},{CJ})")

ICERIK = f"{KOK}/icerik"
DOLU, KOSE = 0.80, 0.36       # seri kuralı: hücre adımın %80'i, köşe yarıçapı hücrenin ~%18'i
E_ICERIK, K_BEKLEME = 2.2, 8.0     # bekleme: T1 bandı ort. ≤ %15


def led_anim(ad="reels_led"):
    m, nt = px._yeni_malzeme(ad)
    D = px.D
    # kanallar (anahtarlanır)
    kan = {}
    for k, (n, v) in enumerate([("p0", 0.35), ("n1", 0), ("n2", 0), ("n3", 0), ("n4", 0),
                                ("lnR", math.log(0.006)), ("bant", 0), ("s0", 0), ("s1", 0),
                                ("s2", 0), ("s3", 0), ("s4", 0), ("genel", 1.0),
                                ("tarama", EA + H + 0.2), ("tarama_cizgi", 0.0), ("acik", 1.0),
                                ("logo", 0.0), ("maske", 1.0)]):
        kan[n] = deger(nt, n, float(v), -2600, 1200 - k * 90).outputs[0]
    tc = D(nt, "ShaderNodeTexCoord", -2600, -600)
    sep = D(nt, "ShaderNodeSeparateXYZ", -2400, -600)
    px.B(nt, (tc, "UV"), (sep, "Vector"))
    ux = M(nt, "MULTIPLY", sep.outputs["X"], float(NX))
    uy = M(nt, "MULTIPLY", sep.outputs["Y"], float(NY))
    fx, fy = M(nt, "FLOOR", ux), M(nt, "FLOOR", uy)
    cu = M(nt, "DIVIDE", M(nt, "ADD", fx, 0.5), float(NX))
    cv = M(nt, "DIVIDE", M(nt, "ADD", fy, 0.5), float(NY))
    cmb = D(nt, "ShaderNodeCombineXYZ", -1900, -600)
    nt.links.new(cu, cmb.inputs["X"])
    nt.links.new(cv, cmb.inputs["Y"])
    img = {}
    for k, ad_ in enumerate(("dalga", "logo", "bekleme")):
        t = D(nt, "ShaderNodeTexImage", -1700, -400 - 300 * k)
        t.image = bpy.data.images.load(f"{ICERIK}/reels-{ad_}.png", check_existing=True)
        t.interpolation = "Closest"
        t.extension = "EXTEND"
        px.B(nt, (cmb, "Vector"), (t, "Vector"))
        img[ad_] = t.outputs["Color"]
    # piksel merkezinin duvar koordinatı (içerik kabinle birlikte hareket eder: UV tabanlı)
    Xw = M(nt, "SUBTRACT", M(nt, "MULTIPLY", cu, W), W / 2)
    Zw = M(nt, "ADD", M(nt, "MULTIPLY", cv, H), EA)
    dx, dz = M(nt, "SUBTRACT", Xw, P0X), M(nt, "SUBTRACT", Zw, P0Z)
    d = M(nt, "SQRT", M(nt, "ADD", M(nt, "MULTIPLY", dx, dx), M(nt, "MULTIPLY", dz, dz)))
    di, dj = M(nt, "SUBTRACT", fx, float(I0)), M(nt, "SUBTRACT", fy, float(J0))
    adi, adj = M(nt, "ABSOLUTE", di), M(nt, "ABSOLUTE", dj)
    pr = M(nt, "MULTIPLY", di, dj)
    p0m = carp(nt, lt(nt, adi, 0.5), lt(nt, adj, 0.5))
    n1m = carp(nt, esit(nt, adi, 1), lt(nt, adj, 0.5))       # sol-sağ
    n2m = carp(nt, lt(nt, adi, 0.5), esit(nt, adj, 1))       # üst-alt
    n3m = esit(nt, pr, -1)                                   # çapraz
    n4m = esit(nt, pr, 1)                                    # çapraz
    # halka (kabin nesnesinin özelliği)
    at = D(nt, "ShaderNodeAttribute", -2400, -1400)
    at.attribute_type = "OBJECT"
    at.attribute_name = "halka"
    h_ = at.outputs["Fac"]
    r0 = lt(nt, h_, 0.5)
    # yanma dalgası (halka 0 kabini)
    R = M(nt, "EXPONENT", kan["lnR"])
    ic = lt(nt, d, M(nt, "MULTIPLY", R, 0.85))
    bant = carp(nt, lt(nt, d, R), gt(nt, d, M(nt, "MULTIPLY", R, 0.85)), kan["bant"], r0)
    mavi = topla(nt, carp(nt, p0m, kan["p0"]), carp(nt, n1m, kan["n1"]), carp(nt, n3m, kan["n3"]),
                 bant)
    cam = topla(nt, carp(nt, n2m, kan["n2"]), carp(nt, n4m, kan["n4"]))
    # bekleme ışığı
    G = topla(nt, carp(nt, r0, ic, kan["s0"]), carp(nt, esit(nt, h_, 1), kan["s1"]),
              carp(nt, esit(nt, h_, 2), kan["s2"]), carp(nt, esit(nt, h_, 3), kan["s3"]),
              carp(nt, gt(nt, h_, 3.5), kan["s4"]))
    G = carp(nt, G, kan["genel"], K_BEKLEME / E_ICERIK)
    # açılış: tarama çizgisi üstten alta; geçtiği satır içerik açar
    acik = gt(nt, Zw, kan["tarama"])
    kapali = M(nt, "SUBTRACT", 1.0, acik)
    cizgi = carp(nt, lt(nt, M(nt, "ABSOLUTE", M(nt, "SUBTRACT", Zw, kan["tarama"])), 0.05),
                 kan["tarama_cizgi"], 1.6)
    # içerik -> logo: logo nokta ızgarasında hücre başına rastgele gecikme (0–14 kare)
    tx = M(nt, "FLOOR", M(nt, "DIVIDE", M(nt, "SUBTRACT", M(nt, "MULTIPLY", cu, 1920.0), LOGO_X0),
                          LOGO_ADIM))
    ty = M(nt, "FLOOR", M(nt, "DIVIDE", M(nt, "SUBTRACT", M(nt, "MULTIPLY",
                                                            M(nt, "SUBTRACT", 1.0, cv), 1080.0),
                                                       LOGO_Y0), LOGO_ADIM))
    tcmb = D(nt, "ShaderNodeCombineXYZ", -900, -1600)
    nt.links.new(tx, tcmb.inputs["X"])
    nt.links.new(ty, tcmb.inputs["Y"])
    wn = D(nt, "ShaderNodeTexWhiteNoise", -700, -1600, noise_dimensions="2D")
    px.B(nt, (tcmb, "Vector"), (wn, "Vector"))
    lm = lt(nt, M(nt, "MULTIPLY", wn.outputs["Value"], 0.999), kan["logo"])
    icm = px.D(nt, "ShaderNodeMix", -400, -500, data_type="RGBA")
    nt.links.new(lm, icm.inputs["Factor"])
    nt.links.new(img["dalga"], icm.inputs["A"])
    nt.links.new(img["logo"], icm.inputs["B"])
    renk_top = rgb_topla(
        nt,
        rgb_olc(nt, "#1F7BFF", mavi),
        rgb_olc(nt, "#22D3EE", cam),
        rgb_olc(nt, img["bekleme"], carp(nt, G, kapali)),
        rgb_olc(nt, icm.outputs["Result"], carp(nt, acik, kan["acik"])),
        rgb_olc(nt, "#9FD0FF", cizgi))
    # SMD maskesi (yuvarlatılmış kare) + LOD (pxlib.mat_led ile aynı formül; maske anahtarlanır)
    gx = M(nt, "ABSOLUTE", M(nt, "SUBTRACT", M(nt, "FRACT", ux), 0.5))
    gy = M(nt, "ABSOLUTE", M(nt, "SUBTRACT", M(nt, "FRACT", uy), 0.5))
    h = DOLU / 2.0
    r = h * KOSE
    qx = M(nt, "MAXIMUM", M(nt, "SUBTRACT", gx, h - r), 0.0)
    qy = M(nt, "MAXIMUM", M(nt, "SUBTRACT", gy, h - r), 0.0)
    ln = M(nt, "SQRT", M(nt, "ADD", M(nt, "MULTIPLY", qx, qx), M(nt, "MULTIPLY", qy, qy)))
    sd = M(nt, "SUBTRACT", ln, r)
    msk = D(nt, "ShaderNodeMapRange", 0, 500, From_Min=0.03, From_Max=-0.06, To_Min=0.0,
            To_Max=1.0, clamp=True)
    nt.links.new(sd, msk.inputs["Value"])
    alan = DOLU * DOLU * (1 - (4 - math.pi) * KOSE * KOSE / 4.0)
    mlod = D(nt, "ShaderNodeMix", 150, 500, data_type="FLOAT")
    nt.links.new(kan["maske"], mlod.inputs["Factor"])
    mlod.inputs["A"].default_value = alan
    px.B(nt, (msk, "Result"), (mlod, "B"))
    olc = M(nt, "MULTIPLY", mlod.outputs["Result"], 1.0 / alan)
    em = rgb_olc(nt, renk_top, olc)
    p = D(nt, "ShaderNodeBsdfPrincipled", 600, 0, Base_Color=px.renk("#040406"), Roughness=0.6,
          Coat_Weight=0.15, Coat_Roughness=0.25)
    p.inputs["Specular IOR Level"].default_value = 0.35
    nt.links.new(em, p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = E_ICERIK
    bump = D(nt, "ShaderNodeBump", 400, -300, Distance=0.0004)
    nt.links.new(M(nt, "MULTIPLY", kan["maske"], 0.4), bump.inputs["Strength"])
    px.B(nt, (msk, "Result"), (bump, "Height"))
    px.B(nt, (bump, "Normal"), (p, "Normal"))
    px._cikis(nt, p, 900)
    return m


m_led = led_anim()
NT = m_led.node_tree

# --- kabinler: halka = P0 kabininden Chebyshev uzaklığı; oturma kareleri kurgu.md (kilitli) ------
OTUR = {1: 106, 2: 121, 3: 136, 4: 140, 5: 143, 6: 146, 7: 148, 8: 150, 9: 150}
X0 = -SUT * HG / 2
KABIN = []
for i in range(SUT):
    for j in range(SAT):
        hk = max(abs(i - CI), abs(j - CJ))
        x, z = X0 + (i + 0.5) * HG, EA + (j + 0.5) * HG
        k = ly.led_kabin(f"kabin_{i}_{j}", m_led, x, z, HG - 0.0015, HG - 0.0015,
                         (i / SUT, (i + 1) / SUT, j / SAT, (j + 1) / SAT), kasa=m_kasa,
                         derinlik=0.1, y=Y_KABIN)
        yuz = bpy.data.objects[f"kabin_{i}_{j}_y"]
        yuz["halka"] = float(hk)
        if hk == 0:
            continue
        F = OTUR[hk] + (rnd.choice((0, 0, 2, 2, 4)) if hk <= 3 else rnd.randint(0, 2))
        F = min(F, 152)
        cx, cz = X0 + (CI + 0.5) * HG, EA + (CJ + 0.5) * HG
        v = (x - cx, z - cz)
        n = math.hypot(*v) or 1.0
        ofs = (0.25 * v[0] / n, -0.35, 0.25 * v[1] / n)
        aci = math.radians(rnd.uniform(6, 10)) * rnd.choice((-1, 1))
        eks = rnd.choice((0, 2))
        don0 = [0.0, 0.0, 0.0]
        don0[eks] = aci
        yer = (x, Y_KABIN, z)
        pat = (x + ofs[0], Y_KABIN + ofs[1], z + ofs[2])
        bas = (pat, (pat[0], pat[1], pat[2]))
        for ix in range(3):
            anahtar(k, "location", [(1, pat[ix], "C"), (F - 18, pat[ix], "GI"),
                                    (F, yer[ix] + (0.002 if ix == 1 else 0), "SO"),
                                    (F + 2, yer[ix], "C")], indeks=ix)
            anahtar(k, "rotation_euler", [(1, don0[ix], "C"), (F - 18, don0[ix], "GI"),
                                          (F, 0.0, "C")], indeks=ix)
        KABIN.append((k, hk, F))

# --- ışık/içerik kanalları (kurgu.md §3) ---------------------------------------------------------
dkey(NT, "p0", [(1, 0.35, "C"), (9, 0.35, "GI"), (13, 1.15, "GO"), (18, 1.0, "B"),
                (105, 1.0, "B"), (150, 0.0, "C")])
for n_, f0 in (("n1", 31), ("n2", 39), ("n3", 47), ("n4", 55)):
    dkey(NT, n_, [(1, 0.0, "C"), (f0, 0.0, "GO"), (f0 + 3, 1.0, "B"), (105, 1.0, "B"),
                  (150, 0.0, "C")])
dkey(NT, "lnR", [(1, math.log(0.006), "C"), (55, math.log(0.006), "L"),
                 (105, math.log(0.40), "SO"), (118, math.log(1.4), "C")])
dkey(NT, "bant", [(1, 0.0, "C"), (55, 1.0, "B"), (105, 1.0, "B"), (118, 0.0, "C")])
dkey(NT, "s0", [(1, 0.0, "C"), (55, 0.6, "C")])
for hk, n_ in ((1, "s1"), (2, "s2"), (3, "s3")):
    dkey(NT, n_, [(1, 0.0, "C"), (OTUR[hk] + 1, 0.0, "GO"), (OTUR[hk] + 6, 0.6, "C")])
dkey(NT, "s4", [(1, 0.0, "C"), (150, 0.0, "GO"), (155, 0.6, "C")])
dkey(NT, "genel", [(1, 1.0, "C"), (166, 1.0, "SIO"), (190, 0.1, "C")])
dkey(NT, "tarama", [(1, EA + H + 0.2, "C"), (196, EA + H + 0.05, "L"), (205, EA - 0.05, "C")])
dkey(NT, "tarama_cizgi", [(1, 0.0, "C"), (196, 1.0, "C"), (206, 0.0, "C")])
dkey(NT, "acik", [(1, 1.25, "C"), (205, 1.25, "GO"), (212, 1.0, "C")])
dkey(NT, "logo", [(1, 0.0, "C"), (256, 0.0, "L"), (270, 1.0, "C")])
dkey(NT, "maske", [(1, 1.0, "C"), (130, 1.0, "B"), (150, 0.6, "B"), (175, 0.15, "B"),
                   (200, 0.0, "C")])

# --- ekran çevresi (02): alt profil, yan kadife masking, truss --------------------------------
EW = SUT * HG
for sx in (-1, 1):
    etek(f"masking_{sx}", 2.4, TAVAN - PLATFORM, (sx * (EW / 2 + 1.25), Y_SAHNE - 0.35, PLATFORM),
         m_perde, 0.05, 0.3)
TZ = EKRAN_ALT + SAT * HG + 0.9
for dz in (0.0, 0.4):
    for dy in (0.0, 0.4):
        px.silindir(f"truss_k_{dz}_{dy}", 0.024, EW + 5.0, (0, Y_SAHNE - 0.6 - dy, TZ + dz),
                    (0, 90, 0), mat=m_sahne, seg=12)
for k in range(int((EW + 5.0) / 0.4)):
    x = -(EW + 5.0) / 2 + k * 0.4
    for dy in (0.0, 0.4):
        o = px.silindir(f"truss_d_{k}_{dy}", 0.01, 0.57, (x + 0.2, Y_SAHNE - 0.6 - dy, TZ + 0.2),
                        (0, 45 if k % 2 else -45, 0), mat=m_sahne, seg=8)
for sx in (-1, 1):
    px.silindir(f"truss_zincir_{sx}", 0.008, TAVAN - TZ, (sx * EW / 2, Y_SAHNE - 0.8,
                (TAVAN + TZ) / 2), mat=m_sahne, seg=6)

# --- salon ışıkları: %40 → f166–190 %5 (kurgu §3); 02 plate değerleri f190 sonrası --------------
KOVE = []
for sx in (-1, 1):
    o = px.alan_isigi(f"kove_{sx}", (sx * 4.95, -14, TAVAN - 0.45), (sx * 4.0, -14, TAVAN),
                      guc=2500.0, boyut=(0.05, 28.0), k=2700, yayilma=90)
    serit_yonu(o, (-sx * 0.95, 0.0, 0.45))
    anahtar(o.data, "energy", [(1, 2500.0, "C"), (166, 2500.0, "SIO"), (190, 120.0, "C")])
for mt in [m for m in bpy.data.materials if m.name.startswith("aplik_")]:
    e = mt.node_tree.nodes.get("Emission")
    anahtar(e.inputs["Strength"], "default_value",
            [(1, 24.0, "C"), (166, 24.0, "SIO"), (190, 3.6, "C")], idb=mt.node_tree)
# ekran takviyesi (görünmez alan ışığı: duvarın yaydığı ışığın salona düşüşü) + açılış şaftları
tk = px.alan_isigi("ekran_takviye", (0, Y_SAHNE - 0.25, EA + H / 2), (0, -20, EA + H / 2 - 1.0),
                   guc=0.0, boyut=(W, H), renk_="#3E7BF0", yayilma=150)
tk.visible_glossy = False
anahtar(tk.data, "energy", [(1, 0.0, "C"), (106, 0.0, "B"), (155, 70.0, "B"), (166, 70.0, "SIO"),
                            (190, 8.0, "C"), (196, 8.0, "GO"), (205, 750.0, "SO"),
                            (212, 600.0, "C")])
for n_, sx in enumerate((-3.2, 0.0, 3.2)):
    o = px.alan_isigi(f"saft_{n_}", (sx, Y_SAHNE - 0.4, EA + 0.5), (sx * 1.6, -20.0, 0.7),
                      guc=0.0, boyut=(2.4, 0.5), renk_="#3A72F0", yayilma=22)
    o.visible_glossy = False
    anahtar(o.data, "energy", [(1, 0.0, "C"), (196, 0.0, "GO"), (206, 120.0, "C")])
# makro dolgu: P0 çevresindeki maske plastiğini ve piksel çukurlarını okutan çok küçük, üstten
# sıyıran yumuşak ışık (yalnız makro bölümde; f100'e kadar söner)
mk = px.alan_isigi("makro_dolgu", (P0X - 0.02, YF - 0.06, P0Z + 0.12), (P0X, YF, P0Z),
                   guc=0.0, boyut=(0.06, 0.06), k=6500)
anahtar(mk.data, "energy", [(1, 0.25, "B"), (60, 0.25, "B"), (100, 0.0, "C")])
# pozlama tepkisi (açılış) + son kart için -1,5 EV kararma (f271–280)
anahtar(sc.view_settings, "exposure", [(1, 0.0, "C"), (196, 0.0, "GO"), (199, -0.3, "SO"),
                                       (212, 0.0, "C"), (271, 0.0, "SIO"), (280, -1.5, "C")])

# --- Masa ve sandalye (örnekleme) -----------------------------------------------------------------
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
m_alev = px.mat_emisyon("alev", "#FF9A3C", 10.0)   # en parlak nokta ekran kalsın
for k, x in enumerate((-0.55, 0.15, 0.62)):   # tealight: masa başına 1–3 (burada 3 yuva, 2 dolu)
    if k == 1 or not A["mum"]:
        continue
    mp.append(px.silindir(f"m_mum_{k}", 0.022, 0.035, (x, 0.08, 0.768), mat=m_mum_cam, seg=20,
                          pah=0.002))
    mp.append(px.silindir(f"m_alev_{k}", 0.0035, 0.012, (x, 0.08, 0.79), mat=m_alev, seg=8, pah=0))
for k in range(3):
    mp.append(px.silindir(f"m_sise_{k}", 0.032, 0.21, (-0.45 + k * 0.6, 0.15, 0.855),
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
    if y - 0.8 < Y_KAM:          # kameranın arkasındaki sıralar kurulmaz
        continue
    for x in xs:
        if abs(x) + 0.95 > GEN / 2 - 0.6:
            continue
        ly.ornek(f"masa_{r_}_{x}", kol_m, (x, y, 0))
        for c in (-0.6, 0.0, 0.6):
            ly.ornek(f"sand_{r_}_{x}_{c}", kol_s,
                     (x + c + rnd.uniform(-0.03, 0.03), y - 0.55 + rnd.uniform(-0.04, 0.04), 0),
                     rnd.uniform(-4, 4))
            say += 1
print(f"[reels] sandalye {say}")

# --- pus (animatikte kapalı) -----------------------------------------------------------------------
if SIS > 0:
    px.sis("pus", (GEN - 0.5, 26, TAVAN - 0.1), (0, -12.5, TAVAN / 2), yogunluk=SIS,
           anizotropi=0.55, gurultu=0.45, gurultu_olcek=0.25)

# =================================================================================================
# KAMERA — log-mesafe sürücüsü (kurgu §2). log_d özel özelliği Bezier (auto clamped) anahtarlanır,
# konum.y ve odak uzaklığı her kare için ondan pişirilir (sürücü ifadesi gerektirmez, headless güvenli).
# Ölçek: kurgu 6 m duvar / 14 m varış -> burada 02 plate'in 9 m duvarı ve kamerası (17,3 m).
# =================================================================================================
D_VARIS = YF - Y_KAM                         # 02 plate mesafesi (~17,3 m)
D_SON = D_VARIS - 1.5                        # push-in (kurgu 14 -> 12 m oranı, sıralara çarpmadan)
UST_TAN = 0.459                              # 02: ekran üst üçte bir
KAYDIR_02 = (UST_TAN - 18 / 28.0) / (36 / 28.0)
LOG = [(1, math.log(0.05), "B"), (60, math.log(0.07), "B"), (80, math.log(0.30), "B"),
       (105, math.log(1.6), "B"), (150, math.log(5.0), "B"), (196, math.log(11.5), "B"),
       (270, math.log(D_VARIS), "B"), (276, math.log(D_VARIS), "B"),
       (345, math.log(D_SON), "B"), (360, math.log(D_SON), "C")]
cam = px.kamera((P0X, YF - 0.05, P0Z), (P0X, YF, P0Z), mm=100.0, fstop=8.0, odak=0.05)
cam.rotation_euler = (math.radians(90), 0, 0)
cd = cam.data
cd.clip_start = 0.004
cam["log_d"] = LOG[0][1]
fc = anahtar(cam, '["log_d"]', LOG)
# f1: Vector tutamaç (ilk karede hareket var); f1–60 neredeyse sabit hızda sürüklenme, f60'ta
# eğim korunarak hızlanma başlar
k1, k60 = fc.keyframe_points[0], fc.keyframe_points[1]
egim = (LOG[1][1] - LOG[0][1]) / 59.0
k1.handle_right_type = k1.handle_left_type = "VECTOR"
k60.handle_left_type = k60.handle_right_type = "FREE"
k60.handle_left = (60 - 15, LOG[1][1] - egim * 15)
k60.handle_right = (60 + 15, LOG[1][1] + egim * 15)
fc.update()
cam.location = (P0X, YF - 0.05, P0Z)
anahtar(cam, "location", [(1, P0X - 0.0012, "L"), (60, P0X + 0.0012, "SO"), (105, P0X, "B"),
                          (150, P0X, "B"), (270, 0.0, "B"), (360, 0.0, "C")], indeks=0)
anahtar(cam, "location", [(1, P0Z, "B"), (150, P0Z, "B"), (196, 2.45, "B"), (270, A_CAMZ, "B"),
                          (360, A_CAMZ, "C")], indeks=2)
anahtar(cd, "lens", [(1, 100.0, "B"), (60, 100.0, "B"), (105, 65.0, "B"), (150, 50.0, "B"),
                     (196, 34.0, "B"), (270, 28.0, "B"), (360, 28.0, "C")])
anahtar(cd.dof, "aperture_fstop", [(1, 8.0, "B"), (60, 8.0, "B"), (105, 5.6, "B"),
                                   (150, 4.0, "B"), (270, 2.8, "B"), (360, 2.8, "C")])
anahtar(cd, "shift_y", [(1, 0.0, "B"), (150, 0.0, "B"), (196, 0.75 * KAYDIR_02, "B"),
                        (270, KAYDIR_02, "B"),
                        (360, KAYDIR_02, "C")])
onceki = None
for f in range(1, 361):
    dist = math.exp(fc.evaluate(f))
    if onceki is not None and dist < onceki - 1e-9 and f <= 270:
        print(f"[reels] UYARI log_d monoton değil: f{f}")
    onceki = dist
    cam.location[1] = YF - dist
    cam.keyframe_insert("location", index=1, frame=f)
    # odak: duvar düzlemi (kamera eksenine dik düzlem, mesafe = dist)
    cd.dof.focus_distance = dist
    cd.dof.keyframe_insert("focus_distance", frame=f)
for idb in (cam, cd):
    for fc_ in _fcurves(idb):
        if fc_.data_path in ("location", "dof.focus_distance") and (
                fc_.data_path != "location" or fc_.array_index == 1):
            for kp in fc_.keyframe_points:
                kp.interpolation = "LINEAR"

# =================================================================================================
# RENDER
# =================================================================================================
if A["blend"]:
    bpy.ops.wm.save_as_mainfile(filepath=A["blend"], compress=True)
if A["kare"]:
    sc.frame_set(A["kare"])
    px.render(A["cikti"] or f"{KLASOR}/tek_{A['kare']:04d}.png")
else:
    os.makedirs(KLASOR, exist_ok=True)
    sc.frame_start, sc.frame_end, sc.frame_step = A["bas"], A["son"], A["adim"]
    sc.render.filepath = KLASOR + "/"
    sc.render.use_file_extension = True
    sc.render.use_overwrite = False        # var olan kare atlanır (yarıda kalırsa devam)
    sc.render.use_placeholder = True       # paralel parçalar aynı kareyi iki kez almaz
    import time
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    n = len(range(A["bas"], A["son"] + 1, A["adim"]))
    print(f"[reels] {A['bas']}-{A['son']} ({n} kare) {X}x{Y} {ORNEK} örnek  "
          f"{time.time() - t0:.1f} sn  ({(time.time() - t0) / max(n, 1):.2f} sn/kare)")
