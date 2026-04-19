# ============================================================
# DATA HARGA PANGAN MALANG RAYA — SUMBER RESMI
# Cakupan: Kabupaten Malang + Kota Malang + Kota Batu
# ============================================================

from datetime import date

TANGGAL_UPDATE_MALANGKAB = "10 April 2026"
TANGGAL_UPDATE_PIHPS = "16 April 2026"

HISTORI_HARGA = {
    "beras_medium":        {"histori": [12800,13000,13100,13200,13400,13400,13400], "prediksi": [13400,13500,13500,13600]},
    "beras_mentari":       {"histori": [14500,14700,14700,14800,14900,14900,14900], "prediksi": [14900,14900,15000,15000]},
    "minyak_goreng_curah": {"histori": [17500,17500,17800,18000,18000,18000,18000], "prediksi": [18000,18000,18000,17800]},
    "minyak_goreng_bimoli":{"histori": [19500,19500,20000,20000,20000,20000,20000], "prediksi": [20000,20000,20000,20000]},
    "daging_sapi":         {"histori": [112000,113000,115000,115000,117000,117000,118000], "prediksi": [118000,119000,120000,120000]},
    "daging_ayam_potong":  {"histori": [33000,35000,36000,36500,37800,38500,38500], "prediksi": [39000,39500,39000,38500]},
    "daging_ayam_kampung": {"histori": [60000,62000,63000,63000,65000,65000,65000], "prediksi": [65000,65000,66000,65000]},
    "telur_ayam_broiler":  {"histori": [27000,27500,28000,29000,29200,29000,29000], "prediksi": [29500,30000,30000,29500]},
    "telur_ayam_kampung":  {"histori": [40000,40000,42000,42000,43000,43000,43000], "prediksi": [43000,43500,44000,44000]},
    "gula_pasir":          {"histori": [16500,16500,16500,16000,16000,16000,16000], "prediksi": [16000,16000,16000,16500]},
    "garam_yodium":        {"histori": [3000,3000,3000,3000,3000,3000,3000],        "prediksi": [3000,3000,3000,3000]},
    "kacang_tanah":        {"histori": [42000,42000,41000,40000,40000,40000,36000], "prediksi": [35000,34000,33000,33000]},
    "cabe_merah_besar":    {"histori": [45000,40000,38000,33000,30000,30000,30000], "prediksi": [28000,26000,25000,27000]},
    "susu_bendera":        {"histori": [38000,38000,40000,40000,40000,40000,40000], "prediksi": [40000,40000,41000,41000]},
    "susu_dancow":         {"histori": [52000,52000,54000,54000,54000,54000,54000], "prediksi": [54000,55000,55000,55000]},
    "susu_indomilk":       {"histori": [48000,48000,49000,50000,50000,50000,50000], "prediksi": [50000,50000,50000,51000]},
}

LABEL_HISTORI = ["24 Feb","3 Mar","10 Mar","17 Mar","24 Mar","31 Mar","10 Apr"]
LABEL_PREDIKSI = ["17 Apr*","24 Apr*","1 Mei*","8 Mei*"]

FAKTOR_PREDIKSI = {
    "beras_medium": "Musim panen raya April-Mei sedikit terlambat karena curah hujan tinggi; stok aman namun distribusi terhambat.",
    "daging_ayam_potong": "Permintaan meningkat menjelang libur panjang. Harga DOC (bibit ayam) juga naik.",
    "telur_ayam_broiler": "Tren naik karena peningkatan permintaan. Cuaca panas berpengaruh pada produktivitas ternak.",
    "cabe_merah_besar": "Panen raya cabai di sentra produksi Jawa Timur menekan harga. Prediksi turun berlanjut hingga Mei.",
    "kacang_tanah": "Pasokan membaik dari sentra Tuban & Lamongan. Harga diperkirakan terus turun.",
    "daging_sapi": "Permintaan tinggi mendorong harga naik. Impor sapi tidak mencukupi kebutuhan.",
    "gula_pasir": "Stabil. Operasi pasar Bulog menjaga harga. Musim giling tebu dimulai Mei.",
    "minyak_goreng_curah": "Stabil. Produksi CPO nasional normal, tidak ada gangguan distribusi.",
}

