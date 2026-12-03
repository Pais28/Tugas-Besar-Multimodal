// =============================================================
//  Template Proyek Akhir Multimodal (Typst)
//  IF25-40304 · Pembelajaran Mesin Multimodal · ITERA
//
//  Dua pintu masuk:
//    #show: instruksi.with(...)     dokumen instruksi milestone (dosen)
//    #show: deliverable.with(...)   templat yang diisi kelompok
//  Palet: Catppuccin Latte (sama dengan situs kuliah dan TOR).
//  Kompilasi: typst compile --root proyek <berkas>.typ   (lihat build.sh)
// =============================================================
#import "data.typ": *

// ── Palet ────────────────────────────────────────────────────
#let c-base = rgb("#eff1f5")
#let c-mantle = rgb("#e6e9ef")
#let c-surface = rgb("#ccd0da")
#let c-overlay = rgb("#8c8fa1")
#let c-text = rgb("#2f3247")
#let c-sub = rgb("#5c5f77")
#let c-blue = rgb("#1e66f5")
#let c-mauve = rgb("#8839ef")
#let c-teal = rgb("#179299")
#let c-green = rgb("#40a02b")
#let c-peach = rgb("#fe640b")
#let c-maroon = rgb("#e64553")

// ── Fonta: Plus Jakarta Sans dibundel di _shared/fonts (OFL); build.sh memakai --font-path ──
#let f-sans = ("Plus Jakarta Sans",)
#let f-serif = ("Libertinus Serif", "New Computer Modern")
#let f-mono = ("DejaVu Sans Mono",)

// ── Aset ─────────────────────────────────────────────────────
#let logo-itera(h: 1.5cm) = image("assets/logo-itera.png", height: h)
#let logo-dikti(h: 1.5cm) = image("assets/logo-dikti.svg", height: h)

// ── Komponen kecil ───────────────────────────────────────────

/// Kotak sorotan dengan garis kiri berwarna.
#let callout(judul, warna: c-blue, body) = block(
  width: 100%,
  breakable: false,
  inset: (left: 12pt, right: 12pt, y: 9pt),
  radius: (right: 5pt),
  fill: warna.lighten(90%),
  stroke: (left: 3pt + warna),
  above: 1.1em,
  below: 1.1em,
)[
  #text(font: f-sans, weight: "bold", size: 9.5pt, fill: warna)[#judul]
  #v(2pt)
  #set text(size: 10pt)
  #body
]

#let info(judul, body) = callout(judul, warna: c-blue, body)
#let peringatan(judul, body) = callout(judul, warna: c-peach, body)
#let sukses(judul, body) = callout(judul, warna: c-green, body)
#let catatan(judul, body) = callout(judul, warna: c-mauve, body)

/// Kotak centang kosong untuk daftar periksa.
#let kotak = box(
  width: 0.85em,
  height: 0.85em,
  stroke: 0.9pt + c-overlay,
  radius: 2pt,
  baseline: 15%,
)

#let checklist(..butir) = {
  set par(justify: false)
  grid(
    columns: (auto, 1fr),
    column-gutter: 8pt,
    row-gutter: 7pt,
    ..butir.pos().map(b => (kotak, b)).flatten(),
  )
}

/// Teks pengisi yang harus diganti kelompok. Ungu agar mudah terlihat.
#let isi(body) = text(fill: c-mauve, style: "italic")[⟦#body⟧]

/// Label kecil huruf kapital berjarak (eyebrow).
#let eyebrow(body) = text(
  font: f-sans,
  size: 8.5pt,
  weight: "bold",
  tracking: 1.4pt,
  fill: c-blue,
)[#upper(body)]

/// Chip berwarna.
#let chip(body, warna: c-blue) = box(
  inset: (x: 7pt, y: 3pt),
  radius: 20pt,
  fill: warna.lighten(86%),
  stroke: 0.6pt + warna.lighten(40%),
)[#text(font: f-sans, size: 8pt, weight: "bold", fill: warna)[#body]]

/// Strip tahapan proyek dengan satu tahap disorot.
#let strip-tahap(aktif) = {
  let idx = tahap.position(t => t.kunci == aktif)
  let n = tahap.len()
  let node(i, t) = {
    let selesai = i < idx
    let kini = i == idx
    let warna = if kini { c-blue } else if selesai { c-teal } else { c-overlay }
    align(center)[
      #box(
        width: 1.6cm,
        height: 0.62cm,
        radius: 20pt,
        fill: if kini { c-blue } else if selesai { c-teal.lighten(82%) } else { c-base },
        stroke: 0.9pt + warna,
      )[#align(center + horizon)[#text(
        font: f-sans,
        size: 7.5pt,
        weight: "bold",
        fill: if kini { white } else { warna },
      )[#t.label]]]
      #v(-2pt)
      #text(font: f-sans, size: 6.8pt, fill: if kini { c-blue } else { c-sub })[#t.pertemuan]
    ]
  }
  block(width: 100%, above: 0.9em, below: 0.9em)[
    #grid(
      columns: (1fr,) * n,
      ..tahap.enumerate().map(((i, t)) => node(i, t)),
    )
  ]
}

