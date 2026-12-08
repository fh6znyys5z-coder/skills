"""v5 look-dev (01, 02, 05) için sahneye özgü yardımcılar.

pxlib'i DEĞİŞTİRMEZ; üstüne kurulur. Genel değeri olanlar notlar.md'de "kütüphaneye önerilir"
diye işaretli (beton_kalip, islak_tas, dunya_gradyan, led_kabin_alani, ornek_koleksiyon).
"""
import math
import sys

sys.path.insert(0, "/home/user/skills/plugins/sanal-reklam-ajansi/skills/cgi-render/scripts")
import pxlib as px  # noqa: E402
import bpy  # noqa: E402

D, B, M = px.D, px.B, px._math


def _konum_xz(nt, x=-1400, y=0):
    """Dünya konumunun (x, z) bileşenleri: duvar gibi dikey XZ düzlemleri için sürekli doku."""
    g = D(nt, "ShaderNodeNewGeometry", x, y)
    s = D(nt, "ShaderNodeSeparateXYZ", x + 180, y)
    B(nt, (g, "Position"), (s, "Vector"))
    return s.outputs["X"], s.outputs["Y"], s.outputs["Z"]


def _hucre_rastgele(nt, a, b, olc_a, olc_b, x=-900, y=0, w=0.0):
    """floor(a/olc_a), floor(b/olc_b) -> 0..1 hücre başına rastgele (kalıp paneli tonu)."""
    fa = M(nt, "FLOOR", M(nt, "DIVIDE", a, olc_a, x - 200, y), None, x - 100, y)
    fb = M(nt, "FLOOR", M(nt, "DIVIDE", b, olc_b, x - 200, y - 80), None, x - 100, y - 80)
    c = D(nt, "ShaderNodeCombineXYZ", x, y)
    nt.links.new(fa, c.inputs["X"])
    nt.links.new(fb, c.inputs["Y"])
    c.inputs["Z"].default_value = w
    wn = D(nt, "ShaderNodeTexWhiteNoise", x + 150, y)
    wn.noise_dimensions = "3D"
    B(nt, (c, "Vector"), (wn, "Vector"))
    return wn.outputs["Value"]


