"""Veri modeli tanımları.

Genel (generic) varlıklar burada alan listesiyle tanımlanır; tablo şeması, API
doğrulaması ve arayüz formları bu tek kaynaktan üretilir.
"""
from __future__ import annotations

ADMIN = "admin"
FINANCE = "finans"
SALES = "satis"
VIEWER = "izleyici"
ROLES = {ADMIN: "Yönetici", FINANCE: "Finans", SALES: "Satış", VIEWER: "İzleyici"}

W_FIN = (ADMIN, FINANCE)
W_SALES = (ADMIN, FINANCE, SALES)
W_ADMIN = (ADMIN,)


def f(name, label, type="str", required=False, options=None, ref=None, default=None, list=True, unique=False,
      computed=False, help=None):
    return {"name": name, "label": label, "type": type, "required": required, "options": options, "ref": ref,
            "default": default, "list": list, "unique": unique, "computed": computed, "help": help}


CURRENCIES = {"TRY": "TL", "USD": "USD"}
UNIT_TYPES = {"walk": "PiXeL Walk", "moto": "PiXeL Moto"}
CATEGORY_KINDS = {
    "gelir": "Gelir",
    "direkt": "Doğrudan hizmet maliyeti",
    "faaliyet": "Faaliyet gideri",
    "finansman": "Finansman gideri",
    "vergi": "Vergi",
    "tahsilat": "Alacak tahsilatı (gelir tablosu dışı)",
    "odeme": "Borç / personel ödemesi (gelir tablosu dışı)",
    "yatirim": "Yatırım harcaması (amortismanla gider)",
    "sermaye": "Sermaye / kredi / virman (gelir tablosu dışı)",
}
PERIOD_LABELS = {"dakika": "Dakika", "saat": "Saat", "gun": "Gün", "hafta": "Hafta", "ay": "Ay"}
SPOT_SECONDS = {"5": "5 sn", "10": "10 sn", "15": "15 sn", "20": "20 sn", "30": "30 sn"}