/// Tabel rubrik milestone (dipakai di semua instruksi M0–M4).
#let tabel-rubrik-milestone() = {
  set text(size: 8.8pt)
  table(
    columns: (2.6cm, 1.9cm, 2.7cm, 2.6cm, 1fr),
    inset: 6pt,
    stroke: (x, y) => (bottom: 0.5pt + c-surface),
    fill: (x, y) => if y == 0 { c-mantle } else { none },
    table.header(
      ..([Kriteria], [Tingkat 0], [Tingkat 1], [Tingkat 2], [Tingkat 3]).map(h => text(
        font: f-sans,
        weight: "bold",
        fill: c-blue,
      )[#h]),
    ),
    ..rubrik-milestone.map(r => (text(weight: "semibold")[#r.at(0)], ..r.slice(1))).flatten(),
  )
  v(2pt)
  text(size: 8.8pt, fill: c-sub)[Empat skor dijumlahkan (maksimum 12), lalu dikonversi proporsional menjadi 5 poin.]
}

/// Tabel peran dan tugasnya pada satu milestone.
#let tabel-peran-milestone(kunci) = {
  let m = milestone.at(kunci)
  set text(size: 9.5pt)
  table(
    columns: (0.7cm, 4.6cm, 1fr),
    inset: 6pt,
    stroke: (x, y) => (bottom: 0.5pt + c-surface),
    fill: (x, y) => if y == 0 { c-mantle } else { none },
    table.header(..([\#], [Peran], [Patokan kontribusi pada #m.kode]).map(h => text(
      font: f-sans,
      weight: "bold",
      fill: c-blue,
    )[#h])),
    ..peran.enumerate().map(((i, p)) => (str(p.no), text(weight: "semibold")[#p.nama], m.peran.at(i))).flatten(),
  )
}

/// Tabel data kosong untuk diisi: kepala + n baris kosong.
#let tabel-isian(kepala, baris: 3, lebar: auto) = {
  set text(size: 9.5pt)
  table(
    columns: if lebar == auto { (1fr,) * kepala.len() } else { lebar },
    rows: (auto,) + (0.8cm,) * baris,
    inset: 7pt,
    stroke: 0.5pt + c-surface,
    fill: (x, y) => if y == 0 { c-mantle } else { none },
    table.header(..kepala.map(h => text(font: f-sans, weight: "bold", fill: c-blue, size: 8.8pt)[#h])),
    ..range(baris * kepala.len()).map(_ => []),
  )
}

/// Blok kode.
#let kode(body) = block(
  width: 100%,
  fill: c-mantle,
  stroke: 0.6pt + c-surface,
  radius: 5pt,
  inset: 9pt,
  above: 0.9em,
  below: 0.9em,
  breakable: false,
)[#set text(font: f-mono, size: 8.5pt); #set par(justify: false); #body]

// ── Metadata dokumen ─────────────────────────────────────────
#let meta-kv(k, v) = (
  text(font: f-sans, size: 7.5pt, weight: "bold", tracking: 0.8pt, fill: c-overlay)[#upper(k)],
  text(size: 9.5pt, fill: c-text)[#v],
)

// ── Pengaturan dasar halaman ─────────────────────────────────
#let base(
  kode-m: "",
  label-doc: "",
  judul: "",
  doc,
) = {
  set document(title: judul, author: kursus.dosen)
  set page(
    paper: "a4",
    margin: (x: 2.2cm, top: 2.9cm, bottom: 2.3cm),
    fill: white,
    header: context {
      if counter(page).get().first() > 1 [
        #set text(font: f-sans, size: 8pt, fill: c-sub)
        #grid(
          columns: (auto, 1fr, auto),
          column-gutter: 8pt,
          align: horizon,
          logo-itera(h: 0.75cm),
          [#text(weight: "bold", fill: c-text)[#kursus.kode] · #kursus.judul],
          align(right)[#chip(kode-m) #h(4pt) #label-doc],
        )
        #v(-4pt)
        #line(length: 100%, stroke: 0.5pt + c-surface)
      ]
    },
    header-ascent: 14pt,
    footer: context {
      set text(font: f-sans, size: 8pt, fill: c-overlay)
      line(length: 100%, stroke: 0.5pt + c-surface)
      v(-2pt)
      grid(
        columns: (1fr, auto),
        [#kursus.institusi · #kursus.prodi],
        [#counter(page).display() / #counter(page).final().first()],
      )
    },
  )
  set text(font: f-serif, size: 10.5pt, lang: "id", fill: c-text)
  set par(justify: true, leading: 0.68em, spacing: 0.95em)
  set heading(numbering: "1.1")
  show heading: set text(font: f-sans, fill: c-text)
  show heading.where(level: 1): it => {
    v(0.9em, weak: true)
    block(sticky: true, below: 0.7em)[
      #text(size: 14pt, weight: "bold", fill: c-blue)[#if it.numbering != none [#counter(heading).display() #h(5pt)]#it.body]
      #v(-6pt)
      #line(length: 2.2cm, stroke: 2pt + c-blue)
    ]
  }
  show heading.where(level: 2): it => {
    v(0.6em, weak: true)
    block(sticky: true, below: 0.5em)[
      #text(size: 11.5pt, weight: "bold")[#if it.numbering != none [#counter(heading).display() #h(4pt)]#it.body]
    ]
  }
  show heading.where(level: 3): it => block(sticky: true, above: 0.8em, below: 0.4em)[
    #text(size: 10pt, weight: "bold", fill: c-teal)[#it.body]
  ]
  show raw: set text(font: f-mono, size: 0.88em)
  show raw.where(block: false): it => box(
    fill: c-mantle,
    inset: (x: 3pt),
    outset: (y: 3pt),
    radius: 3pt,
  )[#it]
  show link: set text(fill: c-blue)
  show emph: set text(style: "italic")
  set list(marker: text(fill: c-blue)[•], indent: 4pt, body-indent: 6pt)
  set enum(numbering: n => text(font: f-sans, weight: "bold", size: 9pt, fill: c-blue)[#n.], indent: 4pt, body-indent: 6pt)
  set table(stroke: 0.5pt + c-surface)
  show table: set par(justify: false)
  doc
}

// ── Blok judul halaman pertama ───────────────────────────────
#let blok-judul(
  eyebrow-teks,
  judul,
  subjudul,
  meta,
  kode-m: none,
  aktif: none,
  kompak: false,
) = {
  if kompak {
    grid(
      columns: (auto, 1fr, auto),
      column-gutter: 14pt,
      align: horizon,
      logo-itera(h: 1.45cm),
      [
        #eyebrow(eyebrow-teks)
        #v(-0.1cm)
        #text(font: f-sans, size: 18pt, weight: "bold", fill: c-text)[#judul]
        #if subjudul != none [
          #v(-0.25cm)
          #text(font: f-sans, size: 10pt, fill: c-sub)[#subjudul]
        ]
      ],
      logo-dikti(h: 1.35cm),
    )
    v(0.1cm)
    line(length: 100%, stroke: 0.6pt + c-surface)
    v(0.15cm)
    block(width: 100%, fill: c-mantle, radius: 5pt, inset: (x: 10pt, y: 6pt))[
      #set par(justify: false, leading: 0.5em)
      #for (k, v) in meta [
        #text(font: f-sans, size: 6.8pt, weight: "bold", tracking: 0.6pt, fill: c-overlay)[#upper(k)]
        #text(size: 9pt, fill: c-text)[#v]
        #h(12pt)
      ]
    ]
    v(0.1cm)
    return
  }
  grid(
    columns: (auto, 1fr, auto),
    align: horizon,
    logo-itera(h: 1.9cm),
    [],
    logo-dikti(h: 1.75cm),
  )
  v(0.2cm)
  line(length: 100%, stroke: 0.6pt + c-surface)
  v(0.5cm)
  eyebrow(eyebrow-teks)
  v(0.15cm)
  par(justify: false, leading: 0.5em, text(font: f-sans, size: 23pt, weight: "bold", fill: c-text)[#judul])
  if subjudul != none {
    v(0.1cm)
    text(font: f-sans, size: 12pt, fill: c-sub)[#subjudul]
  }
  v(0.45cm)
  block(
    width: 100%,
    fill: c-mantle,
    radius: 7pt,
    inset: (x: 14pt, y: 11pt),
    stroke: 0.6pt + c-surface,
  )[
    #set par(justify: false)
    #grid(
      columns: (auto, 1fr, auto, 1fr),
      column-gutter: 10pt,
      row-gutter: 7pt,
      ..meta.map(((k, v)) => meta-kv(k, v)).flatten(),
    )
  ]
  if aktif != none { strip-tahap(aktif) }
  v(0.2cm)
}

// ── Pintu masuk 1: dokumen instruksi ─────────────────────────
#let instruksi(
  kunci: "m0",
  judul: "",
  subjudul: none,
  label: "Instruksi deliverable",
  tenggat: none,
  doc,
) = {
  let m = milestone.at(kunci, default: none)
  let kode-m = if m != none { m.kode } else { upper(kunci) }
  show: base.with(kode-m: kode-m, label-doc: label, judul: judul)
  blok-judul(
    "Proyek akhir · " + label,
    judul,
    subjudul,
    (
      ("Mata kuliah", [#kursus.kode]),
      ("Semester", kursus.semester),
      ("Dosen Pengampu", kursus.dosen),
      (
        "Dikumpulkan",
        if tenggat != none { tenggat } else if m != none { [Pertemuan #m.pertemuan] } else { [] },
      ),
    ),
    kode-m: kode-m,
    aktif: kunci,
  )
  doc
}

// ── Pintu masuk 2: templat yang diisi kelompok ───────────────
#let deliverable(
  kunci: "m0",
  judul: "",
  subjudul: none,
  label: "Templat deliverable",
  grup: (
    nomor: "NN",
    nama: "Nama kelompok",
    anggota: (
      (nama: "Nama lengkap", nim: "NIM", peran: 1),
      (nama: "Nama lengkap", nim: "NIM", peran: 2),
      (nama: "Nama lengkap", nim: "NIM", peran: 3),
      (nama: "Nama lengkap", nim: "NIM", peran: 4),
      (nama: "Nama lengkap", nim: "NIM", peran: 5),
    ),
  ),
  tampil-anggota: true,
  kompak: false,
  doc,
) = {
  let m = milestone.at(kunci, default: none)
  let kode-m = if m != none { m.kode } else { upper(kunci) }
  show: base.with(kode-m: kode-m, label-doc: [Kelompok #grup.nomor], judul: judul)
  blok-judul(
    "Kelompok " + grup.nomor + " · " + label,
    judul,
    subjudul,
    (
      ("Kelompok", [#grup.nomor · #grup.nama]),
      ("Mata kuliah", [#kursus.kode · #kursus.semester]),
      ("Dosen Pengampu", kursus.dosen),
      (
        "Tahap",
        if m != none { [#m.kode · Pertemuan #m.pertemuan] } else if kunci == "klinik" { [Klinik · Pertemuan 14] } else if kunci == "final" { [Presentasi · Pertemuan 15–16] } else { upper(kunci) },
      ),
    ),
    kode-m: kode-m,
    aktif: kunci,
    kompak: kompak,
  )
  if tampil-anggota {
    set text(size: 9pt)
    table(
      columns: (0.6cm, 1fr, 3cm, 4.6cm),
      inset: 5pt,
      stroke: (x, y) => (bottom: 0.5pt + c-surface),
      fill: (x, y) => if y == 0 { c-mantle } else { none },
      table.header(..([\#], [Nama], [NIM], [Peran]).map(h => text(
        font: f-sans,
        weight: "bold",
        fill: c-blue,
        size: 8.5pt,
      )[#h])),
      ..grup.anggota.enumerate().map(((i, a)) => (
        str(i + 1),
        a.nama,
        a.nim,
        [#a.peran · #peran.at(a.peran - 1).nama],
      )).flatten(),
    )
    v(0.2cm)
  }
  doc
}

// ── Penutup standar: atribusi dataset ────────────────────────
#let atribusi-data = callout("Atribusi data", warna: c-teal)[
  Data: SEA-VL Indonesian subset (`KORIKA-AI/sea-vl_crowdsourcing_id`), diturunkan dari SEACrowd/sea-vl_crowdsourcing,
  lisensi *CC BY-SA 4.0* (#link("https://creativecommons.org/licenses/by-sa/4.0/")[creativecommons.org/licenses/by-sa/4.0]).
  Sitasi: Cahyawijaya et al. (2025), _Crowdsource, Crawl, or Generate? Creating SEA-VL, a Multicultural Vision-Language
  Dataset for Southeast Asia_, ACL.
]

#let daftar-referensi(items) = {
  set text(size: 9pt, fill: c-sub)
  set par(justify: false)
  enum(
    numbering: n => text(font: f-mono, size: 8pt)[[#n]],
    ..items,
  )
}
