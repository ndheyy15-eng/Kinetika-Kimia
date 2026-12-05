# Simulasi Kinetika dan Kesetimbangan Kimia

Repositori ini memuat dua simulasi edukatif berbahasa Indonesia: model kinetika tahap awal reaksi Maillard pada pemanasan tempe dan model kesetimbangan pelarutan sukrosa dalam air. Keduanya dirancang untuk membantu pembelajaran melalui perubahan parameter, indikator kuantitatif, dan visualisasi; hasilnya adalah keluaran model, bukan pengukuran eksperimen atau prediksi proses pangan yang tervalidasi.

## Isi repositori

```text
.
├── Reaksi-Kimia/            # Pemanasan tempe dan kinetika tahap awal Maillard
│   ├── Model_Goreng_Tempe.py
│   ├── Simulasi_Visual.py
│   ├── Persamaan_Arrhenius.py
│   ├── Simulasi_Visual.spec
│   └── Model_Menggoreng_Tempe.py  # berkas kosong
└── Kesetimbangan-Kimia/     # Kesetimbangan pelarutan sukrosa
    ├── main.py
    ├── README.md
    ├── build_exe.bat
    └── KesetimbanganKimia.spec
```

Direktori `build/`, `dist/`, dan `__pycache__/` yang mungkin ada merupakan keluaran build atau Python; direktori itu bukan bagian dari mekanisme kimia. Berkas `Model_Menggoreng_Tempe.py` saat ini kosong dan tidak digunakan oleh program. Berkas dependensi terpisah seperti `requirements.txt` tidak disediakan; kedua program menggunakan pustaka standar Python, termasuk Tkinter untuk antarmuka grafis.

## Menjalankan simulasi

Gunakan Python 3 dengan Tkinter tersedia. Jalankan perintah dari direktori masing-masing:

```bash
# Antarmuka interaktif kinetika Maillard
cd Reaksi-Kimia
python Simulasi_Visual.py

# Perhitungan kinetika berbasis terminal
python Persamaan_Arrhenius.py

# Antarmuka interaktif kesetimbangan sukrosa
cd ../Kesetimbangan-Kimia
python main.py
```

Untuk membangun aplikasi Windows kesetimbangan menjadi EXE, jalankan `build_exe.bat` pada Windows. Skrip akan memasang PyInstaller jika belum tersedia dan menghasilkan `dist\KesetimbanganKimia.exe`. Berkas `Reaksi-Kimia/Simulasi_Visual.spec` menyediakan konfigurasi PyInstaller untuk aplikasi visual; dari direktori `Reaksi-Kimia`, build dapat dijalankan dengan `python -m PyInstaller Simulasi_Visual.spec` setelah PyInstaller tersedia. Konfigurasi build bukan bagian dari perhitungan kimia.

## 1. Reaksi-Kimia: pemanasan tempe dan tahap awal Maillard

### Makna kimia model

Simulasi menggambarkan skema efektif kondensasi tahap awal Maillard:

**Glukosa + R–NH₂ → N-glikosilamina + H₂O**

Glukosa berperan sebagai gula pereduksi, sedangkan `R–NH₂` mewakili gugus amino reaktif pada bahan. Pada model, koefisien efektifnya 1:1:1:1: setiap kemajuan reaksi mengonsumsi satu ekuivalen glukosa dan gugus amino, serta membentuk satu ekuivalen produk antara dan air. `R` adalah bagian molekul organik, bukan konstanta gas. Reaksi Maillard nyata memiliki banyak jalur dan tahap lanjutan; glikosilamina di sini adalah produk antara sederhana, bukan pigmen cokelat.

### Urutan perhitungan

