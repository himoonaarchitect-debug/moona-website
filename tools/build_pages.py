#!/usr/bin/env python3
"""Bangun bagian portfolio/FAQ di beranda, 6 halaman SEO, dan sitemap.

Sumber data:
    data/portfolio.json  -> proyek (urutan = urutan tampil, "featured" = proyek pilihan)
    data/faq.json        -> pertanyaan FAQ

Jalankan ulang setiap kali data, header, atau footer berubah:

    python3 tools/build_pages.py

Bagian beranda yang ditulis ulang ada di antara penanda <!-- BUILD:nama --> ... <!-- /BUILD:nama -->.
Tidak perlu library tambahan (ukuran WebP dibaca langsung dari file).
"""
import html
import json
import os
import re
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://moonaarchitect.com"
FORM = "https://whatsform.com/v5mrrk"
PHONE = "+6282336699007"
PHONE_TXT = "+62 823-3669-9007"
EMAIL = "hi.moonaarchitect@gmail.com"
MAP_SBO = "https://maps.app.goo.gl/Civ7d7GN1VoD3hoq8"
MAP_MLG = "https://maps.app.goo.gl/9Ux11D8Qz1edAzhb7"
VERSION = "20261214d"
# Google Analytics 4: aliran data "Web Moona" (https://moonaarchitect.com), dibuat Mas Adhim
# 14 Des 2026. Snippet dibiarkan persis seperti versi resmi Google dan harus ada di <head>:
# Search Console memakainya untuk verifikasi kepemilikan. Snippet yang sama ada di index.html.
GA_ID = "G-N1MD8136WJ"
GTAG = f"""<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());

  gtag('config', '{GA_ID}');
</script>"""
TODAY = date.today().isoformat()
YEAR = date.today().year

# Kecamatan yang termasuk kabupaten tertentu (dipakai untuk mengelompokkan proyek per kota).
CITY_ALIASES = {"Besuki": "Situbondo"}

