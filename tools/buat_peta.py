"""Membuat peta-subkompetensi.md dan halaman di folder kompetensi/ dari 02-kompetensi-dan-subkompetensi.md.

Pemakaian (dari akar repositori):
    python3 tools/buat_peta.py path/ke/02-kompetensi-dan-subkompetensi.md .

Sebelum menulis, skrip memeriksa isi 02: jumlah subkompetensi per kompetensi, kode
prasyarat, siklus, nama kembar, awalan capaian, serta panjang nama dan capaian.
Hasil pemeriksaan dicetak sebagai peringatan. bahan-ajar.md disunting dengan tangan.
"""
import os, re, sys, html

ref, site = sys.argv[1], sys.argv[2]
s = open(ref, encoding='utf-8').read()

# ---------------- baca 02 ----------------
comps = re.findall(r'^\| (C\d+) \| (T\d|Integrasi) \| (.+?) \| (.+?) \| (\d+) \| ([a-z0-9-]+) \|$', s, re.M)
skills = re.findall(r'^\| (S(\d+)\.\d+) \| (.+?) \| (.+?) \| (.+?) \| (.+?) \|$', s, re.M)
xs = re.findall(r'^\| (X\d) \| (.+?) \|$', s, re.M)
C = {c[0]: dict(code=c[0], tahap=c[1], nama=c[2], capaian=c[3], n=int(c[4]), slug=c[5]) for c in comps}
S = {}
for code, cn, nama, capaian, cakupan, pre in skills:
    S[code] = dict(code=code, comp='C' + cn, nama=nama, capaian=capaian, cakupan=cakupan,
                   pre=[] if pre == 'Tidak ada' else [p.strip() for p in pre.split(',')])
X = dict(xs)

# ---------------- periksa 02 ----------------
warn = []
for c in C.values():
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
 ("T1", "d1", "Tahap 1", "Apa yang terjadi?", "Tentukan populasi dan kasus, kumpulkan data, nilai uji diagnostik, dan deskripsikan pola penyakit."),
 ("T2", "d2", "Tahap 2", "Mengapa ia terjadi?", "Bandingkan kelompok, analisis beberapa faktor secara bersamaan, telaah laporan, rancang kajian, dan selidiki wabah."),
 ("T3", "d3", "Tahap 3", "Apa yang dapat terjadi?", "Proyeksikan penyebaran penyakit dalam populasi dan nilai risiko masuknya penyakit."),
 ("T4", "d4", "Tahap 4", "Apa yang perlu dilakukan?", "Pilih intervensi dan bandingkan dari sisi kesehatan dan ekonomi."),
 ("T5", "d5", "Tahap 5", "Apakah intervensinya berhasil?", "Nilai apakah intervensi mengubah penyakit atau mengubah cara deteksinya."),
 ("Integrasi", "integration", "Integrasi", "Semua pertanyaan bersama", "Gabungkan bukti menjadi satu strategi dan pertahankan strategi itu."),
]
VAR = {"T0": "--d0", "T1": "--d1", "T2": "--d2", "T3": "--d3", "T4": "--d4", "T5": "--d5", "Integrasi": "--dint"}
def e(t): return html.escape(t, quote=True)
def anc(code): return code.lower().replace('.', '-')
def comp_url(c): return f"kompetensi/{C[c]['slug']}.html"
def skill_url(k): return f"{comp_url(S[k]['comp'])}#{anc(k)}"

nC, nS = len(C), len(S)

