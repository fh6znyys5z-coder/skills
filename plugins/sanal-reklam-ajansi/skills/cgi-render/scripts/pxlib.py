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
            sondurulmus=0.0, kirmizi_kaydir=0.0):
    """Gerçekçi LED ekran yüzeyi (UV 0–1 ekranın tamamı).

    - Görüntü, her LED pikselinin merkezinden örneklenir (UV kuantalama) -> piksel tek renk.
    - SMD maskesi: her hücrede yuvarlatılmış kare yayıcı (dolu_oran = yayıcı/adım), arası
      derin siyah, hafif pürüzlü maske plastiği (kapalıyken kadife siyah).
    - maske: 1 = tam ızgara (yakın çekim), 0 = düz emisyon (uzak çekimde moiré önler).
      Ara değerler ızgarayı ortalama parlaklığa doğru yumuşatır; ortalama ışık korunur.
    - kaplama: GOB/koruyucu katın ince parlak yansıması (ortam yansır, ekran 'cam' gibi değil).
    - sondurulmus: 0..1 içerik karartma (açılış anı / sönük modüller için).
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


def ekran_takviye(ad, ebeveyn, gen, yuk, merkez, renk_, guc, yayilma=150.0):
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
    return ob


def led_totem(ad="totem", konum=(0, 0, 0), don_z=0.0, icerik=None, px=(256, 768),
              ekran=(0.64, 1.92), derinlik=0.045, ekran_alt=0.15, guc=4.0, maske=0.3,
              kasa_mat=None, taban_mat=None, kaplama=0.35, arka_mat=None, takviye=0.0):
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
        lm = mat_led(ad + "_led", icerik, px[0], px[1], guc=guc, maske=maske, kaplama=kaplama)
        duzlem(ad + "_ekran", W, H, (0, -0.0006, zc), (90, 0, 0), lm, kok)
        if takviye > 0:
            ekran_takviye(ad + "_takviye", kok, W, H, (0, 0, zc), ortalama_renk(icerik)[0],
                          takviye)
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