PAGES = [
    {
        "slug": "jasa-arsitek-situbondo",
        "kind": "kota",
        "city": "Situbondo",
        "title": "Jasa Arsitek & Desain Interior Situbondo | Moona Architect",
        "desc": "Studio arsitek dan workshop furniture di Panarukan, Situbondo. Desain interior, desain eksterior, renovasi rumah, dan kitchen set custom. Konsultasi dan survei lokasi gratis.",
        "h1": "Jasa arsitek & desain interior di Situbondo",
        "lede": "Workshop dan kantor Moona ada di Jl. Tembus Baru, Sumber Kolak, Panarukan. Tim arsitek datang langsung ke rumahmu di Situbondo untuk survei dan konsultasi, gratis.",
        "intro": [
            "Situbondo adalah rumah Moona. Desain, produksi furniture, dan tim eksekusi semuanya berangkat dari workshop kami di Panarukan, jadi koordinasi proyek di Situbondo paling cepat dan kamu bisa mampir melihat proses produksinya sendiri.",
            "Kami mengerjakan desain interior, desain eksterior dan fasad, renovasi rumah, serta furniture custom seperti kitchen set dan lemari pakaian. Di bawah ini proyek yang sudah kami kerjakan di Situbondo, termasuk Besuki.",
        ],
        "filter": lambda p: p["city"] == "Situbondo",
        "faq": [2, 3, 0, 5],
        "hero": "adhim-1",
    },
    {
        "slug": "jasa-arsitek-jember",
        "kind": "kota",
        "city": "Jember",
        "title": "Jasa Arsitek & Desain Interior Jember | Moona Architect",
        "desc": "Moona Architect melayani desain interior, desain eksterior, renovasi rumah, dan kitchen set custom di Jember. Tim arsitek datang ke lokasi, workshop furniture sendiri.",
        "h1": "Jasa arsitek & desain interior di Jember",
        "lede": "Moona melayani Jember sebagai bagian dari area Tapal Kuda. Tim arsitek datang ke lokasi untuk survei, furniture diproduksi di workshop kami sendiri di Situbondo.",
        "intro": [
            "Untuk proyek di Jember, tim arsitek Moona datang ke rumahmu untuk mengukur, mendengar kebutuhan keluarga, dan berdiskusi soal referensi. Desain dan 3D rendering disetujui dulu sebelum produksi dimulai.",
            "Furniture dikerjakan di workshop kami di Situbondo, lalu dipasang oleh tim eksekusi Moona sendiri, bukan subkon. Untuk lokasi lebih dari 50 km dari workshop ada tambahan biaya transport yang dijelaskan saat survei.",
        ],
        "filter": lambda p: p["city"] == "Jember",
        "faq": [2, 3, 4, 7],
        "hero": "erlisa-1",
        "more_note": "Proyek lain dari Situbondo dan sekitarnya bisa kamu lihat di bawah ini sebagai contoh hasil kerja tim yang sama.",
        "fallback": lambda p: p["city"] == "Situbondo",
    },
    {
        "slug": "jasa-arsitek-bondowoso",
        "kind": "kota",
        "city": "Bondowoso",
        "title": "Jasa Arsitek & Desain Interior Bondowoso | Moona Architect",
        "desc": "Desain interior, desain eksterior, renovasi rumah, dan kitchen set custom untuk keluarga di Bondowoso. Tim arsitek Moona datang ke lokasi, workshop sendiri di Situbondo.",
        "h1": "Jasa arsitek & desain interior di Bondowoso",
        "lede": "Bondowoso termasuk area layanan utama Moona di Tapal Kuda. Tim arsitek datang ke lokasi, furniture diproduksi di workshop kami sendiri di Situbondo.",
        "intro": [
            "Keluarga di Bondowoso bisa memakai layanan Moona dengan alur yang sama seperti di Situbondo: survei lokasi, desain dan 3D rendering, produksi di workshop sendiri, lalu instalasi dan serah kunci oleh tim Moona.",
            "Untuk lokasi lebih dari 50 km dari workshop kami ada tambahan biaya transport, yang dijelaskan terbuka saat survei sebelum kamu memutuskan.",
        ],
        "filter": lambda p: p["city"] == "Bondowoso",
        "faq": [2, 3, 4, 7],
        "hero": "sigit-1",
        "more_note": "Berikut contoh proyek tim Moona di Situbondo, kabupaten tetangga Bondowoso.",
        "fallback": lambda p: p["city"] == "Situbondo",
    },
    {
        "slug": "desain-interior-rumah",
        "kind": "layanan",
        "title": "Desain Interior Rumah Situbondo, Jember, Bondowoso | Moona Architect",
        "desc": "Desain interior rumah lengkap: ruang keluarga, kamar tidur, kamar anak, dan renovasi interior. Arsitek + workshop furniture sendiri di Situbondo, melayani Tapal Kuda.",
        "h1": "Desain interior rumah",
        "lede": "Dari ruang keluarga sampai kamar anak, tim arsitek Moona merancang interior yang sesuai kebiasaan keluargamu, lalu workshop kami sendiri yang memproduksi furniturenya.",
        "intro": [
            "Interior adalah layanan utama Moona. Kami mulai dari survei dan pengukuran di rumahmu, lalu menerjemahkan referensi (termasuk screenshot Pinterest) menjadi gambar kerja, material board, dan 3D rendering.",
            "Karena desain dan produksi ada di satu atap, hasil akhirnya sesuai gambar yang kamu setujui. Biaya dikunci setelah desain disetujui.",
        ],
        "filter": lambda p: p["cat"] in ("living", "bedroom", "interior"),
        "faq": [0, 1, 6, 3],
        "hero": "lukman-1",
    },
    {
        "slug": "desain-eksterior-fasad",
        "kind": "layanan",
        "title": "Desain Eksterior & Fasad Rumah di Tapal Kuda | Moona Architect",
        "desc": "Desain fasad dan eksterior rumah: tropis modern, klasik, kontemporer. Moona Architect, studio arsitek di Situbondo yang melayani Tapal Kuda, Jawa Timur, dan luar kota.",
        "h1": "Desain eksterior & fasad rumah",
        "lede": "Tampak depan rumah yang kuat karakternya: tropis modern, klasik, sampai kontemporer. Tim arsitek Moona merancang fasad, eksterior, dan area outdoor rumahmu dari konsep sampai gambar kerja.",
        "intro": [
            "Desain eksterior dimulai dari survei lokasi dan diskusi kebutuhan: arah matahari, sirkulasi udara, carport, pagar, dan gaya yang kamu suka. Hasilnya berupa gambar kerja dan 3D rendering sehingga kamu bisa melihat rumahmu sebelum dibangun.",
            "Fokus utama kami adalah Tapal Kuda, tapi proyek eksterior Moona juga sampai ke luar kota, seperti terlihat di daftar proyek di bawah.",
        ],
        "filter": lambda p: p["cat"] == "eksterior",
        "faq": [6, 7, 2, 0],
        "hero": "rio-1",
    },
    {
        "slug": "kitchen-set-custom",
        "kind": "layanan",
        "title": "Kitchen Set Custom Situbondo, Jember, Bondowoso | Moona Architect",
        "desc": "Kitchen set custom sesuai layout dapur dan kebiasaan masakmu. Diproduksi di workshop Moona sendiri di Situbondo, garansi pengerjaan 1 tahun. Konsultasi gratis via WhatsApp.",
        "h1": "Kitchen set custom",
        "lede": "Kitchen set yang dibuat mengikuti layout dapur dan cara masakmu. Diproduksi 100% di workshop Moona di Situbondo dan dipasang oleh tim kami sendiri.",
        "intro": [
            "Dapur adalah pusat aktivitas keluarga. Tim arsitek Moona mengukur dapurmu, lalu menyusun layout (I, L, atau U-shape), pilihan finishing, dan hardware sebelum produksi.",
            "Material dan merek hardware kami sebutkan terbuka di halaman utama, dan setiap kitchen set mendapat garansi pengerjaan 1 tahun.",
        ],
        "filter": lambda p: p["cat"] == "kitchen",
        "faq": [0, 3, 4, 5],
        "hero": "bayu-1",
        "extra_cta": ("/#material", "Lihat material & hardware yang kami pakai"),
    },
]

CITY_LINKS = [(p["slug"], p["city"]) for p in PAGES if p["kind"] == "kota"]
SERVICE_LINKS = [(p["slug"], p["h1"][0].upper() + p["h1"][1:]) for p in PAGES if p["kind"] == "layanan"]


