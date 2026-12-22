"""Membuat peta mata kuliah di bahan-ajar.md dan halaman di folder kompetensi/ dari 02-kompetensi-dan-subkompetensi.md.

Pemakaian (dari akar repositori):
    python3 tools/buat_peta.py path/ke/02-kompetensi-dan-subkompetensi.md .

Sebelum menulis, skrip memeriksa isi 02: jumlah subkompetensi per kompetensi, kode
prasyarat, siklus, nama kembar, awalan capaian, serta panjang nama dan capaian.
Hasil pemeriksaan dicetak sebagai peringatan. Di bahan-ajar.md, skrip mengganti bagian di antara
penanda "peta:mulai" dan "peta:selesai". Bagian lain disunting dengan tangan.
Prasyarat diperiksa di sini untuk penyusun materi dan tidak ditampilkan di situs.

Tautan modul ditulis oleh skrip ini. Skrip mencari berkas modul di folder modul/ dengan pola
NN-00-*.html (NN adalah nomor kompetensi dua angka, misalnya 04-00-kualitas-uji-diagnostik.html).
Peta dan halaman kompetensi hanya menaut ke modul sebuah kompetensi, tidak ke bahan per subkompetensi.
Submodul dibuka dari dalam modulnya. Bahan tayang dinonaktifkan sementara, sehingga skrip ini tidak
menulis penanda bahan tayang.
"""
import os, re, sys, html

ref, site = sys.argv[1], sys.argv[2]
s = open(ref, encoding='utf-8').read()

# ---------------- baca 02 ----------------
comps = re.findall(r'^\| (C\d+) \| (\d+) \| (T\d) \| (.+?) \| (.+?) \| (\d+) \| ([a-z0-9-]+) \|$', s, re.M)
skills = re.findall(r'^\| (S(\d+)\.\d+) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \|$', s, re.M)
xs = re.findall(r'^\| (X\d) \| (.+?) \|$', s, re.M)
C = {c[0]: dict(code=c[0], pekan=int(c[1]), tahap=c[2], nama=c[3], capaian=c[4], n=int(c[5]), slug=c[6]) for c in comps}
S = {}
for code, cn, nama, capaian, cakupan, pre in skills:
    S[code] = dict(code=code, comp='C' + cn, nama=nama, capaian=capaian, cakupan=cakupan,
                   pre=[] if pre == 'Tidak ada' else [p.strip() for p in pre.split(',')])
X = dict(xs)

# ---------------- periksa 02 ----------------
warn = []
if not C: warn.append('tabel kompetensi di 02 tidak terbaca')
for c in C.values():
    if c['pekan'] != int(c['code'][1:]): warn.append(f"{c['code']}: pekan {c['pekan']} tidak sama dengan nomor kompetensi")
    n = sum(1 for v in S.values() if v['comp'] == c['code'])
    if n != c['n']:
        warn.append(f"{c['code']}: tabel kompetensi menyebut {c['n']} subkompetensi, rinciannya {n}")
for k, v in S.items():
    for p in v['pre']:
        if p not in S and p not in X:
            warn.append(f"{k}: prasyarat {p} tidak ada")
state = {}
def dfs(k, path):
    if state.get(k) == 2: return
    if state.get(k) == 1:
        warn.append('siklus prasyarat: ' + ' > '.join(path + [k])); return
    state[k] = 1
    for p in S[k]['pre']:
        if p in S: dfs(p, path + [k])
    state[k] = 2
for k in S: dfs(k, [])
semua = [(k, v['nama']) for k, v in S.items()] + [(k, v['nama']) for k, v in C.items()]
vistos = {}
for k, nm in semua:
    if nm.lower() in vistos: warn.append(f"nama kembar: {k} dan {vistos[nm.lower()]} ({nm})")
    vistos[nm.lower()] = k
for k, v in S.items():
    if not re.match(r'Me', v['capaian']) or re.match(r'Mampu', v['capaian']):
        warn.append(f"{k}: capaian tidak berawalan me-: {v['capaian']}")
    if len(v['capaian'].split()) > 10: warn.append(f"{k}: capaian lebih dari 10 kata ({len(v['capaian'].split())})")
    if len(v['nama'].split()) > 6 and ',' not in v['nama']: warn.append(f"{k}: nama lebih dari 6 kata ({len(v['nama'].split())})")
for k, v in C.items():
    if len(v['nama'].split()) > 6: warn.append(f"{k}: nama lebih dari 6 kata")
    if not re.match(r'Me', v['capaian']): warn.append(f"{k}: capaian tidak berawalan me-")
for k, t in [(k, v['nama'] + ' ' + v['capaian']) for k, v in {**S, **C}.items()]:
    if '—' in t or '–' in t: warn.append(f"{k}: ada tanda pisah panjang")