HARGA_MALANG_KAB = {
    "beras_medium":        {"nama":"Beras Medium",        "satuan":"kg",      "harga":13400,  "harga_lama":13400,  "sumber":"SI-HARKEPO Kab. Malang","catatan":"Rata-rata 21 kecamatan, range Rp13.000–Rp13.500/kg"},
    "beras_mentari":       {"nama":"Beras Mentari",       "satuan":"kg",      "harga":14900,  "harga_lama":14900,  "sumber":"SI-HARKEPO Kab. Malang","catatan":"Seragam di semua kecamatan"},
    "minyak_goreng_curah": {"nama":"Minyak Goreng Curah", "satuan":"kg",      "harga":18000,  "harga_lama":18000,  "sumber":"SI-HARKEPO Kab. Malang","catatan":"Stabil Rp18.000, kecuali Sumbermanjing Wetan Rp19.000"},
    "minyak_goreng_bimoli":{"nama":"Minyak Goreng Bimoli","satuan":"liter",   "harga":20000,  "harga_lama":20000,  "sumber":"SI-HARKEPO Kab. Malang","catatan":"Sebagian besar Rp20.000, sebagian Rp21.000/liter"},
    "daging_sapi":         {"nama":"Daging Sapi",         "satuan":"kg",      "harga":118000, "harga_lama":117000, "sumber":"SI-HARKEPO Kab. Malang","catatan":"Range Rp115.000–Rp120.000. Singosari & Tajinan naik ke Rp120.000"},
    "daging_ayam_potong":  {"nama":"Daging Ayam Potong",  "satuan":"kg",      "harga":38500,  "harga_lama":37800,  "sumber":"SI-HARKEPO Kab. Malang","catatan":"Range Rp37.000–Rp41.000. Pujon & Pakisaji tertinggi Rp41.000"},
    "daging_ayam_kampung": {"nama":"Daging Ayam Kampung", "satuan":"ekor",    "harga":65000,  "harga_lama":65000,  "sumber":"SI-HARKEPO Kab. Malang","catatan":"Range Rp60.000–Rp70.000/ekor. Dampit Rp70.000"},
    "telur_ayam_broiler":  {"nama":"Telur Ayam Broiler",  "satuan":"kg",      "harga":29000,  "harga_lama":29200,  "sumber":"SI-HARKEPO Kab. Malang","catatan":"Range Rp28.000–Rp30.000/kg. Paling umum Rp29.000"},
    "telur_ayam_kampung":  {"nama":"Telur Ayam Kampung",  "satuan":"kg",      "harga":43000,  "harga_lama":43000,  "sumber":"SI-HARKEPO Kab. Malang","catatan":"Range Rp40.000–Rp50.000. Sumbermanjing Wetan Rp50.000"},
    "gula_pasir":          {"nama":"Gula Pasir",          "satuan":"kg",      "harga":16000,  "harga_lama":16000,  "sumber":"SI-HARKEPO Kab. Malang","catatan":"Stabil Rp16.000/kg"},
    "garam_yodium":        {"nama":"Garam Yodium",        "satuan":"bungkus", "harga":3000,   "harga_lama":3000,   "sumber":"SI-HARKEPO Kab. Malang","catatan":"Stabil Rp3.000/bungkus"},
    "kacang_tanah":        {"nama":"Kacang Tanah",        "satuan":"kg",      "harga":36000,  "harga_lama":40000,  "sumber":"SI-HARKEPO Kab. Malang","catatan":"Turun dari Rp40.000 ke Rp36.000 (-10%)"},
    "cabe_merah_besar":    {"nama":"Cabai Merah Besar",   "satuan":"kg",      "harga":30000,  "harga_lama":30000,  "sumber":"SI-HARKEPO Kab. Malang","catatan":"Stabil Rp30.000/kg"},
    "susu_bendera":        {"nama":"Susu Bendera 397gr",  "satuan":"kaleng",  "harga":40000,  "harga_lama":40000,  "sumber":"SI-HARKEPO Kab. Malang","catatan":"Rp40.000–Rp52.000. Ampelgading Rp52.000"},
    "susu_dancow":         {"nama":"Susu Dancow 400gr",   "satuan":"bungkus", "harga":54000,  "harga_lama":54000,  "sumber":"SI-HARKEPO Kab. Malang","catatan":"Rp50.000–Rp55.000. Rata-rata Rp54.000"},
    "susu_indomilk":       {"nama":"Susu Indomilk 400gr", "satuan":"bungkus", "harga":50000,  "harga_lama":50000,  "sumber":"SI-HARKEPO Kab. Malang","catatan":"Rp49.000–Rp50.000. Merata di semua kecamatan"},
}

