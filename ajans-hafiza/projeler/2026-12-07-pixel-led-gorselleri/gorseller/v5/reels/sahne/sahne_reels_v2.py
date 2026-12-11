"""PiXeL v5 · Reels "Pikselden sahneye" (PX-06) · V2 — kurgu-v2.md + 3d-is-paketi-v2.md (A–G).

Fikir (yazısız): logodaki X'in orta pikseli (P0) yanar, X'in 13 noktası sesle yanar, kamera log-mesafe
ile geri çekilir; kabinler kendi yuvalarının görüş ışınında gelip duvarı kurar; aydınlık salon görülür,
kararır, bekleme ızgarası ve seyircinin telefonları nefes alır; ekran ve moving-head'ler konser salonunu
aydınlatır; içerik logoya döner.

02-K (müşteri revizyonu, look-dev/notlar.md "02-K"): salon artık konser salonudur. 02 betiği `konser=1`
varsayılanıyla modül olarak çağrılır: kara kutu, 10,8×6 m ekran, 1,2 m sahne, ayakta kalabalık,
sanatçı, truss altında 6 moving-head. Masa/mum/kove/aplik yok. Reels ekleri: ev ışığı (house light,
f1–166 açık → f186 kapalı), moving-head'ler f196–205 açılışla yanar, kamera yolunun altında kalan
kalkık el/telefon şablonları kollar-aşağı şablonla değiştirilir (çarpma yok). v2.1: nefes 0,3 ·
pus_alt yükseklik gradyanı (z < pus_alt ×pus_k, pus_alt–pus_ust yumuşak) · varis=kurgu.

Salon TEK KAYNAK: 02 plaka betiği (`salon_kaynak=`, vars. look-dev/sahne/sahne_02_salon.py) modül
olarak çalıştırılır (render ve kamera hariç). 02 ONAY'ı gelince yalnız `salon_kaynak=` / `salon_arg=`
onaylı hâle çevrilir; bu betikte salon geometrisi/malzemesi kopyası yoktur.

Çalıştır:
  PY=/home/user/skills/.venv-blender/bin/python
  $PY sahne_reels_v2.py -- mod=animatik                       # 270×480 / 8 örnek, f1–270
  $PY sahne_reels_v2.py -- mod=animatik x=135 y=240 ornek=4 kareler=1,13,58 klasor=/yol
  $PY sahne_reels_v2.py -- mod=son bas=187 son=270 ornek=64 sis=0.003      # parca_render sözleşmesi
  $PY sahne_reels_v2.py -- mod=son kare=270 tasma=1.15 logo=0 cikti=/yol/tasma.png
Argümanlar (G): salon=0/1 · esik · hacim_adim · hacim_sekme · logo=0/1 · tasma · bas/son/klasor ·
  kareler=a,b,c · kontrol=0/1 (kamera/izdüşüm/boşluk/logo tabloları) · mum_leke=0/1 · varis=kurgu|02
Ölçüler modelleme tahminidir; hiçbir yazıda teknik değer olarak kullanılmaz. 3D görselleştirmedir.
"""
import math
import os
import random
import runpy
import sys
import time

SAHNE02 = ("/home/user/skills/ajans-hafiza/projeler/2026-12-07-pixel-led-gorselleri/gorseller/v5/"
           "look-dev/sahne")
sys.path.insert(0, SAHNE02)
import ld_yardim as ly  # noqa: E402
import bpy  # noqa: E402
import numpy as np  # noqa: E402
px = ly.px
M = px._math

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # .../v5/reels
A = px.arg({"mod": "animatik", "x": 0, "y": 0, "ornek": 0, "bas": 1, "son": 270, "adim": 1,
            "kare": 0, "kareler": "", "cikti": "", "klasor": "", "blend": "", "sis": -1.0,
            "bulanik": -1, "tohum": 3, "salon": 1, "esik": -1.0, "hacim_adim": -1.0,
            "hacim_sekme": -1, "logo": 1, "tasma": 1.0, "kontrol": 1, "mum_leke": 1,
            "salon_kaynak": f"{SAHNE02}/sahne_02_salon.py", "salon_arg": "", "varis": "kurgu",
            "nefes": 0.3, "kontur": 1500.0, "doruk": 1.25, "mum_guc": 1.0,
            # 02-K + v2.1 (kurgu-v2 §8)
            "pus_alt": 1.2, "pus_ust": 2.0, "pus_k": 0.3, "ev": 700.0, "mh_ac": 1,
            # v2.3 bütçe (render-plani §8): ışık yolu sınırları "toplam,yayınık,parlak,geçirgen,hacim"
            "sekme": "",
            # v2.3: pus kutusunun kamera tarafı sınırı (dünya Y, m; 0 = 02'deki gibi −25,5). Dünya
            # koordinatında kesilir: kalan bölgede gürültü deseni ve yoğunluk değişmez.
            "pus_y0": 0.0, "pus_z1": 0.0,
            # v2.3: pus bu kareden önce render'da gizli (0 = hep açık)
            "pus_bas": 0,
            # v2.4 (inceleme-14 #1): yakın telefonlar kollar-aşağı (0 = eski davranış)
            "yakin_telefon": 0, "yt_aralik": "178,203", "yt_px": 55.0, "yt_sondur": "178,185,196,204",
            "tel_tablo": 0})
ANIMATIK = A["mod"] == "animatik"
TAS = max(A["tasma"], 1.0)
if ANIMATIK:
    X, Y, ORNEK = A["x"] or 270, A["y"] or 480, A["ornek"] or 8
    SIS = 0.0 if A["sis"] < 0 else A["sis"]
    BULANIK = A["bulanik"] == 1
    KLASOR = A["klasor"] or f"{KOK}/animatik-v2/kareler"
else:
    X, Y, ORNEK = A["x"] or 1080, A["y"] or 1920, A["ornek"] or 160
    SIS = 0.0035 if A["sis"] < 0 else A["sis"]
    BULANIK = A["bulanik"] != 0
    KLASOR = A["klasor"] or f"{KOK}/render"
X, Y = int(round(X * TAS)), int(round(Y * TAS))

# =================================================================================================
# E. SALON — 02 betiği modül olarak (kamera ve LED duvarı sonra çıkarılır)
# =================================================================================================
Y_KAM = -17.5                      # kurgu §2a f270 varış (D_VARIS ≈ 17,3 m): sıralar buna göre kurulur
KOVE_TAM = 6.0                     # kove nesnelerini 02'nin kendi koduyla kurdurmak için (%40 ≈ 5040 W)
plaka = dict(t.split("=", 1) for t in A["salon_arg"].split(",") if "=" in t)
_isik = plaka.get("isik", "A")
KOVE_PLAKA = 0.0 if _isik == "B" else (3.0 if _isik == "C" else float(plaka.get("kove", 0.0)))


def salon_yukle(kaynak, plaka_arg):
    """02 betiğini çalıştırır; px.render etkisiz. Döndürür: betiğin global sözlüğü."""
    argv, orj = sys.argv, px.render
    ek = [f"{k}={v}" for k, v in plaka_arg.items()]
    ek += ["x=64", "y=64", "ornek=1", f"cam_y={Y_KAM}", f"sis={SIS}", f"kove={KOVE_TAM}",
           "cikti=/dev/null"]
    sys.argv = [kaynak, "--"] + ek
    px.render = lambda *a, **k: 0.0
    try:
        g = runpy.run_path(kaynak, run_name="salon_02")
    finally:
        sys.argv, px.render = argv, orj
    return g


S02 = salon_yukle(A["salon_kaynak"], plaka)
A02 = S02["A"]
for o in [o for o in bpy.data.objects if o.name.startswith("kabin_") or o.type == "CAMERA"]:
    bpy.data.objects.remove(o, do_unlink=True)
SALON_NESNE = [o for o in bpy.data.objects]
GEN, TAVAN = S02["GEN"], S02["TAVAN"]
Y_SAHNE, SUT, SAT, HG = S02["Y_SAHNE"], S02["SUT"], S02["SAT"], S02["HG"]
EA = S02["EKRAN_ALT"]
print(f"[reels] salon: {A['salon_kaynak']}  plaka_arg={plaka}  EKRAN_ALT={EA:.3f}  "
      f"nesne={len(SALON_NESNE)}")

# --- render ayarları (02'ninkini ezer) ---------------------------------------------------------
sc = bpy.context.scene
if ANIMATIK:
    c = px.cycles(ornek=ORNEK, x=X, y=Y, clamp_dolayli=5.0, sekme=(2, 1, 1, 2, 0),
                  hareket_bulaniklik=BULANIK, tohum=A["tohum"])
    c.use_adaptive_sampling = A["esik"] > 0
    try:
        c.denoising_prefilter, c.denoising_quality = "FAST", "BALANCED"
    except Exception:
        pass
    sc.render.use_simplify = True
    sc.render.simplify_subdivision_render = 0
    sc.render.image_settings.color_depth = "8"