def beton_kalip(ad="beton", ton1="#6B6862", ton2="#7C7870", puruz=0.62, panel=(1.5, 1.0),
                delik_adim=0.5, delik_r=0.014, islak=0.0, leke=0.35, kova=0.08, tohum=0.0,
                izgara=None, panel_ton=0.08, derz_gen=0.003, delik_geo=False):
    """Ando tipi brüt (fair-faced) beton, dünya XZ koordinatıyla (bitişik parçalar arasında doku
    sürekli). Kalıp paneli derzleri (panel=(gen, yuk) m), her panelde ayrı ton, kalıp bağlantı
    delikleri (delik_adim ızgarası, tıpalı), hava kabarcığı gözenekleri, yağmur izi lekeleri.
    islak: 0..1 yüzey nemi (koyulaşır, pürüz düşer).
    delik_geo=True: bağlantı delikleri shader'da çizilmez; yüzey o dairede saydamlaşır ve arkadaki
    gerçek delik geometrisi (delik_geometri()) görünür (derinlik, AO, kenar gölgesi gerçek)."""
    m, nt = px._yeni_malzeme(ad)
    X, Y, Z = _konum_xz(nt)
    # 2B vektör (x, z) + tohum
    v2 = D(nt, "ShaderNodeCombineXYZ", -1100, 300)
    nt.links.new(X, v2.inputs["X"])
    nt.links.new(Z, v2.inputs["Y"])
    v2.inputs["Z"].default_value = tohum
    V = v2.outputs["Vector"]
    # 1) bulutlu ton
    n1 = D(nt, "ShaderNodeTexNoise", -900, 500, Scale=0.35, Detail=8.0, Roughness=0.62)
    nt.links.new(V, n1.inputs["Vector"])
    ton = D(nt, "ShaderNodeMix", -600, 500, data_type="RGBA", A=px.renk(ton1), B=px.renk(ton2))
    B(nt, (n1, "Fac"), (ton, "Factor"))
    # 2) panel başına ton (kalıp her dökümde farklı emer)
    pr = _hucre_rastgele(nt, X, Z, panel[0], panel[1], -900, 250, tohum)
    pt = D(nt, "ShaderNodeMapRange", -600, 250, To_Min=1.0 - panel_ton, To_Max=1.0 + panel_ton)
    nt.links.new(pr, pt.inputs["Value"])
    pm = D(nt, "ShaderNodeMix", -400, 450, data_type="RGBA", blend_type="MULTIPLY")
    pm.inputs["Factor"].default_value = 1.0
    B(nt, (ton, "Result"), (pm, "A"))
    pmc = D(nt, "ShaderNodeCombineColor", -500, 250)
    for k in ("Red", "Green", "Blue"):
        B(nt, (pt, "Result"), (pmc, k))
    B(nt, (pmc, "Color"), (pm, "B"))
    # 3) yağmur izi: dikeyde uzamış bulut, üstten aşağı akar
    vs = D(nt, "ShaderNodeMapping", -900, 0)
    vs.inputs["Scale"].default_value = (9.0, 0.35, 1.0)
    nt.links.new(V, vs.inputs["Vector"])
    n2 = D(nt, "ShaderNodeTexNoise", -700, 0, Scale=1.0, Detail=5.0, Roughness=0.6)
    B(nt, (vs, "Vector"), (n2, "Vector"))
    lk = D(nt, "ShaderNodeMapRange", -500, 0, From_Min=0.48, From_Max=0.72, To_Min=1.0,
           To_Max=1.0 - leke, clamp=True)
    B(nt, (n2, "Fac"), (lk, "Value"))
    lkc = D(nt, "ShaderNodeCombineColor", -350, 0)
    for k in ("Red", "Green", "Blue"):
        B(nt, (lk, "Result"), (lkc, k))
    lm = D(nt, "ShaderNodeMix", -200, 400, data_type="RGBA", blend_type="MULTIPLY")
    lm.inputs["Factor"].default_value = 1.0
    B(nt, (pm, "Result"), (lm, "A"))
    B(nt, (lkc, "Color"), (lm, "B"))
    # 4) panel derzi (ince oluk)
    def derz(a, adim, x, y):
        f = M(nt, "FRACT", M(nt, "DIVIDE", a, adim, x - 150, y), None, x - 50, y)
        d = M(nt, "ABSOLUTE", M(nt, "SUBTRACT", f, 0.5, x + 50, y), None, x + 150, y)
        return M(nt, "MULTIPLY", M(nt, "SUBTRACT", 0.5, d, x + 250, y), adim, x + 350, y)  # m
    dx = derz(X, panel[0], -900, -300)
    dz = derz(Z, panel[1], -900, -400)
    dmin = M(nt, "MINIMUM", dx, dz, -450, -350)
    dz_m = D(nt, "ShaderNodeMapRange", -300, -350, From_Min=0.0, From_Max=derz_gen / 2, To_Min=1.0,
             To_Max=0.0, clamp=True)
    nt.links.new(dmin, dz_m.inputs["Value"])
    # 5) bağlantı delikleri (tıpalı): delik_adim ızgarasının hücre merkezleri
    def hucre(a, x, y):
        f = M(nt, "FRACT", M(nt, "DIVIDE", a, delik_adim, x - 150, y), None, x - 50, y)
        return M(nt, "MULTIPLY", M(nt, "SUBTRACT", f, 0.5, x + 50, y), delik_adim, x + 150, y)
    hx, hz = hucre(X, -900, -600), hucre(Z, -900, -700)
    hr = M(nt, "SQRT", M(nt, "ADD", M(nt, "MULTIPLY", hx, hx, -600, -600),
                          M(nt, "MULTIPLY", hz, hz, -600, -700), -500, -650), None, -400, -650)
    delik = D(nt, "ShaderNodeMapRange", -250, -650, From_Min=delik_r * 0.75, From_Max=delik_r,
              To_Min=1.0, To_Max=0.0, clamp=True)
    nt.links.new(hr, delik.inputs["Value"])
    halka = D(nt, "ShaderNodeMapRange", -250, -800, From_Min=delik_r * 1.25, From_Max=delik_r * 1.6,
              To_Min=1.0, To_Max=0.0, clamp=True)
    nt.links.new(hr, halka.inputs["Value"])
    # 6) hava kabarcığı gözenekleri
    vr = D(nt, "ShaderNodeTexVoronoi", -700, -950, Scale=38.0, Randomness=1.0)
    vr.feature = "F1"
    nt.links.new(V, vr.inputs["Vector"])
    gzb = D(nt, "ShaderNodeTexNoise", -700, -1150, Scale=2.5, Detail=2.0)
    nt.links.new(V, gzb.inputs["Vector"])
    gesik = D(nt, "ShaderNodeMapRange", -500, -1150, From_Min=0.45, From_Max=0.7, To_Min=0.0,
              To_Max=0.05, clamp=True)
    B(nt, (gzb, "Fac"), (gesik, "Value"))
    gz = D(nt, "ShaderNodeMapRange", -300, -950, From_Min=0.0, To_Min=1.0, To_Max=0.0, clamp=True)
    B(nt, (vr, "Distance"), (gz, "Value"))
    B(nt, (gesik, "Result"), (gz, "From Max"))
    # 5b) çizik ızgara (izgara=(cx, cz, rx, rz)): elips merkezine yaklaştıkça beliren, kabin
    #     adımında (delik_adim) kesilmiş derzler — beton modül ızgarasına "eriyor".
    if izgara:
        cx, cz, rx, rz = izgara
        gx = derz(X, delik_adim, -900, -1500)
        gzz = derz(Z, delik_adim, -900, -1600)
        gmin = M(nt, "MINIMUM", gx, gzz, -450, -1550)
        gl = D(nt, "ShaderNodeMapRange", -300, -1550, From_Min=0.0, From_Max=0.0018, To_Min=1.0,
               To_Max=0.0, clamp=True)
        nt.links.new(gmin, gl.inputs["Value"])
        ex = M(nt, "DIVIDE", M(nt, "SUBTRACT", X, cx, -700, -1700), rx, -600, -1700)
        ez = M(nt, "DIVIDE", M(nt, "SUBTRACT", Z, cz, -700, -1800), rz, -600, -1800)
        q = M(nt, "SQRT", M(nt, "ADD", M(nt, "MULTIPLY", ex, ex, -500, -1700),
                             M(nt, "MULTIPLY", ez, ez, -500, -1800), -400, -1750), None, -300, -1750)
        jn = D(nt, "ShaderNodeTexNoise", -500, -1950, Scale=1.3, Detail=2.0)
        nt.links.new(V, jn.inputs["Vector"])
        qj = M(nt, "ADD", q, M(nt, "MULTIPLY", M(nt, "SUBTRACT", jn.outputs["Fac"], 0.5, -350, -1950),
                               0.5, -250, -1950), -150, -1800)
        gs = D(nt, "ShaderNodeMapRange", -50, -1800, From_Min=1.0, From_Max=1.55, To_Min=1.0,
               To_Max=0.0, clamp=True)
        nt.links.new(qj, gs.inputs["Value"])
        gcz = M(nt, "MULTIPLY", gl.outputs["Result"], gs.outputs["Result"], 100, -1600)
        dz_m_out = M(nt, "MAXIMUM", dz_m.outputs["Result"], gcz, 200, -1500)
    else:
        dz_m_out = dz_m.outputs["Result"]
    # renk: delik/gözenek/derz koyu
    koyu = M(nt, "MAXIMUM", M(nt, "MAXIMUM", delik.outputs["Result"],
                              M(nt, "MULTIPLY", dz_m_out, 0.6, -100, -350), 0, -500),
             M(nt, "MULTIPLY", gz.outputs["Result"], 0.7, -100, -950), 100, -600)
    km = D(nt, "ShaderNodeMix", 100, 300, data_type="RGBA", B=(0.012, 0.012, 0.012, 1))
    nt.links.new(koyu, km.inputs["Factor"])
    B(nt, (lm, "Result"), (km, "A"))
    tm = D(nt, "ShaderNodeMix", 250, 300, data_type="RGBA", blend_type="MULTIPLY")
    tmf = M(nt, "MULTIPLY", halka.outputs["Result"], 0.35, 100, -800)
    nt.links.new(tmf, tm.inputs["Factor"])
    tm.inputs["B"].default_value = (0.8, 0.8, 0.82, 1)
    B(nt, (km, "Result"), (tm, "A"))
    son = tm.outputs["Result"]
    # ince kum greni
    n3 = D(nt, "ShaderNodeTexNoise", -700, -1350, Scale=420.0, Detail=2.0)
    nt.links.new(V, n3.inputs["Vector"])
    gr = D(nt, "ShaderNodeMix", 400, 300, data_type="RGBA", blend_type="OVERLAY")
    gr.inputs["Factor"].default_value = 0.10
    nt.links.new(son, gr.inputs["A"])
    B(nt, (n3, "Color"), (gr, "B"))
    son = gr.outputs["Result"]
    # nem
    p = D(nt, "ShaderNodeBsdfPrincipled", 800, 0)
    rr = D(nt, "ShaderNodeMapRange", 400, -150, To_Min=puruz - 0.08 - islak * 0.3,
           To_Max=puruz + 0.1 - islak * 0.25)
    B(nt, (n1, "Fac"), (rr, "Value"))
    if islak > 0:
        wm = D(nt, "ShaderNodeMix", 550, 300, data_type="RGBA", blend_type="MULTIPLY")
        wm.inputs["Factor"].default_value = islak
        wm.inputs["B"].default_value = (0.55, 0.55, 0.57, 1)
        nt.links.new(son, wm.inputs["A"])
        son = wm.outputs["Result"]
    nt.links.new(son, p.inputs["Base Color"])
    B(nt, (rr, "Result"), (p, "Roughness"))
    # kabartı: kalıp dokusu + derz oluğu + delik + gözenek
    h = M(nt, "ADD", M(nt, "MULTIPLY", n1.outputs["Fac"], 0.3, 400, -500),
          M(nt, "MULTIPLY", n3.outputs["Fac"], 0.2, 400, -600), 500, -550)
    b1 = D(nt, "ShaderNodeBump", 600, -500, Strength=0.08, Distance=0.002)
    nt.links.new(h, b1.inputs["Height"])
    oy = M(nt, "MAXIMUM", M(nt, "MAXIMUM", delik.outputs["Result"], dz_m_out, 400,
                            -750), gz.outputs["Result"], 500, -750)
    b2 = D(nt, "ShaderNodeBump", 650, -750, Strength=0.5, Distance=0.002, invert=True)
    nt.links.new(oy, b2.inputs["Height"])
    B(nt, (b1, "Normal"), (b2, "Normal"))
    B(nt, (b2, "Normal"), (p, "Normal"))
    if delik_geo:
        # delik içi siyah boyanmasın: koyu/kabartı katkısını sıfırla, yüzeyi dairede kes
        delik.inputs["To Min"].default_value = 0.0
        kes = D(nt, "ShaderNodeMath", 900, -300, operation="LESS_THAN")
        nt.links.new(hr, kes.inputs[0])
        kes.inputs[1].default_value = delik_r
        tr = D(nt, "ShaderNodeBsdfTransparent", 900, -150)
        mx = D(nt, "ShaderNodeMixShader", 1050, 0)
        B(nt, (kes, 0), (mx, 0))
        B(nt, (p, 0), (mx, 1))
        B(nt, (tr, 0), (mx, 2))
        px._cikis(nt, mx, 1250)
    else:
        px._cikis(nt, p, 1050)
    return m


