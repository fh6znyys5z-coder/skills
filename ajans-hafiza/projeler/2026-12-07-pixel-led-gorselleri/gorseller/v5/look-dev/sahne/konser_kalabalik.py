"""02-K (müşteri geri bildirimi 2026-12-08: "konser alanı belli değil") — sahne_02_salon.py konser=1 modülü.
Ayakta seyirci kalabalığı (karanlık silüet, ekran ışığıyla kontur), ön planda kalkık eller ve telefon ekranları,
sahnede tek sanatçı silüeti, truss'a asılı 6 moving-head (pusta huzme). Işığın ana kaynağı yine LED duvar.
Kişiler soyut silüettir (gerçek kişi, yüz, üçüncü taraf marka yok). 3D görselleştirmedir.

Telefon ekranları ve kalkık eller tipografi rezervlerine (tipografi/negatif-alan/02.png: başlık x48–759
y794–1094, alt ray y1110–1314) düşmez: konumlar kamera projeksiyonuyla süzülür.
"""
import math

import bmesh
import bpy

S_PX = 1350 / (36 / 28.0)        # 28 mm, sensör 36 mm dikey (AUTO, portre): 1 tan birimi = 1050 px (1080x1350)
REZ = [(30, 770, 790, 1120), (0, 1110, 1080, 1350)]   # (x0, y0, x1, y1) parlak öğe yasak (pay dahil)


def _proj(A, x, y, z):
    d = y - A["cam_y"]
    if d <= 0.1:
        return None
    s = S_PX * 28.0 / A["mm"]
    return 540 + s * x / d, s * (A["ust_tan"] - (z - A["cam_z"]) / d)


def _rezervde(A, x, y, z, pay=0):
    p = _proj(A, x, y, z)
    if p is None:
        return True
    return any(x0 - pay <= p[0] <= x1 + pay and y0 - pay <= p[1] <= y1 + pay for x0, y0, x1, y1 in REZ)