1. **Pemanasan tempe.** Suhu minyak merupakan kondisi batas, sementara suhu tempe dihitung menuju suhu minyak secara eksponensial. Dengan ketebalan dalam meter, konstanta waktu model adalah `τ = 40 (d / 0,01 m)² s`, dan fraksi pemanasan selama langkah `Δt` adalah `1 − exp(−Δt/τ)`. Karena ketebalan dikuadratkan, irisan yang lebih tebal memerlukan waktu lebih lama untuk mendekati suhu minyak. Ini pendekatan pemanasan sederhana, bukan penyelesaian persamaan perpindahan panas.
2. **Pengaruh suhu pada kinetika.** Suhu reaksi pada satu langkah diaproksimasi sebagai rata-rata suhu tempe sebelum dan sesudah pemanasan, lalu dikonversi ke kelvin: `T(K) = T(°C) + 273,15`. Konstanta laju mengikuti persamaan Arrhenius, `k = A exp(−Ea/RT)`.
3. **Laju reaksi.** Model memakai hukum laju orde dua `r = k[G][N]`, dengan `[G]` konsentrasi glukosa dan `[N]` konsentrasi gugus amino. Turunan konsentrasi adalah `d[G]/dt = −r`, `d[N]/dt = −r`, `d[P]/dt = +r`, dan `d[H₂O]/dt = +r`.
4. **Pembaruan keadaan.** Setiap langkah menghitung kemajuan `min(r Δt, [G], [N])`, sehingga konsumsi tidak dapat melebihi konsentrasi reaktan yang tersedia. Keadaan baru dihitung dengan skema Euler eksplisit sederhana.
5. **Penyajian hasil.** Antarmuka memperbarui suhu, konsentrasi, laju, waktu, grafik konsentrasi terhadap waktu, grafik laju, serta ilustrasi perubahan warna berdasarkan kemajuan produk model. Warna tersebut hanya ilustrasi, tidak dihitung dari konsentrasi pigmen atau ukuran kematangan.

Parameter awal yang ditetapkan dalam kode adalah `A = 1,0 × 10⁸ L mol⁻¹ s⁻¹`, `Ea = 80 kJ mol⁻¹`, suhu tempe `25 °C`, `[G]₀ = 0,020 mol L⁻¹`, dan `[N]₀ = 0,010 mol L⁻¹`. Nilai-nilai tersebut merupakan asumsi edukatif, bukan konstanta hasil pengukuran pada tempe tertentu.

### Berkas dalam `Reaksi-Kimia/`

- **`Model_Goreng_Tempe.py`** — inti model kimia dan pemanasan. Berkas ini mendefinisikan parameter, `konstanta_laju_arrhenius()` untuk menghitung `k`, `hukum_laju()` untuk menghitung `r`, `turunan_laju()` untuk menerapkan tanda konsumsi/pembentukan, serta `langkah_simulasi()` untuk memajukan suhu dan konsentrasi satu langkah.
- **`Simulasi_Visual.py`** — antarmuka Tkinter yang menggunakan inti model tersebut. Pengguna dapat mengatur suhu minyak (140–200 °C), ketebalan irisan (0,5–2,0 cm), dan faktor waktu (2×, 5×, 10×, 20×), serta mulai, menjeda, atau mengatur ulang simulasi. Grafik menyimpan sampel berkala hingga 181 titik; panel panduan menerangkan persamaan, satuan, interpretasi visual, dan batasan model.
- **`Persamaan_Arrhenius.py`** — antarmuka terminal untuk menjalankan model secara mandiri selama 600 langkah satu detik. Program menetapkan minyak 170 °C dan ketebalan 1,0 cm, mencetak keadaan tiap 60 detik, kemudian menampilkan turunan dan laju akhir. Berkas ini mengimpor konstanta serta fungsi dari `Model_Goreng_Tempe.py`.
- **`Simulasi_Visual.spec`** — konfigurasi PyInstaller untuk membungkus `Simulasi_Visual.py` menjadi aplikasi berjendela bernama `Simulasi_Visual`; konfigurasi mengecualikan `matplotlib` dan `numpy` karena kode visualisasi menggunakan Canvas Tkinter, bukan kedua pustaka tersebut.
- **`Model_Menggoreng_Tempe.py`** — berkas kosong pada keadaan repositori saat ini; tidak menyediakan kode maupun dipanggil oleh berkas simulasi.

### Batas interpretasi

Model memakai satu suhu rata-rata tempe, satu skema reaksi, satu hukum laju, dan parameter ilustratif. Model tidak menghitung kadar air, penguapan, difusi, distribusi suhu di dalam irisan, reaksi Maillard lanjutan, pembentukan pigmen, maupun keamanan pangan. Karena itu, simulasi tidak dapat digunakan untuk menentukan kematangan atau keamanan pangan dan bukan panduan memasak.

## 2. Kesetimbangan-Kimia: pelarutan sukrosa

### Makna kimia model

Kesetimbangan yang divisualisasikan adalah pelarutan gula kristal:

**C₁₂H₂₂O₁₁(s) ⇌ C₁₂H₂₂O₁₁(aq)**

Sukrosa tidak dimodelkan mengalami reaksi kimia menjadi zat baru; molekulnya berpindah dari fase padat ke fase terlarut. Jika jumlah sukrosa melampaui kapasitas larut pada kondisi yang dipilih, kelebihannya ditampilkan sebagai kristal padat. Indikator `Q/K` yang dipakai adalah rasio konsentrasi sukrosa terlarut terhadap konsentrasi jenuh model: nilai di bawah satu berarti belum jenuh, mendekati satu berarti jenuh, dan nilai di atas satu mengindikasikan kelebihan relatif terhadap kapasitas larut.