# ---------------- bantuan ----------------
TAHAP = [
 ("T0", "d0", "Tahap 0", "Mengapa epidemiologi?", "Apa itu epidemiologi dan ekonomi veteriner, serta cara melihat masalah kesehatan hewan sebagai masalah populasi."),
 ("T1", "d1", "Tahap 1", "Apa yang terjadi?", "Tentukan populasi dan kasus, kumpulkan data, nilai uji diagnostik, gambarkan pola penyakit, dan telaah sistem surveilans."),
 ("T2", "d2", "Tahap 2", "Mengapa ia terjadi?", "Bandingkan kelompok, analisis beberapa faktor secara bersamaan, telaah dan rancang kajian observasional, dan selidiki wabah."),
 ("T3", "d3", "Tahap 3", "Apa yang dapat terjadi?", "Proyeksikan penyebaran penyakit dalam populasi dan nilai risiko masuknya penyakit."),
 ("T4", "d4", "Tahap 4", "Apa yang perlu dilakukan?", "Susun opsi intervensi dan bandingkan dari sisi kesehatan dan ekonomi."),
 ("T5", "d5", "Tahap 5", "Apakah intervensinya berhasil?", "Nilai apakah intervensi mengubah penyakit atau mengubah cara deteksinya."),
]
VAR = {"T0": "--d0", "T1": "--d1", "T2": "--d2", "T3": "--d3", "T4": "--d4", "T5": "--d5"}
def e(t): return html.escape(t, quote=True)
def miring(t): return re.sub(r'\*([^*]+)\*', r'<em>\1</em>', t)
def anc(code): return code.lower().replace('.', '-')
def comp_url(c): return f"kompetensi/{C[c]['slug']}.html"

# Modul: berkas modul/NN-00-*.html milik tiap kompetensi (NN dua angka). Templat tidak dihitung.
MODUL = {}
if os.path.isdir(f'{site}/modul'):
    for f in sorted(os.listdir(f'{site}/modul')):
        m = re.match(r'^(\d{2})-00-.+\.html$', f)
        if m: MODUL['C' + str(int(m.group(1)))] = f
def modul_url(c, awal): return f"{awal}modul/{MODUL[c]}"

nC, nS = len(C), len(S)

# ---------------- peta mata kuliah di bahan-ajar.md ----------------
peta = ['<p class="section-lead">Mata kuliah ini disusun untuk menjawab lima pertanyaan utama. Setiap pertanyaan dibahas dalam satu tahap. '
        'Tahap 0 diberikan lebih dulu untuk mengajarkan cara berpikir pada tingkat populasi. Setiap tahap berisi kompetensi yang dipelajari satu per pekan, dan setiap kompetensi memiliki beberapa subkompetensi. '
        f'Mata kuliah ini memiliki {nC} kompetensi dan {nS} subkompetensi.</p>',
        '<p class="section-lead">Kompetensi diberi kode C, sedangkan subkompetensi diberi kode S. Sebagai contoh, S4.3 adalah subkompetensi ketiga dari kompetensi C4. '
        f'Klik sebuah baris kompetensi (C1–C{nC}) untuk melihat subkompetensi di dalamnya. Tombol Buka menuju halaman kompetensi, dan tombol Modul menuju modulnya bila sudah tersedia.</p>',
        '<div class="map-tools"><p class="map-legend">Tahap <span aria-hidden="true">›</span> Kompetensi <span aria-hidden="true">›</span> Subkompetensi</p>'
        '<button type="button" class="btn-toggle" id="map-toggle">Buka semua</button></div>']
for t_, did, tn, q, desc in TAHAP:
    peta += [f'<div class="m-stage" id="{did}" style="--dc:var({VAR[t_]})">',
             f'<h3><span class="dot"></span>{tn}. {q}</h3>', f'<p class="m-desc">{desc}</p>', '<ol class="m-list">']
    for c in C.values():
        if c['tahap'] != t_: continue
        links = f'<a class="m-open" href="{comp_url(c["code"])}" aria-label="Buka halaman {c["code"]} {e(c["nama"])}">Buka</a>'
        if c['code'] in MODUL:
            links += f'<a class="m-open m-modul" href="{modul_url(c["code"], "")}" aria-label="Buka modul {c["code"]} {e(c["nama"])}">Modul</a>'
        milik = [v for v in S.values() if v['comp'] == c['code']]
        lis = ''.join(f'<li><span class="code">{v["code"]}</span><span class="m-skill">{e(v["nama"])}</span></li>' for v in milik)
        peta.append(
            f'<li><details><summary><span class="code">{c["code"]}</span><span class="m-name">{e(c["nama"])}</span>'
            f'<span class="m-meta">Pekan {c["pekan"]} · {len(milik)} subkompetensi</span></summary>'
            f'<ol class="m-skills">{lis}</ol></details>'
            f'<div class="m-links">{links}</div></li>')
    peta += ['</ol>', '</div>']