# ---------------- halaman peta ----------------
out = ['---', 'title: Peta subkompetensi', 'toc: true', 'toc-depth: 2', 'toc-title: "Bahan ajar [Peta subkompetensi]{.toc-name}"', '---', '',
'```{=html}',
'<header class="page-head">',
'<nav class="crumb" aria-label="Jejak halaman"><a href="bahan-ajar.html">Bahan ajar</a></nav>',
'<h1>Peta subkompetensi</h1>',
'<p class="page-lead">Seluruh tahap, kompetensi, dan subkompetensi mata kuliah dalam satu halaman.</p>',
f'<dl class="page-facts"><div><dt>Tahap</dt><dd>6</dd></div><div><dt>Kompetensi</dt><dd>{nC}</dd></div><div><dt>Subkompetensi</dt><dd>{nS}</dd></div></dl>',
'</header>',
'<div class="readme">',
'<h2 class="readme-title" id="cara-membaca">Cara membaca halaman ini</h2>',
'<p>Halaman ini memuat keseluruhan subkompetensi pada mata kuliah ini. Terdapat enam tahap yang dibagi menjadi 19 kompetensi dan 137 subkompetensi.</p>',
'<p>Setiap kompetensi dan subkompetensi punya nama dan capaian pembelajaran. Nama berupa frasa yang menyebut topiknya. Capaian menyatakan apa yang akan mampu dilakukan oleh mahasiswa. Daftar di bawah ini hanya menampilkan nama. Capaian subkompetensi muncul saat penunjuk diarahkan ke nama atau dapat ditampilkan sekaligus dengan tombol di bawah.</p>',
'<p>Pilih sebuah kompetensi atau subkompetensi untuk membuka halaman baru yang memberikan uraian secara mendetail.</p>',
'<button type="button" class="btn-toggle" id="toggle-capaian" aria-pressed="false">Tampilkan capaian subkompetensi</button>',
'<script>',
"document.addEventListener('DOMContentLoaded', function () {",
"  var b = document.getElementById('toggle-capaian');",
"  if (!b) return;",
"  b.addEventListener('click', function () {",
"    var on = document.body.classList.toggle('show-capaian');",
"    b.setAttribute('aria-pressed', on ? 'true' : 'false');",
"    b.textContent = on ? 'Sembunyikan capaian subkompetensi' : 'Tampilkan capaian subkompetensi';",
"  });",
"});",
'</script>',
'</div>', '```', '']
for t, did, tn, q, desc in TAHAP:
    head = f'{tn}. {q}' if t != 'Integrasi' else f'{tn}. {q}'
    out += [f'## {head} {{#{did} .domain-title style="--dc:var({VAR[t]})"}}', '', desc, '', '```{=html}', '<div class="card-grid">']
    for c in C.values():
        if c['tahap'] != t: continue
        n = sum(1 for v in S.values() if v['comp'] == c['code'])
        lis = ''.join(
            f'<li><a href="{skill_url(k)}" title="Capaian: {e(v["capaian"])}"><span class="code">{k}</span>'
            f'<span class="s-text"><span class="s-name">{e(v["nama"])}</span><span class="s-outcome">{e(v["capaian"])}</span></span>'
            f'</a></li>'
            for k, v in S.items() if v['comp'] == c['code'])
        out.append(
            f'<article class="comp-card" style="--dc:var({VAR[t]})"><header><p class="card-meta"><span class="dot"></span><span class="code">{c["code"]}</span></p>'
            f'<h3><a href="{comp_url(c["code"])}">{e(c["nama"])}</a></h3>'
            f'<p class="card-stmt">Capaian: {e(c["capaian"])}</p></header>'
            f'<p class="skill-count">{n} subkompetensi</p>'
            f'<ol class="skill-list">{lis}</ol></article>')
    out += ['</div>', '```', '']
out += ['## Kompetensi dari mata kuliah sebelumnya {#x-skills}', '',
        'Kompetensi ini berasal dari Biostatistika dan mata kuliah sebelumnya. Mata kuliah ini memakainya tanpa mengajarkannya lagi.',
        '', '| Kode | Kompetensi |', '|-|-|']
out += [f'| {k} | {v} |' for k, v in X.items()]
open(f'{site}/peta-subkompetensi.md', 'w', newline='', encoding='utf-8').write('\r\n'.join(out) + '\r\n')

# ---------------- halaman kompetensi ----------------
os.makedirs(f'{site}/kompetensi', exist_ok=True)
for f in os.listdir(f'{site}/kompetensi'):
    if f.endswith('.md'): os.remove(f'{site}/kompetensi/{f}')
lanjutan = {k: [q for q, v in S.items() if k in v['pre']] for k in S}
urut = lambda kode: int(kode[1:])
def tautan_komp(c): return f'<li><a href="{C[c]["slug"]}.html"><span class="code">{c}</span> {e(C[c]["nama"])}</a></li>'
def tautan_x(x): return f'<li><a href="../peta-subkompetensi.html#x-skills"><span class="code">{x}</span> {e(X[x])}</a></li>'
def tautan_sub(k):
    if k in X: return tautan_x(k)
    return f'<li><a href="{C[S[k]["comp"]]["slug"]}.html#{anc(k)}"><span class="code">{k}</span> {e(S[k]["nama"])}</a></li>'