ENTITIES: dict[str, dict] = {
    "branches": {
        "label": "Şehir / Şube / Bayilik", "write": W_ADMIN, "sample": True, "order": "name",
        "fields": [
            f("name", "Ad", required=True, unique=True),
            f("city", "Şehir", required=True),
            f("kind", "Tür", "enum", required=True, options={"merkez": "Merkez", "sube": "Şube", "bayi": "Bayilik"}, default="merkez"),
            f("active", "Aktif", "bool", default=1),
        ],
    },
    "units": {
        "label": "Reklam üniteleri", "write": W_FIN, "sample": True, "order": "code",
        "fields": [
            f("code", "Kod", required=True, unique=True),
            f("name", "Ad", required=True),
            f("type", "Tür", "enum", required=True, options=UNIT_TYPES),
            f("branch_id", "Şube", "ref", ref="branches"),
            f("status", "Durum", "enum", options={"aktif": "Aktif", "bakimda": "Bakımda", "pasif": "Pasif"}, default="aktif"),
            f("loop_seconds", "Döngü süresi (sn)", "int", required=True, default=120),
            f("start_date", "Hizmete giriş", "date"),
        ],
    },
    "assets": {
        "label": "Yatırım kalemleri / Envanter", "write": W_FIN, "sample": True, "order": "purchase_date desc",
        "fields": [
            f("unit_id", "Ünite (boşsa genel kuruluş)", "ref", ref="units"),
            f("category", "Kategori", "enum", required=True, options={
                "motosiklet": "Motosiklet", "led": "LED ekran", "batarya": "Batarya", "baglanti": "Bağlantı ekipmanı",
                "montaj": "Montaj", "kurulus": "Kuruluş gideri", "yazilim": "Yazılım / lisans", "yenileme": "Yenileme / büyük onarım",
                "diger": "Diğer"}),
            f("description", "Açıklama", required=True),
            f("amount", "Tutar (KDV hariç)", "money", required=True),
            f("currency", "Para birimi", "enum", options=CURRENCIES, default="TRY"),
            f("fx_rate", "Kur (USD ise)", "dec", default="1", list=False),
            f("purchase_date", "Alış tarihi", "date", required=True),
            f("life_months", "Faydalı ömür (ay)", "int", required=True, default=36),
            f("salvage", "Hurda değer", "money", default="0", list=False),
        ],
    },
    "accounts": {
        "label": "Kasa ve bankalar", "write": W_FIN, "sample": True, "order": "name",
        "fields": [
            f("name", "Hesap adı", required=True, unique=True),
            f("kind", "Tür", "enum", required=True, options={"kasa": "Kasa", "banka": "Banka", "pos": "POS / sanal POS"}),
            f("currency", "Para birimi", "enum", options=CURRENCIES, default="TRY"),
            f("iban", "IBAN", list=False),
            f("opening_balance", "Açılış bakiyesi", "money", default="0"),
            f("opening_date", "Açılış tarihi", "date", required=True),
        ],
    },
    "categories": {
        "label": "Gelir / gider kategorileri", "write": W_FIN, "sample": False, "order": "kind, name",
        "fields": [
            f("name", "Kategori", required=True, unique=True),
            f("kind", "Sınıf", "enum", required=True, options=CATEGORY_KINDS),
            f("behavior", "Davranış", "enum", options={"sabit": "Sabit", "degisken": "Değişken"}, default="sabit"),
        ],
    },
    "transactions": {
        "label": "Kasa / banka hareketleri", "write": W_FIN, "sample": True, "order": "date desc, id desc",
        "fields": [
            f("date", "Tarih", "date", required=True),
            f("account_id", "Hesap", "ref", ref="accounts", required=True),
            f("category_id", "Kategori", "ref", ref="categories", required=True),
            f("direction", "Yön", "enum", required=True, options={"giris": "Giriş", "cikis": "Çıkış"}),
            f("amount", "Tutar (KDV dahil, hesap para biriminde)", "money", required=True),
            f("kdv_rate", "KDV %", "dec", default="0"),
            f("fx_rate", "Kur (USD hesapta)", "dec", default="1", list=False),
            f("description", "Açıklama"),
            f("unit_id", "Ünite", "ref", ref="units", list=False),
            f("branch_id", "Şube", "ref", ref="branches", list=False),
            f("customer_id", "Müşteri", "ref", ref="customers", list=False),
            f("employee_id", "Personel", "ref", ref="employees", list=False),
            f("source", "Kaynak", "enum", options={"manuel": "Manuel", "tahsilat": "Fatura tahsilatı", "borc": "Borç ödemesi",
                                                     "bordro": "Bordro ödemesi"}, default="manuel", computed=True, list=False),
        ],
    },
    "payables": {
        "label": "Borçlar / tedarikçi faturaları", "write": W_FIN, "sample": True, "order": "due_date",
        "fields": [
            f("supplier", "Tedarikçi", required=True),
            f("description", "Açıklama", required=True),
            f("category_id", "Gider kategorisi", "ref", ref="categories", required=True),
            f("date", "Belge tarihi", "date", required=True),
            f("due_date", "Vade", "date", required=True),
            f("net_amount", "Tutar (KDV hariç)", "money", required=True),
            f("kdv_rate", "KDV %", "dec", default="20"),
            f("currency", "Para birimi", "enum", options=CURRENCIES, default="TRY"),
            f("fx_rate", "Kur", "dec", default="1", list=False),
            f("unit_id", "Ünite", "ref", ref="units", list=False),
            f("branch_id", "Şube", "ref", ref="branches", list=False),
        ],
    },
    "recurring": {
        "label": "Düzenli ödemeler", "write": W_FIN, "sample": True, "order": "day_of_month",
        "fields": [
            f("name", "Ad", required=True),
            f("category_id", "Kategori", "ref", ref="categories", required=True),
            f("amount", "Aylık tutar (TL, KDV dahil)", "money", required=True),
            f("day_of_month", "Ödeme günü", "int", required=True, default=1),
            f("active", "Aktif", "bool", default=1),
        ],
    },
    "budgets": {
        "label": "Bütçe", "write": W_FIN, "sample": True, "order": "period desc",
        "fields": [
            f("period", "Dönem (YYYY-AA)", "month", required=True),
            f("category_id", "Kategori", "ref", ref="categories", required=True),
            f("amount", "Bütçe (TL, KDV hariç)", "money", required=True),
        ],
    },
    "employees": {
        "label": "Personel", "write": W_FIN, "sample": True, "order": "full_name",
        "fields": [
            f("code", "Sicil / FIELD kodu", required=True, unique=True),
            f("full_name", "Ad soyad", required=True),
            f("title", "Görev"),
            f("branch_id", "Şube", "ref", ref="branches", list=False),
            f("unit_id", "Atandığı ünite", "ref", ref="units"),
            f("cost_class", "Gider sınıfı", "enum", options={"direkt": "Saha (doğrudan maliyet)", "faaliyet": "Ofis (faaliyet gideri)"}, default="direkt"),
            f("wage_model", "Ücret modeli", "enum", required=True, options={"aylik": "Aylık", "saatlik": "Saatlik"}, default="aylik"),
            f("monthly_salary", "Aylık brüt (TL)", "money", default="0"),
            f("hourly_rate", "Saatlik brüt (TL)", "money", default="0"),
            f("daily_hours", "Günlük saat", "dec", default="8", list=False),
            f("monthly_days", "Aylık gün", "dec", default="26", list=False),
            f("overtime_multiplier", "Fazla mesai çarpanı", "dec", default="1.5", list=False),
            f("sgk_rate", "İşveren SGK %", "dec", default="22.75", list=False),
            f("meal_daily", "Günlük yemek (TL)", "money", default="0", list=False),
            f("transport_daily", "Günlük ulaşım (TL)", "money", default="0", list=False),
            f("other_monthly", "Diğer aylık yan hak (TL)", "money", default="0", list=False),
            f("start_date", "İşe giriş", "date", required=True),
            f("end_date", "Çıkış", "date", list=False),
        ],
    },
    "work_logs": {
        "label": "Çalışma kayıtları", "write": W_FIN, "sample": True, "order": "date desc",
        "fields": [
            f("employee_id", "Personel", "ref", ref="employees", required=True),
            f("date", "Tarih", "date", required=True),
            f("hours", "Normal saat", "dec", required=True),
            f("overtime_hours", "Fazla mesai saat", "dec", default="0"),
            f("unit_id", "Ünite", "ref", ref="units"),
            f("source", "Kaynak", "enum", options={"manuel": "Manuel", "field": "PiXeL FIELD"}, default="manuel"),
            f("external_id", "FIELD kayıt no", unique=True, list=False),
            f("verified", "Doğrulandı", "bool", default=0),
            f("note", "Not", list=False),
        ],
    },
    "payroll_items": {
        "label": "Prim / avans / maaş ödemeleri", "write": W_FIN, "sample": True, "order": "date desc",
        "fields": [
            f("employee_id", "Personel", "ref", ref="employees", required=True),
            f("period", "Bordro dönemi", "month", required=True),
            f("kind", "Tür", "enum", required=True, options={"prim": "Prim (gider)", "avans": "Avans ödemesi", "maas": "Maaş ödemesi",
                                                               "kesinti": "Kesinti"}),
            f("amount", "Tutar (TL)", "money", required=True),
            f("date", "Tarih", "date", required=True),
            f("account_id", "Ödeme hesabı (avans/maaş)", "ref", ref="accounts"),
            f("note", "Not", list=False),
            f("transaction_id", "Bağlı kasa/banka hareketi", "int", computed=True, list=False),
        ],
    },
    "customers": {
        "label": "Müşteriler", "write": W_SALES, "sample": True, "order": "name",
        "fields": [
            f("name", "Ünvan", required=True, unique=True),
            f("segment", "Segment", "enum", options={"kurumsal": "Kurumsal", "kobi": "KOBİ", "ajans": "Ajans", "bireysel": "Bireysel"}, default="kobi"),
            f("tax_office", "Vergi dairesi", list=False),
            f("tax_no", "Vergi no", list=False),
            f("contact", "Yetkili"),
            f("phone", "Telefon"),
            f("email", "E-posta", list=False),
            f("address", "Adres", "text", list=False),
            f("special_discount_pct", "Kurumsal özel indirim %", "dec", default="0"),
            f("payment_terms_days", "Vade (gün)", "int", default=30, list=False),
        ],
    },
    "regions": {
        "label": "Bölgeler", "write": W_FIN, "sample": False, "order": "name",
        "fields": [
            f("name", "Bölge", required=True, unique=True),
            f("multiplier", "Fiyat çarpanı", "dec", required=True, default="1"),
        ],
    },
    "time_bands": {
        "label": "Zaman dilimleri", "write": W_FIN, "sample": False, "order": "start_hour",
        "fields": [
            f("name", "Ad", required=True, unique=True),
            f("start_hour", "Başlangıç saati", "int", required=True),
            f("end_hour", "Bitiş saati", "int", required=True),
            f("multiplier", "Fiyat çarpanı", "dec", required=True, default="1"),
            f("is_peak", "Yoğun saat", "bool", default=0),
        ],
    },
    "packages": {
        "label": "Reklam paketleri", "write": W_FIN, "sample": False, "order": "id",
        "fields": [
            f("name", "Paket", required=True, unique=True),
            f("unit_type", "Ağ", "enum", required=True, options=UNIT_TYPES),
            f("spot_seconds", "Spot süresi", "enum", required=True, options=SPOT_SECONDS),
            f("units_count", "Ünite sayısı", "int", required=True, default=1),
            f("period", "Dönem", "enum", required=True, options=PERIOD_LABELS),
            f("quantity", "Dönem adedi", "dec", required=True, default="1"),
            f("band_id", "Zaman dilimi", "ref", ref="time_bands"),
            f("discount_pct", "Paket indirimi %", "dec", default="0"),
            f("description", "Açıklama", list=False),
        ],
    },
    "campaigns": {
        "label": "Kampanyalar ve teklifler", "write": W_SALES, "sample": True, "order": "start_date desc",
        "fields": [
            f("customer_id", "Müşteri", "ref", ref="customers", required=True),
            f("name", "Kampanya", required=True),
            f("status", "Durum", "enum", required=True, options={"teklif": "Teklif", "onaylandi": "Onaylandı", "aktif": "Yayında",
                                                                  "tamamlandi": "Tamamlandı", "iptal": "İptal"}, default="teklif"),
            f("package_id", "Paket", "ref", ref="packages", list=False),
            f("unit_type", "Ağ", "enum", required=True, options=UNIT_TYPES),
            f("spot_seconds", "Spot süresi", "enum", required=True, options=SPOT_SECONDS),
            f("period", "Dönem", "enum", required=True, options=PERIOD_LABELS),
            f("quantity", "Dönem adedi", "dec", required=True, default="1", list=False),
            f("units_count", "Ünite sayısı", "int", required=True, default=1, list=False),
            f("region_id", "Bölge", "ref", ref="regions", list=False),
            f("band_id", "Zaman dilimi", "ref", ref="time_bands", list=False),
            f("start_date", "Başlangıç", "date", required=True),
            f("end_date", "Bitiş", "date", required=True),
            f("discount_pct", "İndirim %", "dec", default="0"),
            f("list_price", "Liste fiyatı", "money", computed=True),
            f("net_price", "Net satış (KDV hariç)", "money", computed=True),
            f("full_cost", "Kampanya maliyeti", "money", computed=True),
            f("profit", "Kâr", "money", computed=True),
            f("notes", "Notlar", "text", list=False),
        ],
    },
    "bookings": {
        "label": "Yayın rezervasyonları", "write": W_SALES, "sample": True, "order": "start_date desc",
        "fields": [
            f("campaign_id", "Kampanya", "ref", ref="campaigns", required=True),
            f("unit_id", "Ünite", "ref", ref="units", required=True),
            f("start_date", "Başlangıç", "date", required=True),
            f("end_date", "Bitiş", "date", required=True),
            f("start_hour", "Başlangıç saati", "int", required=True, default=10),
            f("end_hour", "Bitiş saati", "int", required=True, default=18),
            f("spot_seconds", "Spot (sn)", "int", required=True, default=10),
        ],
    },
    "invoices": {
        "label": "Faturalar", "write": W_FIN, "sample": True, "order": "date desc",
        "fields": [
            f("number", "Fatura no", required=True, unique=True),
            f("customer_id", "Müşteri", "ref", ref="customers", required=True),
            f("campaign_id", "Kampanya", "ref", ref="campaigns"),
            f("category_id", "Gelir türü", "ref", ref="categories", list=False, help="Boşsa reklam satış geliri sayılır"),
            f("date", "Tarih", "date", required=True),
            f("due_date", "Vade (ilk taksit)", "date", required=True),
            f("net_amount", "Tutar (KDV hariç)", "money", required=True),
            f("kdv_rate", "KDV %", "dec", default="20"),
            f("currency", "Para birimi", "enum", options=CURRENCIES, default="TRY"),
            f("fx_rate", "Kur", "dec", default="1", list=False),
            f("installments", "Taksit sayısı (vadeli)", "int", default=1, list=False),
            f("note", "Not", list=False),
        ],
    },
    "catalog_items": {
        "label": "Ürün ve hizmet kataloğu", "write": W_FIN, "sample": False, "order": "section, id",
        "fields": [
            f("section", "Bölüm", "enum", required=True, options=None),  # CATALOG_SECTIONS aşağıda atanır
            f("name", "Ürün / hizmet", required=True, unique=True),
            f("spec", "Ölçü / kapsam"),
            f("unit", "Birim", "enum", required=True, options=None, default="adet"),
            f("price", "Birim fiyat (KDV hariç)", "money", required=True),
            f("currency", "Para birimi", "enum", options=CURRENCIES, default="TRY"),
            f("cost", "Birim maliyet (isteğe bağlı)", "money", list=False, help="Girilirse tekliflerde kâr marjı hesaplanır"),
            f("kdv_rate", "KDV %", "dec", default="20", list=False),
            f("active", "Satışta", "bool", default=1),
            f("description", "Açıklama", "text", list=False),
            f("source", "Kaynak belge", list=False),
        ],
    },
    "quotes": {
        "label": "Teklifler", "write": W_SALES, "sample": False, "order": "date desc, id desc",
        "fields": [
            f("number", "Teklif no", unique=True, help="Boş bırakılırsa otomatik verilir"),
            f("customer_id", "Müşteri", "ref", ref="customers", required=True),
            f("date", "Teklif tarihi", "date", required=True),
            f("valid_until", "Geçerlilik sonu", "date"),
            f("status", "Durum", "enum", required=True, options={"taslak": "Taslak", "gonderildi": "Gönderildi", "kabul": "Kabul edildi",
                                                                  "red": "Reddedildi", "faturalandi": "Faturalandı"}, default="taslak"),
            f("kind", "Tür", "enum", options={"satis": "Satış", "kiralama": "Kiralama", "ajans": "Ajans", "karma": "Karma"}, computed=True),
            f("currency", "Teklif para birimi", "enum", options=CURRENCIES, default="TRY"),
            f("fx_rate", "USD/TRY kuru", "dec", list=False),
            f("event_start", "Etkinlik / kiralama başlangıcı", "date", list=False),
            f("event_end", "Etkinlik / kiralama bitişi", "date", list=False),
            f("discount_pct", "Genel indirim %", "dec", default="0", list=False),
            f("payment_terms", "Ödeme koşulu", list=False),
            f("lines", "Kalemler", "json", required=True, list=False),
            f("net_amount", "Tutar (KDV hariç)", "money", computed=True),
            f("kdv_amount", "KDV", "money", computed=True, list=False),
            f("total_amount", "Genel toplam", "money", computed=True),
            f("cost_amount", "Maliyet", "money", computed=True, list=False),
            f("invoice_id", "Fatura", "ref", ref="invoices", computed=True, list=False),
            f("notes", "Notlar", "text", list=False),
        ],
    },
    "scenarios": {
        "label": "Senaryolar", "write": W_FIN, "sample": False, "order": "id",
        "fields": [
            f("name", "Senaryo", required=True, unique=True),
            f("kind", "Tür", "enum", options={"iyimser": "İyimser", "gercekci": "Gerçekçi", "kotumser": "Kötümser", "yatirim": "Yeni yatırım", "ozel": "Özel"}, default="ozel"),
            f("params", "Parametreler", "json", required=True, list=False),
            f("is_base", "Fiyatlandırma maliyet tabanı", "bool", default=0),
        ],
    },
}