### Urutan perhitungan

1. **Kelarutan sebagai fungsi suhu.** `solubility_g_per_litre()` memakai pendekatan van’t Hoff di sekitar suhu acuan `Tref = 298,15 K` (25 °C):

   `S(T) = Sref exp[−ΔH/R (1/T − 1/Tref)]`

   dengan `Sref = 2040 g/L`, `ΔH = 10 000 J/mol`, dan `R = 8,314462618 J mol⁻¹ K⁻¹`. Nilai eksponen dibatasi secara numerik. Karena entalpi efektif diasumsikan positif, peningkatan suhu menaikkan kelarutan dalam rentang model.
2. **Kapasitas larut.** Volume air dikonversi dari mL ke L. Kelarutan jenuh dalam g/L dikalikan volume air untuk mendapatkan batas massa gula terlarut. Konsentrasi jenuh molar diperoleh dengan membagi kelarutan massa terhadap massa molar sukrosa `342,30 g/mol`.
3. **Jumlah yang larut dan kristal.** Target massa terlarut adalah nilai terkecil antara massa gula total dan kapasitas larut. Selisih massa gula total dengan massa terlarut menjadi massa kristal tersisa. Dengan demikian, penambahan air atau pemanasan dapat menaikkan kapasitas; pendinginan atau pengurangan air dapat menurunkannya.
4. **Relaksasi visual menuju target.** Perubahan massa terlarut dianimasikan selama kira-kira 1,2 detik dengan fungsi *smoothstep*. Percepatan 2×, 5×, atau 10× hanya mengubah laju animasi; bukan kelarutan atau nilai kesetimbangan. Animasi ini bukan hukum laju pelarutan yang diturunkan dari data kinetika.
5. **Indikator dan gambar.** Program menghitung `Q/K` dari konsentrasi sukrosa terlarut dan kelarutan jenuh, lalu menampilkan keadaan larutan, massa/mol zat terlarut, kristal tersisa, serta ilustrasi titik dan butiran pada gelas.

Kontrol antarmuka mencakup suhu 0–100 °C, volume air 50–500 mL, penambahan/pengurangan gula per 10 g, kecepatan animasi, dan pengaturan ulang ke 25 °C, 100 mL air, serta 10 g gula. Konversi yang ditampilkan meliputi `K = °C + 273,15`, `1 L = 1000 mL`, dan mol sukrosa dari massa dibagi massa molar.

### Berkas dalam `Kesetimbangan-Kimia/`

- **`main.py`** — implementasi lengkap aplikasi Tkinter, fungsi pendekatan kelarutan, perhitungan target pelarutan dan `Q/K`, pengelolaan kontrol, animasi, visualisasi gelas, serta jendela panduan. Program hanya mengimpor modul pustaka standar Python (`math` dan `tkinter`).
- **`README.md`** — petunjuk khusus aplikasi kesetimbangan, cara menjalankan Python atau membuat EXE, penjelasan satuan dan prinsip Le Chatelier, serta asumsi kelarutan dan entalpi model.
- **`build_exe.bat`** — skrip Windows yang memeriksa PyInstaller, memasangnya dengan `pip` bila belum ada, lalu membangun EXE satu berkas tanpa jendela konsol.
- **`KesetimbanganKimia.spec`** — konfigurasi PyInstaller untuk `main.py`, dengan nama keluaran `KesetimbanganKimia` dan mode tanpa konsol.

### Batas interpretasi

Sukrosa dan air diperlakukan secara ideal, volume air dianggap tetap, dan hubungan kelarutan-suhu memakai pendekatan van’t Hoff dengan entalpi pelarutan efektif. Nilai ini bukan kurva eksperimen presisi. Model juga menyederhanakan proses menuju keadaan akhir menjadi animasi; ia tidak menyelesaikan mekanisme molekuler atau kinetika pelarutan yang terukur.

## Catatan pembelajaran

Kedua simulasi menyoroti konsep yang berbeda. `Reaksi-Kimia` berfokus pada **kinetika**—bagaimana suhu, konsentrasi, dan waktu memengaruhi laju serta perubahan jumlah spesies. `Kesetimbangan-Kimia` berfokus pada **kesetimbangan fase dan kejenuhan**—berapa banyak sukrosa dapat berada dalam larutan pada suhu dan volume air tertentu. Parameter keduanya disederhanakan untuk kepentingan pembelajaran; interpretasi yang tepat perlu membedakan hasil simulasi dari data eksperimen.
