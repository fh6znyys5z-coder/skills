"""pxlib — ajansın Blender (bpy, Cycles) ürün/mekân görselleştirme kütüphanesi.

Tek dosya, bağımlılık: bpy (>= 4.2, 5.3 ile sınandı) + mathutils + bmesh.
Bir sahne betiği şöyle başlar:

    import sys; sys.path.insert(0, "<skill>/scripts")
    import pxlib as px
    px.sifirla()
    px.cycles(ornek=64, x=540, y=675)
    px.renk_yonetimi(bakis="AgX - Medium High Contrast", pozlama=0.0)
    ...
    sure = px.render("/yol/kare.png")

Birimler metredir. Renk girdileri HEX (sRGB) ya da 0–1 doğrusal üçlüdür; `hex_lin()` çevirir.
Tüm üreticiler (malzeme, geometri, ışık) adlandırılmış Blender verisi döndürür; betik baştan
çalıştırıldığında aynı kare çıkar (rastgelelik yalnız `tohum` parametreleriyle).
"""
from __future__ import annotations

import math
import os
import time

import bpy  # bpy önce: bmesh/mathutils bpy ile yüklenir
import bmesh
from mathutils import Euler, Matrix, Vector

# ----------------------------------------------------------------------------------------------
# Temel: sıfırlama, Cycles, renk yönetimi
# ----------------------------------------------------------------------------------------------

