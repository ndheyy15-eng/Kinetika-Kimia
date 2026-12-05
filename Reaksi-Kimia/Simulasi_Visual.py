import time
import tkinter as tk
from collections import deque
from tkinter import ttk

from Model_Goreng_Tempe import (
    AMINO_AWAL_MOL_L,
    ENERGI_AKTIVASI,
    FAKTOR_FREKUENSI,
    GLUKOSA_AWAL_MOL_L,
    R_UNIVERSAL,
    SUHU_AWAL_C,
    hukum_laju,
    langkah_simulasi,
)

INTERVAL_PEMBARUAN_MS = 100
INTERVAL_GRAFIK_S = 0.2
INTERVAL_SAMPEL_S = 2.0
JUMLAH_SAMPEL_MAKS = 181


class SimulasiGorengTempe:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulasi Menggoreng Tempe")
        self.root.geometry("1180x760")
        self.root.minsize(900, 620)

        self.suhu_minyak_var = tk.DoubleVar(value=170)
        self.ketebalan_var = tk.DoubleVar(value=1.0)
        self.kecepatan_var = tk.StringVar(value="5x")
        self.suhu_tempe_c = SUHU_AWAL_C
        self.glukosa_mol_l = GLUKOSA_AWAL_MOL_L
        self.amino_mol_l = AMINO_AWAL_MOL_L
        self.produk_mol_l = 0.0
        self.air_ekuivalen_mol_l = 0.0
        self.laju_mol_l_s = hukum_laju(
            self.glukosa_mol_l, self.amino_mol_l, self.suhu_tempe_c
        )
        self.waktu_s = 0.0
        self.berjalan = False
        self.jadwal_parameter = None
        self.jadwal_langkah = None
        self.jadwal_gambar = None
        self.waktu_gambar_terakhir = 0.0
        self.waktu_sampel_terakhir = 0.0
        self.sampel = deque(maxlen=JUMLAH_SAMPEL_MAKS)
        self._simpan_sampel()
        self.jendela_panduan = None

        self._buat_antarmuka()
        self._perbarui_tampilan()

    def _buat_antarmuka(self):
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.area_gulir = tk.Canvas(self.root, highlightthickness=0)
        self.area_gulir.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(
            self.root, orient="vertical", command=self.area_gulir.yview
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.area_gulir.configure(yscrollcommand=scrollbar.set)
        wadah = ttk.Frame(self.area_gulir, padding=16)
        self.jendela_konten = self.area_gulir.create_window(
            (0, 0), window=wadah, anchor="nw"
        )
        wadah.bind("<Configure>", self._perbarui_area_gulir)
        self.area_gulir.bind("<Configure>", self._sesuaikan_lebar_konten)
        self.root.bind("<MouseWheel>", self._gulir_dengan_roda)
        wadah.columnconfigure(0, weight=0, minsize=330)
        wadah.columnconfigure(1, weight=1)
        wadah.rowconfigure(2, weight=1)

        ttk.Label(
            wadah,
            text="Fase Menggoreng Tempe",
            font=("Segoe UI", 19, "bold"),
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 3))
        self.label_kecepatan = ttk.Label(
            wadah,
            text=(
                "Pemanasan tempe dan kinetika tahap awal Maillard "
                f"(percepatan {self.kecepatan_var.get()} dari waktu nyata)."
            ),
            wraplength=900,
        )
        self.label_kecepatan.grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(0, 14)
        )

        panel_kontrol = ttk.LabelFrame(wadah, text="Kontrol dan parameter", padding=12)
        panel_kontrol.grid(row=2, column=0, sticky="nsew", padx=(0, 12))
        panel_kontrol.columnconfigure(0, weight=1)

        self.label_suhu_minyak = ttk.Label(
            panel_kontrol,
            text="Suhu minyak: 170 °C",
            font=("Segoe UI", 10, "bold"),
        )
        self.label_suhu_minyak.grid(row=0, column=0, sticky="w")
        ttk.Scale(
            panel_kontrol,
            from_=140,
            to=200,
            variable=self.suhu_minyak_var,
            command=self._jadwalkan_perubahan_parameter,
        ).grid(row=1, column=0, sticky="ew", pady=(4, 2))
        ttk.Label(
            panel_kontrol,
            text="Atur suhu minyak dalam °C; model mengubahnya ke K dengan K = °C + 273,15.",
            wraplength=300,
        ).grid(row=2, column=0, sticky="w", pady=(0, 12))

        self.label_ketebalan = ttk.Label(
            panel_kontrol,
            text="Ketebalan tempe: 1,0 cm",
            font=("Segoe UI", 10, "bold"),
        )
        self.label_ketebalan.grid(row=3, column=0, sticky="w")
        ttk.Scale(
            panel_kontrol,
            from_=0.5,
            to=2.0,
            variable=self.ketebalan_var,
            command=self._jadwalkan_perubahan_parameter,
        ).grid(row=4, column=0, sticky="ew", pady=(4, 2))
        ttk.Label(
            panel_kontrol,
            text="Atur tebal irisan dalam cm; perhitungan mengonversi cm ke meter (m).",
            wraplength=300,
        ).grid(row=5, column=0, sticky="w", pady=(0, 12))

        ttk.Label(
            panel_kontrol,
            text="Kecepatan simulasi:",
            font=("Segoe UI", 10, "bold"),
        ).grid(row=6, column=0, sticky="w")
        self.pilih_kecepatan = ttk.Combobox(
            panel_kontrol,
            textvariable=self.kecepatan_var,
            values=("2x", "5x", "10x", "20x"),
            state="readonly",
            width=8,
        )
        self.pilih_kecepatan.grid(row=7, column=0, sticky="w", pady=(4, 2))
        self.pilih_kecepatan.bind(
            "<<ComboboxSelected>>", self._kecepatan_diubah
        )
        ttk.Label(
            panel_kontrol,
            text="Pilih berapa detik simulasi berjalan per detik nyata.",
            wraplength=300,
        ).grid(row=8, column=0, sticky="w", pady=(0, 10))

        tombol = ttk.Frame(panel_kontrol)
        tombol.grid(row=9, column=0, sticky="ew")
        tombol.columnconfigure(0, weight=1)
        tombol.columnconfigure(1, weight=1)
        self.tombol_mulai = ttk.Button(
            tombol, text="Mulai Simulasi", command=self._ubah_status
        )
        self.tombol_mulai.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        ttk.Button(tombol, text="Atur Ulang", command=self._atur_ulang).grid(
            row=0, column=1, sticky="ew", padx=(4, 0)
        )
        ttk.Label(
            panel_kontrol,
            text="Mulai/Jeda: jalankan atau hentikan sementara waktu simulasi.",
            wraplength=300,
        ).grid(row=10, column=0, sticky="w", pady=(4, 8))
        ttk.Label(
            panel_kontrol,
            text="Atur Ulang: pulihkan suhu, waktu, dan konsentrasi spesies awal.",
            wraplength=300,
        ).grid(row=11, column=0, sticky="w", pady=(0, 10))
        ttk.Button(
            panel_kontrol, text="Panduan dan Definisi", command=self._tampilkan_panduan
        ).grid(row=12, column=0, sticky="ew")
        ttk.Label(
            panel_kontrol,
            text="Panduan dan Definisi: buka glosarium parameter, rumus, dan indikator.",
            wraplength=300,
        ).grid(row=13, column=0, sticky="w", pady=(4, 12))

        ttk.Separator(panel_kontrol).grid(row=14, column=0, sticky="ew", pady=(0, 8))
        ttk.Label(
            panel_kontrol,
            text=(
                f"R universal = {R_UNIVERSAL:.4f} J/(mol·K)\n"
                f"Ea = {ENERGI_AKTIVASI / 1000:.0f} kJ/mol "
                f"({ENERGI_AKTIVASI:.0f} J/mol)\n"
                f"Faktor frekuensi A = {FAKTOR_FREKUENSI:.1e} "
                "L/(mol·s)"
            ),
            justify="left",
        ).grid(row=15, column=0, sticky="w")
        ttk.Label(
            panel_kontrol,
            text=(
                "Skema efektif:\nGlukosa + R-NH2 -> N-glikosilamina + H2O\n"
                "r = k * [G] * [N]\n"
                "d[G]/dt = -r; d[N]/dt = -r\n"
                "d[P]/dt = r; d[H2O]/dt = r"
            ),
            justify="left",
            wraplength=300,
        ).grid(row=16, column=0, sticky="w", pady=(8, 0))

        panel_hasil = ttk.Frame(wadah)
        panel_hasil.grid(row=2, column=1, sticky="nsew")
        panel_hasil.columnconfigure(0, weight=1)
        panel_hasil.rowconfigure(2, weight=3)
        panel_hasil.rowconfigure(3, weight=2)

        self.gambar_tempe = tk.Canvas(
            panel_hasil, height=145, background="#fffaf0", highlightthickness=0
        )
        self.gambar_tempe.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        self.gambar_tempe.bind("<Configure>", self._jadwalkan_gambar)
        self.label_tahap = ttk.Label(
            panel_hasil, text="", font=("Segoe UI", 11, "bold")
        )
        self.label_tahap.grid(row=1, column=0, sticky="w", pady=(0, 5))

        self.grafik_konsentrasi = tk.Canvas(
            panel_hasil,
            height=250,
            background="white",
            highlightthickness=1,
            highlightbackground="#d0d7de",
        )
        self.grafik_konsentrasi.grid(row=2, column=0, sticky="nsew", pady=(0, 6))
        self.grafik_konsentrasi.bind("<Configure>", self._jadwalkan_gambar)

        self.grafik_laju = tk.Canvas(
            panel_hasil,
            height=155,
            background="white",
            highlightthickness=1,
            highlightbackground="#d0d7de",
        )
        self.grafik_laju.grid(row=3, column=0, sticky="nsew")
        self.grafik_laju.bind("<Configure>", self._jadwalkan_gambar)

        self.label_indikator = ttk.Label(
            panel_hasil, text="", justify="left", font=("Segoe UI", 10)
        )
        self.label_indikator.grid(row=4, column=0, sticky="ew", pady=(8, 0))
        ttk.Label(
            wadah,
            text=(
                "Catatan: skema efektif tahap awal Maillard, bukan reaksi lengkap "
                "atau stoikiometri terukur tempe. A dan Ea ilustratif. Model tidak "
                "menentukan kematangan maupun keamanan pangan."
            ),
            wraplength=950,
            foreground="#5c4b35",
        ).grid(row=3, column=0, columnspan=2, sticky="w", pady=(12, 0))

    def _perbarui_area_gulir(self, _event=None):
        self.area_gulir.configure(scrollregion=self.area_gulir.bbox("all"))

    def _sesuaikan_lebar_konten(self, event):
        self.area_gulir.itemconfigure(self.jendela_konten, width=event.width)

    def _gulir_dengan_roda(self, event):
        if event.widget.winfo_toplevel() is self.root:
            self.area_gulir.yview_scroll(-int(event.delta / 120), "units")

    def _kecepatan_diubah(self, _event=None):
        self.label_kecepatan.config(
            text=(
                "Pemanasan tempe dan kinetika tahap awal Maillard "
                f"(percepatan {self.kecepatan_var.get()} dari waktu nyata)."
            )
        )
        self._perbarui_tampilan()

    def _jadwalkan_perubahan_parameter(self, _nilai=None):
        if self.jadwal_parameter is not None:
            self.root.after_cancel(self.jadwal_parameter)
        self.jadwal_parameter = self.root.after(45, self._parameter_diubah)

    def _parameter_diubah(self):
        self.jadwal_parameter = None
        self._perbarui_tampilan()

    def _jadwalkan_gambar(self, _event=None):
        if self.jadwal_gambar is not None:
            self.root.after_cancel(self.jadwal_gambar)
        self.jadwal_gambar = self.root.after(80, self._ukuran_gambar_diubah)

    def _ukuran_gambar_diubah(self):
        self.jadwal_gambar = None
        self._gambar_tempe()
        self._gambar_grafik_konsentrasi()
        self._gambar_grafik_laju()

    def _ubah_status(self):
        self.berjalan = not self.berjalan
        if self.berjalan:
            self.jadwal_langkah = self.root.after(0, self._langkah)
        elif self.jadwal_langkah is not None:
            self.root.after_cancel(self.jadwal_langkah)
            self.jadwal_langkah = None
        self._perbarui_tampilan()

    def _langkah(self):
        self.jadwal_langkah = None
        if not self.berjalan:
            return

        durasi_langkah_s = (
            0.1 * int(self.kecepatan_var.get().removesuffix("x"))
        )
        (
            self.suhu_tempe_c,
            keadaan,
            self.laju_mol_l_s,
        ) = langkah_simulasi(
            self.suhu_tempe_c,
            self.glukosa_mol_l,
            self.amino_mol_l,
            self.produk_mol_l,
            self.air_ekuivalen_mol_l,
            self.suhu_minyak_var.get(),
            self.ketebalan_var.get(),
            durasi_langkah_s,
        )
        (
            self.glukosa_mol_l,
            self.amino_mol_l,
            self.produk_mol_l,
            self.air_ekuivalen_mol_l,
        ) = keadaan
        self.waktu_s += durasi_langkah_s
        if self.waktu_s - self.waktu_sampel_terakhir >= INTERVAL_SAMPEL_S:
            self._simpan_sampel()
            self.waktu_sampel_terakhir = self.waktu_s

        sekarang = time.monotonic()
        if sekarang - self.waktu_gambar_terakhir >= INTERVAL_GRAFIK_S:
            self._perbarui_tampilan()
            self.waktu_gambar_terakhir = sekarang
        self.jadwal_langkah = self.root.after(
            INTERVAL_PEMBARUAN_MS, self._langkah
        )

    def _atur_ulang(self):
        self.berjalan = False
        if self.jadwal_langkah is not None:
            self.root.after_cancel(self.jadwal_langkah)
            self.jadwal_langkah = None
        self.suhu_tempe_c = SUHU_AWAL_C
        self.glukosa_mol_l = GLUKOSA_AWAL_MOL_L
        self.amino_mol_l = AMINO_AWAL_MOL_L
        self.produk_mol_l = 0.0
        self.air_ekuivalen_mol_l = 0.0
        self.laju_mol_l_s = hukum_laju(
            self.glukosa_mol_l, self.amino_mol_l, self.suhu_tempe_c
        )
        self.waktu_s = 0.0
        self.waktu_sampel_terakhir = 0.0
        self.sampel.clear()
        self._simpan_sampel()
        self._perbarui_tampilan()

    def _simpan_sampel(self):
        self.sampel.append(
            (
                self.waktu_s,
                self.glukosa_mol_l,
                self.amino_mol_l,
                self.produk_mol_l,
                self.laju_mol_l_s,
            )
        )

    def _perbarui_tampilan(self):
        suhu_minyak_c = self.suhu_minyak_var.get()
        ketebalan_cm = self.ketebalan_var.get()
        suhu_tempe_k = self.suhu_tempe_c + 273.15
        suhu_minyak_k = suhu_minyak_c + 273.15
        self.laju_mol_l_s = hukum_laju(
            self.glukosa_mol_l, self.amino_mol_l, self.suhu_tempe_c
        )

        self.label_suhu_minyak.config(
            text=f"Suhu minyak: {suhu_minyak_c:.0f} °C"
        )
        self.label_ketebalan.config(
            text=f"Ketebalan tempe: {ketebalan_cm:.1f} cm"
        )
        if self.berjalan:
            self.tombol_mulai.config(text="Jeda Simulasi")
            status = "Sedang menggoreng"
        elif self.waktu_s > 0:
            self.tombol_mulai.config(text="Lanjutkan Simulasi")
            status = "Dijeda"
        else:
            self.tombol_mulai.config(text="Mulai Simulasi")
            status = "Siap digoreng"

        if self.produk_mol_l == 0.0:
            tahap = "Pemanasan / reaksi belum terukur"
        else:
            tahap = "Tahap awal Maillard (indikasi model)"
        self.label_tahap.config(
            text=f"{status}  |  Tahap model: {tahap}"
        )
        self.label_indikator.config(
            text=(
                f"Suhu tempe (indikator model): {self.suhu_tempe_c:.1f} °C "
                f"({suhu_tempe_k:.1f} K)    •    "
                f"Suhu minyak: {suhu_minyak_c:.0f} °C "
                f"({suhu_minyak_k:.1f} K)\n"
                f"[Glukosa]: {self.glukosa_mol_l * 1000:.3f} mmol/L  •  "
                f"[Amino]: {self.amino_mol_l * 1000:.3f} mmol/L\n"
                f"[Produk antara]: {self.produk_mol_l * 1000:.3f} mmol/L  •  "
                f"r = {self.laju_mol_l_s * 1000:.4g} mmol/(L·s)\n"
                f"Waktu: {self.waktu_s / 60:.1f} menit "
                f"({self.waktu_s:.0f} s)"
            )
        )
        self._gambar_tempe()
        self._gambar_grafik_konsentrasi()
        self._gambar_grafik_laju()

    def _gambar_tempe(self):
        kanvas = self.gambar_tempe
        kanvas.delete("scene")
        lebar = max(280, kanvas.winfo_width())
        tinggi = max(120, kanvas.winfo_height())
        tengah = lebar / 2
        kanvas.create_text(
            12,
            12,
            anchor="nw",
            text="Ilustrasi warna berbasis kemajuan reaksi, bukan pigmen terukur",
            fill="#57422b",
            font=("Segoe UI", 9),
            tags="scene",
        )
        kanvas.create_oval(
            tengah - 145, 52, tengah + 145, tinggi + 30,
            fill="#45403a", outline="#292622", width=3, tags="scene"
        )
        kanvas.create_oval(
            tengah - 126, 62, tengah + 126, tinggi + 10,
            fill="#d9a441", outline="#bd8730", width=2, tags="scene"
        )
        fraksi_reaksi = min(
            1.0,
            self.produk_mol_l / min(
                GLUKOSA_AWAL_MOL_L, AMINO_AWAL_MOL_L
            ),
        )
        warna_mentah = (244, 224, 184)
        warna_matang = (139, 76, 35)
        warna = tuple(
            round(awal + (akhir - awal) * fraksi_reaksi)
            for awal, akhir in zip(warna_mentah, warna_matang)
        )
        warna_tempe = "#{:02x}{:02x}{:02x}".format(*warna)
        kanvas.create_rectangle(
            tengah - 84, 74, tengah + 84, 119,
            fill=warna_tempe, outline="#6b4028", width=2, tags="scene"
        )
        kanvas.create_text(
            tengah - 110, tinggi - 8, text="Mentah",
            fill="#57422b", font=("Segoe UI", 8), tags="scene"
        )
        kanvas.create_text(
            tengah + 110, tinggi - 8, text="Matang (ilustrasi)",
            fill="#57422b", font=("Segoe UI", 8), tags="scene"
        )
        for offset_x, offset_y in ((-55, 87), (-20, 105), (18, 86), (55, 105)):
            kanvas.create_oval(
                tengah + offset_x - 4,
                offset_y - 4,
                tengah + offset_x + 4,
                offset_y + 4,
                fill="#f3d9ac",
                outline="#8e613b",
                tags="scene",
            )

    def _gambar_grafik_konsentrasi(self):
        kanvas = self.grafik_konsentrasi
        kanvas.delete("plot")
        lebar = max(300, kanvas.winfo_width())
        tinggi = max(180, kanvas.winfo_height())
        kiri, kanan, atas, bawah = 58, lebar - 12, 42, tinggi - 30
        area_lebar = max(1, kanan - kiri)
        area_tinggi = max(1, bawah - atas)
        massimo = max(GLUKOSA_AWAL_MOL_L, AMINO_AWAL_MOL_L) * 1000 * 1.1
        waktu_akhir = max(60.0, self.waktu_s)
        waktu_awal = max(0.0, waktu_akhir - 360.0)

        kanvas.create_text(
            lebar / 2,
            12,
            text="Konsentrasi spesies tahap awal Maillard (mmol/L)",
            font=("Segoe UI", 10, "bold"),
            fill="#24292f",
            tags="plot",
        )
        for i in range(4):
            nilai = massimo * (1 - i / 3)
            y = atas + area_tinggi * i / 3
            kanvas.create_line(kiri, y, kanan, y, fill="#e6e9ed", tags="plot")
            kanvas.create_text(
                kiri - 7, y, text=f"{nilai:.0f}",
                anchor="e", fill="#57606a", font=("Segoe UI", 8), tags="plot"
            )
        for i in range(5):
            waktu = waktu_awal + (waktu_akhir - waktu_awal) * i / 4
            x = kiri + area_lebar * i / 4
            kanvas.create_line(x, atas, x, bawah, fill="#f0f1f3", tags="plot")
            kanvas.create_text(
                x, bawah + 13, text=f"{waktu / 60:.1f}",
                fill="#57606a", font=("Segoe UI", 8), tags="plot"
            )
        kanvas.create_line(kiri, atas, kiri, bawah, fill="#57606a", tags="plot")
        kanvas.create_line(kiri, bawah, kanan, bawah, fill="#57606a", tags="plot")

        warna_garis = ("#2878b5", "#27864b", "#d97706")
        koordinat = [[], [], []]
        rentang_waktu = max(1.0, waktu_akhir - waktu_awal)
        for waktu, glukosa, amino, produk, _laju in self.sampel:
            x = kiri + (waktu - waktu_awal) / rentang_waktu * area_lebar
            for seri, konsentrasi in zip(koordinat, (glukosa, amino, produk)):
                y = bawah - konsentrasi * 1000 / massimo * area_tinggi
                seri.extend((x, y))
        for seri, warna in zip(koordinat, warna_garis):
            self._gambar_garis(kanvas, seri, warna)

        legenda = (
            ("Glukosa", warna_garis[0], 0.18),
            ("Gugus amino", warna_garis[1], 0.48),
            ("Glikosilamina", warna_garis[2], 0.79),
        )
        for nama, warna, posisi in legenda:
            x = kiri + area_lebar * posisi
            kanvas.create_line(
                x, atas - 15, x + 14, atas - 15,
                fill=warna, width=2, tags="plot"
            )
            kanvas.create_text(
                x + 18, atas - 15, text=nama, anchor="w",
                fill="#24292f", font=("Segoe UI", 8), tags="plot"
            )
        kanvas.create_text(
            (kiri + kanan) / 2, tinggi - 5, text="Waktu simulasi (menit)",
            fill="#57606a", font=("Segoe UI", 8), tags="plot"
        )

    def _gambar_grafik_laju(self):
        kanvas = self.grafik_laju
        kanvas.delete("plot")
        lebar = max(300, kanvas.winfo_width())
        tinggi = max(120, kanvas.winfo_height())
        kiri, kanan, atas, bawah = 58, lebar - 12, 33, tinggi - 27
        area_lebar = max(1, kanan - kiri)
        area_tinggi = max(1, bawah - atas)
        laju_maks = max(
            1e-9,
            max((sampel[4] for sampel in self.sampel), default=0.0) * 1.1,
        )
        waktu_akhir = max(60.0, self.waktu_s)
        waktu_awal = max(0.0, waktu_akhir - 360.0)
        kanvas.create_text(
            lebar / 2, 11,
            text="Laju reaksi r = k[G][N] (mmol/(L·s))",
            font=("Segoe UI", 9, "bold"),
            fill="#24292f",
            tags="plot",
        )
        for i in range(3):
            nilai = laju_maks * (1 - i / 2)
            y = atas + area_tinggi * i / 2
            kanvas.create_line(kiri, y, kanan, y, fill="#e6e9ed", tags="plot")
            kanvas.create_text(
                kiri - 7, y, text=f"{nilai * 1000:.2g}",
                anchor="e", fill="#57606a", font=("Segoe UI", 8), tags="plot"
            )
        rentang_waktu = max(1.0, waktu_akhir - waktu_awal)
        koordinat = []
        for waktu, _glukosa, _amino, _produk, laju in self.sampel:
            x = kiri + (waktu - waktu_awal) / rentang_waktu * area_lebar
            y = bawah - laju / laju_maks * area_tinggi
            koordinat.extend((x, y))
        self._gambar_garis(kanvas, koordinat, "#8a42a6")
        kanvas.create_line(kiri, atas, kiri, bawah, fill="#57606a", tags="plot")
        kanvas.create_line(kiri, bawah, kanan, bawah, fill="#57606a", tags="plot")
        kanvas.create_text(
            (kiri + kanan) / 2, tinggi - 5,
            text=f"Waktu (menit), 0–{waktu_akhir / 60:.1f}",
            fill="#57606a", font=("Segoe UI", 8), tags="plot"
        )

    @staticmethod
    def _gambar_garis(kanvas, koordinat, warna):
        if len(koordinat) >= 4:
            kanvas.create_line(
                *koordinat, fill=warna, width=2, tags="plot"
            )
        elif koordinat:
            x, y = koordinat
            kanvas.create_oval(
                x - 2, y - 2, x + 2, y + 2,
                fill=warna, outline=warna, tags="plot"
            )

    def _tampilkan_panduan(self):
        if self.jendela_panduan is not None and self.jendela_panduan.winfo_exists():
            self.jendela_panduan.lift()
            return

        jendela = tk.Toplevel(self.root)
        self.jendela_panduan = jendela
        jendela.title("Panduan dan definisi simulasi")
        jendela.geometry("650x570")
        teks = tk.Text(jendela, wrap="word", padx=14, pady=12)
        gulir = ttk.Scrollbar(jendela, orient="vertical", command=teks.yview)
        teks.configure(yscrollcommand=gulir.set)
        teks.pack(side="left", fill="both", expand=True)
        gulir.pack(side="right", fill="y")
        teks.insert(
            "1.0",
            (
                "PANDUAN KONTROL\n"
                "• Suhu minyak: atur suhu minyak dalam °C. Suhu dipakai sebagai "
                "pendorong pemanasan; Arrhenius memakai suhu tempe mutlak "
                "T(K) = T(°C) + 273,15.\n"
                "• Ketebalan tempe: ubah ketebalan irisan dalam cm; model "
                "mengonversinya ke meter (m). Irisan tebal lebih lambat memanas.\n"
                "• Kecepatan simulasi: pilih 2x, 5x, 10x, atau 20x waktu nyata.\n"
                "• Mulai/Jeda: jalankan atau jeda waktu simulasi.\n"
                "• Atur Ulang: pulihkan suhu dan konsentrasi awal model; slider "
                "tetap pada pilihan terakhir.\n"
                "• Panduan dan Definisi: buka glosarium ini.\n\n"
                "REAKSI YANG DIMODELKAN\n"
                "Glukosa + R-NH2 -> N-glikosilamina + H2O\n"
                "Ini skema efektif reaksi kondensasi tahap awal Maillard: glukosa "
                "(gula pereduksi) dan gugus amino bebas/asam amino (R-NH2) yang "
                "terdapat pada bahan tempe membentuk glikosilamina dan air. R di "
                "sini adalah sisa molekul organik, bukan konstanta gas.\n"
                "Koefisien model 1:1:1:1 menyatakan satu kemajuan reaksi memakai "
                "satu ekuivalen tiap reaktan dan membentuk satu ekuivalen produk "
                "serta air. Ini bukan stoikiometri lengkap/terukur tempe; Maillard "
                "sebenarnya melibatkan banyak molekul dan tahap lanjutan. "
                "Glikosilamina adalah produk awal, bukan pigmen cokelat.\n\n"
                "HUKUM LAJU DAN TURUNAN\n"
                "k = A * exp(-Ea / (R * T))\n"
                "r = k * [G] * [N]\n"
                "d[G]/dt = -r; d[N]/dt = -r\n"
                "d[P]/dt = r; d[H2O]/dt = r\n"
                "G = glukosa, N = gugus amino reaktif, P = glikosilamina, r = "
                "laju reaksi. Konsentrasi dalam mol/L membuat k satuannya "
                "L/(mol·s), dan r satuannya mol/(L·s). Grafik menampilkan "
                "konsentrasi spesies (mmol/L) serta r (mmol/(L·s)) terhadap waktu.\n\n"
                "DEFINISI PARAMETER DAN INDIKATOR\n"
                f"• R universal = {R_UNIVERSAL:.9f} J/(mol·K): konstanta gas "
                "universal, sama dengan yang dipakai dalam PV=nRT; di sini "
                "dipakai pada persamaan Arrhenius.\n"
                f"• Ea = {ENERGI_AKTIVASI / 1000:.1f} kJ/mol "
                f"({ENERGI_AKTIVASI:.0f} J/mol): energi aktivasi pendekatan.\n"
                f"• A = {FAKTOR_FREKUENSI:.2e} L/(mol·s): faktor frekuensi "
                "pendekatan untuk hukum laju orde dua; bukan nilai terukur tempe.\n"
                f"• [G] awal = {GLUKOSA_AWAL_MOL_L * 1000:.1f} mmol/L dan "
                f"[N] awal = {AMINO_AWAL_MOL_L * 1000:.1f} mmol/L: konsentrasi "
                "awal ilustratif, bukan analisis kandungan tempe tertentu.\n"
                "• k: konstanta laju yang bergantung pada suhu; r: laju aktual "
                "yang juga bergantung pada konsentrasi reaktan.\n"
                "• Turunan d[X]/dt: perubahan konsentrasi X tiap sekon; tanda "
                "minus berarti reaktan dikonsumsi, tanda plus produk terbentuk.\n"
                "• Suhu tempe: perkiraan suhu benda, bukan pengukuran inti nyata.\n"
                "• Ketebalan cm → m; waktu dihitung dalam s dan ditampilkan juga "
                "sebagai menit; 1 mol/L = 1000 mmol/L.\n"
                "• Grafik atas: G dan N berkurang; P bertambah. Grafik bawah: "
                "laju r. Warna berubah dari mentah ke matang mengikuti konversi "
                "reaktan sebagai ilustrasi visual saja; glikosilamina bukan pigmen "
                "cokelat dan warna bukan ukuran kematangan.\n\n"
                "BATASAN\n"
                "Model pemanasan memakai konstanta waktu sederhana dan kinetika "
                "memakai satu langkah, suhu rata-rata, serta Euler eksplisit. "
                "Nilai A, Ea, konsentrasi awal, dan stoikiometri bersifat "
                "asumsi edukatif, tidak dikalibrasi untuk tempe tertentu. "
                "Model tidak menghitung tahapan Maillard lanjutan/pigmen, kadar "
                "air, difusi, penguapan, perpindahan panas rinci, atau keamanan "
                "pangan; bukan panduan memasak."
            ),
        )
        teks.configure(state="disabled")
        jendela.protocol("WM_DELETE_WINDOW", self._tutup_panduan)

    def _tutup_panduan(self):
        if self.jendela_panduan is not None:
            self.jendela_panduan.destroy()
            self.jendela_panduan = None


def main():
    root = tk.Tk()
    SimulasiGorengTempe(root)
    root.mainloop()


if __name__ == "__main__":
    main()