def delik_geometri(ad, kol_adi, r=0.0145, derin=0.009, mat=None):
    """Tek kalıp bağlantı deliği (örnekleme kaynağı): açık uçlu tüp + dipte tıpa diski.
    Ekseni +Y (duvarın içine); örnek konumu = duvar yüzündeki delik merkezi."""
    import bmesh
    me = bpy.data.meshes.new(ad)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=24, radius1=r, radius2=r, depth=derin)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0),
                     matrix=__import__("mathutils").Matrix.Rotation(math.radians(90), 3, "X"))
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, derin / 2 + 0.0002, 0))
    disk = bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=r * 0.98)
    bmesh.ops.rotate(bm, verts=disk["verts"], cent=(0, 0, 0),
                     matrix=__import__("mathutils").Matrix.Rotation(math.radians(90), 3, "X"))
    bmesh.ops.translate(bm, verts=disk["verts"], vec=(0, derin, 0))
    bm.to_mesh(me)
    bm.free()
    for p_ in me.polygons:
        p_.use_smooth = True
    ob = bpy.data.objects.new(ad, me)
    if mat:
        me.materials.append(mat)
    kol = koleksiyon(kol_adi)
    kol.objects.link(ob)
    return kol


def islak_tas(ad="zemin", ton1="#26272A", ton2="#34353A", karo=(0.6, 0.6), derz="#0C0C0D",
              birikinti=0.45, puruz=0.55, olcek=1.0, bolge_x=None, birikinti_puruz=0.03):
    """Islak granit/bazalt döşeme: karo başına ton, derz, birikintilerde ayna gibi pürüz (0.03)
    ve koyulaşma. Yatay XY düzlemi, dünya koordinatı."""
    m, nt = px._yeni_malzeme(ad)
    g = D(nt, "ShaderNodeNewGeometry", -1400, 0)
    V = g.outputs["Position"]
    br = D(nt, "ShaderNodeTexBrick", -900, 300, Mortar_Size=0.006, Mortar_Smooth=0.3, Bias=0.0,
           Brick_Width=karo[0], Row_Height=karo[1], Scale=1.0)
    br.offset = 0.5
    br.inputs["Color1"].default_value = px.renk(ton1)
    br.inputs["Color2"].default_value = px.renk(ton2)
    br.inputs["Mortar"].default_value = px.renk(derz)
    nt.links.new(V, br.inputs["Vector"])
    n1 = D(nt, "ShaderNodeTexNoise", -900, 0, Scale=0.45 * olcek, Detail=6.0, Roughness=0.6)
    nt.links.new(V, n1.inputs["Vector"])
    bir = D(nt, "ShaderNodeMapRange", -600, 0, From_Min=0.52 - birikinti * 0.1,
            From_Max=0.56 - birikinti * 0.1, To_Min=0.0, To_Max=1.0, clamp=True)
    B(nt, (n1, "Fac"), (bir, "Value"))
    if bolge_x is not None:
        # birikintiler yalnız x > bolge_x tarafında (yumuşak geçiş)
        sx = D(nt, "ShaderNodeSeparateXYZ", -1200, -150)
        nt.links.new(V, sx.inputs["Vector"])
        bx = D(nt, "ShaderNodeMapRange", -1000, -150, From_Min=bolge_x - 1.0, From_Max=bolge_x + 1.0,
               clamp=True)
        B(nt, (sx, "X"), (bx, "Value"))
        bm_ = D(nt, "ShaderNodeMath", -450, 0, operation="MULTIPLY")
        B(nt, (bir, "Result"), (bm_, 0))
        B(nt, (bx, "Result"), (bm_, 1))
        bir = bm_
        bir.outputs[0].name  # noqa
    n3 = D(nt, "ShaderNodeTexNoise", -900, -300, Scale=180.0, Detail=3.0)
    nt.links.new(V, n3.inputs["Vector"])
    gr = D(nt, "ShaderNodeMix", -500, 300, data_type="RGBA", blend_type="OVERLAY")
    gr.inputs["Factor"].default_value = 0.25
    B(nt, (br, "Color"), (gr, "A"))
    B(nt, (n3, "Color"), (gr, "B"))
    wm = D(nt, "ShaderNodeMix", -300, 300, data_type="RGBA", blend_type="MULTIPLY",
           B=(0.45, 0.45, 0.47, 1))
    B(nt, (bir, 0), (wm, "Factor"))
    B(nt, (gr, "Result"), (wm, "A"))
    p = D(nt, "ShaderNodeBsdfPrincipled", 200, 0)
    B(nt, (wm, "Result"), (p, "Base Color"))
    rr = D(nt, "ShaderNodeMapRange", -300, -100, To_Min=puruz, To_Max=birikinti_puruz)
    B(nt, (bir, 0), (rr, "Value"))
    # derzde su: pürüz düşük
    rmin = M(nt, "MINIMUM", rr.outputs["Result"],
             M(nt, "SUBTRACT", 1.0, M(nt, "MULTIPLY", br.outputs["Fac"], 0.85, -300, -250), -200,
               -250), -100, -150)
    nt.links.new(rmin, p.inputs["Roughness"])
    b1 = D(nt, "ShaderNodeBump", 0, -400, Strength=0.25, Distance=0.002, invert=True)
    B(nt, (br, "Fac"), (b1, "Height"))
    b0 = D(nt, "ShaderNodeBump", -150, -550, Strength=0.06, Distance=0.001)
    B(nt, (n3, "Fac"), (b0, "Height"))
    B(nt, (b0, "Normal"), (b1, "Normal"))
    # birikintide kabartı yok (su yüzeyi düz)
    nm = D(nt, "ShaderNodeMix", 100, -450, data_type="VECTOR")
    B(nt, (bir, 0), (nm, "Factor"))
    B(nt, (b1, "Normal"), (nm, 4))
    gnn = D(nt, "ShaderNodeNewGeometry", -100, -700)
    B(nt, (gnn, "Normal"), (nm, 5))
    B(nt, (nm, 1), (p, "Normal"))
    px._cikis(nt, p, 500)
    return m


