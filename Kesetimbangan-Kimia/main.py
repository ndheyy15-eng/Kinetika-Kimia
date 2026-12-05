"""Simulasi edukasi kesetimbangan pelarutan gula (sukrosa) dalam air."""

from __future__ import annotations

import math
import tkinter as tk
from tkinter import ttk


R_UNIVERSAL = 8.314462618  # J mol-1 K-1
T_REF = 298.15  # K
SOLUBILITY_REF = 2040.0  # g/L air pada 25 C, pendekatan
DELTA_H_DISSOLUTION = 10_000.0  # J/mol, entalpi pelarutan efektif pendekatan
MOLAR_MASS_SUCROSE = 342.30  # g/mol
TRANSITION_SECONDS = 1.2
FRAME_MS = 100
SUGAR_STEP_G = 10.0


def solubility_g_per_litre(temperature_k: float) -> float:
    """Perkirakan kelarutan dengan pendekatan van't Hoff di sekitar 25 C."""
    exponent = -DELTA_H_DISSOLUTION / R_UNIVERSAL * (1.0 / temperature_k - 1.0 / T_REF)
    return SOLUBILITY_REF * math.exp(max(-20.0, min(20.0, exponent)))


class SugarWaterApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Gula dan Air | Kesetimbangan Pelarutan")
        self.root.geometry("1080x740")
        self.root.minsize(900, 650)
        self.root.configure(bg="#f3f6fb")

        self.temperature_c = tk.DoubleVar(value=25.0)
        self.water_ml = tk.DoubleVar(value=100.0)
        self.total_sugar_g = 10.0
        self.start_dissolved_g = 10.0
        self.target_dissolved_g = 10.0
        self.speed_factor = 1.0
        self.transition_started = self._now()
        self.last_temperature_k = T_REF
        self.last_water_l = 0.1
        self.note = "Sistem siap. Gula yang ditambahkan mulai larut dalam air."

        self._build_ui()
        self._recalculate("Simulasi dimulai")
        self.root.after(FRAME_MS, self._tick)

    def _now(self) -> float:
        return float(self.root.tk.call("clock", "milliseconds")) / 1000.0

    def _dissolved_now(self) -> float:
        elapsed = (self._now() - self.transition_started) * self.speed_factor
        progress = min(1.0, max(0.0, elapsed / TRANSITION_SECONDS))
        progress = progress * progress * (3.0 - 2.0 * progress)
        return self.start_dissolved_g + (self.target_dissolved_g - self.start_dissolved_g) * progress

    def _build_ui(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#f3f6fb")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("TLabel", background="#f3f6fb", foreground="#17243a", font=("Segoe UI", 10))
        style.configure("Card.TLabel", background="#ffffff", foreground="#17243a", font=("Segoe UI", 10))
        style.configure("Title.TLabel", font=("Segoe UI", 20, "bold"), foreground="#12213a")
        style.configure("Subtitle.TLabel", foreground="#53647d")
        style.configure("Section.TLabel", background="#ffffff", font=("Segoe UI", 11, "bold"))
        style.configure("Value.TLabel", background="#ffffff", foreground="#1769aa", font=("Segoe UI", 10, "bold"))
        style.configure("Accent.TButton", font=("Segoe UI", 9, "bold"), padding=(8, 6))

        outer = ttk.Frame(self.root, padding=(22, 16))
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="Gula + Air: Kapan Gula Berhenti Larut?", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            outer,
            text="Visualisasi sederhana kesetimbangan pelarutan dan Prinsip Le Chatelier",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(2, 4))
        ttk.Button(outer, text="Panduan tombol & parameter", command=self._show_help).pack(
            anchor="e", pady=(0, 10)
        )

        body = ttk.Frame(outer)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=0, minsize=330)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        controls = ttk.Frame(body, style="Card.TFrame", padding=16)
        controls.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        visual = ttk.Frame(body, style="Card.TFrame", padding=14)
        visual.grid(row=0, column=1, sticky="nsew")
        visual.columnconfigure(0, weight=1)
        visual.rowconfigure(1, weight=1)

        ttk.Label(controls, text="Atur kondisi larutan", style="Section.TLabel").pack(anchor="w", pady=(0, 8))
        self._make_slider(
            controls, "Suhu air", self.temperature_c, 0, 100, "°C",
            lambda value: self._recalculate("Suhu air diubah"),
        )
        self._make_slider(
            controls, "Volume air", self.water_ml, 50, 500, "mL",
            lambda value: self._recalculate("Volume air diubah"), resolution=10,
        )

        ttk.Label(controls, text="Jumlah gula", style="Section.TLabel").pack(anchor="w", pady=(14, 5))
        ttk.Label(
            controls, text="Satu langkah tombol = 10 gram gula.",
            style="Card.TLabel", wraplength=285,
        ).pack(anchor="w", pady=(0, 6))
        sugar_buttons = ttk.Frame(controls, style="Card.TFrame")
        sugar_buttons.pack(fill="x")
        ttk.Button(
            sugar_buttons, text="− 10 g", style="Accent.TButton",
            command=lambda: self._change_sugar(-SUGAR_STEP_G),
        ).pack(side="left", padx=(0, 6))
        ttk.Button(
            sugar_buttons, text="+ 10 g", style="Accent.TButton",
            command=lambda: self._change_sugar(SUGAR_STEP_G),
        ).pack(side="left")
        self.sugar_amount_label = ttk.Label(controls, text="", style="Value.TLabel")
        self.sugar_amount_label.pack(anchor="w", pady=(5, 0))

        ttk.Label(controls, text="Percepat simulasi", style="Section.TLabel").pack(anchor="w", pady=(12, 5))
        speed_buttons = ttk.Frame(controls, style="Card.TFrame")
        speed_buttons.pack(fill="x")
        for factor in (1, 2, 5, 10):
            label = "Normal" if factor == 1 else f"{factor}×"
            ttk.Button(
                speed_buttons, text=label, style="Accent.TButton",
                command=lambda value=factor: self._set_speed(value),
            ).pack(side="left", padx=(0, 4))
        self.speed_label = ttk.Label(controls, text="Kecepatan: 1×", style="Value.TLabel")
        self.speed_label.pack(anchor="w", pady=(4, 0))

        ttk.Separator(controls).pack(fill="x", pady=12)
        ttk.Label(controls, text="Satuan yang familiar", style="Section.TLabel").pack(anchor="w", pady=(0, 5))
        self.units_label = ttk.Label(controls, text="", style="Card.TLabel", justify="left")
        self.units_label.pack(anchor="w", fill="x")
        ttk.Separator(controls).pack(fill="x", pady=10)
        ttk.Label(controls, text="Asumsi model", style="Section.TLabel").pack(anchor="w", pady=(0, 4))
        ttk.Label(
            controls,
            text="Sukrosa murni, larutan ideal, dan volume air dianggap tetap. "
            "Kelarutan dihitung sebagai pendekatan edukasi.",
            style="Card.TLabel", wraplength=285, justify="left",
        ).pack(anchor="w")
        ttk.Button(controls, text="Atur ulang", command=self._reset).pack(anchor="w", pady=(10, 0))

        ttk.Label(visual, text="Apa yang terjadi di dalam gelas?", style="Section.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        self.beaker = tk.Canvas(visual, height=270, bg="#fbfdff", highlightthickness=0)
        self.beaker.grid(row=1, column=0, sticky="nsew", pady=(8, 10))
        self.state_label = ttk.Label(visual, text="", style="Section.TLabel", wraplength=620)
        self.state_label.grid(row=2, column=0, sticky="w", pady=(0, 6))
        self.quotient_label = ttk.Label(visual, text="", style="Value.TLabel", wraplength=640)
        self.quotient_label.grid(row=3, column=0, sticky="w", pady=(0, 5))
        self.lechatelier_label = ttk.Label(visual, text="", style="Card.TLabel", wraplength=640)
        self.lechatelier_label.grid(row=4, column=0, sticky="w", pady=(0, 8))
        self.amounts_label = ttk.Label(visual, text="", style="Card.TLabel", wraplength=640)
        self.amounts_label.grid(row=5, column=0, sticky="w")

        ttk.Label(
            outer,
            text="Gula adalah sukrosa: C₁₂H₂₂O₁₁(s) ⇌ C₁₂H₂₂O₁₁(aq). Kristal hanya tersisa jika larutan jenuh.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(9, 0))

    def _make_slider(
        self,
        parent: ttk.Frame,
        label: str,
        variable: tk.DoubleVar,
        minimum: float,
        maximum: float,
        unit: str,
        callback,
        resolution: float = 1.0,
    ) -> None:
        row = ttk.Frame(parent, style="Card.TFrame")
        row.pack(fill="x", pady=4)
        ttk.Label(row, text=label, style="Card.TLabel").pack(side="left")
        value_label = ttk.Label(row, text="", style="Value.TLabel")
        value_label.pack(side="right")

        def update_label(value: str) -> None:
            number = float(value)
            value_label.configure(text=f"{number:.0f} {unit}")
            callback(number)

        tk.Scale(
            parent, variable=variable, from_=minimum, to=maximum, resolution=resolution,
            orient="horizontal", showvalue=False, command=update_label, length=280,
            bg="#ffffff", highlightthickness=0, troughcolor="#e8eef6", activebackground="#1769aa",
        ).pack(fill="x", pady=(0, 4))
        update_label(str(variable.get()))

    def _recalculate(self, reason: str) -> None:
        dissolved = min(self.total_sugar_g, self._dissolved_now())
        water_l = self.water_ml.get() / 1000.0
        temperature_k = self.temperature_c.get() + 273.15
        saturation_g_l = solubility_g_per_litre(temperature_k)
        saturation_g = saturation_g_l * water_l
        saturation_mol_l = saturation_g_l / MOLAR_MASS_SUCROSE
        q_mol_l = dissolved / water_l / MOLAR_MASS_SUCROSE
        self.start_dissolved_g = dissolved
        self.target_dissolved_g = min(self.total_sugar_g, saturation_g)
        self.transition_started = self._now()

        if self.target_dissolved_g < self.total_sugar_g - 1e-6:
            direction = "Sebagian gula belum larut; larutan mencapai jenuh."
            note = "Menambah air atau memanaskan air menaikkan kelarutan, sehingga lebih banyak gula dapat larut."
        elif self.total_sugar_g >= saturation_g - 1e-6:
            direction = "Kapasitas larut tercapai; larutan jenuh."
            note = "Gula tambahan tidak larut seluruhnya dan dapat tertinggal sebagai kristal."
        else:
            direction = "Semua gula larut; larutan belum jenuh."
            note = "Menambah gula dapat membuat lebih banyak gula larut. Jika melewati batas kelarutan, kristal akan tersisa."

        if "Suhu air diubah" in reason:
            if temperature_k > self.last_temperature_k:
                note += " Pemanasan mendukung pelarutan sukrosa pada model ini."
            elif temperature_k < self.last_temperature_k:
                note += " Pendinginan menurunkan kelarutan; gula dapat mengkristal kembali."
        if "Volume air diubah" in reason:
            if water_l > self.last_water_l:
                note += " Penambahan air mengencerkan larutan dan memberi ruang bagi gula untuk larut."
            elif water_l < self.last_water_l:
                note += " Pengurangan air memekatkan larutan; kelebihan gula dapat mengkristal."
        if "gula diubah" in reason and self.total_sugar_g > dissolved + 1e-6:
            note += " Gula berlebih tetap sebagai kristal di dasar gelas."

        self.note = f"{reason}: {direction} {note}"
        self.last_temperature_k = temperature_k
        self.last_water_l = water_l
        self.state_text = direction

    def _change_sugar(self, change_g: float) -> None:
        self.total_sugar_g = max(0.0, self.total_sugar_g + change_g)
        self._recalculate("Jumlah gula diubah")

    def _set_speed(self, factor: int) -> None:
        if factor not in (1, 2, 5, 10):
            raise ValueError("Kecepatan simulasi hanya mendukung 1×, 2×, 5×, atau 10×.")
        current_dissolved = self._dissolved_now()
        self.start_dissolved_g = current_dissolved
        self.transition_started = self._now()
        self.speed_factor = float(factor)
        self.speed_label.configure(text=f"Kecepatan: {factor}×")

    def _reset(self) -> None:
        self.temperature_c.set(25.0)
        self.water_ml.set(100.0)
        self.total_sugar_g = 10.0
        self.speed_factor = 1.0
        self.speed_label.configure(text="Kecepatan: 1×")
        self.last_temperature_k = T_REF
        self.last_water_l = 0.1
        self._recalculate("Simulasi diatur ulang")

    def _tick(self) -> None:
        dissolved = min(self.total_sugar_g, max(0.0, self._dissolved_now()))
        water_l = self.water_ml.get() / 1000.0
        temperature_k = self.temperature_c.get() + 273.15
        saturation_g_l = solubility_g_per_litre(temperature_k)
        saturation_g = saturation_g_l * water_l
        saturation_mol_l = saturation_g_l / MOLAR_MASS_SUCROSE
        q_mol_l = dissolved / water_l / MOLAR_MASS_SUCROSE
        solid_g = max(0.0, self.total_sugar_g - dissolved)
        q_over_k = q_mol_l / saturation_mol_l if saturation_mol_l > 0 else 0.0
        comparison = "Q/K < 1 (belum jenuh)" if q_over_k < 1.0 - 1e-5 else (
            "Q/K ≈ 1 (jenuh)" if q_over_k <= 1.0 + 1e-5 else "Q/K > 1 (kelebihan gula)"
        )

        self.sugar_amount_label.configure(text=f"Jumlah gula total: {self.total_sugar_g:.1f} g")
        self.units_label.configure(
            text=(
                f"Suhu: {temperature_k:.2f} K = {self.temperature_c.get():.0f} °C\n"
                f"Air: {water_l:.3f} L = {self.water_ml.get():.0f} mL\n"
                f"Gula: {self.total_sugar_g:.1f} g = {self.total_sugar_g / MOLAR_MASS_SUCROSE:.4f} mol\n"
                f"Kelarutan model: {saturation_g_l:.0f} g/L air"
            )
        )
        self.state_label.configure(text=self.state_text)
        self.quotient_label.configure(
            text=f"Quotient reaksi: Q/K = [sukrosa] / kelarutan jenuh = "
            f"{q_over_k:.3f} → {comparison}"
        )
        self.lechatelier_label.configure(text=self.note)
        self.amounts_label.configure(
            text=f"Terlarut: {dissolved:.1f} g ({dissolved / MOLAR_MASS_SUCROSE:.4f} mol)   •   "
            f"Kristal tersisa: {solid_g:.1f} g"
        )
        self._draw_beaker(dissolved, solid_g)
        self.root.after(FRAME_MS, self._tick)

    def _draw_beaker(self, dissolved_g: float, solid_g: float) -> None:
        canvas = self.beaker
        canvas.delete("all")
        width = max(320, canvas.winfo_width())
        height = max(210, canvas.winfo_height())
        center = width * 0.5
        top, bottom = 22, height - 24
        beaker_width = min(230, width * 0.58)
        left, right = center - beaker_width / 2, center + beaker_width / 2
        water_top = top + (bottom - top) * 0.34

        canvas.create_text(center, 12, text="Gula terlarut (titik)   •   Kristal gula (butiran)", fill="#53647d", font=("Segoe UI", 9))
        canvas.create_rectangle(left + 3, water_top, right - 3, bottom - 4, fill="#bde9f5", outline="")
        canvas.create_line(left + 3, water_top, right - 3, water_top, fill="#61b9d1", width=2)

        dissolved_count = min(42, int(round(4 + 38 * min(1.0, dissolved_g / max(1.0, self.total_sugar_g)))))
        for index in range(dissolved_count):
            column = index % 7
            row = index // 7
            x = left + 18 + column * (beaker_width - 36) / 6 + (row % 2) * 5
            y = water_top + 18 + row * 22
            if y < bottom - 17:
                canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill="#d89a27", outline="")

        crystal_count = min(24, int(round(solid_g / 5.0)))
        for index in range(crystal_count):
            x = left + 14 + (index * 37) % max(1, int(beaker_width - 35))
            y = bottom - 9 - (index % 3) * 3
            size = 3 + (index % 3)
            canvas.create_polygon(
                x, y - size, x + size, y, x, y + size, x - size, y,
                fill="#d89a27", outline="#ae7516",
            )

        canvas.create_line(left, top, left + 14, bottom, fill="#7e8da1", width=3)
        canvas.create_line(right, top, right - 14, bottom, fill="#7e8da1", width=3)
        canvas.create_line(left + 14, bottom, right - 14, bottom, fill="#7e8da1", width=3)
        canvas.create_text(center, bottom + 12, text="Gelas berisi air dan gula", fill="#53647d", font=("Segoe UI", 9))

    def _show_help(self) -> None:
        window = tk.Toplevel(self.root)
        window.title("Panduan simulasi gula dan air")
        window.geometry("630x570")
        window.minsize(480, 380)
        window.transient(self.root)
        text = tk.Text(
            window, wrap="word", padx=16, pady=14, font=("Segoe UI", 10),
            bg="#ffffff", fg="#17243a", relief="flat",
        )
        scrollbar = ttk.Scrollbar(window, orient="vertical", command=text.yview)
        text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        text.pack(side="left", fill="both", expand=True)
        text.insert(
            "1.0",
            "REAKSI YANG DISIMULASIKAN\n"
            "Sukrosa padat (gula kristal) ⇌ sukrosa terlarut dalam air. "
            "Gula tidak berubah menjadi zat lain; molekul gula hanya berpindah dari kristal ke larutan.\n\n"
            "FUNGSI TOMBOL\n"
            "• Slider Suhu air: atur 0–100 °C. Pada model, suhu lebih tinggi meningkatkan kelarutan gula.\n"
            "• Slider Volume air: atur banyaknya air dalam mL. Lebih banyak air dapat melarutkan lebih banyak gula.\n"
            "• +10 g / −10 g: tambahkan atau kurangi gula total. Jumlah gula tidak bisa negatif.\n"
            "• Atur ulang: kembalikan kondisi ke 25 °C, 100 mL air, dan 10 g gula.\n"
            "• Normal, 2×, 5×, 10×: pilih kecepatan animasi proses menuju keadaan setimbang. "
            "Tombol ini hanya mempercepat visualisasi, bukan mengubah kelarutan atau hasil akhir.\n"
            "• Gambar gelas: titik kuning mewakili gula terlarut; butiran kuning di dasar mewakili kristal yang belum larut.\n\n"
            "ARTI PARAMETER DAN INDIKATOR\n"
            "• T: suhu air. K = °C + 273,15.\n"
            "• V air: volume air; 1 L = 1000 mL.\n"
            "• Massa gula: jumlah total sukrosa; massa molar sukrosa C₁₂H₂₂O₁₁ = 342,30 g/mol.\n"
            "• Kelarutan jenuh: perkiraan maksimum gula terlarut per liter air pada suhu tertentu.\n"
            "• Q/K: konsentrasi sukrosa saat ini dibagi konsentrasi jenuh. Q/K < 1 berarti belum jenuh; "
            "Q/K ≈ 1 berarti jenuh; gula tambahan akan tetap sebagai kristal jika kapasitas larut tercapai.\n"
            "• Kecepatan 2×, 5×, dan 10×: faktor percepatan animasi perubahan gula terlarut.\n"
            "• R universal = 8,314462618 J mol⁻¹ K⁻¹, digunakan dalam persamaan van't Hoff "
            "untuk memperkirakan pengaruh suhu terhadap kelarutan.\n\n"
            "LE CHATELIER\n"
            "Pemanasan mendukung pelarutan pada model karena prosesnya dianggap endoterm. "
            "Penambahan air memperbesar kapasitas pelarutan. Penambahan gula menaikkan jumlah zat "
            "yang dapat larut sampai jenuh; kelebihannya menjadi kristal. Pendinginan atau pengurangan "
            "air dapat menurunkan kelarutan sehingga sebagian gula mengkristal kembali.\n\n"
            "Penyederhanaan: sukrosa dan air dianggap ideal; kelarutan memakai pendekatan van't Hoff "
            "dengan R universal dan entalpi efektif, sehingga bukan data eksperimen presisi."
        )
        text.configure(state="disabled")


def main() -> None:
    root = tk.Tk()
    SugarWaterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