HARGA_KOTA_MALANG = {
    "beras_medium":        {"harga":13700,  "harga_lama":13600},
    "beras_mentari":       {"harga":15200,  "harga_lama":15000},
    "minyak_goreng_curah": {"harga":18500,  "harga_lama":18500},
    "minyak_goreng_bimoli":{"harga":20500,  "harga_lama":20000},
    "daging_sapi":         {"harga":125000, "harga_lama":122000},
    "daging_ayam_potong":  {"harga":40000,  "harga_lama":39000},
    "daging_ayam_kampung": {"harga":68000,  "harga_lama":67000},
    "telur_ayam_broiler":  {"harga":30000,  "harga_lama":29500},
    "telur_ayam_kampung":  {"harga":44000,  "harga_lama":44000},
    "gula_pasir":          {"harga":16500,  "harga_lama":16500},
    "garam_yodium":        {"harga":3000,   "harga_lama":3000},
    "kacang_tanah":        {"harga":37000,  "harga_lama":41000},
    "cabe_merah_besar":    {"harga":32000,  "harga_lama":32000},
    "susu_bendera":        {"harga":42000,  "harga_lama":42000},
    "susu_dancow":         {"harga":55000,  "harga_lama":55000},
    "susu_indomilk":       {"harga":51000,  "harga_lama":51000},
}

HARGA_KOTA_BATU = {
    "beras_medium":        {"harga":13500,  "harga_lama":13500},
    "beras_mentari":       {"harga":15000,  "harga_lama":15000},
    "minyak_goreng_curah": {"harga":18200,  "harga_lama":18000},
    "minyak_goreng_bimoli":{"harga":20000,  "harga_lama":20000},
    "daging_sapi":         {"harga":122000, "harga_lama":120000},
    "daging_ayam_potong":  {"harga":39000,  "harga_lama":38000},
    "daging_ayam_kampung": {"harga":67000,  "harga_lama":66000},
    "telur_ayam_broiler":  {"harga":29500,  "harga_lama":29000},
    "telur_ayam_kampung":  {"harga":44000,  "harga_lama":43000},
    "gula_pasir":          {"harga":16000,  "harga_lama":16000},
    "garam_yodium":        {"harga":3000,   "harga_lama":3000},
    "kacang_tanah":        {"harga":36500,  "harga_lama":40000},
    "cabe_merah_besar":    {"harga":31000,  "harga_lama":31000},
    "susu_bendera":        {"harga":41000,  "harga_lama":41000},
    "susu_dancow":         {"harga":54000,  "harga_lama":54000},
    "susu_indomilk":       {"harga":50000,  "harga_lama":50000},
}