def sifirla():
    """Boş sahne + Cycles eklentisi. Her betiğin ilk çağrısı."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils
    addon_utils.enable("cycles", default_set=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.unit_settings.system = "METRIC"
    sc.unit_settings.scale_length = 1.0
    return sc


def cycles(ornek=64, x=540, y=675, gurultu_giderici=True, esik=0.01, clamp_dolayli=10.0,
           clamp_dogrudan=0.0, sekme=(12, 4, 8, 12, 8), hareket_bulaniklik=False, seffaf=False,
           cekirdek=0, isik_agaci=True, tohum=0):
    """Cycles CPU ayarı. sekme = (toplam, yayınık, parlak, geçirgen, hacim)."""
    sc = bpy.context.scene
    c = sc.cycles
    c.device = "CPU"
    c.samples = ornek
    c.preview_samples = 16
    c.use_adaptive_sampling = True
    c.adaptive_threshold = esik
    c.use_denoising = gurultu_giderici
    if gurultu_giderici:
        c.denoiser = "OPENIMAGEDENOISE"
        try:
            c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
            c.denoising_prefilter = "ACCURATE"
            c.denoising_quality = "HIGH"
        except Exception:
            pass
    c.sample_clamp_indirect = clamp_dolayli
    c.sample_clamp_direct = clamp_dogrudan
    top, dif, glo, tra, vol = sekme
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = top, dif, glo
    c.transmission_bounces, c.volume_bounces = tra, vol
    c.transparent_max_bounces = 16
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.blur_glossy = 1.0
    c.seed = tohum
    try:
        c.use_light_tree = isik_agaci
    except Exception:
        pass
    sc.render.resolution_x, sc.render.resolution_y = x, y
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = seffaf
    sc.render.use_motion_blur = hareket_bulaniklik
    sc.render.threads_mode = "FIXED" if cekirdek else "AUTO"
    if cekirdek:
        sc.render.threads = cekirdek
    sc.render.use_persistent_data = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "16"
    sc.render.image_settings.color_mode = "RGBA" if seffaf else "RGB"
    try:
        sc.render.image_settings.compression = 30
    except Exception:
        pass
    return c


def renk_yonetimi(gorunum="AgX", bakis="AgX - Medium High Contrast", pozlama=0.0, gama=1.0):
    """AgX (varsayılan) ya da Filmic. Bakış listesi: 'None', 'AgX - Punchy', 'AgX - Base Contrast',
    'AgX - Medium High Contrast', 'AgX - High Contrast', 'AgX - Very High Contrast' ..."""
    vs = bpy.context.scene.view_settings
    bpy.context.scene.display_settings.display_device = "sRGB"
    vs.view_transform = gorunum
    vs.look = bakis
    vs.exposure = pozlama
    vs.gamma = gama


# ----------------------------------------------------------------------------------------------
# Renk yardımcıları
# ----------------------------------------------------------------------------------------------

def _s2l(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_lin(h, alfa=1.0):
    """'#1F7BFF' -> doğrusal RGBA (Blender düğüm girdileri doğrusal ister)."""
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return (_s2l(r), _s2l(g), _s2l(b), alfa)


def renk(c):
    """HEX ya da üçlü/dörtlü -> doğrusal RGBA."""
    if isinstance(c, str):
        return hex_lin(c)
    if len(c) == 3:
        return (c[0], c[1], c[2], 1.0)
    return tuple(c)


def kelvin(k):
    """Renk sıcaklığı -> doğrusal RGB (Tanner Helland yaklaşımı, 1000–15000 K)."""
    t = k / 100.0
    if t <= 66:
        r = 255
        g = 99.4708025861 * math.log(t) - 161.1195681661
        b = 0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307
    else:
        r = 329.698727446 * ((t - 60) ** -0.1332047592)
        g = 288.1221695283 * ((t - 60) ** -0.0755148492)
        b = 255
    rgb = [min(max(v, 0), 255) / 255 for v in (r, g, b)]
    return tuple(_s2l(v) for v in rgb)


# ----------------------------------------------------------------------------------------------
# Düğüm yardımcıları
# ----------------------------------------------------------------------------------------------

def _yeni_malzeme(ad):
    m = bpy.data.materials.get(ad) or bpy.data.materials.new(ad)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    return m, nt


def D(nt, tur, x=0, y=0, **girdi):
    """Düğüm ekle; girdi adları boşluk yerine alt çizgiyle verilebilir (Base_Color)."""
    n = nt.nodes.new(tur)
    n.location = (x, y)
    for k, v in girdi.items():
        ad = k.replace("_", " ")
        if ad in n.inputs:
            n.inputs[ad].default_value = v
        elif hasattr(n, k):
            setattr(n, k, v)
        else:
            raise KeyError(f"{tur}: '{k}' yok")
    return n


def B(nt, a, b):
    """Bağla: a = (düğüm, çıkış adı|indeks), b = (düğüm, giriş adı|indeks)."""
    nt.links.new(a[0].outputs[a[1]], b[0].inputs[b[1]])


def _math(nt, op, a=None, b=None, x=0, y=0, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    n.location = (x, y)
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _cikis(nt, bsdf, x=600):
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    o.location = (x, 0)
    o.target = "CYCLES"
    nt.links.new(bsdf.outputs[0], o.inputs["Surface"])
    return o


def _koord(nt, tur="Object", olcek=(1, 1, 1), x=-1200, y=0, don=(0, 0, 0)):
    tc = D(nt, "ShaderNodeTexCoord", x, y)
    mp = D(nt, "ShaderNodeMapping", x + 200, y)
    mp.inputs["Scale"].default_value = olcek
    mp.inputs["Rotation"].default_value = don
    nt.links.new(tc.outputs[tur], mp.inputs["Vector"])
    return mp.outputs[0]


# ----------------------------------------------------------------------------------------------
# Malzemeler
# ----------------------------------------------------------------------------------------------

def mat_basit(ad, taban="#808080", puruz=0.5, metal=0.0, kaplama=0.0, kaplama_puruz=0.05,
              speküler=0.5, emisyon=None, emisyon_guc=0.0):
    m, nt = _yeni_malzeme(ad)
    p = D(nt, "ShaderNodeBsdfPrincipled", 0, 0, Base_Color=renk(taban), Roughness=puruz,
          Metallic=metal, Coat_Weight=kaplama, Coat_Roughness=kaplama_puruz)
    p.inputs["Specular IOR Level"].default_value = speküler
    if emisyon:
        p.inputs["Emission Color"].default_value = renk(emisyon)
        p.inputs["Emission Strength"].default_value = emisyon_guc
    _cikis(nt, p)
    return m


def mat_toz_boya(ad="toz_boya_siyah", taban="#0B0C0F", puruz=0.42, doku=0.25):
    """Elektrostatik toz boya: ince portakal kabuğu tümseği + pürüz değişimi (plastik görünümü kırar)."""
    m, nt = _yeni_malzeme(ad)
    v = _koord(nt, olcek=(1, 1, 1))
    nz = D(nt, "ShaderNodeTexNoise", -800, 0, Scale=900.0, Detail=4.0, Roughness=0.6)
    nt.links.new(v, nz.inputs["Vector"])
    nz2 = D(nt, "ShaderNodeTexNoise", -800, -250, Scale=18.0, Detail=3.0)
    nt.links.new(v, nz2.inputs["Vector"])
    bump = D(nt, "ShaderNodeBump", -300, -300, Strength=0.06 * doku, Distance=0.0005)
    B(nt, (nz, "Fac"), (bump, "Height"))
    rr = D(nt, "ShaderNodeMapRange", -400, 150, From_Min=0.3, From_Max=0.7,
           To_Min=puruz - 0.06, To_Max=puruz + 0.06)
    B(nt, (nz2, "Fac"), (rr, "Value"))
    p = D(nt, "ShaderNodeBsdfPrincipled", 0, 0, Base_Color=renk(taban), Metallic=0.0)
    p.inputs["Specular IOR Level"].default_value = 0.5
    B(nt, (rr, "Result"), (p, "Roughness"))
    B(nt, (bump, "Normal"), (p, "Normal"))
    _cikis(nt, p)
    return m


def mat_firca_metal(ad="aluminyum_firca", taban="#B9BDC4", puruz=0.28, anizo=0.75, yon="X",
                    anodize=None):
    """Fırçalanmış alüminyum: anizotropik yansıma + yön boyunca uzatılmış gürültü çizgileri.
    yon: fırça çizgilerinin uzandığı nesne ekseni ('X' ya da 'Z')."""
    m, nt = _yeni_malzeme(ad)
    olc = {"X": (2.0, 900.0, 900.0), "Z": (900.0, 900.0, 2.0), "Y": (900.0, 2.0, 900.0)}[yon]
    v = _koord(nt, olcek=olc)
    nz = D(nt, "ShaderNodeTexNoise", -800, 0, Scale=1.0, Detail=6.0, Roughness=0.7)
    nt.links.new(v, nz.inputs["Vector"])
    rr = D(nt, "ShaderNodeMapRange", -500, 100, To_Min=puruz - 0.08, To_Max=puruz + 0.08)
    B(nt, (nz, "Fac"), (rr, "Value"))
    bump = D(nt, "ShaderNodeBump", -400, -250, Strength=0.08, Distance=0.0002)
    B(nt, (nz, "Fac"), (bump, "Height"))
    p = D(nt, "ShaderNodeBsdfPrincipled", 0, 0, Base_Color=renk(anodize or taban), Metallic=1.0,
          Anisotropic=anizo)
    B(nt, (rr, "Result"), (p, "Roughness"))
    B(nt, (bump, "Normal"), (p, "Normal"))
    # Tanjant: UV yönü (kutu() UV üretir); fırça izi asıl olarak tümsek çizgilerinden okunur.
    tg = D(nt, "ShaderNodeTangent", -400, -450)
    tg.direction_type = "UV_MAP"
    B(nt, (tg, "Tangent"), (p, "Tangent"))
    _cikis(nt, p)
    return m


def mat_tas(ad="tas", renk1="#1A1B1E", renk2="#2A2B2F", damar="#4A4B50", damar_yogun=0.35,
            olcek=3.0, puruz=0.45, cilali=False, tohum=0.0, karo=None, derz="#0E0E10",
            derz_gen=0.002, damar_gen=0.06, hale=0.0, gozenek=0.0, bant=0.0, gren_k=0.12):
    """Genel taş: mermer (cilali=True, belirgin damar) / bazalt-granit (honed, ince damar).
    karo=(gen, yuk) verilirse Brick Texture ile karo ve derz üretilir (her karoya ayrı ton)."""
    m, nt = _yeni_malzeme(ad)
    v = _koord(nt, olcek=(1, 1, 1))
    vv = D(nt, "ShaderNodeVectorMath", -1000, 300, operation="ADD")
    vv.inputs[1].default_value = (tohum, tohum * 1.7, tohum * 0.3)
    nt.links.new(v, vv.inputs[0])
    vin = vv.outputs[0]
    # damar: gürültünün 0.5 eş-yükselti çizgisi (sırt) -> kıvrımlı, kesintisiz damar ağı
    nz = D(nt, "ShaderNodeTexNoise", -800, 300, Scale=olcek, Detail=7.0, Roughness=0.58,
           Distortion=0.9)
    nt.links.new(vin, nz.inputs["Vector"])
    wv = nz  # (geri uyum: 'wv' çıkışı Fac)
    sirt = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", nz.outputs["Fac"], 0.5, -650, 300), None,
                 -550, 300)
    dmr = D(nt, "ShaderNodeMapRange", -400, 300, From_Min=0.0, From_Max=damar_gen * 0.25,
            To_Min=1.0, To_Max=0.0, clamp=True)
    nt.links.new(sirt, dmr.inputs["Value"])
    dmr.outputs["Result"].name  # noqa
    # taban bulut tonu
    nz2 = D(nt, "ShaderNodeTexNoise", -800, 0, Scale=olcek * 2.2, Detail=10.0, Roughness=0.55)
    nt.links.new(vin, nz2.inputs["Vector"])
    ton = D(nt, "ShaderNodeMix", -300, 0, data_type="RGBA", A=renk(renk1), B=renk(renk2))
    B(nt, (nz2, "Fac"), (ton, "Factor"))
    # ince gren (kristal)
    nz3 = D(nt, "ShaderNodeTexNoise", -800, -300, Scale=olcek * 120, Detail=2.0)
    nt.links.new(vin, nz3.inputs["Vector"])
    dmrv = dmr.outputs["Result"]
    if hale > 0:
        # damarın çevresinde geniş, düşük yoğunluklu hale (gerçek mermerde damar 'kanar')
        hl = D(nt, "ShaderNodeMapRange", -400, 450, From_Min=0.0, From_Max=damar_gen * 1.5,
               To_Min=hale, To_Max=0.0, clamp=True)
        nt.links.new(sirt, hl.inputs["Value"])
        dmrv = _math(nt, "MAXIMUM", dmrv, hl.outputs["Result"], -250, 400)
    dmrk = _math(nt, "MULTIPLY", dmrv, damar_yogun, -200, 300)
    renkli = D(nt, "ShaderNodeMix", -50, 100, data_type="RGBA", B=renk(damar))
    nt.links.new(dmrk, renkli.inputs["Factor"])
    B(nt, (ton, "Result"), (renkli, "A"))
    gren = D(nt, "ShaderNodeMix", 100, 100, data_type="RGBA", blend_type="OVERLAY",
             B=(0.5, 0.5, 0.5, 1))
    gren.inputs["Factor"].default_value = gren_k
    B(nt, (renkli, "Result"), (gren, "A"))
    B(nt, (nz3, "Color"), (gren, "B"))
    son_renk = gren.outputs["Result"]
    gz_h = None
    if bant > 0:
        # traverten tortu bantları: tek yönde (X) uzamış bulut
        bv = _koord(nt, olcek=(olcek * 0.6, olcek * 6.0, olcek * 6.0), x=-1200, y=-900)
        bn = D(nt, "ShaderNodeTexNoise", -800, -900, Scale=1.0, Detail=6.0, Roughness=0.6)
        nt.links.new(bv, bn.inputs["Vector"])
        bm = D(nt, "ShaderNodeMix", 150, -50, data_type="RGBA", blend_type="MULTIPLY",
               B=(0.78, 0.74, 0.68, 1))
        bf = D(nt, "ShaderNodeMapRange", -500, -900, From_Min=0.45, From_Max=0.65, To_Min=0.0,
               To_Max=bant)
        B(nt, (bn, "Fac"), (bf, "Value"))
        B(nt, (bf, "Result"), (bm, "Factor"))
        nt.links.new(son_renk, bm.inputs["A"])
        son_renk = bm.outputs["Result"]
    if gozenek > 0:
        # gözenek / boşluk: X yönünde uzamış voronoi çukurları (koyu + içe tümsek)
        gv = _koord(nt, olcek=(olcek * 1.0, olcek * 4.0, olcek * 4.0), x=-1200, y=-1100)
        # düzensiz boşluk: koordinatı gürültüyle bük, boyutu ikinci gürültüyle değiştir
        gd = D(nt, "ShaderNodeTexNoise", -1000, -1250, Scale=3.0, Detail=2.0)
        nt.links.new(gv, gd.inputs["Vector"])
        gmx = D(nt, "ShaderNodeMix", -900, -1100, data_type="VECTOR")
        gmx.inputs["Factor"].default_value = 0.35
        nt.links.new(gv, gmx.inputs[4])
        B(nt, (gd, "Color"), (gmx, 5))
        vr = D(nt, "ShaderNodeTexVoronoi", -800, -1100, Scale=8.0, Randomness=1.0)
        vr.feature = "F1"
        B(nt, (gmx, 1), (vr, "Vector"))
        gzm = D(nt, "ShaderNodeMapRange", -550, -1100, From_Min=0.0, From_Max=0.3 * gozenek,
                To_Min=1.0, To_Max=0.0, clamp=True)
        # her hücrede farklı boyut: hücre rengine göre eşiği ölçekle (bazı hücrelerde boşluk yok)
        hs = D(nt, "ShaderNodeMapRange", -700, -1300, From_Min=0.3, From_Max=1.0, To_Min=0.0,
               To_Max=0.3 * gozenek, clamp=True)
        sepc = D(nt, "ShaderNodeSeparateColor", -850, -1300)
        B(nt, (vr, "Color"), (sepc, "Color"))
        B(nt, (sepc, 0), (hs, "Value"))
        B(nt, (hs, "Result"), (gzm, "From Max"))
        B(nt, (vr, "Distance"), (gzm, "Value"))
        gk = D(nt, "ShaderNodeMix", 200, -100, data_type="RGBA", B=(0.12, 0.1, 0.08, 1))
        gkf = _math(nt, "MULTIPLY", gzm.outputs["Result"], 0.55, 100, -250)
        nt.links.new(gkf, gk.inputs["Factor"])
        nt.links.new(son_renk, gk.inputs["A"])
        son_renk = gk.outputs["Result"]
        gz_h = gzm.outputs["Result"]
    p = D(nt, "ShaderNodeBsdfPrincipled", 450, 0)
    # pürüz: cilalıda düşük + bulutlu iz; honed'da orta
    pr = D(nt, "ShaderNodeMapRange", 200, -200,
           To_Min=(puruz * 0.5 if cilali else puruz - 0.08), To_Max=(puruz * 1.6 if cilali else puruz + 0.1))
    B(nt, (nz2, "Fac"), (pr, "Value"))
    rough = pr.outputs["Result"]
    bump = D(nt, "ShaderNodeBump", 200, -450, Strength=(0.03 if cilali else 0.12), Distance=0.001)
    B(nt, (nz3, "Fac"), (bump, "Height"))
    if gz_h is not None:
        bump_g = D(nt, "ShaderNodeBump", 300, -700, Strength=0.6, Distance=0.0015, invert=True)
        nt.links.new(gz_h, bump_g.inputs["Height"])
        B(nt, (bump, "Normal"), (bump_g, "Normal"))
        bump = bump_g
    if karo:
        br = D(nt, "ShaderNodeTexBrick", -600, -600, Mortar_Size=derz_gen, Mortar_Smooth=0.2,
               Bias=0.0, Brick_Width=karo[0], Row_Height=karo[1], Scale=1.0)
        br.offset = 0.5
        br.squash = 1.0
        br.inputs["Color1"].default_value = (1, 1, 1, 1)
        br.inputs["Color2"].default_value = (0.82, 0.82, 0.82, 1)
        nt.links.new(v, br.inputs["Vector"])
        karot = D(nt, "ShaderNodeMix", 250, 250, data_type="RGBA", blend_type="MULTIPLY")
        karot.inputs["Factor"].default_value = 1.0
        nt.links.new(son_renk, karot.inputs["A"])
        B(nt, (br, "Color"), (karot, "B"))
        drz = D(nt, "ShaderNodeMix", 330, 250, data_type="RGBA", B=renk(derz))
        B(nt, (br, "Fac"), (drz, "Factor"))
        B(nt, (karot, "Result"), (drz, "A"))
        son_renk = drz.outputs["Result"]
        r2 = _math(nt, "MAXIMUM", rough, None, 300, -150)
        mx = _math(nt, "MULTIPLY", br.outputs["Fac"], 0.6, 200, -350)
        r2.node.inputs[1].default_value = 0
        nt.links.new(mx, r2.node.inputs[1])
        rough = r2
        bump2 = D(nt, "ShaderNodeBump", 300, -550, Strength=0.15, Distance=0.001, invert=True)
        B(nt, (br, "Fac"), (bump2, "Height"))
        B(nt, (bump, "Normal"), (bump2, "Normal"))
        bump = bump2
    nt.links.new(son_renk, p.inputs["Base Color"])
    nt.links.new(rough, p.inputs["Roughness"])
    B(nt, (bump, "Normal"), (p, "Normal"))
    _cikis(nt, p, 750)
    return m


def mat_ahsap(ad="mese", acik="#9A7650", koyu="#5E4227", olcek=1.0, puruz=0.5, yon="Z",
              kaplama=0.08, panel=None, derz="#0A0806", tohum=0.0, halka=1.0):
    """Meşe/ceviz (düz biçilmiş kaplama): lif boyunca uzamış katmanlar —
    ince lif çizgileri + geniş ton bantları + hafif katedral halkası + kısa gözenek çizikleri.
    yon: lifin uzandığı nesne ekseni. panel=(gen, yuk) dikey panel derzleri. halka: halka sıklığı."""
    m, nt = _yeni_malzeme(ad)
    # lif ekseni boyunca 0.04 ile sıkıştır: desen lif boyunca uzar
    s_ = {"Z": (1.0, 1.0, 0.04), "X": (0.04, 1.0, 1.0), "Y": (1.0, 0.04, 1.0)}[yon]
    v = _koord(nt, olcek=tuple(c * olcek for c in s_))
    vv = D(nt, "ShaderNodeVectorMath", -1000, 300, operation="ADD")
    vv.inputs[1].default_value = (tohum, tohum * 0.37, tohum * 2.1)
    nt.links.new(v, vv.inputs[0])
    vin = vv.outputs[0]
    # bükülme (lif dalgalanması)
    bz = D(nt, "ShaderNodeTexNoise", -850, 500, Scale=2.0, Detail=2.0)
    nt.links.new(vin, bz.inputs["Vector"])
    bk = D(nt, "ShaderNodeMix", -700, 450, data_type="VECTOR")
    bk.inputs["Factor"].default_value = 0.08
    nt.links.new(vin, bk.inputs[4])
    B(nt, (bz, "Color"), (bk, 5))
    vb = bk.outputs[1]
    # 1) geniş ton bantları
    t1 = D(nt, "ShaderNodeTexNoise", -500, 450, Scale=9.0 * halka, Detail=3.0, Roughness=0.5)
    nt.links.new(vb, t1.inputs["Vector"])
    # 2) ince lif çizgileri
    t2 = D(nt, "ShaderNodeTexNoise", -500, 250, Scale=90.0 * halka, Detail=6.0, Roughness=0.65)
    nt.links.new(vb, t2.inputs["Vector"])
    l2 = D(nt, "ShaderNodeMapRange", -300, 250, From_Min=0.35, From_Max=0.7, To_Min=0.0,
           To_Max=1.0)
    B(nt, (t2, "Fac"), (l2, "Value"))
    # 3) katedral halkası (düşük kontrast)
    wv = D(nt, "ShaderNodeTexWave", -500, 50, Scale=3.0 * halka, Distortion=3.0, Detail=3.0)
    wv.wave_type = "BANDS"
    wv.bands_direction = {"Z": "X", "X": "Y", "Y": "X"}[yon]
    wv.wave_profile = "SIN"
    nt.links.new(vb, wv.inputs["Vector"])
    # karışım: değer = 0.55*bant + 0.3*lif + 0.15*halka
    a1 = _math(nt, "MULTIPLY", t1.outputs["Fac"], 0.55, -150, 450)
    a2 = _math(nt, "MULTIPLY", l2.outputs["Result"], 0.30, -150, 250)
    a3 = _math(nt, "MULTIPLY", wv.outputs["Fac"], 0.15, -150, 50)
    deger = _math(nt, "ADD", _math(nt, "ADD", a1, a2, 0, 350), a3, 100, 300)
    cr = D(nt, "ShaderNodeValToRGB", 250, 300)
    cr.color_ramp.elements[0].position = 0.25
    cr.color_ramp.elements[0].color = renk(acik)
    cr.color_ramp.elements[1].position = 0.75
    cr.color_ramp.elements[1].color = renk(koyu)
    nt.links.new(deger, cr.inputs["Fac"])
    # 4) gözenek çizikleri: lif boyunca kısa koyu çizgiler
    gz = D(nt, "ShaderNodeTexNoise", -500, -200, Scale=260.0, Detail=1.0)
    nt.links.new(vb, gz.inputs["Vector"])
    gzr = D(nt, "ShaderNodeMapRange", -300, -200, From_Min=0.66, From_Max=0.74, To_Min=1.0,
            To_Max=0.55, clamp=True)
    B(nt, (gz, "Fac"), (gzr, "Value"))
    ml = D(nt, "ShaderNodeMix", 450, 200, data_type="RGBA", blend_type="MULTIPLY")
    ml.inputs["Factor"].default_value = 1.0
    B(nt, (cr, "Color"), (ml, "A"))
    nt.links.new(gzr.outputs["Result"], ml.inputs["B"])
    son = ml.outputs["Result"]
    p = D(nt, "ShaderNodeBsdfPrincipled", 900, 0, Coat_Weight=kaplama, Coat_Roughness=0.25)
    rr = D(nt, "ShaderNodeMapRange", 450, -150, From_Min=0.55, From_Max=1.0,
           To_Min=puruz + 0.15, To_Max=puruz)
    nt.links.new(gzr.outputs["Result"], rr.inputs["Value"])
    rough = rr.outputs["Result"]
    hb = _math(nt, "ADD", l2.outputs["Result"], _math(nt, "MULTIPLY", gzr.outputs["Result"], 2.0,
                                                      300, -350), 450, -350)
    bump = D(nt, "ShaderNodeBump", 600, -400, Strength=0.12, Distance=0.0004)
    nt.links.new(hb, bump.inputs["Height"])
    if panel:
        vo = _koord(nt, olcek=(1, 1, 1), x=-1200, y=-700)
        br = D(nt, "ShaderNodeTexBrick", -600, -700, Mortar_Size=0.004, Mortar_Smooth=0.1,
               Bias=0.0, Brick_Width=panel[0], Row_Height=panel[1], Scale=1.0)
        br.offset = 0.0
        sep = D(nt, "ShaderNodeSeparateXYZ", -900, -700)
        nt.links.new(vo, sep.inputs[0])
        cmb = D(nt, "ShaderNodeCombineXYZ", -750, -700)
        B(nt, (sep, "Y" if yon == "Z" else "X"), (cmb, "X"))
        B(nt, (sep, "Z"), (cmb, "Y"))
        B(nt, (cmb, "Vector"), (br, "Vector"))
        # panel başına ton farkı
        drz = D(nt, "ShaderNodeMix", 650, 200, data_type="RGBA", B=renk(derz))
        B(nt, (br, "Fac"), (drz, "Factor"))
        nt.links.new(son, drz.inputs["A"])
        son = drz.outputs["Result"]
        b2 = D(nt, "ShaderNodeBump", 750, -600, Strength=0.8, Distance=0.004, invert=True)
        B(nt, (br, "Fac"), (b2, "Height"))
        B(nt, (bump, "Normal"), (b2, "Normal"))
        bump = b2
    nt.links.new(son, p.inputs["Base Color"])
    nt.links.new(rough, p.inputs["Roughness"])
    B(nt, (bump, "Normal"), (p, "Normal"))
    _cikis(nt, p, 1150)
    return m


def mat_beton(ad="beton", renk1="#5A5853", renk2="#6E6B65", olcek=2.0, puruz=0.8, delik=0.5):
    """Brüt/perdah beton: bulutlu ton + gözenek (hava kabarcığı) + kalıp izi."""
    m, nt = _yeni_malzeme(ad)
    v = _koord(nt)
    nz = D(nt, "ShaderNodeTexNoise", -800, 200, Scale=olcek, Detail=12.0, Roughness=0.6)
    nt.links.new(v, nz.inputs["Vector"])
    ton = D(nt, "ShaderNodeMix", -400, 200, data_type="RGBA", A=renk(renk1), B=renk(renk2))
    B(nt, (nz, "Fac"), (ton, "Factor"))
    vr = D(nt, "ShaderNodeTexVoronoi", -800, -200, Scale=olcek * 90)
    vr.feature = "F1"
    nt.links.new(v, vr.inputs["Vector"])
    dk = D(nt, "ShaderNodeMapRange", -600, -200, From_Min=0.0, From_Max=0.12 * delik,
           To_Min=0.0, To_Max=1.0)
    B(nt, (vr, "Distance"), (dk, "Value"))
    km = D(nt, "ShaderNodeMix", -200, 100, data_type="RGBA", B=(0.02, 0.02, 0.02, 1))
    inv = _math(nt, "SUBTRACT", 1.0, dk.outputs["Result"], -400, -100)
    kmf = _math(nt, "MULTIPLY", inv, 0.6, -300, -100)
    nt.links.new(kmf, km.inputs["Factor"])
    B(nt, (ton, "Result"), (km, "A"))
    p = D(nt, "ShaderNodeBsdfPrincipled", 200, 0, Roughness=puruz)
    B(nt, (km, "Result"), (p, "Base Color"))
    bump = D(nt, "ShaderNodeBump", 0, -300, Strength=0.35, Distance=0.002)
    hh = _math(nt, "ADD", dk.outputs["Result"], nz.outputs["Fac"], -200, -300)
    nt.links.new(hh, bump.inputs["Height"])
    B(nt, (bump, "Normal"), (p, "Normal"))
    _cikis(nt, p, 500)
    return m


def mat_cam(ad="cam", renk_="#E8F0F0", puruz=0.0, ince=True):
    """Mimari cam. ince=True: Thin Wall (kırılmasız), gölge düşürmesin diye nesnede
    visible_shadow=False önerilir."""
    m, nt = _yeni_malzeme(ad)
    p = D(nt, "ShaderNodeBsdfPrincipled", 0, 0, Base_Color=renk(renk_), Roughness=puruz,
          Transmission_Weight=1.0, IOR=1.5)
    if "Thin Wall" in p.inputs:
        p.inputs["Thin Wall"].default_value = ince
    _cikis(nt, p)
    return m


def mat_emisyon(ad, renk_="#FFFFFF", guc=10.0, kamera_gorur=True):
    m, nt = _yeni_malzeme(ad)
    e = D(nt, "ShaderNodeEmission", 0, 0, Color=renk(renk_), Strength=guc)
    _cikis(nt, e)
    return m


def mat_led(ad, goruntu, px_x, px_y, guc=4.0, maske=1.0, dolu_oran=0.62, kose=0.25,
            siyah="#040406", maske_puruz=0.38, kaplama=0.35, kaplama_puruz=0.12,
            sondurulmus=0.0, kirmizi_kaydir=0.0, ek=None, modul_sapma=0.0, ek_gen=0.18,
            piksel_sapma=0.0):
    """Gerçekçi LED ekran yüzeyi (UV 0–1 ekranın tamamı).

    - Görüntü, her LED pikselinin merkezinden örneklenir (UV kuantalama) -> piksel tek renk.
    - SMD maskesi: her hücrede yuvarlatılmış kare yayıcı (dolu_oran = yayıcı/adım), arası
      derin siyah, hafif pürüzlü maske plastiği (kapalıyken kadife siyah).
    - maske: 1 = tam ızgara (yakın çekim), 0 = düz emisyon (uzak çekimde moiré önler).
      Ara değerler ızgarayı ortalama parlaklığa doğru yumuşatır; ortalama ışık korunur.
    - kaplama: GOB/koruyucu katın ince parlak yansıması (ortam yansır, ekran 'cam' gibi değil).
    - sondurulmus: 0..1 içerik karartma (açılış anı / sönük modüller için).
    - ek=(nx, ny): modül birleşim çizgileri (piksel ızgarasına hizalı, ek_gen piksel genişliğinde,
      hafif koyu; moiré yapmaz). modul_sapma: modül başına ±parlaklık/ton farkı (kalibrasyon
      toleransı; ekranı "düz LCD" görünümünden çıkarır, 0.02–0.04 yeterli).
    - piksel_sapma: LED başına ±parlaklık (bin toleransı). Izgara çözülemeyen mesafede bile yüzeye
      düzenli olmayan mikro doku verir, moiré yapmaz (0.03–0.06).
    """
    m, nt = _yeni_malzeme(ad)
    tc = D(nt, "ShaderNodeTexCoord", -1600, 0)
    sep = D(nt, "ShaderNodeSeparateXYZ", -1400, 0)
    B(nt, (tc, "UV"), (sep, "Vector"))
    ux = _math(nt, "MULTIPLY", sep.outputs["X"], float(px_x), -1250, 100)
    uy = _math(nt, "MULTIPLY", sep.outputs["Y"], float(px_y), -1250, -100)
    # piksel merkezleri
    fx = _math(nt, "FLOOR", ux, None, -1100, 200)
    fy = _math(nt, "FLOOR", uy, None, -1100, -200)
    cx = _math(nt, "DIVIDE", _math(nt, "ADD", fx, 0.5, -1000, 200), float(px_x), -900, 200)
    cy = _math(nt, "DIVIDE", _math(nt, "ADD", fy, 0.5, -1000, -200), float(px_y), -900, -200)
    cmb = D(nt, "ShaderNodeCombineXYZ", -750, 0)
    nt.links.new(cx, cmb.inputs["X"])
    nt.links.new(cy, cmb.inputs["Y"])
    img = D(nt, "ShaderNodeTexImage", -600, 0)
    img.image = bpy.data.images.load(goruntu, check_existing=True)
    img.image.colorspace_settings.name = "sRGB"
    img.interpolation = "Closest"
    img.extension = "EXTEND"
    B(nt, (cmb, "Vector"), (img, "Vector"))
    # SMD maskesi: hücre içi konum
    gx = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", ux, None, -1100, 400), 0.5,
                                -1000, 400), None, -900, 400)
    gy = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", _math(nt, "FRACT", uy, None, -1100, 600), 0.5,
                                -1000, 600), None, -900, 600)
    # yuvarlatılmış kare: |p| - (h - r) -> pozitif kısmın uzunluğu - r
    h = dolu_oran / 2.0
    r = h * kose
    qx = _math(nt, "MAXIMUM", _math(nt, "SUBTRACT", gx, h - r, -800, 400), 0.0, -700, 400)
    qy = _math(nt, "MAXIMUM", _math(nt, "SUBTRACT", gy, h - r, -800, 600), 0.0, -700, 600)
    ln = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", qx, qx, -600, 400),
                                 _math(nt, "MULTIPLY", qy, qy, -600, 600), -500, 500),
               None, -400, 500)
    sd = _math(nt, "SUBTRACT", ln, r, -300, 500)
    # yumuşak kenar (difüzör dağılımı)
    # yayıcı: kenarda yumuşak düşüş, merkezde hafif sıcak nokta (difüzörlü SMD)
    msk = D(nt, "ShaderNodeMapRange", -150, 500, From_Min=0.05, From_Max=-0.09, To_Min=0.0,
            To_Max=1.0, clamp=True)
    nt.links.new(sd, msk.inputs["Value"])
    # LOD: maske -> ortalama doluluk (ışık enerjisi korunur: 1/alan ile ölçekle)
    alan = max(dolu_oran * dolu_oran * (1 - (4 - math.pi) * kose * kose / 4.0), 0.05)
    mlod = D(nt, "ShaderNodeMix", 0, 500, data_type="FLOAT")
    mlod.inputs["Factor"].default_value = maske
    mlod.inputs["A"].default_value = alan
    B(nt, (msk, "Result"), (mlod, "B"))
    olc = _math(nt, "MULTIPLY", mlod.outputs["Result"], 1.0 / alan, 150, 500)
    if piksel_sapma:
        pc = D(nt, "ShaderNodeCombineXYZ", -300, 1100)
        nt.links.new(fx, pc.inputs[0])
        nt.links.new(fy, pc.inputs[1])
        pw = D(nt, "ShaderNodeTexWhiteNoise", -150, 1100, noise_dimensions="3D")
        nt.links.new(pc.outputs[0], pw.inputs["Vector"])
        olc = _math(nt, "MULTIPLY", olc, _math(nt, "ADD", 1.0 - piksel_sapma, _math(
            nt, "MULTIPLY", pw.outputs["Value"], 2 * piksel_sapma)), 150, 1100)
    if ek:
        mx = _math(nt, "FLOOR", _math(nt, "MULTIPLY", sep.outputs["X"], float(ek[0])))
        my = _math(nt, "FLOOR", _math(nt, "MULTIPLY", sep.outputs["Y"], float(ek[1])))
        mc = D(nt, "ShaderNodeCombineXYZ", -300, 900)
        nt.links.new(mx, mc.inputs[0])
        nt.links.new(my, mc.inputs[1])
        wn = D(nt, "ShaderNodeTexWhiteNoise", -150, 900, noise_dimensions="3D")
        nt.links.new(mc.outputs[0], wn.inputs["Vector"])
        mf = _math(nt, "ADD", 1.0 - modul_sapma, _math(nt, "MULTIPLY", wn.outputs["Value"],
                                                      2 * modul_sapma), 0, 900)
        # piksel cinsinden modül kenarına uzaklık
        ppx, ppy = px_x / float(ek[0]), px_y / float(ek[1])
        ex = _math(nt, "MULTIPLY", _math(nt, "FRACT", _math(nt, "MULTIPLY", sep.outputs["X"],
                                                            float(ek[0]))), ppx)
        ey = _math(nt, "MULTIPLY", _math(nt, "FRACT", _math(nt, "MULTIPLY", sep.outputs["Y"],
                                                            float(ek[1]))), ppy)
        kx = _math(nt, "MINIMUM", ex, _math(nt, "SUBTRACT", ppx, ex))
        ky = _math(nt, "MINIMUM", ey, _math(nt, "SUBTRACT", ppy, ey))
        dz = _mr(nt, _math(nt, "MINIMUM", kx, ky), 0.0, ek_gen, 0.62, 1.0, 0, 750)
        olc = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", olc, mf), dz, 150, 750)
    emr = D(nt, "ShaderNodeMix", 300, 200, data_type="RGBA", blend_type="MULTIPLY")
    emr.inputs["Factor"].default_value = 1.0
    B(nt, (img, "Color"), (emr, "A"))
    nt.links.new(olc, emr.inputs["B"])
    p = D(nt, "ShaderNodeBsdfPrincipled", 600, 0, Base_Color=renk(siyah), Roughness=maske_puruz,
          Coat_Weight=kaplama, Coat_Roughness=kaplama_puruz, Coat_IOR=1.45)
    p.inputs["Specular IOR Level"].default_value = 0.35
    B(nt, (emr, "Result"), (p, "Emission Color"))
    p.inputs["Emission Strength"].default_value = guc * (1.0 - sondurulmus)
    # maske tümseği: yayıcı hafif çukurda (yakında ışık kenarda kırılır)
    bump = D(nt, "ShaderNodeBump", 400, -300, Strength=0.25 * maske, Distance=0.0003)
    B(nt, (msk, "Result"), (bump, "Height"))
    B(nt, (bump, "Normal"), (p, "Normal"))
    _cikis(nt, p, 900)
    m["px"] = (px_x, px_y)
    return m


# ----------------------------------------------------------------------------------------------
# Geometri
# ----------------------------------------------------------------------------------------------

def _obj(ad, me, koleksiyon=None):
    ob = bpy.data.objects.new(ad, me)
    (koleksiyon or bpy.context.scene.collection).objects.link(ob)
    return ob


def _pah(ob, gen=0.002, seg=3, aci=40):
    if gen <= 0:
        return ob
    md = ob.modifiers.new("pah", "BEVEL")
    md.width = gen
    md.segments = seg
    md.limit_method = "ANGLE"
    md.angle_limit = math.radians(aci)
    md.harden_normals = True
    md.miter_outer = "MITER_ARC"
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def kutu(ad, boyut, konum=(0, 0, 0), don=(0, 0, 0), mat=None, pah=0.002, seg=3, taban=False,
         ebeveyn=None):
    """Kutu: boyut=(x,y,z) m. taban=True ise konum alt yüzün merkezidir."""
    me = bpy.data.meshes.new(ad)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True)
    bmesh.ops.scale(bm, vec=Vector(boyut), verts=bm.verts)
    if taban:
        bmesh.ops.translate(bm, vec=Vector((0, 0, boyut[2] / 2)), verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    ob = _obj(ad, me)
    ob.location = konum
    ob.rotation_euler = [math.radians(a) for a in don]
    if mat:
        me.materials.append(mat)
    _pah(ob, pah, seg)
    if ebeveyn:
        ob.parent = ebeveyn
    return ob


def silindir(ad, r, h, konum=(0, 0, 0), don=(0, 0, 0), mat=None, seg=48, pah=0.001,
             ebeveyn=None):
    me = bpy.data.meshes.new(ad)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h,
                          calc_uvs=True)
    bm.to_mesh(me)
    bm.free()
    ob = _obj(ad, me)
    ob.location = konum
    ob.rotation_euler = [math.radians(a) for a in don]
    if mat:
        me.materials.append(mat)
    _pah(ob, pah, 2, 30)
    for p in me.polygons:
        p.use_smooth = True
    if ebeveyn:
        ob.parent = ebeveyn
    return ob


def duzlem(ad, gen, yuk, konum=(0, 0, 0), don=(0, 0, 0), mat=None, ebeveyn=None):
    """UV'li dikdörtgen (yerel XY düzlemi, normal +Z)."""
    me = bpy.data.meshes.new(ad)
    w, h = gen / 2, yuk / 2
    me.from_pydata([(-w, -h, 0), (w, -h, 0), (w, h, 0), (-w, h, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    ob = _obj(ad, me)
    ob.location = konum
    ob.rotation_euler = [math.radians(a) for a in don]
    if mat:
        me.materials.append(mat)
    if ebeveyn:
        ob.parent = ebeveyn
    return ob


def bos(ad, konum=(0, 0, 0), don=(0, 0, 0)):
    ob = bpy.data.objects.new(ad, None)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = konum
    ob.rotation_euler = [math.radians(a) for a in don]
    return ob


def teker(ad, konum, ebeveyn, mat_lastik, mat_metal, r=0.035, gen=0.026, don_z=0.0):
    """Döner tekerlek: lastik teker + çatal + üst plaka (portatif totem tabanı)."""
    k = bos(ad, konum, (0, 0, don_z))
    k.parent = ebeveyn
    silindir(ad + "_teker", r, gen, (0.012, 0, r), (90, 0, 0), mat_lastik, 40, 0.004, k)
    silindir(ad + "_gobek", r * 0.45, gen + 0.004, (0.012, 0, r), (90, 0, 0), mat_metal, 24,
             0.001, k)
    kutu(ad + "_catal_a", (0.05, 0.004, 0.05), (0.004, gen / 2 + 0.004, r + 0.012), mat=mat_metal,
         pah=0.0015, ebeveyn=k)
    kutu(ad + "_catal_b", (0.05, 0.004, 0.05), (0.004, -gen / 2 - 0.004, r + 0.012),
         mat=mat_metal, pah=0.0015, ebeveyn=k)
    kutu(ad + "_plaka", (0.06, 0.05, 0.006), (0, 0, 2 * r + 0.012), mat=mat_metal, pah=0.0015,
         ebeveyn=k)
    silindir(ad + "_mil", 0.009, 0.014, (0, 0, 2 * r + 0.004), mat=mat_metal, seg=20,
             ebeveyn=k)
    return k


def ortalama_renk(goruntu):
    """Görüntünün ortalama doğrusal rengi (ekran takviye ışığının rengi için)."""
    import numpy as np
    im = bpy.data.images.load(goruntu, check_existing=True)
    px_ = np.empty(len(im.pixels), dtype=np.float32)
    im.pixels.foreach_get(px_)
    rgb = px_.reshape(-1, 4)[:, :3].mean(axis=0)
    m = float(rgb.max()) or 1.0
    return tuple(float(c) / m for c in rgb), float(rgb.mean())


def ekran_takviye(ad, ebeveyn, gen, yuk, merkez, renk_, guc, yayilma=150.0, hacim=True):
    """Ekranın önüne, ekranla aynı boyda, KAMERAYA GÖRÜNMEYEN alan ışığı (ön yüz yerel -Y).
    Fotoğrafçının ekran yönünde jelatinli softbox'ı gibi: ekranın çevreye düşen ışığını
    görüntüyü patlatmadan güçlendirir. Yansımalarda da görünmez (glossy=False)."""
    li = bpy.data.lights.new(ad, "AREA")
    li.shape = "RECTANGLE"
    li.size, li.size_y = gen, yuk
    li.energy = guc
    li.color = renk_
    li.spread = math.radians(yayilma)
    ob = _obj(ad, li)
    ob.parent = ebeveyn
    ob.location = (merkez[0], merkez[1] - 0.003, merkez[2])
    ob.rotation_euler = (math.radians(-90), 0, 0)  # alan ışığı -Z'ye yayar; Rx(-90): -Z -> -Y
    ob.visible_camera = False
    ob.visible_glossy = False
    # hacim=False: pusu bu takviye değil ekranın kendi emisyonu aydınlatır (ekran önünde sis perdesi oluşmaz)
    ob.visible_volume_scatter = hacim
    return ob


def led_totem(ad="totem", konum=(0, 0, 0), don_z=0.0, icerik=None, px=(256, 768),
              ekran=(0.64, 1.92), derinlik=0.045, ekran_alt=0.15, guc=4.0, maske=0.3,
              kasa_mat=None, taban_mat=None, kaplama=0.35, arka_mat=None, takviye=0.0,
              ek=None, modul_sapma=0.0, takviye_hacim=True, takviye_yayilma=150.0):
    """Portatif LED poster totem (müşteri referans fotoğraflarından oranlı; ölçüler modelleme
    tahminidir, ürün özelliği değildir).
    - Ekran oranı ≈ 1:3, ince siyah alüminyum kasa (çerçeve ~8 mm), arka kapak.
    - Taban: siyah toz boyalı alçak platform, 4 döner teker, ekranı taşıyan orta ayak.
    Ön yüz yerel -Y yönüne bakar (kamera -Y tarafında). Döndürmek için don_z (derece)."""
    kok = bos(ad, konum, (0, 0, don_z))
    kasa = kasa_mat or mat_toz_boya(ad + "_kasa", "#0C0D10", 0.38)
    tab = taban_mat or mat_toz_boya(ad + "_taban", "#0A0A0C", 0.5)
    lastik = mat_basit(ad + "_lastik", "#0D0D0E", 0.75)
    metal = mat_firca_metal(ad + "_metal", "#8E939A", 0.32, 0.5)
    W, H = ekran
    tw, td, th = 0.74, 0.46, 0.032  # taban platformu
    plat_z = 0.035 * 2 + 0.012 + 0.006  # teker yüksekliği
    kutu(ad + "_platform", (tw, td, th), (0, 0.04, plat_z), mat=tab, pah=0.004, taban=True,
         ebeveyn=kok)
    for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        teker(f"{ad}_teker{i}", (sx * (tw / 2 - 0.05), 0.04 + sy * (td / 2 - 0.05), 0), kok,
              lastik, metal, don_z=30 * i)
    # orta ayak + arka destek
    z0 = plat_z + th
    kutu(ad + "_ayak", (0.16, 0.06, ekran_alt + 0.08 - th), (0, 0.035, z0), mat=kasa, pah=0.003,
         taban=True, ebeveyn=kok)
    # ekran kasası
    ez = z0 + ekran_alt - th + 0.0
    zc = ez + H / 2
    kutu(ad + "_kasa", (W + 0.016, derinlik, H + 0.016), (0, derinlik / 2, zc), mat=kasa,
         pah=0.0035, seg=4, ebeveyn=kok)
    if arka_mat:
        kutu(ad + "_arka", (W - 0.04, 0.004, H - 0.06), (0, derinlik + 0.002, zc), mat=arka_mat,
             pah=0.001, ebeveyn=kok)
    # ekran yüzeyi (kasanın ön yüzünden 0.6 mm önde)
    if icerik:
        lm = mat_led(ad + "_led", icerik, px[0], px[1], guc=guc, maske=maske, kaplama=kaplama,
                     ek=ek, modul_sapma=modul_sapma)
        duzlem(ad + "_ekran", W, H, (0, -0.0006, zc), (90, 0, 0), lm, kok)
        if takviye > 0:
            ekran_takviye(ad + "_takviye", kok, W, H, (0, 0, zc), ortalama_renk(icerik)[0],
                          takviye, yayilma=takviye_yayilma, hacim=takviye_hacim)
    return kok


def led_modul(ad, gen=0.32, yuk=0.16, kalinlik=0.018, icerik=None, px=(128, 64), guc=4.0,
              maske=1.0, konum=(0, 0, 0), don=(0, 0, 0), kasa_mat=None, kaplama=0.25,
              arka_detay=True, takviye=0.0, dolu_oran=0.42, kose=0.3):
    """Tek LED modülü (numune): siyah maske yüzü + pahlı döküm kasa (arka_detay: ileride arka yüz detayı için ayrıldı).
    Ön yüz yerel -Y."""
    kok = bos(ad, konum, don)
    kasa = kasa_mat or mat_toz_boya(ad + "_kasa", "#101114", 0.45)
    kutu(ad + "_kasa", (gen, kalinlik, yuk), (0, kalinlik / 2, 0), mat=kasa, pah=0.0012,
         seg=3, ebeveyn=kok)
    if icerik:
        lm = mat_led(ad + "_led", icerik, px[0], px[1], guc=guc, maske=maske, kaplama=kaplama,
                     dolu_oran=dolu_oran, kose=kose)
        duzlem(ad + "_yuz", gen - 0.0016, yuk - 0.0016, (0, -0.0004, 0), (90, 0, 0), lm, kok)
        if takviye > 0:
            ekran_takviye(ad + "_takviye", kok, gen, yuk, (0, 0, 0), ortalama_renk(icerik)[0],
                          takviye)
    return kok


def led_duvar(ad, sutun, satir, mod_gen=0.5, mod_yuk=0.5, icerik=None, px_mod=(128, 128),
              guc=4.0, maske=0.5, konum=(0, 0, 0), don=(0, 0, 0), aralik=0.0006,
              sonuk=None, kasa_mat=None):
    """Modüler LED duvar: her kabin ayrı nesne, içerik tüm duvara UV ile dağıtılır.
    sonuk: {(i,j): oran} — tek tek kabinleri karartmak için (0..1)."""
    kok = bos(ad, konum, don)
    kasa = kasa_mat or mat_toz_boya(ad + "_kasa", "#0E0F12", 0.45)
    W, H = sutun * mod_gen, satir * mod_yuk
    lm = mat_led(ad + "_led", icerik, px_mod[0] * sutun, px_mod[1] * satir, guc=guc,
                 maske=maske) if icerik else None
    for i in range(sutun):
        for j in range(satir):
            x = -W / 2 + (i + 0.5) * mod_gen
            z = (j + 0.5) * mod_yuk
            kutu(f"{ad}_k{i}_{j}", (mod_gen - aralik, 0.08, mod_yuk - aralik), (x, 0.04, z),
                 mat=kasa, pah=0.001, ebeveyn=kok)
            if lm:
                y = duzlem(f"{ad}_y{i}_{j}", mod_gen - aralik, mod_yuk - aralik,
                           (x, -0.0005, z), (90, 0, 0), lm, kok)
                uv = y.data.uv_layers[0]
                u0, u1 = i / sutun, (i + 1) / sutun
                v0, v1 = j / satir, (j + 1) / satir
                for k, c in enumerate([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                    uv.data[k].uv = c
    return kok


# ----------------------------------------------------------------------------------------------
# Işık, dünya, sis, kamera
# ----------------------------------------------------------------------------------------------

def _bak(ob, hedef):
    d = Vector(hedef) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def alan_isigi(ad, konum, hedef, guc=200.0, boyut=(1.0, 1.0), renk_=None, k=None,
               sekil="RECTANGLE", yayilma=180.0, kamera_gorur=False, golge_yumusak=True):
    """Alan ışığı (softbox). guc: Watt. renk_: HEX/üçlü; k: Kelvin (renk_ yerine)."""
    li = bpy.data.lights.new(ad, "AREA")
    li.shape = sekil
    li.size, li.size_y = boyut
    li.energy = guc
    li.color = kelvin(k) if k else renk(renk_ or "#FFFFFF")[:3]
    li.spread = math.radians(yayilma)
    ob = _obj(ad, li)
    ob.location = konum
    _bak(ob, hedef)
    ob.visible_camera = kamera_gorur
    return ob


def nokta_isik(ad, konum, guc=50.0, r=0.05, renk_=None, k=None):
    li = bpy.data.lights.new(ad, "POINT")
    li.energy = guc
    li.shadow_soft_size = r
    li.color = kelvin(k) if k else renk(renk_ or "#FFFFFF")[:3]
    ob = _obj(ad, li)
    ob.location = konum
    return ob


def spot(ad, konum, hedef, guc=500.0, aci=30.0, yumusak=0.3, r=0.05, renk_=None, k=None):
    li = bpy.data.lights.new(ad, "SPOT")
    li.energy = guc
    li.spot_size = math.radians(aci)
    li.spot_blend = yumusak
    li.shadow_soft_size = r
    li.color = kelvin(k) if k else renk(renk_ or "#FFFFFF")[:3]
    ob = _obj(ad, li)
    ob.location = konum
    _bak(ob, hedef)
    return ob


def gunes(ad, yon_hedef_vektor, guc=3.0, aci=0.5, renk_=None, k=5200):
    """Güneş: yon_hedef_vektor = ışığın gittiği yön (ör. (0,-1,-0.3))."""
    li = bpy.data.lights.new(ad, "SUN")
    li.energy = guc
    li.angle = math.radians(aci)
    li.color = kelvin(k) if k else renk(renk_)[:3]
    ob = _obj(ad, li)
    ob.rotation_euler = Vector(yon_hedef_vektor).to_track_quat("-Z", "Y").to_euler()
    return ob


def dunya(renk_="#000000", guc=0.0, hacim=None):
    """Dünya rengi (çoğu stüdyo karesinde siyah: ışık yalnız tasarlanmış kaynaklardan)."""
    w = bpy.data.worlds.new("dunya")
    bpy.context.scene.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    bg = D(nt, "ShaderNodeBackground", 0, 0, Color=renk(renk_), Strength=guc)
    o = nt.nodes.new("ShaderNodeOutputWorld")
    o.location = (300, 0)
    nt.links.new(bg.outputs[0], o.inputs["Surface"])
    return w


def sis(ad="sis", boyut=(10, 10, 4), konum=(0, 0, 2), yogunluk=0.02, anizotropi=0.35,
        renk_="#FFFFFF", gurultu=0.0, gurultu_olcek=0.8):
    """Hacimsel sis kutusu (yalnız sahnenin bulunduğu hacim; dünya hacmi yerine — daha hızlı).
    gurultu > 0: yoğunluk bulutlu (sahne sisi/pus)."""
    m, nt = _yeni_malzeme(ad + "_m")
    pv = D(nt, "ShaderNodeVolumePrincipled", 200, 0, Density=yogunluk, Anisotropy=anizotropi,
           Color=renk(renk_))
    if gurultu > 0:
        v = _koord(nt, olcek=(gurultu_olcek,) * 3, x=-900)
        nz = D(nt, "ShaderNodeTexNoise", -500, 0, Scale=1.0, Detail=3.0)
        nt.links.new(v, nz.inputs["Vector"])
        mr = D(nt, "ShaderNodeMapRange", -250, 0, To_Min=yogunluk * (1 - gurultu),
               To_Max=yogunluk * (1 + gurultu))
        B(nt, (nz, "Fac"), (mr, "Value"))
        B(nt, (mr, "Result"), (pv, "Density"))
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    o.location = (500, 0)
    nt.links.new(pv.outputs[0], o.inputs["Volume"])
    ob = kutu(ad, boyut, konum, mat=m, pah=0)
    ob.visible_shadow = False
    return ob


def kamera(konum, hedef, mm=50.0, fstop=None, odak=None, sensor=36.0, kaydirma=(0.0, 0.0),
           ad="kamera", yuvarlanma=0.0, bicak=7):
    """Fiziksel kamera. odak: nesne ya da (x,y,z) nokta ya da mesafe (m). fstop None -> DOF kapalı.
    kaydirma: lens shift (dikey çizgileri düz tutmak için mimari kadrajda shift_y kullan)."""
    cd = bpy.data.cameras.new(ad)
    cd.lens = mm
    cd.sensor_width = sensor
    cd.sensor_fit = "AUTO"
    cd.shift_x, cd.shift_y = kaydirma
    cd.clip_start, cd.clip_end = 0.02, 200
    ob = _obj(ad, cd)
    ob.location = konum
    _bak(ob, hedef)
    if yuvarlanma:
        ob.rotation_euler.rotate_axis("Z", math.radians(yuvarlanma))
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.aperture_blades = bicak
        cd.dof.aperture_rotation = math.radians(12)
        if isinstance(odak, bpy.types.Object):
            cd.dof.focus_object = odak
        elif isinstance(odak, (tuple, list, Vector)):
            cd.dof.focus_distance = (Vector(odak) - Vector(konum)).length
        elif odak:
            cd.dof.focus_distance = float(odak)
    bpy.context.scene.camera = ob
    return ob


def kamera_duz(konum, bakis_yon_z_derece, egim_derece, mm=50.0, kaydirma_y=0.0, **kw):
    """Mimari kamera: yatay bakış (dikey çizgiler düz), egim_derece ile hafif aşağı/yukarı;
    çerçeveyi lens shift ile kaydır."""
    yaw = math.radians(bakis_yon_z_derece)
    hedef = (konum[0] + math.sin(yaw) * 10, konum[1] + math.cos(yaw) * 10,
             konum[2] + math.tan(math.radians(egim_derece)) * 10)
    return kamera(konum, hedef, mm, kaydirma=(0.0, kaydirma_y), **kw)


# ----------------------------------------------------------------------------------------------
# Render
# ----------------------------------------------------------------------------------------------

def render(yol, blend=None, ornek=None, x=None, y=None, bolge=None):
    """Kareyi PNG (16 bit) olarak yazar, geçen süreyi (sn) döndürür. blend: .blend kayıt yolu.
    bolge=(x0, x1, y0, y1) 0–1 (y aşağıdan): yalnız o kırpımı render eder (2x KK kırpımları için)."""
    sc = bpy.context.scene
    if bolge:
        sc.render.use_border = True
        sc.render.use_crop_to_border = True
        (sc.render.border_min_x, sc.render.border_max_x,
         sc.render.border_min_y, sc.render.border_max_y) = bolge
    if ornek:
        sc.cycles.samples = ornek
    if x and y:
        sc.render.resolution_x, sc.render.resolution_y = x, y
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    sc.render.filepath = yol
    t = time.time()
    bpy.ops.render.render(write_still=True)
    sure = time.time() - t
    if blend:
        bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    print(f"[pxlib] {yol}  {sc.render.resolution_x}x{sc.render.resolution_y} "
          f"{sc.cycles.samples} örnek  {sure:.1f} sn")
    return sure


def arg(varsayilan: dict):
    """Betik argümanları: python sahne.py -- x=540 y=675 ornek=64 cikti=/yol.png"""
    import sys
    a = dict(varsayilan)
    if "--" in sys.argv:
        for t in sys.argv[sys.argv.index("--") + 1:]:
            k, _, v = t.partition("=")
            d = a.get(k)
            a[k] = type(d)(v) if d is not None and not isinstance(d, bool) else (
                v.lower() in ("1", "true", "evet") if isinstance(d, bool) else v)
    return a


# ==============================================================================================
# v2 — zengin prosedürel malzemeler, SMD LED, ürün kalitesinde modül/totem, panel duvar
# (2026-12-08, inceleme-7). Eski fonksiyonlar değişmedi; bunlar ek API'dir.
# Not: taranmış CC0 doku sitelerine (polyhaven, ambientcg) bu ortamın ağ politikası izin vermedi
# (proxy 403). Bu yüzden malzemeler çok ölçekli prosedürel kuruldu: alan bükme (domain warp),
# sırt (ridge) damarları, gözenek alanları, pürüz haritası, gerçek tümsek derinliği.
# assets/ klasörüne CC0 doku konursa mat_pbr_doku() ile kullanılabilir.
# ==============================================================================================

def _sok(nt, v):
    """Soket ya da sabit değeri soket gibi kullanmak için (sabitse Value düğümü)."""
    if isinstance(v, (int, float)):
        n = nt.nodes.new("ShaderNodeValue")
        n.outputs[0].default_value = float(v)
        return n.outputs[0]
    return v


def _vk(nt, olcek=(1, 1, 1), rastgele=0.0, x=-1600, y=0, kayma=(0, 0, 0)):
    """Nesne koordinatı (m) * ölçek; rastgele>0 ise her nesneye ayrı desen kayması (Object Info)."""
    tc = D(nt, "ShaderNodeTexCoord", x, y)
    mp = D(nt, "ShaderNodeMapping", x + 180, y)
    mp.inputs["Scale"].default_value = olcek
    mp.inputs["Location"].default_value = kayma
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    v = mp.outputs[0]
    if rastgele:
        oi = D(nt, "ShaderNodeObjectInfo", x, y - 250)
        cm = D(nt, "ShaderNodeCombineXYZ", x + 180, y - 250)
        for i, k in enumerate((1.0, 1.37, 0.73)):
            nt.links.new(_math(nt, "MULTIPLY", oi.outputs["Random"], rastgele * k, x + 90,
                               y - 250 - i * 40), cm.inputs[i])
        ad = D(nt, "ShaderNodeVectorMath", x + 360, y, operation="ADD")
        nt.links.new(v, ad.inputs[0])
        nt.links.new(cm.outputs[0], ad.inputs[1])
        v = ad.outputs[0]
    return v


def _gur(nt, v, s, d=4.0, r=0.5, dist=0.0, x=0, y=0):
    n = D(nt, "ShaderNodeTexNoise", x, y, Scale=s, Detail=d, Roughness=r, Distortion=dist)
    nt.links.new(v, n.inputs["Vector"])
    return n


def _buk(nt, v, s, miktar, d=3.0, x=0, y=0):
    """Alan bükme: v + (gürültü-0.5)*miktar."""
    n = _gur(nt, v, s, d, 0.5, 0, x, y)
    sb = D(nt, "ShaderNodeVectorMath", x + 180, y, operation="SUBTRACT")
    sb.inputs[1].default_value = (0.5, 0.5, 0.5)
    B(nt, (n, "Color"), (sb, 0))
    sc = D(nt, "ShaderNodeVectorMath", x + 360, y, operation="SCALE")
    sc.inputs["Scale"].default_value = miktar
    nt.links.new(sb.outputs[0], sc.inputs[0])
    ad = D(nt, "ShaderNodeVectorMath", x + 540, y, operation="ADD")
    nt.links.new(v, ad.inputs[0])
    nt.links.new(sc.outputs[0], ad.inputs[1])
    return ad.outputs[0]


def _mr(nt, val, a0, a1, b0, b1, x=0, y=0, clamp=True):
    m = D(nt, "ShaderNodeMapRange", x, y, From_Min=a0, From_Max=a1, To_Min=b0, To_Max=b1)
    m.clamp = clamp
    nt.links.new(_sok(nt, val), m.inputs["Value"])
    return m.outputs["Result"]


def _sirt(nt, fac, gen, x=0, y=0):
    """Sırt maskesi: |fac-0.5| < gen bölgesinde 1 (damar çizgisi)."""
    a = _math(nt, "ABSOLUTE", _math(nt, "SUBTRACT", fac, 0.5, x, y), None, x + 120, y)
    return _mr(nt, a, 0.0, gen, 1.0, 0.0, x + 240, y)


def _karis(nt, fac, a, b, x=0, y=0, tur="MIX"):
    m = D(nt, "ShaderNodeMix", x, y, data_type="RGBA", blend_type=tur)
    nt.links.new(_sok(nt, fac), m.inputs[0])
    for i, c in ((6, a), (7, b)):
        if isinstance(c, (str, tuple, list)):
            m.inputs[i].default_value = renk(c)
        else:
            nt.links.new(c, m.inputs[i])
    return m.outputs[2]


def _tumsek(nt, h, guc, mesafe, normal=None, x=0, y=0, ters=False):
    b = D(nt, "ShaderNodeBump", x, y, Strength=guc, Distance=mesafe)
    b.invert = ters
    nt.links.new(_sok(nt, h), b.inputs["Height"])
    if normal is not None:
        nt.links.new(normal, b.inputs["Normal"])
    return b.outputs["Normal"]


def _bsdf(nt, renk_s, puruz_s, normal, x=1400, **girdi):
    p = D(nt, "ShaderNodeBsdfPrincipled", x, 0)
    for k, v in girdi.items():
        p.inputs[k.replace("_", " ")].default_value = v
    nt.links.new(renk_s, p.inputs["Base Color"])
    nt.links.new(_sok(nt, puruz_s), p.inputs["Roughness"])
    if normal is not None:
        nt.links.new(normal, p.inputs["Normal"])
    _cikis(nt, p, x + 300)
    return p






def _eks(yon, k):
    """yon ekseni boyunca k ile ölçek (k<1 -> o eksende uzamış desen)."""
    return {"X": (k, 1.0, 1.0), "Y": (1.0, k, 1.0), "Z": (1.0, 1.0, k)}[yon]


def _gozenek_katmani(nt, v, olcek, r_min, r_max, esik, duzensiz, alan=None, x=0, y=0):
    """Voronoi tabanlı gözenek: hücre başına rastgele yarıçap (esik altındaki hücrede yok),
    kenarı gürültüyle yırtılmış. Döner: (maske 0-1, derinlik 0-1)."""
    vo = D(nt, "ShaderNodeTexVoronoi", x, y, Scale=olcek, Randomness=1.0)
    nt.links.new(v, vo.inputs["Vector"])
    sc = D(nt, "ShaderNodeSeparateColor", x + 180, y - 120)
    B(nt, (vo, "Color"), (sc, "Color"))
    rr = _mr(nt, sc.outputs[0], esik, 1.0, r_min, r_max, x + 330, y - 120)
    alt = _math(nt, "LESS_THAN", sc.outputs[0], esik, x + 330, y - 220)
    rr = _math(nt, "MULTIPLY", rr, _math(nt, "SUBTRACT", 1.0, alt), x + 480, y - 150)
    if alan is not None:
        rr = _math(nt, "MULTIPLY", rr, alan, x + 600, y - 150)
    yr = _gur(nt, v, olcek * 7.0, 4, 0.65, 0, x, y - 350)
    d = _math(nt, "ADD", vo.outputs["Distance"],
              _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", yr.outputs["Fac"], 0.5), duzensiz),
              x + 330, y)
    fark = _math(nt, "SUBTRACT", rr, d, x + 700, y)          # >0 gözenek içi
    mask = _mr(nt, fark, -0.006, 0.006, 0.0, 1.0, x + 850, y)
    der = _math(nt, "DIVIDE", fark, _math(nt, "MAXIMUM", rr, 0.001), x + 850, y - 150)
    der = _math(nt, "MULTIPLY", _mr(nt, der, 0.0, 1.0, 0.0, 1.0), mask, x + 1000, y - 150)
    return mask, der


def mat_traverten(ad="traverten", renk1="#C4B49A", renk2="#DED5C4", koyu="#9A8669",
                  olcek=1.0, puruz=0.5, gozenek=1.0, yon="X", tohum=0.0, rastgele=0.0,
                  dolgulu=False, uzama=0.17, bant_uzama=0.1, bant=1.0):
    """Honlanmış traverten (damar kesim): yon ekseni boyunca tortu bantları; bantlarda
    kümelenen 1–4 mm genişlikte, yon boyunca uzamış derin gözenek kanalları (koyu iç, yırtık
    kenar) + mikro gözenekler; açık kalsit lekeleri; honlu pürüz. dolgulu=True: gözenekler
    açık dolguyla kapalı (zemin karosu)."""
    m, nt = _yeni_malzeme(ad)
    kay = (tohum, tohum * 1.9, tohum * 0.4)
    vb = _vk(nt, tuple(k * olcek for k in _eks(yon, bant_uzama)), rastgele, -1700, 600, kay)
    vp = _vk(nt, tuple(k * olcek for k in _eks(yon, uzama)), rastgele, -1700, -200, kay)
    v = _vk(nt, (olcek,) * 3, rastgele, -1700, -900, kay)
    vb = _buk(nt, vb, 3.0, 0.15, x=-1400, y=600)
    b1 = _gur(nt, vb, 45.0, 6, 0.62, 0, -1100, 700)
    b2 = _gur(nt, vb, 140.0, 3, 0.5, 0, -1100, 500)
    c = _karis(nt, _mr(nt, b1.outputs["Fac"], 0.4, 0.6, 0.0, bant), renk2, renk1, -700, 700)
    c = _karis(nt, _mr(nt, b1.outputs["Fac"], 0.62, 0.72, 0.0, 0.6 * bant), c, koyu, -550, 700)
    c = _karis(nt, _mr(nt, b2.outputs["Fac"], 0.3, 0.7, 0.0, 0.25 * bant), c, koyu, -400, 650)
    alan = _mr(nt, _gur(nt, vb, 24.0, 4, 0.55, 0, -1100, 250).outputs["Fac"], 0.36, 0.6,
               0.1, 1.15, -900, 250)
    vpw = _buk(nt, vp, 30.0, 0.006, x=-1400, y=-200)
    m1, d1 = _gozenek_katmani(nt, vpw, 85.0, 0.1 * gozenek, 0.26 * gozenek, 0.4, 0.38,
                              alan, -1100, -100)
    m2, d2 = _gozenek_katmani(nt, vpw, 230.0, 0.14 * gozenek, 0.34 * gozenek, 0.35, 0.4,
                              alan, -1100, -600)
    msk = _math(nt, "MAXIMUM", m1, _math(nt, "MULTIPLY", m2, 0.85), 0, -300)
    der = _math(nt, "MAXIMUM", d1, _math(nt, "MULTIPLY", d2, 0.7), 0, -450)
    mik = _gur(nt, v, 700.0, 2, 0.5, 0, -300, -900)
    lek = _mr(nt, _gur(nt, v, 220.0, 3, 0.5, 0, -300, -1100).outputs["Fac"], 0.64, 0.72, 0.0,
              0.25, -100, -1100)
    c = _karis(nt, lek, c, "#F1EADC", 100, 600)
    mot = _gur(nt, v, 45.0, 5, 0.6, 0, -300, -1300)
    c = _karis(nt, _mr(nt, mot.outputs["Fac"], 0.3, 0.7, 0.0, 0.5), c, "#A89377", 120, 500)
    if dolgulu:
        c = _karis(nt, _math(nt, "MULTIPLY", msk, 0.55), c, "#E8DEC9", 250, 600)
        pr = _math(nt, "ADD", puruz, _math(nt, "MULTIPLY", msk, 0.04))
        h = _math(nt, "MULTIPLY", msk, -0.1)
    else:
        ic = _karis(nt, der, "#4A3D2E", "#1E1812", 200, 300)
        c = _karis(nt, msk, c, ic, 350, 600)
        pr = _math(nt, "ADD", puruz, _math(nt, "MULTIPLY", msk, 0.35))
        h = _math(nt, "ADD", _math(nt, "MULTIPLY", msk, -0.6), _math(nt, "MULTIPLY", der, -0.4))
    pr = _math(nt, "ADD", pr, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", b2.outputs["Fac"], 0.5),
                                    0.12), 500, 0)
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", mik.outputs["Fac"], 0.06), 500, -300)
    n = _tumsek(nt, h, 1.0, 0.0012, None, 700, -300)
    _bsdf(nt, c, pr, n, x=1000)
    return m


def mat_mese(ad="mese", acik="#C49B6A", koyu="#8A603E", olcek=1.0, puruz=0.45, yon="X",
             ceyrek=True, tohum=0.0, rastgele=0.0, kaplama=0.05, halka_sik=230.0,
             fleck=1.0):
    """Meşe. ceyrek=True: çeyrek biçilmiş — üst yüzde sık, düz, paralel yıllık halka çizgileri,
    lifin dikine uzanan parlak ışın lekeleri (fleck); kesit yüzlerde halka izleri.
    ceyrek=False: düz biçilmiş katedral deseni. yon: lif ekseni. Bal tonu, albedo kırmızıya
    ısıtılmış (camgöbeği ışıkta zeytin kaymasın); yağlı mat."""
    m, nt = _yeni_malzeme(ad)
    v = _vk(nt, (olcek,) * 3, rastgele, -1900, 0, (tohum, tohum * 0.37, tohum * 2.1))
    sep = D(nt, "ShaderNodeSeparateXYZ", -1700, 0)
    nt.links.new(v, sep.inputs[0])
    eks = {"X": ("X", "Y", "Z"), "Y": ("Y", "X", "Z"), "Z": ("Z", "X", "Y")}[yon]
    L, A, Bk = (sep.outputs[e] for e in eks)
    if ceyrek:
        ra, rb = _math(nt, "ADD", A, 0.30, -1550, 150), _math(nt, "ADD", Bk, 0.03, -1550, 50)
    else:
        ra, rb = A, _math(nt, "ADD", Bk, 0.12, -1550, 50)
    # kütüğün hafif konikliği/eğriliği: yarıçapa lif boyunca yavaş gürültü
    cm = D(nt, "ShaderNodeCombineXYZ", -1500, -150)
    nt.links.new(_math(nt, "MULTIPLY", L, 1.0), cm.inputs[0])
    nt.links.new(_math(nt, "MULTIPLY", A, 2.0), cm.inputs[1])
    nt.links.new(_math(nt, "MULTIPLY", Bk, 2.0), cm.inputs[2])
    dal = _gur(nt, cm.outputs[0], 2.5, 3, 0.5, 0, -1350, -150)
    dal2 = _gur(nt, cm.outputs[0], 14.0, 3, 0.5, 0, -1350, -300)
    r = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", ra, ra),
                                _math(nt, "MULTIPLY", rb, rb)), None, -1300, 100)
    r2 = _math(nt, "ADD", _math(nt, "MULTIPLY", r, halka_sik),
               _math(nt, "ADD", _math(nt, "MULTIPLY", dal.outputs["Fac"], 2.0 if ceyrek else 14.0),
                     _math(nt, "MULTIPLY", dal2.outputs["Fac"], 1.2 if ceyrek else 2.5)), -1150, 100)
    hf = _math(nt, "FRACT", r2, None, -1000, 100)
    # halka başına ton farkı
    hi = D(nt, "ShaderNodeTexWhiteNoise", -1000, 300, noise_dimensions="1D")
    nt.links.new(_math(nt, "FLOOR", r2), hi.inputs["W"])
    erken = _mr(nt, hf, 0.02, 0.2, 1.0, 0.0, -850, 150)
    gec = _mr(nt, hf, 0.35, 0.95, 0.0, 1.0, -850, 50)
    # gözenekler: lif boyunca uzun, ince koyu çizgiler (erken odunda yoğun)
    cl = D(nt, "ShaderNodeCombineXYZ", -1300, -450)
    nt.links.new(_math(nt, "MULTIPLY", L, 0.03), cl.inputs[0])
    nt.links.new(A, cl.inputs[1])
    nt.links.new(Bk, cl.inputs[2])
    gz = _gur(nt, cl.outputs[0], 1400.0, 2, 0.5, 0, -1100, -450)
    gzm = _mr(nt, gz.outputs["Fac"], 0.56, 0.64, 0.0, 1.0, -900, -450)
    gzm = _math(nt, "MULTIPLY", gzm, _math(nt, "ADD", _math(nt, "MULTIPLY", erken, 0.85), 0.15),
                -750, -450)
    # ışın lekeleri (fleck)
    cr_ = D(nt, "ShaderNodeCombineXYZ", -1300, -800)
    nt.links.new(L, cr_.inputs[0])
    nt.links.new(_math(nt, "MULTIPLY", A, 0.3), cr_.inputs[1])
    nt.links.new(_math(nt, "MULTIPLY", Bk, 0.16), cr_.inputs[2])
    irw = _buk(nt, cr_.outputs[0], 60.0, 0.003, x=-1150, y=-800)
    ir = _gur(nt, irw, 45.0, 5, 0.6, 0, -800, -800)
    ir2 = _gur(nt, v, 9.0, 2, 0.5, 0, -800, -1000)
    fl_k = _mr(nt, ir2.outputs["Fac"], 0.35, 0.65, 0.3, 1.0, -650, -1000)
    isin = _mr(nt, ir.outputs["Fac"], 0.6, 0.7, 0.0, fleck if ceyrek else 0.15, -650, -800)
    isin = _math(nt, "MULTIPLY", isin, fl_k, -500, -850)
    ton = _gur(nt, v, 4.0, 3, 0.5, 0, -1100, 600)
    c = _karis(nt, _mr(nt, ton.outputs["Fac"], 0.3, 0.7, 0.1, 0.45), acik, koyu, -600, 600)
    c = _karis(nt, _math(nt, "MULTIPLY", hi.outputs["Value"], 0.35), c, koyu, -450, 600)
    c = _karis(nt, _math(nt, "MULTIPLY", gec, 0.3), c, koyu, -300, 600)
    c = _karis(nt, _math(nt, "MULTIPLY", erken, 0.4), c, koyu, -150, 600)
    lf = _gur(nt, cl.outputs[0], 4000.0, 2, 0.5, 0, -1100, -600)
    c = _karis(nt, _mr(nt, lf.outputs["Fac"], 0.3, 0.7, 0.0, 0.18), c, koyu, -75, 600)
    c = _karis(nt, _math(nt, "MULTIPLY", gzm, 0.5), c, "#3A2010", 0, 600)
    c = _karis(nt, _math(nt, "MULTIPLY", isin, 0.35), c, "#E0B07A", 150, 600)
    pr = _math(nt, "SUBTRACT", _math(nt, "ADD", puruz, _math(nt, "MULTIPLY", gzm, 0.2)),
               _math(nt, "MULTIPLY", isin, 0.25), 300, -200)
    h = _math(nt, "SUBTRACT", _math(nt, "MULTIPLY", isin, 0.15), gzm, 300, -400)
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", erken, -0.25), 400, -400)
    n = _tumsek(nt, h, 0.8, 0.0004, None, 600, -400)
    _bsdf(nt, c, pr, n, x=900, Coat_Weight=kaplama, Coat_Roughness=0.35)
    return m


def _dalga(nt, v, olcek, bozulma, detay=4.0, detay_olcek=1.5, yon="DIAGONAL", x=0, y=0):
    w = D(nt, "ShaderNodeTexWave", x, y, Scale=olcek, Distortion=bozulma, Detail=detay)
    w.wave_type = "BANDS"
    w.bands_direction = yon
    w.wave_profile = "SIN"
    w.inputs["Detail Scale"].default_value = detay_olcek
    w.inputs["Detail Roughness"].default_value = 0.6
    nt.links.new(v, w.inputs["Vector"])
    return w


def mat_mermer(ad="mermer", taban="#F1EEE9", bulut="#D8D3CB", damar="#76726D", hale_renk="#B9B0A4",
               altin="#C4A77C", olcek=1.0, puruz=0.1, sss=0.12, kaplama=0.3, tohum=0.0,
               rastgele=0.0, yogun=1.0):
    """Calacatta tipi cilalı mermer. Klasik 'türbülanslı sinüs' damar modeli (Wave BANDS +
    bozulma): çapraz akan, kalınlığı değişen ana damarlar + gri hale ve ince altın iz; farklı
    yönde ikincil damar ailesi (ana damara yakın yoğunlaşır = dallanma); sırt-gürültü kıl
    damarlar; yumuşak gri bulut; cila (coat) ve ince alt yüzey saçılması.
    olcek: 1 -> 20 cm numunede 1–2 ana damar."""
    m, nt = _yeni_malzeme(ad)
    v = _vk(nt, (olcek,) * 3, rastgele, -1900, 0, (tohum, tohum * 0.7, tohum * 1.3))
    ana = _dalga(nt, v, 3.2, 9.0, 3.0, 1.2, "DIAGONAL", -1200, 500)
    # SIN profil: fac=0.5+0.5sin -> damar fac~0 vadisinde; kalınlık gürültüyle değişir
    kal = _gur(nt, v, 9.0, 2, 0.5, 0, -1200, 700)
    gen = _mr(nt, kal.outputs["Fac"], 0.25, 0.75, 0.003, 0.028, -1000, 700)
    a = ana.outputs["Fac"]
    m_ana = _mr(nt, _math(nt, "DIVIDE", a, gen), 0.5, 1.0, 1.0, 0.0, -850, 500)
    m_hale = _mr(nt, a, 0.0, 0.16, 1.0, 0.0, -850, 400)
    m_alt = _mr(nt, _math(nt, "SUBTRACT", a, _math(nt, "MULTIPLY", gen, 1.4)), 0.0, 0.01,
                1.0, 0.0, -850, 300)
    m_alt = _math(nt, "SUBTRACT", m_alt, m_ana, -700, 300, clamp=True)
    # ikincil aile: farklı yön (döndürülmüş koordinat), ana damara yakın yerde güçlü
    rot = D(nt, "ShaderNodeVectorRotate", -1500, 100, rotation_type="Z_AXIS")
    rot.inputs["Angle"].default_value = 1.1
    nt.links.new(v, rot.inputs["Vector"])
    iki = _dalga(nt, rot.outputs[0], 6.5, 12.0, 4.0, 1.8, "X", -1200, 100)
    m_iki = _mr(nt, iki.outputs["Fac"], 0.0, 0.012, 1.0, 0.0, -850, 100)
    yak = _mr(nt, a, 0.0, 0.35, 1.0, 0.15 * yogun, -850, 0)
    m_iki = _math(nt, "MULTIPLY", m_iki, yak, -700, 100)
    kil = _gur(nt, _buk(nt, v, 4.0, 0.15, x=-1500, y=-250), 18.0, 4, 0.55, 0, -1200, -250)
    m_kil = _sirt(nt, kil.outputs["Fac"], 0.006, -900, -250)
    bul = _gur(nt, _buk(nt, v, 2.0, 0.4, x=-1500, y=-550), 4.0, 5, 0.55, 0, -1200, -550)
    c = _karis(nt, _mr(nt, bul.outputs["Fac"], 0.45, 0.75, 0.0, 0.6), taban, bulut, -400, -400)
    c = _karis(nt, _math(nt, "MULTIPLY", m_hale, 0.45), c, hale_renk, -250, -300)
    c = _karis(nt, _math(nt, "MULTIPLY", m_kil, 0.25 * yogun), c, damar, -100, -200)
    c = _karis(nt, _math(nt, "MULTIPLY", m_iki, 0.6 * yogun), c, damar, 50, -100)
    c = _karis(nt, _math(nt, "MULTIPLY", m_alt, 0.4), c, altin, 200, 0)
    c = _karis(nt, _math(nt, "MULTIPLY", m_ana, 0.85), c, damar, 350, 100)
    pr = _math(nt, "ADD", puruz, _math(nt, "MULTIPLY", m_ana, 0.04), 400, -400)
    mik = _gur(nt, v, 150.0, 3, 0.5, 0, 200, -700)
    n = _tumsek(nt, mik.outputs["Fac"], 0.01, 0.0002, None, 500, -700)
    _bsdf(nt, c, pr, n, x=800, Subsurface_Weight=sss, Subsurface_Scale=0.003,
          Subsurface_Radius=(1.0, 0.85, 0.7), Coat_Weight=kaplama, Coat_Roughness=0.03)
    return m


def mat_bazalt(ad="bazalt", taban="#45474C", acik="#5A5C62", olcek=1.0, puruz=0.5,
               firca="X", tohum=0.0, rastgele=0.0, parilti=1.0):
    """Alevli/fırçalı bazalt: koyu-soğuk gri taban üstünde iki ölçekli benek (cm ve mm),
    0.8–1.5 mm kristal hücreleri (hücre başına ton ve pürüz farkı -> ince speküler pırıltı),
    seyrek açık mineral, alevli yüzeyin mikro çukurları (tümsek) ve fırça yönünde ince çizgi."""
    m, nt = _yeni_malzeme(ad)
    v = _vk(nt, (olcek,) * 3, rastgele, -1900, 0, (tohum, tohum * 2.3, tohum * 0.9))
    bk = _gur(nt, v, 14.0, 5, 0.55, 0, -1100, 500)
    bk2 = _gur(nt, v, 160.0, 4, 0.6, 0, -1100, 300)
    c = _karis(nt, _mr(nt, bk.outputs["Fac"], 0.35, 0.68, 0.0, 1.0), taban, acik, -800, 500)
    c = _karis(nt, _mr(nt, bk2.outputs["Fac"], 0.3, 0.7, 0.0, 0.55), c, "#2A2C30", -650, 500)
    kr = D(nt, "ShaderNodeTexVoronoi", -1100, 0, Scale=800.0, Randomness=1.0)
    nt.links.new(v, kr.inputs["Vector"])
    ks = D(nt, "ShaderNodeSeparateColor", -900, 0)
    B(nt, (kr, "Color"), (ks, "Color"))
    c = _karis(nt, _mr(nt, ks.outputs[1], 0.0, 1.0, 0.0, 0.45), c, "#1C1D20", -500, 450)
    par = _mr(nt, ks.outputs[0], 0.9, 1.0, 0.0, 1.0, -700, 0)
    par = _math(nt, "MULTIPLY", par, parilti)
    c = _karis(nt, _math(nt, "MULTIPLY", par, 0.55), c, "#7A7D84", -350, 400)
    vf = _vk(nt, tuple(k * olcek for k in _eks(firca, 0.02)), 0, -1900, -600)
    fc = _gur(nt, vf, 2500.0, 2, 0.5, 0, -1100, -600)
    al = _gur(nt, v, 350.0, 5, 0.65, 0, -1100, -850)
    pr = _math(nt, "ADD", puruz, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", fc.outputs["Fac"], 0.5), 0.2))
    pr = _math(nt, "SUBTRACT", pr, _math(nt, "MULTIPLY", par, 0.3), -300, -200)
    pr = _math(nt, "ADD", pr, _math(nt, "MULTIPLY", _math(nt, "SUBTRACT", ks.outputs[2], 0.5), 0.25), -200, -200)
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", fc.outputs["Fac"], 0.3), al.outputs["Fac"], -300, -500)
    h = _math(nt, "ADD", h, _math(nt, "MULTIPLY", ks.outputs[1], 0.3), -200, -500)
    n = _tumsek(nt, h, 0.7, 0.0005, None, 0, -500)
    _bsdf(nt, c, pr, n, x=300, Specular_IOR_Level=0.55)
    return m


def mat_siva(ad="siva", renk1="#121418", renk2="#1A1C21", olcek=1.0, puruz=0.85):
    """Koyu perdah sıva: düşük frekanslı mala izi, ince kum gren, pürüz haritası."""
    m, nt = _yeni_malzeme(ad)
    v = _vk(nt, (olcek,) * 3)
    w = _buk(nt, v, 1.5, 0.3, x=-1300, y=0)
    mal = _gur(nt, w, 2.5, 6, 0.55, 0, -900, 200)
    kum = _gur(nt, v, 400.0, 2, 0.5, 0, -900, -200)
    c = _karis(nt, _mr(nt, mal.outputs["Fac"], 0.3, 0.7, 0.0, 1.0), renk1, renk2, -500, 200)
    pr = _mr(nt, mal.outputs["Fac"], 0.3, 0.7, puruz - 0.12, puruz + 0.08, -500, -50)
    h = _math(nt, "ADD", mal.outputs["Fac"], _math(nt, "MULTIPLY", kum.outputs["Fac"], 0.15))
    n = _tumsek(nt, h, 0.12, 0.002, None, -200, -300)
    _bsdf(nt, c, pr, n)
    return m


def mat_ceviz(ad="ceviz", acik="#5A3B26", koyu="#2A190F", olcek=1.0, puruz=0.42, yon="Z",
              tohum=0.0, rastgele=1.0):
    """Ceviz kaplama (düz biçilmiş katedral + koyu damar), panel başına desen kayması."""
    return mat_mese(ad, acik=acik, koyu=koyu, olcek=olcek, puruz=puruz, yon=yon, ceyrek=False,
                    tohum=tohum, rastgele=rastgele, kaplama=0.12, halka_sik=120.0)


def mat_led_smd(ad, goruntu, px_x, px_y, guc=2.0, paket=0.56, nokta=0.12, hale=0.12,
                maske="#020203", maske_puruz=0.72, paket_renk="#0D0E10", paket_puruz=0.32,
                ek=None, ek_kalinlik=0.04):
    """Yakın çekim SMD LED yüzeyi: kesintisiz eşit adımlı ızgara; her hücrede koyu, hafif parlak
    SMD paketi ve içinde R/G/B yayıcı üçlüsü (kanal başına ayrı nokta). Kapalı alan kadife mat
    siyah maske. Görüntü her LED'in merkezinden örneklenir; marka deseni içerik olarak yanar.
    ek=(nx, ny): kabin/modül birleşim çizgileri (hafif koyu)."""
    m, nt = _yeni_malzeme(ad)
    tc = D(nt, "ShaderNodeTexCoord", -1800, 0)
    sp = D(nt, "ShaderNodeSeparateXYZ", -1650, 0)
    B(nt, (tc, "UV"), (sp, "Vector"))
    ux = _math(nt, "MULTIPLY", sp.outputs["X"], float(px_x), -1500, 100)
    uy = _math(nt, "MULTIPLY", sp.outputs["Y"], float(px_y), -1500, -100)
    cx = _math(nt, "DIVIDE", _math(nt, "ADD", _math(nt, "FLOOR", ux), 0.5), float(px_x))
    cy = _math(nt, "DIVIDE", _math(nt, "ADD", _math(nt, "FLOOR", uy), 0.5), float(px_y))
    cm = D(nt, "ShaderNodeCombineXYZ", -1200, 0)
    nt.links.new(cx, cm.inputs[0])
    nt.links.new(cy, cm.inputs[1])
    img = D(nt, "ShaderNodeTexImage", -1050, 0)
    img.image = bpy.data.images.load(goruntu, check_existing=True)
    img.interpolation = "Closest"
    img.extension = "EXTEND"
    B(nt, (cm, "Vector"), (img, "Vector"))
    rgb = D(nt, "ShaderNodeSeparateColor", -850, 0)
    B(nt, (img, "Color"), (rgb, "Color"))
    fx = _math(nt, "SUBTRACT", _math(nt, "FRACT", ux), 0.5, -1300, 400)
    fy = _math(nt, "SUBTRACT", _math(nt, "FRACT", uy), 0.5, -1300, 600)

    def daire(ox, oy, r, yy):
        dx = _math(nt, "SUBTRACT", fx, ox, -1100, yy)
        dy = _math(nt, "SUBTRACT", fy, oy, -1100, yy - 40)
        d = _math(nt, "SQRT", _math(nt, "ADD", _math(nt, "MULTIPLY", dx, dx),
                                    _math(nt, "MULTIPLY", dy, dy)), None, -950, yy)
        return _mr(nt, d, r * 0.75, r * 1.25, 1.0, 0.0, -800, yy), d

    # R/G/B üçlüsü (üçgen dizilim)
    o = 0.15 * nokta / 0.085 if nokta > 0.085 else 0.12
    dr, _ = daire(-o, o * 0.6, nokta, 800)
    dg, _ = daire(o, o * 0.6, nokta, 950)
    db, _ = daire(0.0, -o * 0.95, nokta, 1100)
    alan = math.pi * nokta * nokta
    k = 1.0 / alan
    er = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", dr, rgb.outputs[0]), k, -600, 800)
    eg = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", dg, rgb.outputs[1]), k, -600, 950)
    eb = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", db, rgb.outputs[2]), k, -600, 1100)
    # paket kare maskesi + paket içi difüzör halesi
    ax = _math(nt, "ABSOLUTE", fx)
    ay = _math(nt, "ABSOLUTE", fy)
    kare = _math(nt, "MAXIMUM", ax, ay, -1100, 300)
    pk = _mr(nt, kare, paket / 2 - 0.02, paket / 2 + 0.02, 1.0, 0.0, -900, 300)
    em = D(nt, "ShaderNodeCombineColor", -400, 900)
    hk = hale * 1.0 / max(paket * paket, 0.05)
    for i, (e, ch) in enumerate(((er, 0), (eg, 1), (eb, 2))):
        h_ = _math(nt, "MULTIPLY", _math(nt, "MULTIPLY", pk, rgb.outputs[ch]), hk)
        nt.links.new(_math(nt, "ADD", _math(nt, "MULTIPLY", e, 1.0 - hale), h_), em.inputs[i])
    if ek:
        ex = _math(nt, "FRACT", _math(nt, "MULTIPLY", sp.outputs["X"], float(ek[0])))
        ey = _math(nt, "FRACT", _math(nt, "MULTIPLY", sp.outputs["Y"], float(ek[1])))
        kx = _math(nt, "MINIMUM", ex, _math(nt, "SUBTRACT", 1.0, ex))
        ky = _math(nt, "MINIMUM", ey, _math(nt, "SUBTRACT", 1.0, ey))
        cz = _mr(nt, _math(nt, "MINIMUM", kx, ky), 0.0, ek_kalinlik / max(px_x / ek[0], 1), 0.6, 1.0)
        emk = D(nt, "ShaderNodeMix", -250, 900, data_type="RGBA", blend_type="MULTIPLY")
        emk.inputs[0].default_value = 1.0
        nt.links.new(em.outputs[0], emk.inputs[6])
        cc = D(nt, "ShaderNodeCombineColor", -350, 700)
        for i in range(3):
            nt.links.new(cz, cc.inputs[i])
        nt.links.new(cc.outputs[0], emk.inputs[7])
        em_out = emk.outputs[2]
    else:
        em_out = em.outputs[0]
    renk_ = _karis(nt, pk, maske, paket_renk, -300, 300)
    pr = _mr(nt, pk, 0.0, 1.0, maske_puruz, paket_puruz, -300, 150)
    # maske dokusu: kadife (ince gren tümseği), paket hafif kabarık
    kum = _gur(nt, _vk(nt, (1, 1, 1), 0, x=-900, y=-300), 3000.0, 2, 0.5, 0, -700, -300)
    h = _math(nt, "ADD", _math(nt, "MULTIPLY", pk, 1.0),
              _math(nt, "MULTIPLY", kum.outputs["Fac"], 0.2), -500, -300)
    n = _tumsek(nt, h, 0.25, 0.0003, None, -300, -300)
    p = _bsdf(nt, renk_, pr, n, x=0, Sheen_Weight=0.08, Sheen_Roughness=0.6)
    nt.links.new(em_out, p.inputs["Emission Color"])
    p.inputs["Emission Strength"].default_value = guc
    m["px"] = (px_x, px_y)
    return m


def led_modul_pro(ad, gen=0.25, yuk=0.25, govde=0.018, cerceve=0.0035, icerik=None,
                  px=(32, 32), guc=2.0, konum=(0, 0, 0), don=(0, 0, 0), takviye=0.0,
                  kasa_mat=None, vida_mat=None, takviye_hacim=False, takviye_renk=None,
                  takviye_yayilma=150.0):
    """Ürün kalitesinde tek LED modülü: kadife maske yüzü, 3–4 mm alüminyum ön çerçeve,
    görünür 18 mm döküm gövde, köşelerde vida başları. Ön yüz yerel -Y."""
    kok = bos(ad, konum, don)
    alu = kasa_mat or mat_firca_metal(ad + "_alu", "#5C6066", 0.32, 0.5, yon="X")
    govde_m = mat_toz_boya(ad + "_govde", "#141518", 0.5)
    vida = vida_mat or mat_firca_metal(ad + "_vida", "#9A9EA5", 0.25, 0.3)
    kutu(ad + "_govde", (gen - 0.004, govde, yuk - 0.004), (0, govde / 2 + 0.002, 0),
         mat=govde_m, pah=0.0015, seg=3, ebeveyn=kok)
    c = cerceve
    for n_, b_, k_ in (("ust", (gen, 0.004, c), (0, 0.0, yuk / 2 - c / 2)),
                       ("alt", (gen, 0.004, c), (0, 0.0, -yuk / 2 + c / 2)),
                       ("sol", (c, 0.004, yuk - 2 * c), (-gen / 2 + c / 2, 0.0, 0)),
                       ("sag", (c, 0.004, yuk - 2 * c), (gen / 2 - c / 2, 0.0, 0))):
        kutu(f"{ad}_cerceve_{n_}", b_, k_, mat=alu, pah=0.0006, seg=2, ebeveyn=kok)
    for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        silindir(f"{ad}_vida{i}", 0.0018, 0.0012, (sx * (gen / 2 - c / 2), -0.0022,
                                                    sz * (yuk / 2 - c / 2)), (90, 0, 0), vida, 16,
                 0.0004, kok)
    if icerik:
        lm = mat_led_smd(ad + "_smd", icerik, px[0], px[1], guc=guc)
        duzlem(ad + "_yuz", gen - 2 * c, yuk - 2 * c, (0, -0.0009, 0), (90, 0, 0), lm, kok)
        if takviye > 0:
            ekran_takviye(ad + "_takviye", kok, gen - 2 * c, yuk - 2 * c, (0, -0.001, 0),
                          renk(takviye_renk)[:3] if takviye_renk else ortalama_renk(icerik)[0],
                          takviye, yayilma=takviye_yayilma, hacim=takviye_hacim)
    return kok


def panel_duvar(ad, x0, x1, z0, z1, y, panel=0.6, derz=0.025, derinlik=0.03, mat=None,
                arka_mat=None, normal_y=-1):
    """Dikey ahşap paneller (gerçek geometrik gölge derzleriyle). Duvar düzlemi y'de, yüz -Y'ye
    (normal_y=-1) bakar. Her panel ayrı nesne -> malzemede rastgele desen kayması."""
    kok = bos(ad)
    arka = arka_mat or mat_basit(ad + "_arka", "#050505", 0.9)
    kutu(ad + "_arka", (x1 - x0, 0.02, z1 - z0), ((x0 + x1) / 2, y - normal_y * 0.01, z0),
         mat=arka, pah=0, taban=True, ebeveyn=kok)
    n = max(1, int(round((x1 - x0) / panel)))
    pg = (x1 - x0) / n
    for i in range(n):
        xc = x0 + (i + 0.5) * pg
        kutu(f"{ad}_p{i}", (pg - derz, derinlik, z1 - z0 - 0.004),
             (xc, y + normal_y * derinlik / 2, z0 + 0.002), mat=mat, pah=0.0015, seg=2,
             taban=True, ebeveyn=kok)
    return kok


def karo_zemin(ad, x0, x1, y0, y1, karo=(1.2, 0.6), derz=0.003, kalinlik=0.02, mat=None,
               derz_mat=None, kaydir=True):
    """Büyük formatlı karo zemin: her karo ayrı nesne (desen kayması), arada koyu derz."""
    kok = bos(ad)
    dm = derz_mat or mat_basit(ad + "_derz", "#5A5145", 0.9)
    kutu(ad + "_derz_taban", (x1 - x0, y1 - y0, 0.01), ((x0 + x1) / 2, (y0 + y1) / 2, -0.012),
         mat=dm, pah=0, taban=True, ebeveyn=kok)
    gx, gy = karo
    j = 0
    y = y0
    while y < y1 - 1e-6:
        x = x0 - (gx / 2 if (j % 2 and kaydir) else 0)
        i = 0
        while x < x1 - 1e-6:
            xa, xb = max(x, x0), min(x + gx, x1)
            ya, yb = y, min(y + gy, y1)
            if xb - xa > 0.02:
                kutu(f"{ad}_{j}_{i}", (xb - xa - derz, yb - ya - derz, kalinlik),
                     ((xa + xb) / 2, (ya + yb) / 2, -kalinlik), mat=mat, pah=0.0008, seg=1,
                     taban=True, ebeveyn=kok)
            x += gx
            i += 1
        y += gy
        j += 1
    return kok


def isik_haric(isik, nesneler):
    """Işık bağlama (Cycles light linking): verilen nesneler bu ışığı ALMAZ. Ör. LED maskesinin
    kadife siyahı sıcak set ışığıyla kahverengiye dönmesin diye modül yüzünü set ışıklarından
    çıkarmak. Gerçekte bayrak/kaşe ile yapılan işin karşılığı."""
    col = bpy.data.collections.new(isik.name + "_haric")
    for o in nesneler:
        col.objects.link(o)
    for co in col.collection_objects:
        co.light_linking.link_state = "EXCLUDE"
    isik.light_linking.receiver_collection = col
    return col


def led_totem_pro(ad="totem", konum=(0, 0, 0), don_z=0.0, icerik=None, px=(256, 768),
                  ekran=(0.64, 1.92), derinlik=0.05, cerceve=0.009, ekran_alt=0.15, guc=2.5,
                  maske=0.25, ek=(4, 12), modul_sapma=0.03, kaplama=0.3, takviye=0.0,
                  takviye_hacim=True, takviye_renk=None, takviye_yayilma=150.0,
                  ek_gen=0.18, piksel_sapma=0.0, cerceve_renk="#9DA2A9",
                  govde_renk="#0B0C0F", govde_metal=0.0):
    """Ürün kalitesinde portatif LED poster totem (ölçüler modelleme tahminidir):
    - Ekran yüzü modül birleşim çizgili ve modül başına ±%3 kalibrasyon farkı (düz LCD değil).
    - 9 mm fırçalanmış alüminyum ön çerçeve, yan profilde görünen 50 mm kasa (siyah gövde +
      alüminyum kenar bandı), arka kapak vidaları.
    - Taban: pahlı alçak platform, üstte gömme vida başları, pahlı orta ayak, 4 döner teker
      (her birinde fren pedalı).
    Ön yüz yerel -Y. led_totem ile aynı yerleşim (konum/don_z) mantığı."""
    kok = bos(ad, konum, (0, 0, don_z))
    govde = (mat_basit(ad + "_govde", govde_renk, 0.32, metal=govde_metal) if govde_metal
             else mat_toz_boya(ad + "_govde", govde_renk, 0.42))
    alu = mat_firca_metal(ad + "_alu", cerceve_renk, 0.3, 0.6, yon="Z")
    tab = mat_toz_boya(ad + "_taban", "#0C0C0E", 0.48)
    lastik = mat_basit(ad + "_lastik", "#0D0D0E", 0.75)
    metal = mat_firca_metal(ad + "_metal", "#8E939A", 0.32, 0.5)
    vida = mat_firca_metal(ad + "_vida", "#5E6268", 0.3, 0.3)
    kirmizi = mat_basit(ad + "_fren", "#7A1E1A", 0.5)
    W, H = ekran
    tw, td, th = 0.74, 0.46, 0.032
    plat_z = 0.035 * 2 + 0.012 + 0.006
    kutu(ad + "_platform", (tw, td, th), (0, 0.04, plat_z), mat=tab, pah=0.006, seg=3,
         taban=True, ebeveyn=kok)
    for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
        tk = teker(f"{ad}_teker{i}", (sx * (tw / 2 - 0.05), 0.04 + sy * (td / 2 - 0.05), 0), kok,
                   lastik, metal, don_z=30 * i)
        # fren pedalı: tekerin dışına bakan küçük dil
        kutu(f"{ad}_teker{i}_fren", (0.022, 0.03, 0.006), (-0.028, 0, 0.07), (0, -18, 0),
             mat=kirmizi if i < 2 else metal, pah=0.0015, ebeveyn=tk)
        # platform üstü vida başları (teker plakası bağlantısı)
        for j, (ox, oy) in enumerate([(-0.018, -0.015), (0.018, 0.015)]):
            silindir(f"{ad}_pvida{i}{j}", 0.005, 0.002,
                     (sx * (tw / 2 - 0.05) + ox, 0.04 + sy * (td / 2 - 0.05) + oy,
                      plat_z + th + 0.0008), (0, 0, 0), vida, 20, 0.0006, kok)
    z0 = plat_z + th
    kutu(ad + "_ayak", (0.16, 0.07, ekran_alt + 0.08 - th), (0, 0.035, z0), mat=govde,
         pah=0.006, seg=3, taban=True, ebeveyn=kok)
    for j, ox in enumerate((-0.05, 0.05)):
        silindir(f"{ad}_avida{j}", 0.006, 0.002, (ox, -0.0005, z0 + 0.05), (90, 0, 0), vida, 20,
                 0.0006, kok)
    ez = z0 + ekran_alt - th
    zc = ez + H / 2
    c = cerceve
    # gövde (siyah) + yan alüminyum bant + ön çerçeve
    kutu(ad + "_kasa", (W + 2 * c - 0.004, derinlik - 0.006, H + 2 * c - 0.004),
         (0, derinlik / 2 + 0.003, zc), mat=govde, pah=0.003, seg=3, ebeveyn=kok)
    for n_, b_, k_ in (("ust", (W + 2 * c, 0.012, c), (0, 0.006, zc + H / 2 + c / 2)),
                       ("alt", (W + 2 * c, 0.012, c), (0, 0.006, zc - H / 2 - c / 2)),
                       ("sol", (c, 0.012, H), (-W / 2 - c / 2, 0.006, zc)),
                       ("sag", (c, 0.012, H), (W / 2 + c / 2, 0.006, zc))):
        kutu(f"{ad}_cerceve_{n_}", b_, k_, mat=alu, pah=0.0012, seg=2, ebeveyn=kok)
    # arka kapak vidaları (yan/arka açıdan seçilir)
    for j in range(6):
        for sx in (-1, 1):
            silindir(f"{ad}_kvida{j}{sx}", 0.0035, 0.0015,
                     (sx * (W / 2 - 0.03), derinlik + 0.0008, zc - H / 2 + 0.12 + j * (H - 0.24) / 5),
                     (90, 0, 0), vida, 16, 0.0004, kok)
    if icerik:
        lm = mat_led(ad + "_led", icerik, px[0], px[1], guc=guc, maske=maske, kaplama=kaplama,
                     ek=ek, modul_sapma=modul_sapma, ek_gen=ek_gen,
                     piksel_sapma=piksel_sapma)
        duzlem(ad + "_ekran", W, H, (0, -0.0006, zc), (90, 0, 0), lm, kok)
        if takviye > 0:
            ekran_takviye(ad + "_takviye", kok, W, H, (0, 0, zc),
                          renk(takviye_renk)[:3] if takviye_renk else ortalama_renk(icerik)[0],
                          takviye, yayilma=takviye_yayilma, hacim=takviye_hacim)
    return kok


def mat_pbr_doku(ad, renk_yol, puruz_yol=None, normal_yol=None, yukseklik_yol=None, olcek=1.0,
                 normal_guc=1.0, yukseklik_guc=0.5, yukseklik_mesafe=0.002, kutu_karisim=0.2,
                 albedo_carp=None):
    """Taranmış PBR doku seti (ör. assets/ altındaki CC0 Poly Haven / ambientCG setleri).
    Nesne koordinatında kutu (triplanar) izdüşüm: UV gerekmez, numune/karo kenarlarında doku
    kesintisiz döner. olcek: dokunun 1 m'deki tekrar sayısı (setin gerçek ölçüsüne göre ayarla).
    albedo_carp: '#RRGGBB' ile renk düzeltme (ör. zeytin kaymasını kırmızıya ısıtmak)."""
    m, nt = _yeni_malzeme(ad)
    v = _vk(nt, (olcek,) * 3, 0, -1400, 0)

    def _img(yol, renkli, y):
        n = D(nt, "ShaderNodeTexImage", -900, y)
        n.image = bpy.data.images.load(yol, check_existing=True)
        n.image.colorspace_settings.name = "sRGB" if renkli else "Non-Color"
        n.projection = "BOX"
        n.projection_blend = kutu_karisim
        nt.links.new(v, n.inputs["Vector"])
        return n

    c = _img(renk_yol, True, 300).outputs["Color"]
    if albedo_carp:
        c = _karis(nt, 1.0, c, albedo_carp, -600, 300, tur="MULTIPLY")
    pr = _img(puruz_yol, False, 0).outputs["Color"] if puruz_yol else 0.5
    n = None
    if normal_yol:
        nm = D(nt, "ShaderNodeNormalMap", -600, -300, Strength=normal_guc)
        B(nt, (_img(normal_yol, False, -300), "Color"), (nm, "Color"))
        n = nm.outputs["Normal"]
    if yukseklik_yol:
        n = _tumsek(nt, _img(yukseklik_yol, False, -600).outputs["Color"], yukseklik_guc,
                    yukseklik_mesafe, n, -400, -600)
    if isinstance(pr, float):
        _bsdf(nt, c, pr, n, x=0)
    else:
        p = _bsdf(nt, c, 0.5, n, x=0)
        nt.links.new(pr, p.inputs["Roughness"])
    return m
