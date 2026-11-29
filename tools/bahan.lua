-- Mengisi penanda bahan di blok HTML dari bahan-tayang/daftar.yml saat render.
--   <!--aksi:S2.1-->    tombol bahan sebuah subkompetensi, atau "Segera hadir"
--   <!--komp:C2-->      bahan yang berlaku untuk seluruh kompetensi
--   <!--ada:S2.1-->     tanda di peta bila subkompetensi sudah punya bahan
--   <!--jumlah:C2-->    jumlah bahan sebuah kompetensi di peta
-- Menambah bahan cukup dengan mengubah daftar.yml.

local bahan

local function muat()
  if bahan then return bahan end
  local akar = quarto.project.directory or "."
  local f = assert(io.open(akar .. "/bahan-tayang/daftar.yml", "r"), "bahan-tayang/daftar.yml tidak terbaca")
  local isi = f:read("a"):gsub("\r", "")
  f:close()
  local yaml = "---\ndaftar:\n" .. isi:gsub("[^\n]+", "  %0") .. "\n---\n"
  local meta = pandoc.read(yaml, "markdown").meta
  bahan = {}
  for _, b in ipairs(meta.daftar or {}) do
    local kode = {}
    for _, k in ipairs(b.categories or {}) do kode[pandoc.utils.stringify(k)] = true end
    table.insert(bahan, {
      judul = pandoc.utils.stringify(b.title),
      jenis = pandoc.utils.stringify(b.type),
      jalur = pandoc.utils.stringify(b.path),
      kode = kode
    })
  end
  return bahan
end

local function aman(t)
  return (t:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"):gsub('"', "&quot;"))
end

local function tautan(b, label)
  local awal = quarto.project.offset or "."
  return '<a class="node-btn" href="' .. aman(awal .. b.jalur) .. '" title="' .. aman(b.judul) .. '">' .. aman(label) .. '</a>'
end

local function punya(kode)
  local hasil = {}
  for _, b in ipairs(muat()) do
    if b.kode[kode] then table.insert(hasil, b) end
  end
  return hasil
end

-- Bahan milik kompetensi: memuat kode kompetensi atau salah satu subkompetensinya.
local function milik(c)
  local awalan = "^S" .. c:sub(2) .. "%."
  local hasil = {}
  for _, b in ipairs(muat()) do
    for k in pairs(b.kode) do
      if k == c or k:match(awalan) then table.insert(hasil, b); break end
    end
  end
  return hasil
end

-- Bahan tingkat kompetensi: tidak memuat satu pun kode subkompetensinya.
local function umum(c)
  local awalan = "^S" .. c:sub(2) .. "%."
  local hasil = {}
  for _, b in ipairs(punya(c)) do
    local rinci = false
    for k in pairs(b.kode) do if k:match(awalan) then rinci = true end end
    if not rinci then table.insert(hasil, b) end
  end
  return hasil
end

local isi = {
  aksi = function(kode)
    local d = punya(kode)
    if #d == 0 then return '<p class="node-soon">Segera hadir</p>' end
    local t = {}
    for _, b in ipairs(d) do table.insert(t, tautan(b, #d == 1 and b.jenis or (b.jenis .. ": " .. b.judul))) end
    return '<div class="node-actions">' .. table.concat(t) .. '</div>'
  end,
  komp = function(kode)
    local d = umum(kode)
    if #d == 0 then return "" end
    local t = {}
    for _, b in ipairs(d) do table.insert(t, tautan(b, b.jenis .. ": " .. b.judul)) end
    return '<div class="comp-materials"><p>Bahan untuk seluruh kompetensi</p><div class="node-actions">' .. table.concat(t) .. '</div></div>'
  end,
  ada = function(kode)
    if #punya(kode) == 0 then return "" end
    return '<span class="m-badge">Ada bahan</span>'
  end,
  jumlah = function(kode)
    local n = #milik(kode)
    if n == 0 then return "" end
    return ' <span class="m-badge">' .. n .. ' bahan</span>'
  end
}

function RawBlock(el)
  if not el.format:match("html") then return nil end
  local teks, n = el.text:gsub("<!%-%-(%a+):([%w%.]+)%-%->", function(jenis, kode)
    if isi[jenis] then return isi[jenis](kode) end
    return nil
  end)
  if n == 0 then return nil end
  el.text = teks
  return el
end