daftar = list(C.values())
for i, c in enumerate(daftar):
    t = next(x for x in TAHAP if x[0] == c['tahap'])
    milik = [v for v in S.values() if v['comp'] == c['code']]
    sebelum = sorted({S[p]['comp'] for v in milik for p in v['pre'] if p in S and S[p]['comp'] != c['code']}, key=urut)
    luar = sorted({p for v in milik for p in v['pre'] if p in X}, key=urut)
    sesudah = sorted({S[q]['comp'] for v in milik for q in lanjutan[v['code']] if S[q]['comp'] != c['code']}, key=urut)
    L = ['---', f'title: "{c["code"]}. {c["nama"]}"', 'toc: true', f'toc-title: "Kompetensi {c["code"]} [{c["nama"]}]{{.toc-name}}"', 'listing:']
    for v in milik:
        L += [f'  - id: m-{anc(v["code"])}', '    contents:', '      - "../ensiklopedia/*.md"', '      - "../panduan/*.md"',
              '      - "../bahan-tayang/daftar.yml"', '    type: table', '    fields: [type, title]', '    field-display-names:',
              '      type: Jenis', '      title: Judul', '    sort: type', '    sort-ui: false', '    filter-ui: false', '    include:',
              f'      categories: "{v["code"]}"']
    nama_tahap = t[2]
    tanya = t[3] if c['tahap'] != 'Integrasi' else 'Semua pertanyaan bersama'
    L += ['---', '', '```{=html}', f'<header class="page-head" style="--dc:var({VAR[c["tahap"]]})">',
          f'<nav class="crumb" aria-label="Jejak halaman"><a href="../bahan-ajar.html">Bahan ajar</a><span aria-hidden="true">›</span><a href="../bahan-ajar.html#{t[1]}">{nama_tahap}</a></nav>',
          f'<h1>{e(c["nama"])}</h1>',
          f'<p class="page-lead">{e(c["capaian"])}.</p>',
          f'<dl class="page-facts"><div><dt>Kode</dt><dd>{c["code"]}</dd></div><div><dt>{nama_tahap}</dt><dd><span class="dot"></span>{tanya}</dd></div><div><dt>Subkompetensi</dt><dd>{len(milik)}</dd></div></dl>',
          '</header>',
          '<div class="comp-links">',
          '<div><h2 class="mini-title">Prasyarat</h2><ul>' + (''.join(map(tautan_komp, sebelum)) + ''.join(map(tautan_x, luar)) or '<li>Tidak ada</li>') + '</ul></div>',
          '<div><h2 class="mini-title">Lanjutan</h2><ul>' + (''.join(map(tautan_komp, sesudah)) or '<li>Tidak ada dalam mata kuliah ini</li>') + '</ul></div>',
          '</div>', '<p class="comp-howto">Pelajari subkompetensi secara berurutan.</p>', '```', '']
    for v in milik:
        pre = ''.join(map(tautan_sub, v['pre'])) or '<li>Tidak ada</li>'
        nxt = ''.join(map(tautan_sub, lanjutan[v['code']])) or '<li>Tidak ada dalam mata kuliah ini</li>'
        L += [f'## {v["code"]} {v["nama"]} {{#{anc(v["code"])}}}', '', '```{=html}',
              f'<div class="skill-body"><p class="skill-outcome"><strong>Capaian.</strong> {e(v["capaian"])}.</p><p class="skill-scope">{e(v["cakupan"])}</p>',
              f'<div class="skill-grid"><div><h3 class="mini-title">Prasyarat</h3><ul>{pre}</ul></div>',
              f'<div><h3 class="mini-title">Lanjutan</h3><ul>{nxt}</ul></div></div></div>',
              '```', '', f'::: {{#m-{anc(v["code"])} .skill-materials}}', ':::', '']
    nav = '<nav class="comp-pager">'
    for kelas, label, j in (('prev', 'Sebelumnya', i - 1), ('next', 'Berikutnya', i + 1)):
        if 0 <= j < len(daftar):
            d = daftar[j]
            nav += f'<a class="{kelas}" href="{d["slug"]}.html"><span>{label}</span><strong>{d["code"]} {e(d["nama"])}</strong></a>'
        else:
            nav += '<span></span>'
    L += ['```{=html}', nav + '</nav>', '```']
    with open(f'{site}/kompetensi/{c["slug"]}.md', 'w', newline='', encoding='utf-8') as fh:
        fh.write('\r\n'.join(L) + '\r\n')

print(f'{nC} kompetensi, {nS} subkompetensi, {len(X)} kemampuan prasyarat')
for w in warn: print('PERINGATAN:', w)
if not warn: print('Pemeriksaan 02: tidak ada peringatan')