def dunya_gradyan(alt="#2A3C60", ufuk="#3B5480", ust="#0A1226", guc=1.0, yon_z=0.0, yan=0.0,
                  yan_yon=(-1.0, 0.0, 0.0), yan_us=4.0):
    """Mavi saat gökyüzü: ufuktan zenite gradyan (dünya ışığı olarak da çalışır).
    yan > 0: gün batımı tarafı (yan_yon) daha parlak -> cepheyi yandan sıyıran yumuşak ışık."""
    w = px.dunya("#000000", 0)
    nt = w.node_tree
    bg = [n for n in nt.nodes if n.type == "BACKGROUND"][0]
    bg.inputs["Strength"].default_value = guc
    tc = D(nt, "ShaderNodeTexCoord", -900, 0)
    s = D(nt, "ShaderNodeSeparateXYZ", -700, 0)
    B(nt, (tc, "Generated"), (s, "Vector"))
    cr = D(nt, "ShaderNodeValToRGB", -400, 0)
    e = cr.color_ramp.elements
    e[0].position, e[0].color = 0.0, px.renk(alt)
    e[1].position, e[1].color = 0.5, px.renk(ufuk)
    e.new(0.72).color = px.renk(ust)
    # Generated (dünya): yön vektörü; z -1..1 -> 0..1
    mr = D(nt, "ShaderNodeMapRange", -550, 0, From_Min=-1.0, From_Max=1.0)
    B(nt, (s, "Z"), (mr, "Value"))
    B(nt, (mr, "Result"), (cr, "Fac"))
    if yan > 0:
        dp = D(nt, "ShaderNodeVectorMath", -700, -300, operation="DOT_PRODUCT")
        dp.inputs[1].default_value = yan_yon
        B(nt, (tc, "Generated"), (dp, 0))
        cl = M(nt, "MAXIMUM", dp.outputs["Value"], 0.0, -550, -300)
        pw = M(nt, "POWER", cl, yan_us, -450, -300)
        k = M(nt, "ADD", M(nt, "MULTIPLY", pw, yan, -350, -300), 1.0, -250, -300)
        mx = D(nt, "ShaderNodeMix", -150, 0, data_type="RGBA", blend_type="MULTIPLY")
        mx.inputs["Factor"].default_value = 1.0
        B(nt, (cr, "Color"), (mx, "A"))
        kc = D(nt, "ShaderNodeCombineColor", -200, -300)
        for c in ("Red", "Green", "Blue"):
            nt.links.new(k, kc.inputs[c])
        B(nt, (kc, "Color"), (mx, "B"))
        B(nt, (mx, "Result"), (bg, "Color"))
    else:
        B(nt, (cr, "Color"), (bg, "Color"))
    return w