def _kure(ad, r, konum, olcek=(1, 1, 1), mat=None, seg=16):
    me = bpy.data.meshes.new(ad)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2 + 2, radius=r)
    bm.to_mesh(me)
    bm.free()
    for p_ in me.polygons:
        p_.use_smooth = True
    ob = bpy.data.objects.new(ad, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location, ob.scale = konum, olcek
    if mat:
        me.materials.append(mat)
    return ob


def _boru(ad, noktalar, r, mat, r_uc=None):
    cu = bpy.data.curves.new(ad, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 2
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(noktalar) - 1)
    for k, (x, y, z) in enumerate(noktalar):
        sp.points[k].co = (x, y, z, 1)
        if r_uc is not None:
            sp.points[k].radius = 1.0 + (r_uc / r - 1.0) * k / (len(noktalar) - 1)
    ob = bpy.data.objects.new(ad, cu)
    bpy.context.scene.collection.objects.link(ob)
    cu.materials.append(mat)
    return ob


def mat_kisi(px, sheen):
    """Koyu giysi: çok düşük albedo, güçlü sheen + orta pürüzlü yansıma -> arkadan gelen ekran ışığı
    omuz/baş kenarında kontur çizer, gövde siyah kalır."""
    m, nt = px._yeni_malzeme("kalabalik")
    p = px.D(nt, "ShaderNodeBsdfPrincipled", 0, 0, Roughness=0.5, Sheen_Weight=sheen,
             Sheen_Roughness=0.25)
    p.inputs["Base Color"].default_value = px.renk("#070709")
    p.inputs["Specular IOR Level"].default_value = 0.6
    p.inputs["Sheen Tint"].default_value = (1, 1, 1, 1)
    px._cikis(nt, p, 300)
    return m


def kisi(ad, mat, kol="asagi", m_tel=None, m_govde=None, omuz=0.2, gen=1.0):
    """Ayakta kişi silüeti, ayak tabanı orijinde, yüzü +Y (sahne). Boy ~1,75 m (örnekte ölçeklenir).
    kol: asagi | kalkik (sağ el yukarıda) | v (iki kol) | telefon (sağ el önde-yukarıda, ekran -Y'ye)."""
    p = []
    p.append(_kure(f"{ad}_gov", 1.0, (0, 0, 1.17), (0.205 * gen, 0.12, 0.30), mat))
    p.append(_kure(f"{ad}_kalca", 1.0, (0, 0, 0.92), (0.17 * gen, 0.11, 0.16), mat))
    p.append(_kure(f"{ad}_bas", 1.0, (0, 0.005, 1.625), (0.088, 0.103, 0.115), mat))
    p.append(_boru(f"{ad}_boyun", [(0, 0, 1.42), (0, 0.01, 1.56)], 0.05, mat))
    p.append(_kure(f"{ad}_omuz", 1.0, (0, 0, 1.38), (omuz + 0.03, 0.11, 0.07), mat))
    for sx in (-1, 1):
        p.append(_boru(f"{ad}_bacak_{sx}", [(sx * 0.1, 0, 0.0), (sx * 0.1, 0.01, 0.48), (sx * 0.095, 0, 0.92)],
                       0.06, mat, r_uc=0.075))
    for sx in (-1, 1):
        o = (sx * omuz, 0, 1.4)
        if kol == "v" or (kol == "kalkik" and sx == 1):
            el = (sx * (omuz + 0.24), 0.07, 2.06)
            pts = [o, (sx * (omuz + 0.12), 0.04, 1.73), el]
        elif kol == "telefon" and sx == 1:
            el = (0.13, 0.36, 1.82)
            pts = [o, (0.24, 0.22, 1.58), el]
        else:
            el = (sx * (omuz + 0.04), 0.06, 0.88)
            pts = [o, (sx * (omuz + 0.06), 0.0, 1.14), el]
        p.append(_boru(f"{ad}_kol_{sx}", pts, 0.045, mat, r_uc=0.035))
        p.append(_kure(f"{ad}_el_{sx}", 1.0, el, (0.04, 0.035, 0.06), mat))
    if kol == "telefon":
        # telefon: koyu gövde + kameraya (−Y) bakan parlak ekran (sahnenin görüntüsü: soğuk beyaz)
        p.append(px_kutu(f"{ad}_tel", (0.075, 0.01, 0.15), (0.12, 0.38, 1.9), m_govde))
        p.append(px_kutu(f"{ad}_ekr", (0.066, 0.002, 0.138), (0.12, 0.372, 1.9), m_tel))
    return p


px_kutu = None   # kur() içinde pxlib.kutu'ya bağlanır


def kur(A, px, ly, rnd, O):
    """Kalabalık + sanatçı + moving-head. Döner: kalabalık örnek nesneleri (şaftlardan hariç tutulsun)."""
    global px_kutu
    px_kutu = lambda ad, b, k, m: px.kutu(ad, b, k, mat=m, pah=0.004)   # noqa: E731
    m = mat_kisi(px, A["kisi_sheen"])
    m_tel = px.mat_emisyon("telefon_ekran", "#D8E8FF", 3.0)
    m_gov = px.mat_basit("telefon_govde", "#0A0A0C", 0.4)
    sablon = {}
    for ad, kol, gen in (("a", "asagi", 1.0), ("b", "asagi", 1.12), ("k", "kalkik", 1.0), ("v", "v", 1.0),
                         ("t", "telefon", 1.0)):
        kol_ = ly.koleksiyon(f"kisi_{ad}")
        for o in kisi(f"ks_{ad}", m, kol, m_tel, m_gov, gen=gen):
            ly.koleksiyona_tasi(o, kol_)
        ly.gizle_kaynak(kol_)
        sablon[ad] = kol_

    ornekler = []

    def koy(ad, s, x, y, don, olcek):
        e = ly.ornek(ad, sablon[s], (x, y, 0), don)
        e.scale = (olcek, olcek, olcek)
        ornekler.append(e)

    # ayakta kalabalık: sahne önünde 2 m bariyer boşluğu, kameraya 1,8 m kalana kadar; ~3,3 kişi/m²
    y0, y1 = A["kalabalik_on"], A["cam_y"] + 1.8
    say, n = {}, 0
    y = y0
    while y > y1:
        x = -O["GEN"] / 2 + 0.9 + rnd.uniform(0, 0.3)
        while x < O["GEN"] / 2 - 0.9:
            xx, yy = x + rnd.uniform(-0.12, 0.12), y + rnd.uniform(-0.15, 0.15)
            olc = rnd.uniform(0.9, 1.07)
            d = yy - A["cam_y"]
            r = rnd.random()
            s = "a" if r < 0.5 else "b" if r < 0.7 else "k" if r < 0.8 else "v" if r < 0.87 else "t"
            if d < 5.5:            # yakın plan: eller/telefon yalnız rezerv dışında (projeksiyon denetimi)
                el = (xx + 0.45 * olc, yy, 2.1 * olc) if s in "kv" else (xx + 0.12 * olc, yy + 0.37, 1.9 * olc)
                if s in "kvt" and _rezervde(A, *el, pay=30):
                    s = "a"
            if s == "t" and _rezervde(A, xx + 0.12 * olc, yy + 0.37, 1.9 * olc, pay=20):
                s = "a"
            koy(f"kisi_{n}", s, xx, yy, rnd.uniform(-18, 18), olc)
            say[s] = say.get(s, 0) + 1
            n += 1
            x += rnd.uniform(0.5, 0.62)
        y -= rnd.uniform(0.5, 0.6)
    # ön plan anlatısı: sağ üçte birde, başlık bandının üstünde/yanında 3 kalkık el ve 2 telefon
    for k, (x, d, s) in enumerate(((0.95, 2.7, "t"), (1.55, 3.3, "k"), (0.45, 4.4, "t"), (2.3, 4.0, "v"),
                                   (-0.5, 6.0, "k"), (-1.6, 5.4, "t"))):
        yy = A["cam_y"] + d
        el = (x + 0.12, yy + 0.37, 1.9) if s == "t" else (x + 0.45, yy, 2.1)
        if _rezervde(A, *el, pay=30):
            print(f"[02-K] ön plan {k} rezervde, atlandı")
            continue
        koy(f"onplan_{k}", s, x, yy, rnd.uniform(-10, 10), 1.0)
    print(f"[02-K] kalabalık {n} kişi {say} + ön plan")

    # sanatçı: platformda tek silüet, logonun altında ve solunda (ekran içeriğini kapatmaz)
    if A["sanatci"]:
        kol_ = ly.koleksiyon("sanatci")
        for o in kisi("sanatci", m, "kalkik", gen=1.0, omuz=0.21):
            ly.koleksiyona_tasi(o, kol_)
        ly.gizle_kaynak(kol_)
        ly.ornek("sanatci_ornek", kol_, (-1.6, O["Y_SAHNE"] - 1.3, O["PLATFORM"]), 170)   # yüzü seyirciye (−Y)
        # ayak sahne zemininde temas gölgesi alır; mikrofon sehpası
        px.silindir("mik_sehpa", 0.012, 1.45, (-1.25, O["Y_SAHNE"] - 1.7, O["PLATFORM"] + 0.72),
                    (8, 0, 0), mat=px.mat_basit("sehpa", "#1A1B1E", 0.3, metal=1.0), seg=10)
        px.silindir("mik_taban", 0.16, 0.02, (-1.25, O["Y_SAHNE"] - 1.62, O["PLATFORM"] + 0.01),
                    mat=px.mat_basit("sehpa2", "#1A1B1E", 0.3, metal=1.0), seg=24)

    # moving-head: truss ön kordunun altına asılı 6 gövde; huzmeler seyirciye doğru dışa açılır (V yelpaze)
    if A["mh"] > 0:
        m_mh = px.mat_toz_boya("mh_govde", "#101114", 0.45)
        renk = {1.6: "#22D3EE", 3.2: "#8457EA", 4.8: "#FFB36B"}   # iç camgöbeği, orta mor, dış sıcak vurgu
        xs = sorted(renk)[: max(1, A["mh"] // 2)]
        for sx in (-1, 1):
            for xf in xs:
                x = sx * xf
                kon = (x, O["Y_SAHNE"] - 0.65, O["TZ"] - 0.42)
                hedef = (sx * (xf * 2.4 + 1.2), A["cam_y"] + 7.0, 1.9)
                px.kutu(f"mh_govde_{sx}_{xf}", (0.32, 0.26, 0.3), (x, kon[1], kon[2] + 0.16), mat=m_mh,
                        pah=0.03, taban=True)
                lens = px.silindir(f"mh_lens_{sx}_{xf}", 0.085, 0.02, kon,
                                   mat=px.mat_emisyon(f"mh_lens_m_{sx}_{xf}", renk[xf], 40.0), seg=24)
                from mathutils import Vector
                dv = Vector(hedef) - Vector(kon)
                lens.rotation_euler = dv.to_track_quat("Z", "Y").to_euler()
                o = px.spot(f"mh_{sx}_{xf}", kon, hedef, guc=A["mh_guc"] * (0.8 if xf > 4 else 1.0),
                            aci=A["mh_aci"], yumusak=0.15, r=0.04, renk_=renk[xf])
                o.location = Vector(kon) + dv.normalized() * 0.03
    return ornekler