def esc(s):
    return html.escape(str(s), quote=True)


def cap(s):
    return s[0].upper() + s[1:]


# ---------------------------------------------------------------- data

def webp_size(path):
    """Lebar & tinggi file WebP tanpa library gambar."""
    with open(path, "rb") as f:
        d = f.read(40)
    if d[:4] != b"RIFF" or d[8:12] != b"WEBP":
        raise ValueError(f"bukan WebP: {path}")
    kind = d[12:16]
    if kind == b"VP8 ":
        return int.from_bytes(d[26:28], "little") & 0x3FFF, int.from_bytes(d[28:30], "little") & 0x3FFF
    if kind == b"VP8L":
        b = d[21:25]
        return 1 + (((b[1] & 0x3F) << 8) | b[0]), 1 + (((b[3] & 0x0F) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
    if kind == b"VP8X":
        return 1 + int.from_bytes(d[24:27], "little"), 1 + int.from_bytes(d[27:30], "little")
    raise ValueError(f"format WebP tidak dikenal: {path}")


def photo(name):
    full = f"assets/portfolio/{name}.webp"
    sm = f"assets/portfolio/{name}-sm.webp"
    w, h = webp_size(os.path.join(ROOT, full))
    if os.path.exists(os.path.join(ROOT, sm)):
        ws, hs = webp_size(os.path.join(ROOT, sm))
    else:
        sm, ws, hs = full, w, h
    im = {"full": "/" + full, "sm": "/" + sm, "w": w, "h": h, "ws": ws, "hs": hs}
    md = f"assets/portfolio/{name}-md.webp"   # ukuran tengah (800 px), opsional, untuk HP layar padat
    if os.path.exists(os.path.join(ROOT, md)):
        im["md"], im["wm"] = "/" + md, webp_size(os.path.join(ROOT, md))[0]
    return im


def srcset(im):
    parts = [f'{im["sm"]} {im["ws"]}w']
    if im.get("md"):
        parts.append(f'{im["md"]} {im["wm"]}w')
    if im["full"] != im["sm"]:
        parts.append(f'{im["full"]} {im["w"]}w')
    return ", ".join(parts)


def split_words(text):
    """Judul hero dipecah per kata langsung di HTML supaya animasinya jalan tanpa menunggu JS."""
    words = text.split()
    return " ".join(
        f'<span class="w"><span class="wi" style="--i:{i}">{esc(w)}{"<span class=\"dot\">.</span>" if i == len(words) - 1 else ""}</span></span>'
        for i, w in enumerate(words))


def load():
    with open(os.path.join(ROOT, "data", "portfolio.json"), encoding="utf-8") as f:
        pdata = json.load(f)
    with open(os.path.join(ROOT, "data", "faq.json"), encoding="utf-8") as f:
        faqs = [(q["q"], q["a"]) for q in json.load(f)["faq"]]
    projects = []
    for p in pdata["projects"]:
        if p.get("hidden"):
            continue
        name, _, desc = p["title"].partition(" · ")
        place, _, detail = p["meta"].partition(" · ")
        place = place.strip()
        projects.append({
            **p,
            "name": name.strip(), "desc": desc.strip(), "place": place, "detail": detail.strip(),
            "city": CITY_ALIASES.get(place, place),
            "imgs": [dict(photo(f), alt=alt) for f, alt in p["photos"]],
        })
    return pdata["categories"], projects, faqs


# ---------------------------------------------------------------- potongan bersama

SPRITE = '''<svg xmlns="http://www.w3.org/2000/svg" style="position:absolute;width:0;height:0;overflow:hidden" aria-hidden="true" focusable="false">
  <symbol id="i-mark" viewBox="136 96 1737 894"><path d="M136 96H356V322H1524V989H1307V539H942V988H723V539H356V989H136Z"/><circle cx="1733" cy="850" r="140"/></symbol>
  <symbol id="i-wa" viewBox="0 0 24 24"><path fill="currentColor" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></symbol>
  <symbol id="i-arrow" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M5 12h14M13 6l6 6-6 6"/></symbol>
  <symbol id="i-tel" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></symbol>
  <symbol id="i-pin" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/></g></symbol>
  <symbol id="i-cam" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="3"/><circle cx="9" cy="9" r="2"/><path d="M21 15l-5-5L5 21"/></g></symbol>
  <symbol id="i-plus" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" d="M12 5v14M5 12h14"/></symbol>
  <symbol id="i-check" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" d="M5 12.5l4.5 4.5L19 7"/></symbol>
  <symbol id="i-close" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" d="M18 6 6 18M6 6l12 12"/></symbol>
  <symbol id="i-left" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" d="M15 18l-6-6 6-6"/></symbol>
  <symbol id="i-right" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" d="M9 18l6-6-6-6"/></symbol>
  <symbol id="i-up" viewBox="0 0 24 24"><path fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" d="M12 19V5M6 11l6-6 6 6"/></symbol>
  <symbol id="i-ig" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.8"><rect x="2.5" y="2.5" width="19" height="19" rx="5"/><circle cx="12" cy="12" r="4.2"/></g><circle cx="17.6" cy="6.4" r="1.2" fill="currentColor"/></symbol>
  <symbol id="i-tt" viewBox="0 0 24 24"><path fill="currentColor" d="M19.6 6.3a4.8 4.8 0 0 1-3-1.7 4.8 4.8 0 0 1-1-2.6h-3.4v13.5a2.7 2.7 0 0 1-4.9 1.5 2.7 2.7 0 0 1 3.6-3.6V9.9a6 6 0 1 0 4.6 5.8V8.8a8.2 8.2 0 0 0 4.7 1.5V6.7a4.7 4.7 0 0 1-.6-.4z"/></symbol>
</svg>'''

NAV = [("layanan", "Layanan"), ("portofolio", "Portfolio"), ("proses", "Proses"), ("tim", "Tim"), ("faq", "FAQ")]
MENU = [("layanan", "Layanan"), ("portofolio", "Portfolio"), ("proses", "Proses kerja"), ("tim", "Tim & workshop"), ("sosmed", "Media sosial"), ("faq", "FAQ")]


def btn_wa(label, key, cls="btn btn--blue", extra=""):
    return (f'<a class="{cls}" href="{FORM}" data-wa="{key}" target="_blank" rel="noopener"{extra}>{label} '
            f'<span class="ic"><svg aria-hidden="true"><use href="#i-wa"/></svg></span></a>')


def header(base):
    home = "#beranda" if base == "" else "/"
    nav = "".join(f'<a href="{base}#{a}">{esc(t)}</a>' for a, t in NAV)
    menu = "\n    ".join(f'<a href="{base}#{a}" style="--i:{i}"><small>0{i + 1}</small>{esc(t)}</a>' for i, (a, t) in enumerate(MENU))
    return f'''<header class="hd" data-hd>
  <div class="hd-in">
    <a class="hd-logo" href="{home}" aria-label="Moona Architect, ke beranda"><svg aria-hidden="true"><use href="#i-mark"/></svg><span>Moona <small>Architect</small></span></a>
    <nav class="hd-nav" aria-label="Menu utama">{nav}</nav>
    {btn_wa("Konsultasi gratis", "konsultasi", "btn btn--blue btn--sm hd-cta")}
    <button class="hd-burger" type="button" aria-expanded="false" aria-controls="menu" data-burger><span data-burger-label>Menu</span><i aria-hidden="true"></i></button>
  </div>
</header>

<div class="menu" id="menu" aria-hidden="true" data-lenis-prevent>
  <nav class="menu-nav" aria-label="Menu">
    {menu}
  </nav>
  <div class="menu-foot">
    {btn_wa("Konsultasi gratis via WhatsApp", "konsultasi", "btn btn--blue btn--block")}
    <a class="tel" href="tel:{PHONE}" data-track="telepon">{PHONE_TXT}</a>
    <p>Workshop &amp; kantor: Jl. Tembus Baru, Sumber Kolak, Panarukan, Situbondo · Senin–Sabtu 08.00–17.00</p>
  </div>
</div>'''


def footer(base):
    city_links = "".join(f'<a href="/{s}/">Jasa arsitek {esc(n)}</a>' for s, n in CITY_LINKS)
    return f'''<footer class="ft">
  <div class="wrap ft-top">
    <p class="ft-tag">Masa depan yang cerah, dimulai dari rumah yang <span class="serif">tenang</span><span class="dot">.</span></p>
    {btn_wa("Konsultasi gratis", "konsultasi")}
  </div>
  <div class="ft-cols">
    <div class="ft-col ft-brand">
      <a class="hd-logo" href="{'#beranda' if base == '' else '/'}" aria-label="Moona Architect" style="color:#fff"><svg aria-hidden="true" style="width:52px;height:27px;fill:var(--blue)"><use href="#i-mark"/></svg><span>Moona <small>Architect</small></span></a>
      <p>Studio arsitek dan workshop furniture. Berdiri 2020 di Situbondo, fokus melayani keluarga di Tapal Kuda.</p>
      <div class="ft-social">
        <a href="{FORM}" data-wa="konsultasi" target="_blank" rel="noopener" aria-label="WhatsApp"><svg aria-hidden="true"><use href="#i-wa"/></svg></a>
        <a href="https://www.instagram.com/moona_arch/" target="_blank" rel="noopener" aria-label="Instagram" data-social="instagram"><svg aria-hidden="true"><use href="#i-ig"/></svg></a>
        <a href="https://www.tiktok.com/@moona__architect" target="_blank" rel="noopener" aria-label="TikTok" data-social="tiktok"><svg aria-hidden="true"><use href="#i-tt"/></svg></a>
      </div>
    </div>
    <div class="ft-col">
      <h3>Layanan</h3>
      <a href="/desain-interior-rumah/">Desain interior rumah</a>
      <a href="/desain-eksterior-fasad/">Desain eksterior &amp; fasad</a>
      <a href="/kitchen-set-custom/">Kitchen set custom</a>
      <a href="{base}#layanan">Lemari &amp; wardrobe</a>
      <a href="{base}#layanan">Renovasi rumah</a>
    </div>
    <div class="ft-col">
      <h3>Area layanan</h3>
      {city_links}
      <small>Juga Banyuwangi, Probolinggo &amp; luar kota</small>
    </div>
    <div class="ft-col">
      <h3>Moona</h3>
      <a href="{base}#tentang">Tentang</a>
      <a href="{base}#proses">Proses kerja</a>
      <a href="{base}#tim">Tim &amp; workshop</a>
      <a href="{base}#portofolio">Portfolio</a>
      <a href="{base}#garansi">Garansi 1 tahun</a>
      <a href="{base}#faq">FAQ</a>
    </div>
    <div class="ft-col">
      <h3>Hubungi kami</h3>
      <a href="{FORM}" data-wa="konsultasi" target="_blank" rel="noopener">WhatsApp {PHONE_TXT}</a>
      <a href="mailto:{EMAIL}">{EMAIL}</a>
      <a href="{MAP_SBO}" target="_blank" rel="noopener">Jl. Tembus Baru, Sumber Kolak, Panarukan, Situbondo</a>
      <a href="{MAP_MLG}" target="_blank" rel="noopener">Jl. Raya Gondowangi, Wagir, Malang</a>
      <span>Senin–Sabtu, 08.00–17.00 WIB</span>
    </div>
  </div>
  <div class="ft-giant" aria-hidden="true" data-draw><svg viewBox="130 90 1750 906"><path pathLength="1" d="M136 96H356V322H1524V989H1307V539H942V988H723V539H356V989H136Z"/><circle class="d" cx="1733" cy="850" r="140"/></svg></div>
  <div class="ft-bot">
    <span>© {YEAR} Moona Architect &amp; Interior. Studio arsitek &amp; workshop furniture.</span>
    <a href="#main" data-top>Kembali ke atas ↑</a>
  </div>
</footer>

<nav class="dock" data-dock aria-label="Kontak cepat">
  <span class="dock-av" aria-hidden="true"><svg><use href="#i-mark"/></svg></span>
  <span class="dock-txt"><strong>Konsultasi gratis</strong><span>Tim arsitek datang ke lokasi</span></span>
  <a class="dock-call" href="tel:{PHONE}" data-track="telepon" aria-label="Telepon Moona"><svg aria-hidden="true"><use href="#i-tel"/></svg><span>Telepon</span></a>
  <a class="dock-wa" href="{FORM}" data-wa="konsultasi" target="_blank" rel="noopener"><svg aria-hidden="true"><use href="#i-wa"/></svg><span>Konsultasi</span></a>
</nav>

<div class="lb" id="lb" role="dialog" aria-modal="true" aria-labelledby="lb-title" aria-hidden="true" data-lenis-prevent>
  <div class="lb-top"><span class="lb-count" id="lb-count"></span><button class="lb-btn" type="button" data-lb-close aria-label="Tutup galeri"><svg aria-hidden="true"><use href="#i-close"/></svg></button></div>
  <div class="lb-stage" id="lb-stage">
    <button class="lb-btn lb-prev" type="button" data-lb-prev aria-label="Foto sebelumnya"><svg aria-hidden="true"><use href="#i-left"/></svg></button>
    <figure class="lb-fig"><img id="lb-img" alt="" /></figure>
    <button class="lb-btn lb-next" type="button" data-lb-next aria-label="Foto berikutnya"><svg aria-hidden="true"><use href="#i-right"/></svg></button>
  </div>
  <div class="lb-thumbs" id="lb-thumbs"></div>
  <div class="lb-foot"><div><h3 id="lb-title"></h3><p id="lb-meta"></p></div>{btn_wa("Mau yang seperti ini? Konsultasi gratis", "proyek", "btn btn--blue", ' id="lb-wa"')}</div>
</div>
<div class="cur" id="cur" aria-hidden="true"><span>Lihat</span></div>'''


MARQUEE = '''<div class="mq" data-mq aria-hidden="true">
  <div class="mq-track">
    <div class="mq-group">''' + "".join(
    f'<span class="mq-item">{t} <svg class="mq-sep"><use href="#i-mark"/></svg></span>' for t in
    ["Desain Interior", "Desain Eksterior", "Kitchen Set", "Wardrobe", "Renovasi Rumah",
     '<span class="serif">Situbondo</span>', '<span class="serif">Bondowoso</span>', '<span class="serif">Jember</span>',
     '<span class="serif">Banyuwangi</span>', '<span class="serif">Probolinggo</span>']) + '''</div>
  </div>
</div>'''


# ---------------------------------------------------------------- kartu proyek

def pj_card(p, eager=False):
    im = p["imgs"][0]
    n = len(p["imgs"])
    return f'''      <article class="pj" data-cat="{p["cat"]}" data-reveal>
        <button class="pj-media" type="button" data-open="{p["id"]}" data-cursor aria-label="Buka galeri {esc(p["name"])}, {n} foto">
          <img src="{im["sm"]}" srcset="{srcset(im)}" sizes="(max-width: 639px) 92vw, (max-width: 1099px) 46vw, 30vw" width="{im["ws"]}" height="{im["hs"]}" alt="{esc(im["alt"])}" loading="{"eager" if eager else "lazy"}" decoding="async" />
          <span class="pj-tag">{esc(p["tag"])}</span>
          <span class="pj-count"><svg aria-hidden="true"><use href="#i-cam"/></svg>{n}</span>
        </button>
        <div class="pj-body">
          <span class="pj-place"><svg aria-hidden="true"><use href="#i-pin"/></svg>{esc(p["place"])}</span>
          <h3>{esc(p["name"])}<span>{esc(p["desc"])}</span></h3>
          <p class="pj-meta">{esc(p["detail"])}</p>
        </div>
      </article>'''


def sc_card(p, i):
    im = p["imgs"][p.get("cover", 0)]
    ar = round(im["w"] / im["h"], 3)
    return f'''        <article class="sc" style="--ar:{ar}">
          <button class="sc-media" type="button" data-open="{p["id"]}" data-start="{p.get("cover", 0)}" data-cursor aria-label="{esc(p["tag"])} · {len(p["imgs"])} foto, buka galeri {esc(p["name"])}">
            <img src="{im["sm"]}" srcset="{srcset(im)}" sizes="(max-width: 899px) 80vw, calc({ar} * 54vh)" width="{im["w"]}" height="{im["h"]}" alt="{esc(im["alt"])}" loading="lazy" decoding="async" />
            <span class="sc-pill">{esc(p["tag"])} · {len(p["imgs"])} foto</span>
          </button>
          <div class="sc-info"><span class="sc-num">{i:02d}</span><h3>{esc(p["name"])}</h3><p>{esc(p["desc"])} · {esc(p["place"])}</p></div>
        </article>'''


def gallery_json(projects):
    data = {p["id"]: {"t": p["title"], "m": p["meta"], "p": [[im["full"], im["alt"], im["sm"]] for im in p["imgs"]]}
            for p in projects}
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def faq_html(faqs, first_open=True):
    return "\n".join(
        f'''      <details class="faq-item"{" open" if (i == 0 and first_open) else ""}>
        <summary>{esc(q)}<span class="faq-ico" aria-hidden="true"></span></summary>
        <div class="faq-body"><p>{esc(a)}</p></div>
      </details>''' for i, (q, a) in enumerate(faqs))


# ---------------------------------------------------------------- beranda

def put(s, name, content):
    pat = re.compile(rf"(<!-- BUILD:{name} -->)(.*?)(<!-- /BUILD:{name} -->)", re.S)
    if not pat.search(s):
        raise SystemExit(f"Penanda BUILD:{name} tidak ditemukan di index.html")
    return pat.sub(lambda m: m.group(1) + "\n" + content + "\n" + m.group(3), s, count=1)


def build_home(cats, projects, faqs):
    path = os.path.join(ROOT, "index.html")
    with open(path, encoding="utf-8") as f:
        s = f.read()
    featured = sorted((p for p in projects if p.get("featured")), key=lambda p: p["featured"])
    show = "\n".join(sc_card(p, i + 1) for i, p in enumerate(featured))
    show += f'''
        <a class="sc-end" href="#semua-proyek"><strong>Lihat semua {len(projects)} proyek</strong><span class="ic"><svg aria-hidden="true" style="width:22px;height:22px"><use href="#i-arrow"/></svg></span></a>'''
    counts = {c["id"]: sum(1 for p in projects if p["cat"] == c["id"]) for c in cats}
    filters = [f'        <button class="filter is-active" type="button" data-filter="all" aria-pressed="true">Semua <sup>{len(projects)}</sup></button>']
    filters += [f'        <button class="filter" type="button" data-filter="{c["id"]}" aria-pressed="false">{esc(c["label"])} <sup>{counts[c["id"]]}</sup></button>'
                for c in cats if counts[c["id"]]]
    s = put(s, "sprite", SPRITE)
    s = put(s, "header", header(""))
    s = put(s, "footer", footer(""))
    s = put(s, "showcase", show)
    s = put(s, "filters", "\n".join(filters))
    s = put(s, "grid", "\n".join(pj_card(p) for p in projects))
    s = put(s, "faq", faq_html(faqs))
    s = re.sub(r'(<script type="application/json" id="pj-data">).*?(</script>)',
               lambda m: m.group(1) + gallery_json(projects) + m.group(2), s, count=1, flags=re.S)
    with open(path, "w", encoding="utf-8") as f:
        f.write(s)
    print(f"index.html: {len(projects)} proyek, {len(featured)} proyek pilihan, {len(faqs)} FAQ")


# ---------------------------------------------------------------- halaman SEO

STEPS = [
    ("Konsultasi & survei lokasi", "Tim arsitek datang ke rumahmu, gratis. Kami ukur ruangan dan dengarkan kebutuhan keluarga."),
    ("Desain & 3D rendering", "Ide dan referensimu jadi gambar kerja, material board, dan 3D rendering. Revisi sampai cocok."),
    ("Produksi & eksekusi", "Furniture diproduksi di workshop Moona sendiri. Tim eksekusi Moona kerja langsung di lokasi."),
    ("Instalasi & serah kunci", "Pemasangan, finishing, dan QC bersama klien. Garansi pengerjaan 1 tahun."),
]


def build_page(page, projects, faqs):
    slug = page["slug"]
    url = f"{SITE}/{slug}/"
    own = [p for p in projects if page["filter"](p)]
    extra = []
    if "fallback" in page:
        extra = [p for p in projects if page["fallback"](p) and p not in own][: max(0, 9 - len(own))]
    hero = next((im for p in projects for im in p["imgs"] if f"/{page['hero']}." in im["full"]), projects[0]["imgs"][0])
    sel_faq = [faqs[i] for i in page["faq"] if i < len(faqs)]
    title_h1 = cap(page["h1"])

    crumbs = [("Beranda", f"{SITE}/"), (title_h1, url)]
    ld = [
        {
            "@context": "https://schema.org", "@type": "Service",
            "name": title_h1, "url": url, "description": page["desc"],
            "provider": {"@id": f"{SITE}/#bisnis"},
            "areaServed": ([{"@type": "City", "name": page["city"]}] if page["kind"] == "kota" else
                           [{"@type": "City", "name": c} for c in ("Situbondo", "Bondowoso", "Jember", "Banyuwangi", "Probolinggo")]),
        },
        {
            "@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(crumbs)],
        },
        {
            "@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in sel_faq],
        },
        {
            "@context": "https://schema.org", "@type": "HomeAndConstructionBusiness", "@id": f"{SITE}/#bisnis",
            "name": "Moona Architect", "url": f"{SITE}/", "telephone": PHONE_TXT.replace(" ", "-"),
            "image": f"{SITE}/assets/og-image.jpg",
            "address": {"@type": "PostalAddress", "streetAddress": "Jl. Tembus Baru, Sumber Kolak",
                        "addressLocality": "Panarukan, Situbondo", "addressRegion": "Jawa Timur", "addressCountry": "ID"},
        },
    ]
    proj_head = (f"Proyek Moona di {page['city']}" if page["kind"] == "kota" else "Proyek yang sudah kami kerjakan")
    proj_html = ""
    if own:
        proj_html += f'''    <div class="works-head">
      <div><span class="eyebrow" data-reveal>Portfolio</span><h2 class="h-lg" data-split style="margin-top:18px">{esc(proj_head)}<span class="dot">.</span></h2></div>
      <p class="lede" data-reveal>{len(own)} proyek. Ketuk foto untuk melihat galeri lengkap.</p>
    </div>
    <div class="works-grid">
{chr(10).join(pj_card(p) for p in own)}
    </div>
'''
    if extra:
        proj_html += f'''    <div class="works-head"{' style="margin-top:clamp(72px,9vw,140px)"' if own else ''}>
      <div><span class="eyebrow" data-reveal>Portfolio</span><h2 class="h-lg" data-split style="margin-top:18px">{"Contoh proyek lainnya" if own else "Contoh proyek tim Moona"}<span class="dot">.</span></h2></div>
      <p class="lede" data-reveal>{esc(page.get("more_note", ""))}</p>
    </div>
    <div class="works-grid">
{chr(10).join(pj_card(p) for p in extra)}
    </div>
'''
    shown = own + extra
    others = [(s, n) for s, n in CITY_LINKS if s != slug]
    svc = [(s, n) for s, n in SERVICE_LINKS if s != slug]
    steps_html = "".join(f"<li data-reveal style=\"--d:{i * .08:.2f}s\"><strong>{esc(t)}</strong><span>{esc(d)}</span></li>" for i, (t, d) in enumerate(STEPS))
    intro_html = "\n".join(f"      <p data-reveal>{esc(t)}</p>" for t in page["intro"])
    extra_cta = ""
    if page.get("extra_cta"):
        h, t = page["extra_cta"]
        extra_cta = f'<div data-reveal><a class="btn btn--line-dark" href="{h}">{esc(t)} <span class="ic ic-arrow"><svg aria-hidden="true"><use href="#i-arrow"/></svg></span></a></div>'
    links_city = "".join(f'<a href="/{s}/">Jasa arsitek {esc(n)}</a>' for s, n in others)
    links_svc = "".join(f'<a href="/{s}/">{esc(n)}</a>' for s, n in svc)

    return f'''<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
<title>{esc(page["title"])}</title>
<meta name="description" content="{esc(page["desc"])}" />
<link rel="canonical" href="{url}" />
<meta name="theme-color" content="#0A1222" />
<meta name="robots" content="index, follow, max-image-preview:large" />
<link rel="icon" href="/favicon.ico" sizes="32x32" />
<link rel="icon" href="/favicon.svg" type="image/svg+xml" />
<link rel="apple-touch-icon" href="/apple-touch-icon.png" />
<link rel="manifest" href="/site.webmanifest" />
<meta property="og:type" content="website" />
<meta property="og:locale" content="id_ID" />
<meta property="og:site_name" content="Moona Architect" />
<meta property="og:url" content="{url}" />
<meta property="og:title" content="{esc(page["title"])}" />
<meta property="og:description" content="{esc(page["desc"])}" />
<meta property="og:image" content="{SITE}{hero["full"]}" />
<meta name="twitter:card" content="summary_large_image" />
<link rel="preload" as="image" imagesrcset="{srcset(hero)}" imagesizes="100vw" fetchpriority="high" />
<link rel="preload" href="/assets/fonts/plus-jakarta-sans-latin.woff2" as="font" type="font/woff2" crossorigin />
<link rel="preload" href="/assets/fonts/instrument-serif-latin-italic.woff2" as="font" type="font/woff2" crossorigin />
<link rel="stylesheet" href="/assets/css/moona.css?v={VERSION}" />
<script>document.documentElement.classList.add('js');document.addEventListener('DOMContentLoaded',function(){{if(!window.MOONA)document.documentElement.classList.remove('js')}})</script>
{GTAG}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<a class="skip" href="#main">Langsung ke konten</a>
{SPRITE}
{header("/")}

<main id="main">
<section class="pg-hero">
  <div class="pg-hero-bg"><img src="{hero["sm"]}" srcset="{srcset(hero)}" sizes="100vw" width="{hero["w"]}" height="{hero["h"]}" alt="{esc(hero["alt"])}" fetchpriority="high" decoding="async" /></div>
  <div class="wrap">
    <nav class="crumb" aria-label="Breadcrumb"><a href="/">Beranda</a><span>/</span><span>{esc(title_h1)}</span></nav>
    <h1 class="hero-words">{split_words(title_h1)}</h1>
    <p class="lede hero-rise" style="--d:.35s">{esc(page["lede"])}</p>
    <div class="ctas hero-rise" style="--d:.5s">
      {btn_wa("Konsultasi gratis", "konsultasi")}
      <a class="btn btn--line" href="#proyek">Lihat proyek <span class="ic ic-arrow"><svg aria-hidden="true"><use href="#i-arrow"/></svg></span></a>
    </div>
  </div>
</section>

{MARQUEE}

<section class="sec sec--paper cols">
  <div class="wrap pg-intro">
    <div class="prose">
      <span class="eyebrow" data-reveal>Kenapa Moona</span>
      <h2 class="h-lg" data-split>Arsitek dan workshop <span class="serif">satu atap</span><span class="dot">.</span></h2>
{intro_html}
      {extra_cta}
    </div>
    <ul class="facts">
      <li data-reveal><strong>Konsultasi gratis</strong><span>Tim arsitek datang ke lokasi</span></li>
      <li data-reveal style="--d:.08s"><strong>Workshop sendiri</strong><span>Furniture diproduksi di Situbondo</span></li>
      <li data-reveal style="--d:.16s"><strong>Biaya dikunci</strong><span>Setelah desain disetujui</span></li>
      <li data-reveal style="--d:.24s"><strong>Garansi 1 tahun</strong><span>Untuk pengerjaan &amp; instalasi</span></li>
    </ul>
  </div>
</section>

<section class="sec sec--white" id="proyek">
  <div class="wrap">
{proj_html}  </div>
</section>

<section class="sec sec--ink grain">
  <div class="wrap">
    <div class="sec-head"><span class="eyebrow" data-reveal>Proses kerja</span><h2 class="h-lg" data-split>Empat langkah, dari konsultasi sampai <span class="serif">serah kunci</span><span class="dot">.</span></h2></div>
    <ol class="steps">{steps_html}</ol>
  </div>
</section>

<section class="sec sec--paper faq">
  <div class="wrap faq-grid">
    <div class="faq-side">
      <span class="eyebrow" data-reveal>FAQ</span>
      <h2 class="h-lg" data-split>Pertanyaan yang sering <span class="serif">ditanyakan</span><span class="dot">.</span></h2>
      <div data-reveal><a class="btn btn--line-dark" href="{FORM}" data-wa="tanya" target="_blank" rel="noopener">Tanya langsung <span class="ic ic-arrow"><svg aria-hidden="true"><use href="#i-arrow"/></svg></span></a></div>
    </div>
    <div class="faq-list" data-faq>
{faq_html(sel_faq)}
    </div>
  </div>
</section>

<section class="sec sec--paper" style="padding-top:0">
  <div class="wrap">
    <div class="cta-box" data-reveal>
      <span class="eyebrow eyebrow--light">Konsultasi gratis</span>
      <h2 class="h-lg">Siap mulai merancang rumahmu?</h2>
      <p>Ceritakan kebutuhan dan budget kamu. Tim arsitek Moona akan menjadwalkan survei lokasi gratis.</p>
      <div class="ctas">{btn_wa("Isi form konsultasi", "konsultasi", "btn btn--light")}<a class="btn btn--line" href="tel:{PHONE}" data-track="telepon">{PHONE_TXT} <span class="ic"><svg aria-hidden="true"><use href="#i-tel"/></svg></span></a></div>
    </div>
    <div class="xlinks">
      <div><h3>Area layanan</h3>{links_city}<span class="xl-note">Juga melayani Banyuwangi, Probolinggo, Jawa Timur, dan luar kota.</span></div>
      <div><h3>Layanan lain</h3>{links_svc}</div>
    </div>
  </div>
</section>
</main>

{footer("/")}

<script type="application/json" id="pj-data">{gallery_json(shown)}</script>
<script src="/assets/js/moona.js?v={VERSION}" defer></script>
</body>
</html>
'''


def write_sitemap():
    urls = [f"{SITE}/"] + [f"{SITE}/{p['slug']}/" for p in PAGES]
    body = "\n".join(f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>" for u in urls)
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n')


def main():
    cats, projects, faqs = load()
    assert projects and faqs, "data portfolio/FAQ kosong"
    build_home(cats, projects, faqs)
    for page in PAGES:
        out = os.path.join(ROOT, page["slug"])
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
            f.write(build_page(page, projects, faqs))
        n = sum(1 for p in projects if page["filter"](p))
        print(f"{page['slug']}: {n} proyek")
    write_sitemap()


if __name__ == "__main__":
    main()