def led_kabin(ad, mat_led, x, z, gen, yuk, uv, derinlik=0.09, kasa=None, y=0.0, don=(0, 0, 0),
              ebeveyn=None, kenar=0.004, pah=0.003):
    """Tek LED kabini (ön yüz -Y): pahlı kasa + LED yüzü; uv=(u0,u1,v0,v1) içerik alt bölgesi.
    kenar: yüzün kasadan içeri payı (m); maket ölçeğinde ölçekle küçült."""
    k = px.bos(ad, (x, y, z), don)
    if ebeveyn:
        k.parent = ebeveyn
    px.kutu(ad + "_k", (gen, derinlik, yuk), (0, derinlik / 2, 0), mat=kasa, pah=pah, seg=2,
            ebeveyn=k)
    f = px.duzlem(ad + "_y", gen - kenar, yuk - kenar, (0, -0.0008, 0), (90, 0, 0), mat_led, k)
    u0, u1, v0, v1 = uv
    for i, c in enumerate([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
        f.data.uv_layers[0].data[i].uv = c
    return k


def koleksiyon(ad):
    c = bpy.data.collections.new(ad)
    bpy.context.scene.collection.children.link(c)
    return c


def koleksiyona_tasi(ob, kol):
    """Nesneyi (ve çocuklarını) sahne kökünden koleksiyona taşı."""
    for o in [ob] + list(ob.children_recursive):
        for c in list(o.users_collection):
            c.objects.unlink(o)
        kol.objects.link(o)


def ornek(ad, kol, konum, don_z=0.0):
    """Koleksiyon örneği (instancing): yüzlerce sandalye/masa için bellek dostu."""
    e = bpy.data.objects.new(ad, None)
    e.instance_type = "COLLECTION"
    e.instance_collection = kol
    e.location = konum
    e.rotation_euler = (0, 0, math.radians(don_z))
    bpy.context.scene.collection.objects.link(e)
    return e


def gizle_kaynak(kol):
    """Kaynak koleksiyonu render'dan çıkar (örnekler görünür kalır)."""
    lc = bpy.context.view_layer.layer_collection.children[kol.name]
    lc.exclude = True