ba = open(f'{site}/bahan-ajar.md', encoding='utf-8', newline='').read().replace('\r\n', '\n')
pola = re.compile(r'(<!-- peta:mulai[^\n]*-->\n).*?(<!-- peta:selesai -->)', re.S)
if not pola.search(ba):
    sys.exit('Penanda peta:mulai dan peta:selesai tidak ada di bahan-ajar.md')
ba = pola.sub(lambda m: m.group(1) + '\n'.join(peta) + '\n' + m.group(2), ba)
open(f'{site}/bahan-ajar.md', 'w', encoding='utf-8', newline='').write(ba.replace('\n', '\r\n'))

# Halaman peta lama diganti alias di bahan-ajar.md.
lama = f'{site}/peta-subkompetensi.md'
if os.path.exists(lama): os.remove(lama)

# ---------------- halaman kompetensi ----------------
os.makedirs(f'{site}/kompetensi', exist_ok=True)
for f in os.listdir(f'{site}/kompetensi'):
    if f.endswith('.md'): os.remove(f'{site}/kompetensi/{f}')
daftar = list(C.values())
for i, c in enumerate(daftar):
    t = next(x for x in TAHAP if x[0] == c['tahap'])
    milik = [v for v in S.values() if v['comp'] == c['code']]
    nama_tahap = t[2]
    L = ['---', f'title: "{c["code"]}. {c["nama"]}"', 'toc: true',
         f'toc-title: "Kompetensi {c["code"]} [{c["nama"]}]{{.toc-name}}"', '---', '', '```{=html}',
         f'<header class="page-head" style="--dc:var({VAR[c["tahap"]]})">',
         f'<nav class="crumb" aria-label="Jejak halaman"><a href="../bahan-ajar.html">Bahan ajar</a><span aria-hidden="true">›</span><a href="../bahan-ajar.html#{t[1]}">{nama_tahap}. {t[3]}</a></nav>',
         f'<p class="page-code"><span class="dot"></span>Kompetensi {c["code"]}</p>',
         f'<h1>{e(c["nama"])}</h1>',
         f'<p class="page-lead">{e(c["capaian"])}.</p>',
         '</header>']
    if c['code'] in MODUL:
        L.insert(L.index('</header>'), '<div class="comp-materials"><p>Bahan untuk seluruh kompetensi</p><div class="node-actions">'
                 f'<a class="node-btn" href="{modul_url(c["code"], "../")}">Modul</a></div></div>')
    setahap = [d for d in daftar if d['tahap'] == c['tahap']]
    if len(setahap) > 1:
        chips = ''.join(
            f'<li><a href="{d["slug"]}.html" title="{e(d["nama"])}" aria-label="{d["code"]} {e(d["nama"])}"'
            + (' aria-current="page"' if d is c else '') + f'>{d["code"]}</a></li>' for d in setahap)
        L.append(f'<nav class="stage-strip" style="--dc:var({VAR[c["tahap"]]})" aria-label="Posisi dalam {nama_tahap}"><p>Posisi dalam {nama_tahap}</p><ol>{chips}</ol></nav>')
    L += ['```', '']
    for v in milik:
        L += [f'## [{v["code"]}]{{.code}} {v["nama"]} {{#{anc(v["code"])}}}', '', '```{=html}',
              f'<div class="node-card"><p class="node-outcome">{e(v["capaian"])}.</p>'
              f'<details class="node-scope"><summary>Cakupan</summary><p>{miring(e(v["cakupan"]))}</p></details></div>', '```', '']
    nav = '<nav class="comp-pager" aria-label="Kompetensi lain">'
    for kelas, label, j in (('prev', 'Sebelumnya', i - 1), ('next', 'Berikutnya', i + 1)):
        if 0 <= j < len(daftar):
            d = daftar[j]
            nav += f'<a class="{kelas}" href="{d["slug"]}.html"><span>{label}</span><strong>{d["code"]} {e(d["nama"])}</strong></a>'
        else:
            nav += '<span></span>'
    L += ['```{=html}', nav + '</nav>', '```']
    with open(f'{site}/kompetensi/{c["slug"]}.md', 'w', newline='', encoding='utf-8') as fh:
        fh.write('\r\n'.join(L) + '\r\n')

print(f'{nC} kompetensi, {nS} subkompetensi')
for w in warn: print('PERINGATAN:', w)
if not warn: print('Pemeriksaan 02: tidak ada peringatan')