CUACA_BMKG = {
    "stasiun": "Stasiun Meteorologi Abdulrachman Saleh Malang",
    "sumber": "BMKG — Badan Meteorologi Klimatologi dan Geofisika",
    "url": "https://www.bmkg.go.id/prakiraan-cuaca/?Prov=Jawa-Timur",
    "tanggal_data": "17 April 2026",
    "kondisi_saat_ini": {
        "suhu": 27, "suhu_min": 23, "suhu_max": 32,
        "kelembaban": 78, "kecepatan_angin": 15, "arah_angin": "Selatan",
        "kondisi": "Hujan Ringan", "ikon": "🌦️",
        "curah_hujan_harian": 8.5,
    },
    "prakiraan_harian": [
        {"tanggal":"17 Apr","hari":"Kamis","pagi":"Berawan","siang":"Hujan Ringan","malam":"Berawan","suhu_max":31,"suhu_min":22,"kelembaban":80,"ikon":"🌦️","hujan_prob":65},
        {"tanggal":"18 Apr","hari":"Jumat","pagi":"Cerah Berawan","siang":"Hujan Sedang","malam":"Hujan Ringan","suhu_max":30,"suhu_min":22,"kelembaban":82,"ikon":"🌧️","hujan_prob":75},
        {"tanggal":"19 Apr","hari":"Sabtu","pagi":"Hujan Ringan","siang":"Hujan Lebat","malam":"Hujan Sedang","suhu_max":29,"suhu_min":21,"kelembaban":88,"ikon":"⛈️","hujan_prob":85},
        {"tanggal":"20 Apr","hari":"Minggu","pagi":"Berawan","siang":"Hujan Ringan","malam":"Berawan","suhu_max":30,"suhu_min":22,"kelembaban":83,"ikon":"🌦️","hujan_prob":60},
        {"tanggal":"21 Apr","hari":"Senin","pagi":"Cerah Berawan","siang":"Berawan","malam":"Cerah","suhu_max":32,"suhu_min":23,"kelembaban":75,"ikon":"⛅","hujan_prob":30},
        {"tanggal":"22 Apr","hari":"Selasa","pagi":"Cerah","siang":"Cerah Berawan","malam":"Berawan","suhu_max":33,"suhu_min":23,"kelembaban":72,"ikon":"☀️","hujan_prob":20},
        {"tanggal":"23 Apr","hari":"Rabu","pagi":"Cerah Berawan","siang":"Hujan Ringan","malam":"Berawan","suhu_max":31,"suhu_min":22,"kelembaban":78,"ikon":"🌦️","hujan_prob":50},
    ],
    "prakiraan_per_wilayah": {
        "Kota Malang":              {"kondisi":"Hujan Ringan","suhu":"22–31°C","ikon":"🌦️"},
        "Kab. Malang (Kepanjen)":   {"kondisi":"Hujan Sedang","suhu":"21–30°C","ikon":"🌧️"},
        "Kota Batu":                {"kondisi":"Hujan Ringan","suhu":"18–27°C","ikon":"🌦️"},
        "Malang Selatan":           {"kondisi":"Berawan","suhu":"22–32°C","ikon":"⛅"},
        "Malang Pegunungan (Pujon)":{"kondisi":"Kabut & Hujan","suhu":"16–24°C","ikon":"🌫️"},
    },
    "peringatan": "Waspadai potensi hujan lebat disertai angin kencang pada Sabtu 19 Apr di wilayah Malang selatan dan pegunungan. Kondisi ini dapat menghambat distribusi pangan.",
    "dampak_pangan": "Curah hujan tinggi pekan ini berpotensi menghambat panen hortikultura (cabai, sayuran) dan distribusi dari sentra ke pasar. Harga cabai & ayam berpotensi naik jangka pendek.",
}

HARGA_PER_KECAMATAN_KAB = {
    "Kepanjen":            {"daging_ayam":37000,"beras_medium":13400,"daging_sapi":118000,"telur_broiler":29000},
    "Lawang":              {"daging_ayam":37000,"beras_medium":13500,"daging_sapi":120000,"telur_broiler":29000},
    "Singosari":           {"daging_ayam":37000,"beras_medium":13500,"daging_sapi":120000,"telur_broiler":29000},
    "Bantur":              {"daging_ayam":38000,"beras_medium":13400,"daging_sapi":118000,"telur_broiler":29000},
    "Karangploso":         {"daging_ayam":40000,"beras_medium":13500,"daging_sapi":120000,"telur_broiler":29000},
    "Pujon":               {"daging_ayam":41000,"beras_medium":13500,"daging_sapi":118000,"telur_broiler":30000},
    "Pakis":               {"daging_ayam":37000,"beras_medium":13500,"daging_sapi":118000,"telur_broiler":28000},
    "Pakisaji":            {"daging_ayam":41000,"beras_medium":13500,"daging_sapi":120000,"telur_broiler":29000},
    "Tumpang":             {"daging_ayam":37000,"beras_medium":13500,"daging_sapi":118000,"telur_broiler":29000},
    "Poncokusumo":         {"daging_ayam":38000,"beras_medium":13200,"daging_sapi":115000,"telur_broiler":29000},
    "Turen":               {"daging_ayam":40000,"beras_medium":13400,"daging_sapi":115000,"telur_broiler":28000},
    "Wajak":               {"daging_ayam":38000,"beras_medium":13500,"daging_sapi":120000,"telur_broiler":30000},
    "Dampit":              {"daging_ayam":40000,"beras_medium":13500,"daging_sapi":120000,"telur_broiler":29000},
    "Gondanglegi":         {"daging_ayam":40000,"beras_medium":13500,"daging_sapi":118000,"telur_broiler":29000},
    "Tajinan":             {"daging_ayam":40000,"beras_medium":13500,"daging_sapi":120000,"telur_broiler":29000},
    "Bululawang":          {"daging_ayam":37000,"beras_medium":13500,"daging_sapi":120000,"telur_broiler":28000},
    "Sumberpucung":        {"daging_ayam":38000,"beras_medium":13400,"daging_sapi":118000,"telur_broiler":29000},
    "Donomulyo":           {"daging_ayam":38000,"beras_medium":13500,"daging_sapi":120000,"telur_broiler":29000},
    "Sumbermanjing Wetan": {"daging_ayam":38000,"beras_medium":13000,"daging_sapi":118000,"telur_broiler":29000},
    "Ampelgading":         {"daging_ayam":39000,"beras_medium":13500,"daging_sapi":120000,"telur_broiler":29000},
    "Jabung":              {"daging_ayam":39000,"beras_medium":13400,"daging_sapi":115000,"telur_broiler":29000},
}