else:
    c = px.cycles(ornek=ORNEK, x=X, y=Y, clamp_dolayli=5.0, sekme=(6, 3, 3, 4, 0),
                  hareket_bulaniklik=BULANIK, tohum=A["tohum"])
    c.adaptive_threshold = A["esik"] if A["esik"] > 0 else 0.03
    c.volume_step_rate = A["hacim_adim"] if A["hacim_adim"] > 0 else 2.0
    c.volume_bounces = A["hacim_sekme"] if A["hacim_sekme"] >= 0 else 0
    if A["sekme"]:                       # v2.3: ör. sekme=4,2,2,2,1 (hacim_sekme verilirse o geçerli)
        _sk = [int(v) for v in A["sekme"].split(",")]
        c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = _sk[:4]
        c.volume_bounces = A["hacim_sekme"] if A["hacim_sekme"] >= 0 else _sk[4]
    print(f"[G] cycles: {c.samples} örnek, eşik {c.adaptive_threshold}, sekme {c.max_bounces}/"
          f"{c.diffuse_bounces}/{c.glossy_bounces}/{c.transmission_bounces}/{c.volume_bounces}, "
          f"kostik {c.caustics_reflective or c.caustics_refractive}, ışık ağacı {c.use_light_tree}, "
          f"OIDN {c.denoiser if c.use_denoising else 'kapalı'}")
    sc.render.image_settings.color_depth = "16"
if ANIMATIK and A["esik"] > 0:
    c.adaptive_threshold = A["esik"]
c.use_animated_seed = False
sc.render.motion_blur_shutter = 0.5
sc.render.fps = 30
sc.frame_start, sc.frame_end = 1, 360
px.renk_yonetimi(bakis="AgX - Medium High Contrast")
rnd = random.Random(A["tohum"])


# =================================================================================================
# Animasyon yardımcıları
# =================================================================================================
def _fcurves(idb):
    ad = idb.animation_data
    try:
        return ad.action.fcurves
    except AttributeError:
        from bpy_extras import anim_utils
        return anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot).fcurves


def anahtar(sahip, yol, kareler, indeks=-1, idb=None):
    """kareler: [(kare, değer, geçiş)] — 'B' Bezier · 'L' · 'C' · 'GI/GO/GIO' quad · 'SI/SO/SIO' sinüs."""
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
            if g in ("B", "L", "C"):
                kp.interpolation = {"B": "BEZIER", "L": "LINEAR", "C": "CONSTANT"}[g]
            else:
                kp.interpolation = "SINE" if g.startswith("S") else "QUAD"
                kp.easing = {"I": "EASE_IN", "O": "EASE_OUT", "IO": "EASE_IN_OUT"}[g[1:]]
        fc.update()
        return fc
    return None


def deger(nt, ad, v0):
    n = px.D(nt, "ShaderNodeValue", -2600, 0)
    n.name = n.label = ad
    n.outputs[0].default_value = v0
    return n.outputs[0]


def dkey(nt, ad, kareler):
    return anahtar(nt.nodes[ad].outputs[0], "default_value", kareler, idb=nt)


def lt(nt, a, b): return M(nt, "LESS_THAN", a, b)
def gt(nt, a, b): return M(nt, "GREATER_THAN", a, b)
def esit(nt, a, h): return lt(nt, M(nt, "ABSOLUTE", M(nt, "SUBTRACT", a, float(h))), 0.5)


def carp(nt, *l):
    o = l[0]
    for b in l[1:]:
        o = M(nt, "MULTIPLY", o, b)
    return o


def topla(nt, *l):
    o = l[0]
    for b in l[1:]:
        o = M(nt, "ADD", o, b)
    return o


def sinir(nt, v, a0, a1, b0=0.0, b1=1.0):
    return px._mr(nt, v, a0, a1, b0, b1)


def rgb(nt, c):
    """HEX / üçlü / soket -> renk soketi."""
    if not isinstance(c, (str, tuple, list)):
        return c
    n = px.D(nt, "ShaderNodeRGB", 0, 0)
    n.outputs[0].default_value = px.renk(c) if isinstance(c, str) else (*c, 1.0)
    return n.outputs[0]


def rgb_olc(nt, c, s):
    mx = px.D(nt, "ShaderNodeMix", 0, 0, data_type="RGBA", blend_type="MULTIPLY")
    mx.inputs["Factor"].default_value = 1.0
    nt.links.new(rgb(nt, c), mx.inputs["A"])
    cc = px.D(nt, "ShaderNodeCombineColor", 0, 0)
    for k in range(3):
        nt.links.new(px._sok(nt, s), cc.inputs[k])
    nt.links.new(cc.outputs[0], mx.inputs["B"])
    return mx.outputs["Result"]


def rgb_topla(nt, *l):
    o = l[0]
    for b in l[1:]:
        mx = px.D(nt, "ShaderNodeMix", 0, 0, data_type="RGBA", blend_type="ADD")
        mx.inputs["Factor"].default_value = 1.0
        nt.links.new(o, mx.inputs["A"])
        nt.links.new(b, mx.inputs["B"])
        o = mx.outputs["Result"]
    return o


def rgb_karis(nt, f, a, b):
    mx = px.D(nt, "ShaderNodeMix", 0, 0, data_type="RGBA")
    nt.links.new(px._sok(nt, f), mx.inputs["Factor"])
    nt.links.new(rgb(nt, a), mx.inputs["A"])
    nt.links.new(rgb(nt, b), mx.inputs["B"])
    return mx.outputs["Result"]


def f_karis(nt, f, a, b):
    mx = px.D(nt, "ShaderNodeMix", 0, 0, data_type="FLOAT")
    nt.links.new(px._sok(nt, f), mx.inputs["Factor"])
    nt.links.new(px._sok(nt, a), mx.inputs["A"])
    nt.links.new(px._sok(nt, b), mx.inputs["B"])
    return mx.outputs["Result"]


# =================================================================================================
# B. LED duvar: 18 × 10 kabin (0,5 m), kabin başına 128 × 128 piksel (adım 3,9 mm) — makro SMD yüzeyi
# =================================================================================================
NPX = 128
NX, NY = SUT * NPX, SAT * NPX
W, H = SUT * HG, SAT * HG
Y_KABIN = Y_SAHNE - 0.2
YF = Y_KABIN - 0.0005                        # LED yüzü düzlemi (kabin yerel y −0,5 mm)
_ol = 820.0 / 577.0                          # içerikte logo 820 px (1920×1080 tuval), SVG 577 birim
LOGO_X0, LOGO_Y0, LOGO_ADIM = 960 - 410.0, 540 - 147 * _ol / 2, 21.5 * _ol
_cx = LOGO_X0 + (258 + 9) * _ol              # X orta noktası (SVG rect x=258 y=64.5, 18 birim)
_cy = LOGO_Y0 + (64.5 + 9) * _ol
I0 = int(_cx / 1920 * NX)
J0 = int((1 - _cy / 1080) * NY) + 12         # derzden uzak (makroda boş yuva görünmesin), X noktası içinde
P0X = ((I0 + 0.5) / NX - 0.5) * W
P0Z = EA + (J0 + 0.5) / NY * H
CI, CJ = I0 // NPX, J0 // NPX
print(f"[reels] P0 piksel ({I0},{J0}) yerel ({I0 % NPX},{J0 % NPX})  x={P0X:.4f} z={P0Z:.4f}  "
      f"kabin ({CI},{CJ})")

ICERIK = f"{KOK}/icerik"
DOLU, KOSE = 0.80, 0.36          # seri kuralı: kubbe ışık yayılımı = adımın %80'i, köşe ~%18
A_PK = DOLU * DOLU * (1 - (4 - math.pi) * KOSE * KOSE / 4.0)
HALE = 0.55                      # piksel enerjisinin kubbe yayılımındaki payı; kalan die çekirdeklerinde
DIE = 0.036                      # die yarı kenarı (hücre birimi) ≈ 0,28 mm
A_D = (2 * DIE) ** 2
# AgX (Medium High Contrast) ön telafisi: ekranda #1F7BFF görünmesi için kubbe radyansı (doğrusal).
# agx_ters() ile bulundu (ΔE76 = 7,5; doğrudan lin(#1F7BFF) AgX'te (58,136,218) = #A0C4FF yönüne kayıyor)
L_MAVI = (0.00006, 0.02927, 1.37237)
E_ICERIK, K_BEKLEME = 2.2, 8.0   # V1 kalibrasyonu (T1 bandı bekleme ≈ %13)


def _lin_ort(yol):
    im = bpy.data.images.load(yol, check_existing=True)
    a = np.array(im.pixels[:], dtype=np.float32).reshape(-1, 4)[:, :3]
    a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    return tuple(float(v) for v in a.mean(0))


BEK_DUZ = _lin_ort(f"{ICERIK}/reels-bekleme.png")      # düz bekleme = ızgara görüntüsünün ortalaması