CATALOG_SECTIONS = {
    "satis_ic": "Satış · İç mekân LED Poster",
    "satis_dis": "Satış · Dış mekân LED Poster",
    "satis_kup": "Satış · Küp LED Box",
    "kiralama": "Kiralama · LED ekran",
    "ajans_sosyal": "Ajans · Sosyal medya paketi",
    "ajans_produksiyon": "Ajans · Video, drone ve fotoğraf",
    "ajans_tasarim": "Ajans · Tasarım, reklam ve web",
    "diger": "Diğer",
}
CATALOG_UNITS = {"adet": "Adet", "gun_adet": "Gün × adet", "ay": "Ay", "paket": "Paket"}
for _f in ENTITIES["catalog_items"]["fields"]:
    if _f["name"] == "section":
        _f["options"] = CATALOG_SECTIONS
    elif _f["name"] == "unit":
        _f["options"] = CATALOG_UNITS

SYSTEM_TABLES = """
CREATE TABLE IF NOT EXISTS users (
  id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, full_name TEXT, role TEXT NOT NULL,
  pw_hash TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1, failed_attempts INTEGER NOT NULL DEFAULT 0,
  locked_until TEXT, must_change INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sessions (
  token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  created_at TEXT NOT NULL, expires_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS api_keys (
  id INTEGER PRIMARY KEY, name TEXT NOT NULL, prefix TEXT NOT NULL, key_hash TEXT UNIQUE NOT NULL,
  scopes TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL, last_used TEXT);
CREATE TABLE IF NOT EXISTS audit_log (
  id INTEGER PRIMARY KEY, ts TEXT NOT NULL, user_id INTEGER, actor TEXT, action TEXT NOT NULL,
  entity TEXT, entity_id INTEGER, before_json TEXT, after_json TEXT, ip TEXT);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS invoice_installments (
  id INTEGER PRIMARY KEY, invoice_id INTEGER NOT NULL REFERENCES invoices(id) ON DELETE CASCADE,
  seq INTEGER NOT NULL, due_date TEXT NOT NULL, amount TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS invoice_payments (
  id INTEGER PRIMARY KEY, invoice_id INTEGER NOT NULL REFERENCES invoices(id) ON DELETE CASCADE,
  date TEXT NOT NULL, amount TEXT NOT NULL, kind TEXT NOT NULL, account_id INTEGER REFERENCES accounts(id),
  transaction_id INTEGER, is_sample INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS payable_payments (
  id INTEGER PRIMARY KEY, payable_id INTEGER NOT NULL REFERENCES payables(id) ON DELETE CASCADE,
  date TEXT NOT NULL, amount TEXT NOT NULL, account_id INTEGER REFERENCES accounts(id),
  transaction_id INTEGER, is_sample INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL);
"""