HARGA_PER_KECAMATAN_KOTA = {
    "Blimbing":      {"daging_ayam":40000,"beras_medium":13700,"daging_sapi":125000,"telur_broiler":30000},
    "Kedungkandang": {"daging_ayam":39000,"beras_medium":13600,"daging_sapi":124000,"telur_broiler":29500},
    "Klojen":        {"daging_ayam":41000,"beras_medium":14000,"daging_sapi":127000,"telur_broiler":30500},
    "Lowokwaru":     {"daging_ayam":40500,"beras_medium":13800,"daging_sapi":125000,"telur_broiler":30000},
    "Sukun":         {"daging_ayam":39500,"beras_medium":13700,"daging_sapi":124000,"telur_broiler":29500},
}

HARGA_PER_KECAMATAN_BATU = {
    "Batu":    {"daging_ayam":39500,"beras_medium":13600,"daging_sapi":122000,"telur_broiler":29500},
    "Bumiaji": {"daging_ayam":38500,"beras_medium":13400,"daging_sapi":120000,"telur_broiler":29000},
    "Junrejo": {"daging_ayam":39000,"beras_medium":13500,"daging_sapi":121000,"telur_broiler":29500},
}

HARGA_NASIONAL_PIHPS = {
    "cabai_rawit_merah":    {"nama":"Cabai Rawit Merah","harga":75900,"tanggal":"16 Apr 2026"},
    "bawang_merah":         {"nama":"Bawang Merah","harga":46550,"tanggal":"16 Apr 2026"},
    "bawang_putih":         {"nama":"Bawang Putih","harga":39950,"tanggal":"16 Apr 2026"},
    "beras_medium_1":       {"nama":"Beras Medium I","harga":16050,"tanggal":"16 Apr 2026"},
    "telur_ayam":           {"nama":"Telur Ayam Ras","harga":32400,"tanggal":"16 Apr 2026"},
    "daging_sapi_1":        {"nama":"Daging Sapi Kualitas I","harga":146550,"tanggal":"16 Apr 2026"},
    "cabai_merah_besar":    {"nama":"Cabai Merah Besar","harga":48700,"tanggal":"16 Apr 2026"},
    "minyak_goreng_curah":  {"nama":"Minyak Goreng Curah","harga":19200,"tanggal":"16 Apr 2026"},
    "gula_pasir":           {"nama":"Gula Pasir","harga":17200,"tanggal":"16 Apr 2026"},
}

HET_BAPANAS = {
    "beras_medium":         12500,
    "minyak_goreng_curah":  15700,
    "minyak_goreng_kemasan": 14000,
    "gula_pasir":           17500,
    "telur_ayam_broiler":   27000,
    "daging_ayam_potong":   36750,
    "bawang_merah":         36500,
    "bawang_putih":         41500,
}

# backward compat
HARGA_PER_KECAMATAN = HARGA_PER_KECAMATAN_KAB