def agx_ters(hexs, tur=25):
    """Hedef sRGB'yi AgX çıkışında veren doğrusal radyansı arar (render yok; Image.save_render)."""
    import tempfile

    def agx(l):
        im = bpy.data.images.new("_t", len(l), 1, float_buffer=True)
        p = np.ones((1, len(l), 4), np.float32)
        p[0, :, :3] = l
        im.pixels.foreach_set(p.ravel())
        yol = tempfile.mktemp(suffix=".png")
        im.save_render(yol, scene=sc)
        o = bpy.data.images.load(yol)
        a = np.array(o.pixels[:]).reshape(-1, 4)[:, :3]
        bpy.data.images.remove(o)
        bpy.data.images.remove(im)
        os.remove(yol)
        return a * 255

    def lab(s):
        c_ = np.asarray(s, float) / 255
        c_ = np.where(c_ <= 0.04045, c_ / 12.92, ((c_ + 0.055) / 1.055) ** 2.4)
        Mx = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
        xyz = c_ @ Mx.T / np.array([0.95047, 1, 1.08883])
        f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
        return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]),
                         200 * (f[..., 1] - f[..., 2])], -1)
    t = lab([int(hexs[i:i + 2], 16) for i in (1, 3, 5)])
    en, adim, g = np.log(np.array(px.renk(hexs)[:3]) + 1e-4), 1.5, np.random.default_rng(0)
    ed = 1e9
    for _ in range(tur):
        k = en + g.normal(0, adim, (400, 3))
        k[0] = en
        d = np.linalg.norm(lab(agx(np.exp(k))) - t, axis=1)
        if d.min() < ed:
            en, ed = k[d.argmin()], d.min()
        adim *= 0.8
    return np.exp(en), ed