DEFAULT_SETTINGS = {
    "company_name": "PiXeL Digital Display Network",
    "usd_try": "51.3241",  # TCMB döviz satış, 18.12.2026 bülteni; açılışta ve her gün TCMB'den güncellenir
    "usd_auto_update": "1",  # USD/TRY her gün TCMB'den otomatik güncellenir (app/fx.py)
    "usd_try_source": "Varsayılan (güncellenmedi)",
    "display_currency": "TRY",
    "default_kdv": "20",
    "corporate_tax_pct": "25",
    "monthly_hours_divisor": "225",
    "hours_per_day": "8",
    "weekly_days": "6",
    "monthly_days": "26",
    "base_price_walk_10s_hour": "85",
    "base_price_moto_10s_hour": "170",
    "duration_multipliers": '{"5": "0.6", "10": "1", "15": "1.5", "20": "2", "30": "3"}',
    "period_factors": '{"dakika": "1.25", "saat": "1", "gun": "0.9", "hafta": "0.8", "ay": "0.7"}',
    "target_margin_pct": "20",
    "target_occupancy_pct": "45",
    "sales_commission_pct": "5",
    "include_sample": "1",
    "backup_hour": "3",
    "backup_keep": "14",
    "payroll_day": "5",
    # Teklif PDF'i – varsayılanlar "PiXeL X Ajans Hizmetleri 2026" belgesinden alınmıştır; Ayarlar'dan değiştirilebilir.
    "quote_validity": "3 iş günü",
    "contact_email": "sales@pixelxnetwork.com",
    "contact_web": "www.pixelxnetwork.com",
    "contact_instagram": "@pixelxnetwork",
    "brand_tagline": "Görünürlük Gelecektir.",
    "contact_info_email": "info@pixelxnetwork.com",
    "quote_payment_terms": "Peşin",  # Ajans Hizmetleri 2026: "Tarifeler ön ödemelidir"
    "rental_note": "Çoklu ekran ve uzun süreli kiralamalar için özel fiyatlandırma.",
}
