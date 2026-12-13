#!/usr/bin/env python3
"""Bangun halaman SEO per kota dan per layanan dari data yang sudah ada di index.html.

Sumber data tunggal: kartu portfolio dan FAQ di index.html. Jalankan ulang setelah
portfolio atau FAQ di beranda berubah:

    python3 tools/build_pages.py

Hasilnya folder seperti /jasa-arsitek-situbondo/index.html dan sitemap.xml.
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
TODAY = date.today().isoformat()

# Kecamatan yang termasuk kabupaten tertentu (dipakai untuk mengelompokkan proyek).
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
        "hero": "bayu-1",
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
        "hero": "asyheri-1",
    },
    {
        "slug": "kitchen-set-custom",
        "kind": "layanan",
        "title": "Kitchen Set Custom Situbondo, Jember, Bondowoso | Moona Architect",
        "desc": "Kitchen set custom sesuai layout dapur dan kebiasaan masakmu. Diproduksi di workshop Moona sendiri di Situbondo, garansi pengerjaan 1 tahun. Hitung estimasi biaya online.",
        "h1": "Kitchen set custom",
        "lede": "Kitchen set yang dibuat mengikuti layout dapur dan cara masakmu. Diproduksi 100% di workshop Moona di Situbondo dan dipasang oleh tim kami sendiri.",
        "intro": [
            "Dapur adalah pusat aktivitas keluarga. Tim arsitek Moona mengukur dapurmu, lalu menyusun layout (I, L, atau U-shape), pilihan finishing, dan hardware sebelum produksi.",
            "Material dan merek hardware kami sebutkan terbuka di halaman utama, dan setiap kitchen set mendapat garansi pengerjaan 1 tahun. Kamu juga bisa menghitung perkiraan biaya dulu lewat estimator di beranda.",
        ],
        "filter": lambda p: p["cat"] == "kitchen",
        "faq": [0, 3, 4, 5],
        "hero": "atika-1",
        "extra_cta": ("/#estimasi", "Hitung estimasi biaya kitchen set"),
    },
]

CITY_LINKS = [(p["slug"], p["city"]) for p in PAGES if p["kind"] == "kota"]
SERVICE_LINKS = [(p["slug"], p["h1"][0].upper() + p["h1"][1:]) for p in PAGES if p["kind"] == "layanan"]


def esc(s):
    return html.escape(s, quote=True)


def read_index():
    with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
        return f.read()


def parse_projects(s):
    projects = []
    for m in re.finditer(r'<article class="portf-card" data-cat="(\w+)">(.*?)</article>', s, re.S):
        cat, body = m.group(1), m.group(2)
        title = html.unescape(re.search(r"<h3>(.*?)</h3>", body, re.S).group(1).strip())
        meta = html.unescape(re.search(r'<div class="pc-meta">(.*?)</div>', body, re.S).group(1).strip())
        tag = re.search(r'<span class="pc-tag">(.*?)</span>', body)
        city = meta.split("·")[0].strip()
        imgs = re.findall(r'<img src="(assets/portfolio/[\w-]+-sm\.webp)"[^>]*?data-full="([^"]+)"', body)
        alts = re.findall(r'<img src="assets/portfolio/[\w-]+-sm\.webp"[^>]*?alt="([^"]*)"', body)
        if not imgs:
            continue
        projects.append({
            "cat": cat, "title": title, "meta": meta, "tag": html.unescape(tag.group(1)) if tag else "",
            "city": CITY_ALIASES.get(city, city), "place": city,
            "imgs": [(sm, full, html.unescape(a)) for (sm, full), a in zip(imgs, alts)],
        })
    return projects


def parse_faq(s):
    out = []
    for m in re.finditer(r'<details class="faq-item"[^>]*>\s*<summary>\s*<span>(.*?)</span>.*?<div class="faq-body">\s*<p>(.*?)</p>', s, re.S):
        out.append((html.unescape(m.group(1).strip()), html.unescape(re.sub(r"<[^>]+>", "", m.group(2)).strip())))
    return out


ICON_WA = '<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.5 14.4c-.3-.1-1.7-.8-2-.9-.3-.1-.5-.1-.7.1-.2.3-.8.9-1 1.1-.2.2-.4.2-.7.1-.3-.1-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6.1-.1.3-.3.4-.5.1-.2.2-.3.3-.5.1-.2 0-.4 0-.5 0-.1-.7-1.7-1-2.3-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.4 0 1.4 1 2.8 1.2 3 .1.2 2 3 4.8 4.2.7.3 1.2.5 1.6.6.7.2 1.3.2 1.8.1.6-.1 1.7-.7 1.9-1.3.2-.7.2-1.2.2-1.3-.1-.1-.3-.2-.5-.3M12 2C6.5 2 2 6.5 2 12c0 1.8.5 3.5 1.3 5L2 22l5.2-1.3C8.6 21.5 10.3 22 12 22c5.5 0 10-4.5 10-10S17.5 2 12 2"/></svg>'
ICON_TEL = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>'

STEPS = [
    ("Konsultasi & survei lokasi", "Tim arsitek datang ke rumahmu, gratis. Kami ukur ruangan dan dengarkan kebutuhan keluarga."),
    ("Desain & 3D rendering", "Ide dan referensimu jadi gambar kerja, material board, dan 3D rendering. Revisi sampai cocok."),
    ("Produksi & eksekusi", "Furniture diproduksi di workshop Moona sendiri. Tim eksekusi Moona kerja langsung di lokasi."),
    ("Instalasi & serah kunci", "Pemasangan, finishing, dan QC bersama klien. Garansi pengerjaan 1 tahun."),
]


def card(p, i):
    sm, full, alt = p["imgs"][0]
    data = esc(json.dumps([f for _, f, _ in p["imgs"]]))
    alts = esc(json.dumps([a for _, _, a in p["imgs"]]))
    return f'''      <button type="button" class="pj" data-photos="{data}" data-alts="{alts}" data-title="{esc(p["title"])}" data-meta="{esc(p["meta"])}">
        <img src="/{sm}" alt="{esc(alt)}" loading="{"eager" if i < 2 else "lazy"}" decoding="async" width="576" height="720" />
        {f'<span class="pj-tag">{esc(p["tag"])}</span>' if p["tag"] else ""}
        <span class="pj-count">{len(p["imgs"])} foto</span>
        <span class="pj-body"><strong>{esc(p["title"])}</strong><span>{esc(p["meta"])}</span></span>
      </button>'''


def build(page, projects, faqs):
    slug = page["slug"]
    url = f"{SITE}/{slug}/"
    own = [p for p in projects if page["filter"](p)]
    extra = []
    if "fallback" in page:
        extra = [p for p in projects if page["fallback"](p) and p not in own][: max(0, 9 - len(own))]
    hero = next((im for p in projects for im in p["imgs"] if f"/{page['hero']}." in im[1]), projects[0]["imgs"][0])
    sel_faq = [faqs[i] for i in page["faq"] if i < len(faqs)]

    crumbs = [("Beranda", f"{SITE}/"), (page["h1"][0].upper() + page["h1"][1:], url)]
    ld = [
        {
            "@context": "https://schema.org", "@type": "Service",
            "name": page["h1"][0].upper() + page["h1"][1:],
            "url": url, "description": page["desc"],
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
    grid = "\n".join(card(p, i) for i, p in enumerate(own))
    grid_extra = "\n".join(card(p, i + len(own)) for i, p in enumerate(extra))
    proj_html = ""
    if own:
        proj_html += f'''    <div class="sec-head"><h2>{esc(proj_head)}</h2><p>{len(own)} proyek. Ketuk foto untuk melihat galeri lengkap.</p></div>
    <div class="pj-grid">
{grid}
    </div>
'''
    if extra:
        proj_html += f'''    <div class="sec-head"{' style="margin-top:56px"' if own else ''}><h2>{"Contoh proyek lainnya" if own else "Contoh proyek tim Moona"}</h2><p>{esc(page.get("more_note", ""))}</p></div>
    <div class="pj-grid">
{grid_extra}
    </div>
'''
    others = [(s, n) for s, n in CITY_LINKS if s != slug]
    svc = [(s, n) for s, n in SERVICE_LINKS if s != slug]
    faq_html = "\n".join(f'''      <details class="fq"><summary>{esc(q)}</summary><p>{esc(a)}</p></details>''' for q, a in sel_faq)
    steps_html = "\n".join(f'<li><strong>{esc(t)}</strong><span>{esc(d)}</span></li>' for t, d in STEPS)
    intro_html = "\n".join(f"      <p>{esc(t)}</p>" for t in page["intro"])
    extra_cta = ""
    if page.get("extra_cta"):
        h, t = page["extra_cta"]
        extra_cta = f'<a class="btn btn-ghost" href="{h}">{esc(t)} →</a>'
    links_city = "".join(f'<a href="/{s}/">Jasa arsitek {esc(n)}</a>' for s, n in others)
    links_svc = "".join(f'<a href="/{s}/">{esc(n)}</a>' for s, n in svc)

    return f'''<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{esc(page["title"])}</title>
<meta name="description" content="{esc(page["desc"])}" />
<link rel="canonical" href="{url}" />
<meta name="theme-color" content="#0F1A2E" />
<meta name="robots" content="index, follow, max-image-preview:large" />
<link rel="icon" href="/favicon.ico" sizes="32x32" />
<link rel="icon" href="/favicon.svg" type="image/svg+xml" />
<link rel="apple-touch-icon" href="/apple-touch-icon.png" />
<meta property="og:type" content="website" />
<meta property="og:locale" content="id_ID" />
<meta property="og:site_name" content="Moona Architect" />
<meta property="og:url" content="{url}" />
<meta property="og:title" content="{esc(page["title"])}" />
<meta property="og:description" content="{esc(page["desc"])}" />
<meta property="og:image" content="{SITE}/{hero[1]}" />
<meta name="twitter:card" content="summary_large_image" />
<link rel="preload" as="image" href="/{hero[1]}" fetchpriority="high" />
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/pages.css" />
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header class="hd">
  <div class="wrap hd-in">
    <a href="/" class="hd-logo" aria-label="Moona Architect, ke beranda"><img src="/assets/moona-logo.svg" alt="Moona Architect" width="58" height="30" /></a>
    <nav class="hd-nav" aria-label="Menu">
      <a href="/">Beranda</a><a href="/#layanan">Layanan</a><a href="/#portofolio">Portfolio</a><a href="/#estimasi">Estimasi Biaya</a>
    </nav>
    <a href="{FORM}" class="btn btn-accent hd-cta" data-cta="header" target="_blank" rel="noopener">Konsultasi</a>
  </div>
</header>

<main>
<section class="hero" style="--hero:url('/{hero[1]}')">
  <div class="wrap hero-in">
    <nav class="crumb" aria-label="Breadcrumb"><a href="/">Beranda</a><span>/</span><span>{esc(crumbs[1][0])}</span></nav>
    <h1>{esc(page["h1"])}</h1>
    <p class="lede">{esc(page["lede"])}</p>
    <div class="ctas">
      <a href="{FORM}" class="btn btn-accent btn-lg" data-cta="hero" target="_blank" rel="noopener">{ICON_WA} Konsultasi gratis</a>
      <a href="#proyek" class="btn btn-line btn-lg">Lihat proyek</a>
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap two">
    <div class="prose">
      <h2>Kenapa memilih Moona</h2>
{intro_html}
      <div class="ctas-inline">{extra_cta}</div>
    </div>
    <ul class="facts">
      <li><strong>Konsultasi gratis</strong><span>Tim arsitek datang ke lokasi</span></li>
      <li><strong>Workshop sendiri</strong><span>Furniture diproduksi di Situbondo</span></li>
      <li><strong>Biaya dikunci</strong><span>Setelah desain disetujui</span></li>
      <li><strong>Garansi 1 tahun</strong><span>Untuk pengerjaan & instalasi</span></li>
    </ul>
  </div>
</section>

<section class="sec sec-tint" id="proyek">
  <div class="wrap">
{proj_html}  </div>
</section>

<section class="sec sec-dark">
  <div class="wrap">
    <div class="sec-head"><h2>Empat langkah, dari konsultasi sampai serah kunci</h2></div>
    <ol class="steps">{steps_html}</ol>
  </div>
</section>

<section class="sec">
  <div class="wrap narrow">
    <div class="sec-head"><h2>Pertanyaan yang sering ditanyakan</h2></div>
{faq_html}
  </div>
</section>

<section class="sec sec-tint">
  <div class="wrap">
    <div class="cta-box">
      <h2>Siap mulai merancang rumahmu?</h2>
      <p>Ceritakan kebutuhan dan budget kamu. Tim arsitek Moona akan menjadwalkan survei lokasi gratis.</p>
      <div class="ctas"><a href="{FORM}" class="btn btn-accent btn-lg" data-cta="penutup" target="_blank" rel="noopener">{ICON_WA} Isi form konsultasi</a><a href="tel:{PHONE}" class="btn btn-line btn-lg" data-cta="telepon">{ICON_TEL} {PHONE_TXT}</a></div>
    </div>
    <div class="xlinks">
      <div><h3>Area layanan</h3>{links_city}<span class="xl-note">Juga melayani Banyuwangi, Probolinggo, Jawa Timur, dan luar kota.</span></div>
      <div><h3>Layanan lain</h3>{links_svc}</div>
    </div>
  </div>
</section>
</main>

<footer class="ft">
  <div class="wrap ft-in">
    <div>
      <img src="/assets/moona-logo-white.svg" alt="Moona Architect" width="62" height="32" />
      <p>Studio arsitek dan workshop furniture. Berdiri 2020 di Situbondo, fokus melayani Tapal Kuda.</p>
    </div>
    <div>
      <h3>Kantor & workshop</h3>
      <p><a href="https://maps.app.goo.gl/Civ7d7GN1VoD3hoq8" target="_blank" rel="noopener">Jl. Tembus Baru, Sumber Kolak, Panarukan, Situbondo</a></p>
      <p><a href="https://maps.app.goo.gl/9Ux11D8Qz1edAzhb7" target="_blank" rel="noopener">Jl. Raya Gondowangi, Wagir, Malang</a></p>
      <p>Senin–Sabtu, 08.00–17.00 WIB</p>
    </div>
    <div>
      <h3>Kontak</h3>
      <p><a href="tel:{PHONE}">{PHONE_TXT}</a></p>
      <p><a href="mailto:hi.moonaarchitect@gmail.com">hi.moonaarchitect@gmail.com</a></p>
      <p><a href="https://www.instagram.com/moona_arch/" target="_blank" rel="noopener">Instagram</a> · <a href="https://www.tiktok.com/@moona__architect" target="_blank" rel="noopener">TikTok</a></p>
    </div>
  </div>
  <div class="wrap ft-bot">© {date.today().year} Moona Architect &amp; Interior</div>
</footer>

<nav class="mbar" aria-label="Kontak cepat">
  <a href="tel:{PHONE}" class="mb-call" data-cta="telepon">{ICON_TEL} Telepon</a>
  <a href="{FORM}" class="mb-wa" data-cta="bar-bawah" target="_blank" rel="noopener">{ICON_WA} Konsultasi</a>
</nav>

<div class="lb" id="lb" role="dialog" aria-modal="true" aria-label="Galeri proyek" hidden>
  <div class="lb-top"><span id="lb-count"></span><button type="button" class="lb-btn" id="lb-close" aria-label="Tutup galeri">✕</button></div>
  <div class="lb-stage" id="lb-stage">
    <button type="button" class="lb-btn lb-prev" id="lb-prev" aria-label="Foto sebelumnya">‹</button>
    <img id="lb-img" alt="" />
    <button type="button" class="lb-btn lb-next" id="lb-next" aria-label="Foto berikutnya">›</button>
  </div>
  <div class="lb-foot"><div><strong id="lb-title"></strong><span id="lb-meta"></span></div><a href="{FORM}" class="btn btn-accent" data-cta="galeri" target="_blank" rel="noopener">Mau yang seperti ini? Konsultasi gratis</a></div>
</div>
<script src="/assets/pages.js" defer></script>
</body>
</html>
'''


def write_sitemap():
    urls = [f"{SITE}/"] + [f"{SITE}/{p['slug']}/" for p in PAGES]
    body = "\n".join(f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod></url>" for u in urls)
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}\n</urlset>\n')


def main():
    s = read_index()
    projects, faqs = parse_projects(s), parse_faq(s)
    assert projects and faqs, "portfolio/FAQ tidak ditemukan di index.html"
    for page in PAGES:
        out = os.path.join(ROOT, page["slug"])
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
            f.write(build(page, projects, faqs))
        n = sum(1 for p in projects if page["filter"](p))
        print(f"{page['slug']}: {n} proyek")
    write_sitemap()


if __name__ == "__main__":
    main()