def led_v2():
    m, nt = px._yeni_malzeme("reels_led_v2")
    D = px.D
    kan = {}
    for n, v in [("p0", 0.05), ("n1", 0), ("n2", 0), ("n3", 0), ("n4", 0), ("lnR", math.log(0.006)),
                 ("bant", 0), ("ic", 0), ("genel", 1.0), ("izgara", 0.0), ("tarama", EA + H + 0.2),
                 ("tarama_cizgi", 0.0), ("acik", 1.0), ("logo", 0.0), ("maske", 1.0), ("kare", 1.0)]:
        kan[n] = deger(nt, n, float(v))
    tc = D(nt, "ShaderNodeTexCoord")
    sep = D(nt, "ShaderNodeSeparateXYZ")
    px.B(nt, (tc, "UV"), (sep, "Vector"))
    ux = M(nt, "MULTIPLY", sep.outputs["X"], float(NX))
    uy = M(nt, "MULTIPLY", sep.outputs["Y"], float(NY))
    fx, fy = M(nt, "FLOOR", ux), M(nt, "FLOOR", uy)
    cu = M(nt, "DIVIDE", M(nt, "ADD", fx, 0.5), float(NX))
    cv = M(nt, "DIVIDE", M(nt, "ADD", fy, 0.5), float(NY))
    cmb = D(nt, "ShaderNodeCombineXYZ")
    nt.links.new(cu, cmb.inputs["X"])
    nt.links.new(cv, cmb.inputs["Y"])
    img = {}
    for ad_ in ("dalga", "logo", "bekleme"):
        t = D(nt, "ShaderNodeTexImage")
        t.image = bpy.data.images.load(f"{ICERIK}/reels-{ad_}.png", check_existing=True)
        t.interpolation, t.extension = "Closest", "EXTEND"
        px.B(nt, (cmb, "Vector"), (t, "Vector"))
        img[ad_] = t.outputs["Color"]
    # --- piksel olayları ----------------------------------------------------------------------
    Xw = M(nt, "SUBTRACT", M(nt, "MULTIPLY", cu, W), W / 2)
    Zw = M(nt, "ADD", M(nt, "MULTIPLY", cv, H), EA)
    dx, dz = M(nt, "SUBTRACT", Xw, P0X), M(nt, "SUBTRACT", Zw, P0Z)
    d = M(nt, "SQRT", M(nt, "ADD", M(nt, "MULTIPLY", dx, dx), M(nt, "MULTIPLY", dz, dz)))
    di, dj = M(nt, "SUBTRACT", fx, float(I0)), M(nt, "SUBTRACT", fy, float(J0))
    adi, adj = M(nt, "ABSOLUTE", di), M(nt, "ABSOLUTE", dj)
    pr = M(nt, "MULTIPLY", di, dj)
    # X'in 13 noktası (logo SVG satır 0–6, sütun 10–14; P0 = satır 3 sütun 12; LED'de satır yukarı)
    p0m = carp(nt, lt(nt, adi, 0.5), lt(nt, adj, 0.5))
    n1m = carp(nt, esit(nt, pr, 1), lt(nt, adi, 1.5))       # SVG (−1,+1)(+1,−1)
    n2m = carp(nt, esit(nt, pr, -1), lt(nt, adi, 1.5))      # SVG (+1,+1)(−1,−1)
    n3m = carp(nt, esit(nt, adi, 2), esit(nt, adj, 2))      # (±2,±2)
    n4m = carp(nt, esit(nt, adi, 2), esit(nt, adj, 3))      # (±2,±3)
    at = D(nt, "ShaderNodeAttribute")
    at.attribute_type, at.attribute_name = "OBJECT", "halka"
    af = D(nt, "ShaderNodeAttribute")
    af.attribute_type, af.attribute_name = "OBJECT", "F"
    r0 = lt(nt, at.outputs["Fac"], 0.5)
    R = M(nt, "EXPONENT", kan["lnR"])
    ic = lt(nt, d, M(nt, "MULTIPLY", R, 0.85))
    bant = carp(nt, lt(nt, d, R), gt(nt, d, M(nt, "MULTIPLY", R, 0.85)), kan["bant"], r0)
    mavi = carp(nt, r0, topla(nt, carp(nt, p0m, kan["p0"]), carp(nt, n1m, kan["n1"]),
                              carp(nt, n2m, kan["n2"]), carp(nt, n3m, kan["n3"]),
                              carp(nt, n4m, kan["n4"]), bant))
    # bekleme: halka 0 dalganın içi; diğer kabinler oturduktan sonra F+1 → F+6 %0 → %60
    lr = sinir(nt, M(nt, "SUBTRACT", kan["kare"], af.outputs["Fac"]), 1.0, 6.0)
    G = carp(nt, kan["genel"], topla(nt, carp(nt, r0, ic, kan["ic"]),
                                     carp(nt, M(nt, "SUBTRACT", 1.0, r0), lr, 0.6)))
    bek = rgb_karis(nt, kan["izgara"], BEK_DUZ, img["bekleme"])
    acik = gt(nt, Zw, kan["tarama"])
    kapali = M(nt, "SUBTRACT", 1.0, acik)
    cizgi = carp(nt, lt(nt, M(nt, "ABSOLUTE", M(nt, "SUBTRACT", Zw, kan["tarama"])), 0.05),
                 kan["tarama_cizgi"], 1.6)
    tx = M(nt, "FLOOR", M(nt, "DIVIDE", M(nt, "SUBTRACT", M(nt, "MULTIPLY", cu, 1920.0), LOGO_X0),
                          LOGO_ADIM))
    ty = M(nt, "FLOOR", M(nt, "DIVIDE", M(nt, "SUBTRACT", M(nt, "MULTIPLY",
                                                            M(nt, "SUBTRACT", 1.0, cv), 1080.0),
                                                       LOGO_Y0), LOGO_ADIM))
    tcm = D(nt, "ShaderNodeCombineXYZ")
    nt.links.new(tx, tcm.inputs["X"])
    nt.links.new(ty, tcm.inputs["Y"])
    wn = D(nt, "ShaderNodeTexWhiteNoise", noise_dimensions="2D")
    px.B(nt, (tcm, "Vector"), (wn, "Vector"))
    lm = lt(nt, M(nt, "MULTIPLY", wn.outputs["Value"], 0.999), kan["logo"])
    icerik = rgb_karis(nt, lm, img["dalga"], img["logo"])
    # ortalama radyans (uzak görünüm) — makro grubu kubbe radyansı L_MAVI olacak şekilde ölçeklenir
    Cavg = rgb_topla(nt,
                     rgb_olc(nt, tuple(v * A_PK / HALE for v in L_MAVI), mavi),
                     rgb_olc(nt, bek, carp(nt, G, kapali, K_BEKLEME)),
                     rgb_olc(nt, icerik, carp(nt, acik, kan["acik"], E_ICERIK)),
                     rgb_olc(nt, "#9FD0FF", M(nt, "MULTIPLY", cizgi, E_ICERIK)))
    # --- hücre içi yapı (makro SMD) -----------------------------------------------------------
    gxs = M(nt, "SUBTRACT", M(nt, "FRACT", ux), 0.5)
    gys = M(nt, "SUBTRACT", M(nt, "FRACT", uy), 0.5)
    gx, gy = M(nt, "ABSOLUTE", gxs), M(nt, "ABSOLUTE", gys)
    h_, r_ = DOLU / 2.0, DOLU / 2.0 * KOSE
    qx = M(nt, "MAXIMUM", M(nt, "SUBTRACT", gx, h_ - r_), 0.0)
    qy = M(nt, "MAXIMUM", M(nt, "SUBTRACT", gy, h_ - r_), 0.0)
    sd = M(nt, "SUBTRACT", M(nt, "SQRT", M(nt, "ADD", M(nt, "MULTIPLY", qx, qx),
                                          M(nt, "MULTIPLY", qy, qy))), r_)
    Pk = sinir(nt, sd, 0.012, -0.025)                       # kubbe / ışık yayılımı (seri biçimi)
    kub = M(nt, "SQRT", sinir(nt, sd, 0.0, -0.10))          # epoksi kubbe yükseklik profili

    def kare_m(cx_, cy_, s):
        k_ = M(nt, "MAXIMUM", M(nt, "ABSOLUTE", M(nt, "SUBTRACT", gxs, cx_)),
               M(nt, "ABSOLUTE", M(nt, "SUBTRACT", gys, cy_)))
        return sinir(nt, k_, s + 0.004, s - 0.004)

    def tel(a, b, w=0.0034):
        ax, ay = a
        bx, by = b
        vx, vy = bx - ax, by - ay
        L2 = vx * vx + vy * vy
        pxm, pym = M(nt, "SUBTRACT", gxs, ax), M(nt, "SUBTRACT", gys, ay)
        t = M(nt, "DIVIDE", M(nt, "ADD", M(nt, "MULTIPLY", pxm, vx), M(nt, "MULTIPLY", pym, vy)), L2)
        t = M(nt, "MINIMUM", M(nt, "MAXIMUM", t, 0.0), 1.0)
        ex = M(nt, "SUBTRACT", pxm, M(nt, "MULTIPLY", t, vx))
        ey = M(nt, "SUBTRACT", pym, M(nt, "MULTIPLY", t, vy))
        dd = M(nt, "SQRT", M(nt, "ADD", M(nt, "MULTIPLY", ex, ex), M(nt, "MULTIPLY", ey, ey)))
        return sinir(nt, dd, w + 0.002, w - 0.002)
    DIEPOS = {"R": (-0.085, -0.045), "G": (0.085, -0.045), "B": (0.0, 0.075)}
    die = {k: kare_m(*p, DIE) for k, p in DIEPOS.items()}
    ped = M(nt, "MAXIMUM", kare_m(0.0, 0.0, 0.16), topla(
        nt, kare_m(-0.29, -0.27, 0.035), kare_m(0.29, -0.27, 0.035), kare_m(0.29, 0.06, 0.035),
        kare_m(-0.27, 0.25, 0.035), kare_m(0.22, 0.29, 0.035)))
    teller = M(nt, "MINIMUM", topla(
        nt, tel(DIEPOS["R"], (-0.29, -0.27)), tel(DIEPOS["G"], (0.29, -0.27)),
        tel(DIEPOS["G"], (0.29, 0.06)), tel(DIEPOS["B"], (-0.27, 0.25)),
        tel(DIEPOS["B"], (0.22, 0.29))), 1.0)
    dies = topla(nt, die["R"], die["G"], die["B"])
    # emisyon dağılımı: hale (kubbe) + kanal başına die; maske ile ortalamaya (uzak görünüm) karışır
    sepc = D(nt, "ShaderNodeSeparateColor")
    nt.links.new(Cavg, sepc.inputs["Color"])
    em = D(nt, "ShaderNodeCombineColor")
    hale = M(nt, "MULTIPLY", Pk, HALE / A_PK)
    for i, k in enumerate("RGB"):
        sekil = M(nt, "ADD", hale, M(nt, "MULTIPLY", die[k], (1 - HALE) / A_D))
        w_ = f_karis(nt, kan["maske"], 1.0, sekil)
        nt.links.new(M(nt, "MULTIPLY", sepc.outputs[i], w_), em.inputs[i])
    # --- yüzey: mat dokulu maske, gölgelik sırtı, kubbe altı (ped, die, tel), epoksi kaplama ----
    v = px._koord(nt, olcek=(1, 1, 1))
    nz = D(nt, "ShaderNodeTexNoise", Scale=2600.0, Detail=3.0, Roughness=0.6)
    nt.links.new(v, nz.inputs["Vector"])
    sirt = sinir(nt, M(nt, "SUBTRACT", 0.5, gy), 0.075, 0.0)      # satırlar arası louvre sırtı
    maske_renk = rgb_olc(nt, "#060607", sinir(nt, nz.outputs["Fac"], 0.3, 0.7, 0.8, 1.2))
    taban = rgb_karis(nt, sirt, maske_renk, "#0B0B0D")
    taban = rgb_karis(nt, Pk, taban, "#0A0B0D")
    taban = rgb_karis(nt, M(nt, "MULTIPLY", ped, Pk), taban, "#A3A6AB")
    for k, rk in (("R", "#4A1A0E"), ("G", "#22301F"), ("B", "#1E2638")):
        taban = rgb_karis(nt, die[k], taban, rk)
    taban = rgb_karis(nt, teller, taban, "#D8AE55")
    taban = rgb_karis(nt, kan["maske"], "#060607", taban)
    metal = carp(nt, M(nt, "MINIMUM", M(nt, "ADD", M(nt, "MULTIPLY", ped, Pk), teller), 1.0),
                 M(nt, "SUBTRACT", 1.0, dies), kan["maske"])
    puruz = f_karis(nt, Pk, sinir(nt, nz.outputs["Fac"], 0.3, 0.7, 0.68, 0.86), 0.4)
    puruz = f_karis(nt, sirt, puruz, 0.5)
    puruz = f_karis(nt, M(nt, "ADD", teller, M(nt, "MULTIPLY", ped, Pk)), puruz, 0.28)
    puruz = f_karis(nt, kan["maske"], 0.6, puruz)
    p = D(nt, "ShaderNodeBsdfPrincipled")
    p.inputs["Specular IOR Level"].default_value = 0.35
    p.inputs["Coat IOR"].default_value = 1.5
    nt.links.new(taban, p.inputs["Base Color"])
    nt.links.new(metal, p.inputs["Metallic"])
    nt.links.new(puruz, p.inputs["Roughness"])
    nt.links.new(f_karis(nt, kan["maske"], 0.15, Pk), p.inputs["Coat Weight"])
    nt.links.new(f_karis(nt, kan["maske"], 0.25, 0.035), p.inputs["Coat Roughness"])
    # Coat Tint beyaz: kaplama emisyonu da boyar (ΔE testinde kubbe #1F7BFF'ten koyuya kayıyordu)
    nt.links.new(em.outputs[0], p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = 1.0
    b1 = D(nt, "ShaderNodeBump", Distance=0.0006)
    nt.links.new(kan["maske"], b1.inputs["Strength"])
    nt.links.new(topla(nt, sirt, M(nt, "MULTIPLY", nz.outputs["Fac"], 0.04),
                       M(nt, "MULTIPLY", dies, 0.08)), b1.inputs["Height"])
    nt.links.new(b1.outputs["Normal"], p.inputs["Normal"])
    b2 = D(nt, "ShaderNodeBump", Distance=0.00035)
    nt.links.new(kan["maske"], b2.inputs["Strength"])
    nt.links.new(kub, b2.inputs["Height"])
    nt.links.new(b2.outputs["Normal"], p.inputs["Coat Normal"])
    px._cikis(nt, p, 900)
    return m


m_led = led_v2()
NT = m_led.node_tree

# =================================================================================================
# A. KAMERA — log-mesafe sürücüsü (kurgu-v2 §2a). Kabin yolları C(F)'ye bağlı olduğu için önce kurulur.
# =================================================================================================
if A["varis"] == "02":                           # 02 revize kamerası (cam_y/cam_z/ust_tan/mm)
    Y_VARIS, Z_VARIS, UST_TAN, MM_VARIS = A02["cam_y"], A02["cam_z"], A02["ust_tan"], A02["mm"]
else:                                            # kurgu-v2 tablosu (paket A)
    Y_VARIS, Z_VARIS, UST_TAN, MM_VARIS = Y_KAM, 2.2, 0.459, 28.0
D_VARIS = YF - Y_VARIS
K02 = (UST_TAN - 18 / MM_VARIS) / (36 / MM_VARIS)
LOGK = [(1, 0.05), (60, 0.13), (80, 0.60), (106, 3.75), (121, 5.70), (136, 7.60), (150, 9.00),
        (166, 10.0), (196, 11.5), (270, D_VARIS)]
LOG = [(f, math.log(dd), "B") for f, dd in LOGK] + [(360, math.log(D_VARIS), "C")]
LOG[-2] = (270, math.log(D_VARIS), "C")
LENS = [(1, 100), (60, 100), (80, 70), (106, 40), (121, 37), (136, 35), (150, 35), (166, 34),
        (196, 34), (270, MM_VARIS)]
FSTOP = [8, 8, 8, 5.6, 4.5, 4, 4, 3.5, 2.8, 2.8]
cam = px.kamera((P0X, YF - 0.05, P0Z), (P0X, YF, P0Z), mm=100.0, fstop=8.0, odak=0.05)
cam.rotation_euler = (math.radians(90), 0, 0)
cd = cam.data
cd.clip_start = 0.004
cam["log_d"] = LOG[0][1]
fc = anahtar(cam, '["log_d"]', LOG)
k1, k60 = fc.keyframe_points[0], fc.keyframe_points[1]
egim = (LOG[1][1] - LOG[0][1]) / 59.0
k1.handle_right_type = k1.handle_left_type = "VECTOR"
k60.handle_left_type = k60.handle_right_type = "FREE"
k60.handle_left = (60 - 6, LOG[1][1] - egim * 6)
k60.handle_right = (60 + 6, LOG[1][1] + egim * 6)
fc.update()
fx_ = anahtar(cam, "location", [(1, P0X - 0.0012, "L"), (60, P0X + 0.0012, "SO"), (80, P0X, "B"),
                                (150, P0X, "B"), (270, 0.0, "C")], indeks=0)
fz_ = anahtar(cam, "location", [(1, P0Z, "B"), (150, P0Z, "B"), (196, 2.45, "B"),
                                (270, Z_VARIS, "C")], indeks=2)
anahtar(cd, "lens", [(f, l_ / TAS, "B") for f, l_ in LENS[:-1]] + [(270, LENS[-1][1] / TAS, "C")])
anahtar(cd.dof, "aperture_fstop", [(f, s, "B") for (f, _), s in zip(LENS[:-1], FSTOP)]
        + [(270, 2.8, "C")])
anahtar(cd, "shift_y", [(1, 0.0, "B"), (150, 0.0, "B"), (196, 0.75 * K02 / TAS, "B"),
                        (270, K02 / TAS, "C")])
fl_ = [f for f in _fcurves(cd) if f.data_path == "lens"][0]


def kam(f):
    return (fx_.evaluate(f), YF - math.exp(fc.evaluate(f)), fz_.evaluate(f))


onceki, hizlar = None, []
for f in range(1, 361):
    dist = math.exp(fc.evaluate(f))
    if onceki is not None and f <= 270:
        if dist < onceki - 1e-9:
            print(f"[reels] UYARI log_d monoton değil: f{f}")
        hizlar.append((math.log(dist) - math.log(onceki), f))
    onceki = dist
    cam.location[1] = YF - dist
    cam.keyframe_insert("location", index=1, frame=f)
    cd.dof.focus_distance = dist
    cd.dof.keyframe_insert("focus_distance", frame=f)
for idb in (cam, cd):
    for fc2 in _fcurves(idb):
        if (fc2.data_path == "location" and fc2.array_index == 1) or \
                fc2.data_path == "dof.focus_distance":
            for kp in fc2.keyframe_points:
                kp.interpolation = "LINEAR"
if A["kontrol"]:
    print("[A] kare  d(m)    lens  H(m)   Δln d")
    for f in range(1, 271, 5):
        dd, ln_ = math.exp(fc.evaluate(f)), fl_.evaluate(f) * TAS
        dl = math.log(dd) - math.log(math.exp(fc.evaluate(max(f - 1, 1))))
        print(f"[A] f{f:<4d} {dd:7.3f} {ln_:5.1f} {dd * 20.25 / ln_:6.3f}  {dl:.4f}")
    tepe = max(hizlar)
    print(f"[A] hız tepesi f{tepe[1]} (Δln d {tepe[0]:.4f}/kare); kurgu: f80 civarı (whoosh f79)")

# =================================================================================================
# C. Kabinler — görüş ışını yolu
# =================================================================================================
m_alu = px.mat_firca_metal("kabin_alu", "#6C7178", 0.32, 0.5, yon="X")
m_arka = px.mat_toz_boya("kabin_arka", "#121316", 0.5)
m_kablo = px.mat_basit("kablo", "#0A0A0B", 0.55)
m_mandal = px.mat_basit("mandal", "#8E9298", 0.3, metal=1.0)
m_louvre = px.mat_toz_boya("louvre", "#070708", 0.55, doku=0.15)
DERIN, GK = 0.09, HG - 0.0015


def _sablon(ob):
    """Bevel değiştiricisi uygulanmış paylaşılan mesh (180 kabin aynı veriyi kullanır)."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    me.transform(ob.matrix_basis)                 # konum/dönme meshe gömülür (yerel kabin koordinatı)
    bpy.data.objects.remove(ob, do_unlink=True)
    return me


ME_GOVDE = _sablon(px.kutu("_govde", (GK, DERIN, GK), (0, DERIN / 2, 0), mat=m_alu, pah=0.001,
                           seg=2))
ME_ARKA = _sablon(px.kutu("_arka", (GK - 0.05, 0.006, GK - 0.05), (0, DERIN + 0.003, 0),
                          mat=m_arka, pah=0.001))
ME_MANDAL = _sablon(px.kutu("_mandal", (0.04, 0.014, 0.022), (-GK / 2 + 0.05, DERIN + 0.012,
                                                              GK / 2 - 0.04), mat=m_mandal,
                            pah=0.002))
ME_KABLO = _sablon(px.silindir("_kablo", 0.0055, GK - 0.08, (0.0, DERIN + 0.014, -0.12),
                               (0, 90, 0), mat=m_kablo, seg=10))


KASALAR = []


def kabin(ad, i, j, x, z):
    k = px.bos(ad, (x, Y_KABIN, z))
    for ek, me in (("_k", ME_GOVDE), ("_a", ME_ARKA), ("_m", ME_MANDAL), ("_c", ME_KABLO)):
        o = bpy.data.objects.new(ad + ek, me)
        sc.collection.objects.link(o)
        o.parent = k
        KASALAR.append(o)
    f_ = px.duzlem(ad + "_y", GK - 0.001, GK - 0.001, (0, -0.0005, 0), (90, 0, 0), m_led, k)
    for n_, c_ in enumerate([(i / SUT, j / SAT), ((i + 1) / SUT, j / SAT),
                             ((i + 1) / SUT, (j + 1) / SAT), (i / SUT, (j + 1) / SAT)]):
        f_.data.uv_layers[0].data[n_].uv = c_
    return k, f_


OTUR = {1: 106, 2: 121, 3: 136, 4: 140, 5: 143, 6: 146, 7: 148, 8: 150, 9: 150}
DELTA = {1: 0.8, 2: 1.0, 3: 1.0}
X0 = -SUT * HG / 2
KABIN, P0_KABIN = [], None
for i in range(SUT):
    for j in range(SAT):
        hk = max(abs(i - CI), abs(j - CJ))
        x, z = X0 + (i + 0.5) * HG, EA + (j + 0.5) * HG
        k, yuz = kabin(f"kabin_{i}_{j}", i, j, x, z)
        yuz["halka"] = float(hk)
        if hk == 0:
            yuz["F"] = 0.0
            P0_KABIN, P0_YUZ = k, yuz
            continue
        F = min(OTUR[hk] + (rnd.choice((0, 0, 2, 2, 4)) if hk <= 3 else rnd.randint(0, 2)), 152)
        yuz["F"] = float(F)
        dl = DELTA.get(hk, 0.6)
        C = kam(F)
        Ly = (x, YF, z)
        t = dl / (Ly[1] - C[1])
        pat = [Ly[n] + (C[n] - Ly[n]) * t for n in range(3)]
        cx, cz = X0 + (CI + 0.5) * HG, EA + (CJ + 0.5) * HG
        vx, vz = x - cx, z - cz
        nn = math.hypot(vx, vz) or 1.0
        pat[0] += 0.05 * vx / nn
        pat[2] += 0.05 * vz / nn
        pat[1] += Y_KABIN - YF                      # boş nesnesi kabin düzleminde
        aci = math.radians(rnd.uniform(6, 10)) * rnd.choice((-1, 1))
        eks = rnd.choice((0, 2))
        yer = (x, Y_KABIN, z)
        for ix in range(3):
            anahtar(k, "location", [(1, pat[ix], "C"), (F - 18, pat[ix], "GI"),
                                    (F, yer[ix] + (0.002 if ix == 1 else 0), "SO"),
                                    (F + 2, yer[ix], "C")], indeks=ix)
            d0 = aci if ix == eks else 0.0
            anahtar(k, "rotation_euler", [(1, d0, "C"), (F - 18, d0, "GI"), (F, 0.0, "C")],
                    indeks=ix)
        KABIN.append((k, yuz, hk, F))


# P0 kabini: geometrik gölgelik (louvre) sırtları — makro f1–84 gerçek gölge; f84–96 yüzün arkasına çekilir
def louvre_mesh():
    import bmesh
    me = bpy.data.meshes.new("louvre")
    bm = bmesh.new()
    adim = GK / NPX
    for r in range(NPX + 1):
        z = -GK / 2 + r * adim
        y0, y1, th = -0.0006, -0.0018, 0.00035
        vs = [bm.verts.new((sx * (GK / 2 - 0.001), y, z + dz))
              for sx in (-1, 1) for (y, dz) in ((y0, 0), (y0, th), (y1, th - 0.0002),
                                                 (y1, -0.0002))]
        for a, b, c_, d_ in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3),
                             (3, 7, 4, 0)):
            bm.faces.new((vs[a], vs[b], vs[c_], vs[d_]))
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m_louvre)
    return me


LOUV = bpy.data.objects.new("louvre_p0", louvre_mesh())
sc.collection.objects.link(LOUV)
LOUV.parent = P0_KABIN
anahtar(LOUV, "location", [(1, 0.0, "C"), (84, 0.0, "SIO"), (96, 0.0016, "C")], indeks=1)
LOUV.hide_render = False
LOUV.keyframe_insert("hide_render", frame=96)
LOUV.hide_render = True
LOUV.keyframe_insert("hide_render", frame=97)
LOUV.hide_render = False

# kabin kontur ışığı: yalnız kasaları aydınlatır (ışık bağlama INCLUDE) — gelen kabinler karanlıkta
# siluet olarak okunur; alüminyum kenar ve 1 mm pah ince parlama verir. Duvar yüzü ve salon etkilenmez.
kk_ = px.alan_isigi("kabin_kontur", (P0X - 1.8, YF - 3.0, P0Z + 2.2), (P0X, YF, P0Z), guc=0.0,
                    boyut=(1.5, 1.5), k=5600)
_kol = bpy.data.collections.new("kabin_kontur_alici")
for o in KASALAR:
    _kol.objects.link(o)
for co in _kol.collection_objects:
    co.light_linking.link_state = "INCLUDE"
kk_.light_linking.receiver_collection = _kol
anahtar(kk_.data, "energy", [(1, 0.0, "C"), (80, 0.0, "SIO"), (96, A["kontur"], "B"),
                             (150, A["kontur"], "SIO"), (170, 0.0, "C")])

# =================================================================================================
# B/D. Işık ve içerik kanalları (kurgu-v2 §2c)
# =================================================================================================
dkey(NT, "kare", [(1, 1.0, "L"), (360, 360.0, "L")])
dkey(NT, "p0", [(1, 0.05, "C"), (9, 0.05, "GI"), (13, 1.15, "GO"), (18, 1.0, "B"),
                (121, 1.0, "SIO"), (150, 0.0, "C")])
for n_, f0 in (("n1", 31), ("n2", 39), ("n3", 47), ("n4", 55)):
    dkey(NT, n_, [(1, 0.0, "C"), (f0, 0.0, "GO"), (f0 + 3, 1.0, "B"), (121, 1.0, "SIO"),
                  (150, 0.0, "C")])
# dalga X tamamlandıktan sonra (f58) P0'dan çıkar: R 3 mm'den başlar (X komşularını yakmaz), bant X'ten sönük
dkey(NT, "lnR", [(1, math.log(0.003), "C"), (58, math.log(0.003), "SIO"),
                 (105, math.log(0.40), "L"), (118, math.log(1.4), "C")])
dkey(NT, "bant", [(1, 0.0, "C"), (58, 0.6, "B"), (86, 0.6, "B"), (104, 0.2, "B"),
                  (112, 0.0, "C")])            # T1 bandı (f91–105): yay söner
dkey(NT, "ic", [(1, 0.0, "C"), (55, 0.6, "C")])
dkey(NT, "genel", [(1, 1.0, "C"), (166, 1.0, "SIO"), (186, A["nefes"], "C")])
dkey(NT, "izgara", [(1, 0.0, "C"), (150, 0.0, "SIO"), (166, 1.0, "C")])
dkey(NT, "maske", [(1, 1.0, "C"), (95, 1.0, "B"), (106, 0.6, "B"), (121, 0.15, "B"),
                   (136, 0.0, "C")])
dkey(NT, "tarama", [(1, EA + H + 0.2, "C"), (196, EA + H + 0.05, "L"), (205, EA - 0.05, "C")])
dkey(NT, "tarama_cizgi", [(1, 0.0, "C"), (196, 1.0, "C"), (206, 0.0, "C")])
dkey(NT, "acik", [(1, A["doruk"], "C"), (205, A["doruk"], "GO"), (212, 1.0, "C")])
if A["logo"]:
    dkey(NT, "logo", [(1, 0.0, "C"), (256, 0.0, "L"), (270, 1.0, "C")])

# salon ışıkları: f1–166 %40 (= 02 plakasının 8 katı; plaka = %5) → f166–186 02 plaka değeri
from mathutils import Matrix as _Mx, Vector as _Vc  # noqa: E402
for sx in (-1, 1):
    o = bpy.data.objects.get(f"kove_{sx}")
    if o:
        # 02'de şeridin 28 m'lik kenarı (yerel Y) _bak() yüzünden düşeye dönüyor (yarısı tavanın üstünde);
        # Reels'te yalnız yönelim düzeltilir: uzun kenar salon boyunca (dünya Y), yüz içeri-yukarı
        zl = -_Vc((-sx * 0.95, 0.0, 0.45)).normalized()
        yl = _Vc((0, 1, 0))
        xl = yl.cross(zl).normalized()
        o.rotation_euler = _Mx((xl, yl, zl)).transposed().to_euler()
        # LED yüzleri kove'yi almaz (kadife maske sıcak ışıkla kahverengiye dönmesin; 02'deki isik_haric ilkesi)
        px.isik_haric(o, [yz for _, yz, _, _ in KABIN] + [P0_YUZ])
        e_pl = 30.0 * KOVE_PLAKA * 28
        e40 = max(8 * e_pl, 30.0 * KOVE_TAM * 28)
        anahtar(o.data, "energy", [(1, e40, "C"), (166, e40, "SIO"), (186, e_pl, "C")])
for mt in [m for m in bpy.data.materials if m.name.startswith("aplik_")]:
    e = mt.node_tree.nodes.get("Emission")
    e_pl = e.inputs["Strength"].default_value
    anahtar(e.inputs["Strength"], "default_value",
            [(1, 8 * e_pl, "C"), (166, 8 * e_pl, "SIO"), (186, e_pl, "C")], idb=mt.node_tree)
tk = bpy.data.objects.get("ekran_takviye")
if tk:
    T = tk.data.energy
    anahtar(tk.data, "energy", [(1, 0.0, "C"), (106, 0.0, "B"), (155, 0.12 * T, "B"),
                                (166, 0.12 * T, "SIO"), (186, 0.014 * T, "C"),
                                (196, 0.014 * T, "GO"), (205, A["doruk"] * T, "SO"), (212, T, "C")])
for n_ in range(3):
    o = bpy.data.objects.get(f"saft_{n_}")
    if o:
        S = o.data.energy
        anahtar(o.data, "energy", [(1, 0.0, "C"), (196, 0.0, "GO"), (205, 1.25 * S, "SO"),
                                   (212, S, "C")])
# 02-K: ev ışığı (house light). Konser salonunda kove/aplik yok; f1–166 "aydınlık salon" bunu taşır.
EV = px.alan_isigi("ev_isigi", (0, -15.5, TAVAN - 0.3), (0, -6.0, 0.0), guc=A["ev"], boyut=(18.0, 3.0),
                   k=4000, yayilma=90)
# sanatçı ışık almaz (sahnede silüet kalır); kalabalık yalnız tepeden ince kontur alır
px.isik_haric(EV, [yz for _, yz, _, _ in KABIN] + [P0_YUZ] +
              [o for o in bpy.data.objects if o.name.startswith(("sanatci", "mik_"))])
anahtar(EV.data, "energy", [(1, A["ev"], "C"), (166, A["ev"], "SIO"), (186, 0.0, "C")])
SALON_NESNE.append(EV)
# 02-K: moving-head'ler gösteri açılışında yanar (f196 → f205), öncesinde sönük gövde
for o in [o for o in bpy.data.objects if o.type == "LIGHT" and o.name.startswith("mh_")]:
    E_ = o.data.energy if A["mh_ac"] else 0.0
    anahtar(o.data, "energy", [(1, 0.0, "C"), (196, 0.0, "GO"), (205, 1.25 * E_, "SO"), (212, E_, "C")])
for mt in [m for m in bpy.data.materials if m.name.startswith("mh_lens_m_")]:
    e = mt.node_tree.nodes.get("Emission")
    if e:
        e_pl = e.inputs["Strength"].default_value if A["mh_ac"] else 0.0
        anahtar(e.inputs["Strength"], "default_value", [(1, 0.0, "C"), (196, 0.0, "GO"), (205, e_pl, "C")],
                idb=mt.node_tree)
# v2.1 (b): pus yükseklik gradyanı — z < pus_alt yoğunluk ×pus_k, pus_alt–pus_ust yumuşak geçiş
pus = bpy.data.objects.get("pus")
if pus and A["pus_alt"] > 0:
    ntp = pus.active_material.node_tree
    pv = [n for n in ntp.nodes if n.type == "PRINCIPLED_VOLUME"][0]
    _yk = pv.inputs["Density"].links[0].from_socket if pv.inputs["Density"].is_linked else None
    _geo = ntp.nodes.new("ShaderNodeNewGeometry")
    _sep = ntp.nodes.new("ShaderNodeSeparateXYZ")
    ntp.links.new(_geo.outputs["Position"], _sep.inputs[0])
    _mr = ntp.nodes.new("ShaderNodeMapRange")
    _mr.interpolation_type, _mr.clamp = "SMOOTHSTEP", True
    _mr.inputs["From Min"].default_value, _mr.inputs["From Max"].default_value = A["pus_alt"], A["pus_ust"]
    _mr.inputs["To Min"].default_value, _mr.inputs["To Max"].default_value = A["pus_k"], 1.0
    ntp.links.new(_sep.outputs["Z"], _mr.inputs["Value"])
    _ml = ntp.nodes.new("ShaderNodeMath")
    _ml.operation = "MULTIPLY"
    if _yk is not None:
        ntp.links.new(_yk, _ml.inputs[0])
    else:
        _ml.inputs[0].default_value = pv.inputs["Density"].default_value
    ntp.links.new(_mr.outputs["Result"], _ml.inputs[1])
    ntp.links.new(_ml.outputs[0], pv.inputs["Density"])
    print(f"[E] pus_alt: z<{A['pus_alt']} ×{A['pus_k']}, {A['pus_alt']}–{A['pus_ust']} m geçiş")
if pus and A["pus_y0"] < 0:
    _ly = A["pus_y0"] - pus.location.y
    for _v in pus.data.vertices:
        if _v.co.y < _ly:
            _v.co.y = _ly
    print(f"[E] pus kutusu Y ≥ {A['pus_y0']} m'ye kısaltıldı (huzme bölgesi)")
if pus and A["pus_z1"] > 0:
    _lz = A["pus_z1"] - pus.location.z
    for _v in pus.data.vertices:
        if _v.co.z > _lz:
            _v.co.z = _lz
    print(f"[E] pus kutusu üstü z ≤ {A['pus_z1']} m (truss üstü boş)")
if pus and A["pus_bas"] > 1:
    # f<pus_bas: pus render'da yok. f187–195 (nefes) karanlık: pusun görüntüye katkısı RMSE %0,3,
    # maliyeti ~%45. Işıklar f196'da 0'dan açıldığı için pusun gelişi görünmez (sıçrama yok).
    pus.hide_render = True
    pus.keyframe_insert("hide_render", frame=1)
    pus.hide_render = False
    pus.keyframe_insert("hide_render", frame=A["pus_bas"])
    print(f"[E] pus f{A['pus_bas']}'den itibaren")
# 02-K: kamera yolu kalabalığın üstünden iner — yolun altında kalan kalkık el/telefon/V şablonları
# kollar-aşağı şablona çevrilir (lens ile el arasında ≥ 0,45 m)
_kol_a = bpy.data.collections.get("kisi_a")
if _kol_a:
    _yol = []
    for f in range(140, 271, 2):
        sc.frame_set(f)
        _yol.append(tuple(cam.matrix_world.translation))
    _deg = 0
    for o in [o for o in bpy.data.objects if o.instance_type == "COLLECTION" and o.instance_collection
              and o.instance_collection.name in ("kisi_k", "kisi_v", "kisi_t")]:
        cx_, cy_, cz_ = min(_yol, key=lambda p: abs(p[1] - o.location.y))
        if abs(cy_ - o.location.y) < 1.0 and abs(cx_ - o.location.x) < 0.9 and \
                cz_ - 2.3 * o.scale[2] < 0.45:
            o.instance_collection = _kol_a
            _deg += 1
    print(f"[E] kamera yolu altında {_deg} kalkık el/telefon kollar-aşağıya çevrildi")
# v2.4 (inceleme-14 #1): kameraya yakın, odak dışı telefon ekranları T2/beyan bandında büyük beyaz leke
# yapıyordu (f184–196). Seçim: yt_aralik karelerinde ekranı bantta (x 96–760, y 960–1240, 1080×1920
# normal kadraj) geometrik olarak yt_px'ten büyük görünen telefonlar (DOF öncesi ölçü; bulanıklık ~×1,4).
# Uzaktaki küçük telefonlar kalır (nefes fikri). Varsayılan 0 = eski davranış.
#   yakin_telefon=1: seçilenler kollar-aşağı şablona çevrilir (tüm film; kesik riski, yalnız tam render)
#   yakin_telefon=2: geometri aynı (kol ve telefon yerinde), yalnız ekran söner: yt_sondur="a0,a1,b0,b1"
#     → a0→a1 söner, b0→b1 yeniden yanar (açılışla). a0'dan önce ve b1'den sonra eski karelerle birebir.
from bpy_extras.object_utils import world_to_camera_view as _w2c  # noqa: E402
from mathutils import Vector as _V  # noqa: E402
_EKR = [_V((0.12 + sx * 0.033, 0.371, 1.9 + sz * 0.069)) for sx in (-1, 1) for sz in (-1, 1)]


def _tel_kutu(o, f=None):
    """Telefon ekranının 1080×1920 normal kadrajdaki kutusu (x0, y0, x1, y1) ya da None (arkada)."""
    if f is not None:
        sc.frame_set(f)
    mw = o.matrix_world
    xs, ys = [], []
    for c in _EKR:
        p = _w2c(sc, cam, mw @ c)
        if p.z <= 0:
            return None
        xs.append(((p.x - 0.5) * TAS + 0.5) * 1080)
        ys.append((1 - ((p.y - 0.5) * TAS + 0.5)) * 1920)
    return min(xs), min(ys), max(xs), max(ys)


def _bantta(k, px_):
    if k is None:
        return False
    x0, y0, x1, y1 = k
    return max(x1 - x0, y1 - y0) > px_ and x1 > 96 and x0 < 760 and y1 > 960 and y0 < 1240 and \
        x1 > 0 and x0 < 1080


_TEL = [o for o in bpy.data.objects if o.instance_type == "COLLECTION" and o.instance_collection
        and o.instance_collection.name == "kisi_t"]
if A["yakin_telefon"] or A["tel_tablo"]:
    _a, _b = (int(v) for v in A["yt_aralik"].split(","))
    _kut = {o.name: {} for o in _TEL}
    for f in range(_a, _b + 1):
        sc.frame_set(f)
        for o in _TEL:
            _kut[o.name][f] = _tel_kutu(o)
    _sec = [o for o in _TEL if any(_bantta(k, A["yt_px"]) for k in _kut[o.name].values())]
    if A["tel_tablo"]:
        for o in _TEL:
            ks = [(f, k) for f, k in _kut[o.name].items() if k and k[2] > 0 and k[0] < 1080 and
                  k[3] > 0 and k[1] < 1920]
            if not ks:
                continue
            fm, km = max(ks, key=lambda t: t[1][3] - t[1][1])
            print(f"[T] {o.name:12s} ({o.location.x:6.2f},{o.location.y:6.2f}) kadrajda f{ks[0][0]}–f{ks[-1][0]}"
                  f"  en büyük f{fm} {km[2] - km[0]:5.1f}×{km[3] - km[1]:5.1f} px @({km[0]:.0f},{km[1]:.0f})"
                  f"  bantta>{A['yt_px']:.0f}: {[f for f, k in ks if _bantta(k, A['yt_px'])]}"
                  f"{'  SEÇİLDİ' if o in _sec else ''}")
    if A["yakin_telefon"] == 1:
        for o in _sec:
            o.instance_collection = _kol_a
        print(f"[E] yakin_telefon=1: f{_a}–{_b} bantta >{A['yt_px']:.0f} px {len(_sec)} telefon kollar-aşağı: "
              + ", ".join(o.name for o in _sec))
    elif A["yakin_telefon"] == 2 and _sec:
        # kisi_t'nin birebir kopyası; yalnız ekran malzemesi ayrı (Emission gücü anahtarlı)
        _kt = bpy.data.collections["kisi_t"]
        _m0 = bpy.data.materials["telefon_ekran"]
        _m1 = _m0.copy()
        _m1.name = "telefon_ekran_yakin"
        _em = [n for n in _m1.node_tree.nodes if n.type == "EMISSION"][0]
        _g0 = _em.inputs["Strength"].default_value
        _a0, _a1, _b0, _b1 = (int(v) for v in A["yt_sondur"].split(","))
        # emisyon g0=3 beyazı kırpar: doğrusal rampa ~0,3'e inene dek "kesik" görünür. Rampa üstel
        # (k=5; yarı yolda g0×0,076) ve kare kare anahtarlı (LINEAR): parlaklık algısal olarak düzgün.
        def _ramp(t):
            return _g0 * (math.exp(5 * t) - 1) / (math.exp(5) - 1)
        _anah = [(f_, _ramp(1 - (f_ - _a0) / (_a1 - _a0))) for f_ in range(_a0, _a1 + 1)] + \
                [(f_, _ramp((f_ - _b0) / (_b1 - _b0))) for f_ in range(_b0, _b1 + 1)]
        for f_, v_ in _anah:
            _em.inputs["Strength"].default_value = v_
            _em.inputs["Strength"].keyframe_insert("default_value", frame=f_)
        for fc_ in _fcurves(_m1.node_tree):
            for kp in fc_.keyframe_points:
                kp.interpolation = "LINEAR"
        if A["kontrol"] or A["tel_tablo"]:
            print("[E] yakın ekran gücü: " + " ".join(f"f{f_}:{v_:.3f}" for f_, v_ in _anah))
        _kty = ly.koleksiyon("kisi_t_yakin")
        for o in _kt.objects:
            o2 = o.copy()
            if o2.data is not None and any(sl.material == _m0 for sl in o2.material_slots):
                o2.data = o.data.copy()
                for sl in o2.material_slots:
                    if sl.material == _m0:
                        sl.material = _m1
            _kty.objects.link(o2)
        _kty.instance_offset = _kt.instance_offset
        ly.gizle_kaynak(_kty)
        for o in _sec:
            o.instance_collection = _kty
        print(f"[E] yakin_telefon=2: f{_a}–{_b} bantta >{A['yt_px']:.0f} px {len(_sec)} telefon ekranı "
              f"f{_a0}→{_a1} söner, f{_b0}→{_b1} yanar: " + ", ".join(o.name for o in _sec))
# mumlar sabit (kararmaz). mum_leke=1: alev yalnız kamerada; ışığı yarıçaplı nokta ışık (denoise lekesi)
if A["mum_leke"]:
    kol_m = bpy.data.collections.get("masa")
    for o in [o for o in bpy.data.objects if o.name.startswith("m_alev_")]:
        o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
        li = px.nokta_isik(o.name + "_isik", tuple(o.location), guc=A["mum_guc"], r=0.03, renk_="#FF9A3C")
        for c_ in list(li.users_collection):
            c_.objects.unlink(li)
        kol_m.objects.link(li)
# makro: yumuşak dolgu (maske dokusu) + ince şerit (kubbede yansıma çizgisi); f100'e kadar söner
mk = px.alan_isigi("makro_dolgu", (P0X - 0.02, YF - 0.06, P0Z + 0.12), (P0X, YF, P0Z),
                   guc=0.25, boyut=(0.06, 0.06), k=6500)
anahtar(mk.data, "energy", [(1, 0.25, "B"), (60, 0.25, "B"), (100, 0.0, "C")])
ms = px.alan_isigi("makro_cizgi", (P0X, YF - 0.07, P0Z + 0.05), (P0X, YF, P0Z), guc=0.02,
                   boyut=(0.10, 0.003), k=7500)
anahtar(ms.data, "energy", [(1, 0.02, "B"), (60, 0.02, "B"), (90, 0.0, "C")])
# pozlama tepkisi (açılış). f271–280 −1,5 EV render'da DEĞİL: post perdesinde (editör)
anahtar(sc.view_settings, "exposure", [(1, 0.0, "C"), (196, 0.0, "GO"), (199, -0.3, "SO"),
                                       (212, 0.0, "C")])
# G. salon=0: salon nesneleri ve ışıkları render'da gizli (duvar, makro ışıklar, P0 çevresi kalır)
if not A["salon"]:
    for o in SALON_NESNE:
        o.hide_render = True

# =================================================================================================
# Kontrol tabloları (C izdüşüm, C boşluk vekili, F logo dikdörtgeni, G taşma)
# =================================================================================================
from bpy_extras.object_utils import world_to_camera_view as w2c  # noqa: E402
from mathutils import Vector  # noqa: E402


def _ic(co, pay=0.05):
    p = w2c(sc, cam, co)
    return p.z > 0 and pay <= p.x <= 1 - pay and pay <= p.y <= 1 - pay


if A["kontrol"]:
    for f in (100, 106, 118, 121, 133, 136):
        sc.frame_set(f)
        n = sum(1 for k, yz, hk, F in KABIN if F - 18 <= f <= F + 2 and
                _ic(yz.matrix_world.translation))
        print(f"[C] izdüşüm f{f}: hareketli ve kadraj içinde (%5 pay) {n} kabin  "
              f"{'OK' if n >= 3 else 'KALDI'}")
    # f96–112 siyah alan vekili: ışın ızgarası (36×64) → boş yuva / sönük kabin yüzü oranı
    dg = bpy.context.evaluated_depsgraph_get()
    onc = None
    for f in range(96, 113):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        mw = cam.matrix_world
        fr = cam.data.view_frame(scene=sc)
        bos_ = son_ = 0
        for a_ in range(36):
            for b_ in range(64):
                u, v = (a_ + 0.5) / 36, (b_ + 0.5) / 64
                pl = fr[2] + (fr[1] - fr[2]) * u + (fr[0] - fr[1]) * v
                yon = (mw.to_3x3() @ pl).normalized()
                ok, loc, nor, idx, ob, _ = sc.ray_cast(dg, mw.translation, yon)
                if A["kontrol"] > 1 and a_ == 18 and b_ == 32:
                    print("[C] debug", f, ok, ob.name if ok else None, tuple(loc))
                if not ok or ob.name in ("sahne_duvar",) or ob.name.endswith(("_k", "_a")):
                    bos_ += 1
                elif ob.name.endswith("_y") and ob.get("halka", 0) > 0 and f < ob["F"] + 1:
                    son_ += 1
        oran = (bos_ + son_) / (36 * 64)
        uyar = " HATA(>%10 düşüş)" if onc is not None and onc - oran > 0.10 else ""
        print(f"[C] f{f} karanlık vekil %{100 * oran:4.1f} (boş yuva %{100 * bos_ / 2304:4.1f}, "
              f"sönük yüz %{100 * son_ / 2304:4.1f}){uyar}")
        onc = oran
    for f in (160, 191, 205):
        sc.frame_set(f)
        print(f"[D] f{f} ışıklar: " + " ".join(f"{o.name}={o.data.energy:.0f}" for o in
                                             bpy.data.objects if o.type == "LIGHT"))
    # f270 logo dikdörtgeni (ekrandaki logo; 1080×1920 normal kadraj)
    sc.frame_set(270)
    kos = []
    for (u, v_) in ((LOGO_X0, LOGO_Y0), (LOGO_X0 + 820, LOGO_Y0 + 147 * _ol)):
        p = w2c(sc, cam, Vector(((u / 1920 - 0.5) * W, YF, EA + (1 - v_ / 1080) * H)))
        cx_ = (p.x - 0.5) * TAS + 0.5
        cy_ = (p.y - 0.5) * TAS + 0.5
        kos.append((cx_ * 1080, (1 - cy_) * 1920))
    (x0, y0), (x1, y1) = kos
    print(f"[F] f270 logo dikdörtgeni (1080×1920): x={x0:.1f} y={y0:.1f} w={x1 - x0:.1f} "
          f"h={y1 - y0:.1f}  merkez ({(x0 + x1) / 2:.1f}, {(y0 + y1) / 2:.1f})"
          f"{'  [tasma ' + str(TAS) + ' → merkez kırpım koordinatı]' if TAS > 1 else ''}")
    # taşma kontrolü: lens/TAS + shift/TAS'ın merkez kırpımı normal kadrajla aynı mı (ekran köşeleri)
    if TAS > 1:
        hata = 0.0
        for co in ((-W / 2, YF, EA), (W / 2, YF, EA + H), (0, YF, EA + H / 2)):
            p1 = w2c(sc, cam, Vector(co))
            ln0, sh0 = cd.lens, cd.shift_y
            cd.lens, cd.shift_y = ln0 * TAS, sh0 * TAS
            p0 = w2c(sc, cam, Vector(co))
            cd.lens, cd.shift_y = ln0, sh0
            dxp = ((p1.x - 0.5) * TAS + 0.5 - p0.x) * 1080
            dyp = ((p1.y - 0.5) * TAS + 0.5 - p0.y) * 1920
            hata = max(hata, abs(dxp), abs(dyp))
        print(f"[G] taşma {TAS}: merkez kırpım ↔ normal kadraj en büyük fark {hata:.3f} px "
              f"{'OK' if hata <= 1 else 'KALDI'}")

# =================================================================================================
# RENDER
# =================================================================================================
if A["blend"]:
    bpy.ops.wm.save_as_mainfile(filepath=A["blend"], compress=True)
os.makedirs(KLASOR, exist_ok=True)
if A["kare"] or A["kareler"]:
    liste = [A["kare"]] if A["kare"] else [int(v) for v in A["kareler"].split(",") if v.strip()]
    for f in liste:
        yol = A["cikti"] if (A["kare"] and A["cikti"]) else f"{KLASOR}/{f:04d}.png"
        if os.path.exists(yol) and not A["kare"]:
            continue
        sc.frame_set(f)
        px.render(yol)
else:
    sc.frame_start, sc.frame_end, sc.frame_step = A["bas"], A["son"], A["adim"]
    sc.render.filepath = KLASOR + "/"
    sc.render.use_file_extension = True
    sc.render.use_overwrite = False        # var olan kare atlanır (yarıda kalırsa devam)
    sc.render.use_placeholder = True
    t0 = time.time()
    bpy.ops.render.render(animation=True)
    n = len(range(A["bas"], A["son"] + 1, A["adim"]))
    print(f"[reels] {A['bas']}-{A['son']} ({n} kare) {X}x{Y} {ORNEK} örnek  "
          f"{time.time() - t0:.1f} sn  ({(time.time() - t0) / max(n, 1):.2f} sn/kare)")
