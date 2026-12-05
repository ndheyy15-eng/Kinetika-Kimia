# Simulasi Kesetimbangan Gula dan Air

Aplikasi desktop interaktif berbahasa Indonesia untuk mengenalkan kesetimbangan pelarutan sukrosa:

**C₁₂H₂₂O₁₁(s) ⇌ C₁₂H₂₂O₁₁(aq)**

## Menjalankan dari Python

- Windows dengan Python 3 dan Tkinter: `python main.py`
- Tidak memerlukan pustaka pihak ketiga saat dijalankan dari Python.

Atur suhu dan volume air, lalu tambahkan/kurangi gula dengan tombol 10 g. Tombol **2×**, **5×**, dan **10×** mempercepat animasi menuju kondisi akhir; **Normal** mengembalikan kecepatan biasa. Percepatan hanya mengubah laju visual, bukan perhitungan kelarutan atau hasil kesetimbangannya. Titik kuning pada gelas mewakili gula terlarut; butiran kuning di dasar mewakili kristal yang tersisa setelah larutan jenuh. **Panduan tombol & parameter** menjelaskan kontrol, satuan, dan indikator Q/K.

## Le Chatelier dan satuan

Model memperlihatkan bahwa pemanasan meningkatkan kapasitas pelarutan, penambahan air memungkinkan lebih banyak gula larut, dan gula berlebih tertinggal sebagai kristal. Indikator **Q/K** membandingkan konsentrasi sukrosa saat ini dengan kelarutan jenuh: Q/K < 1 belum jenuh, Q/K ≈ 1 jenuh, dan Q/K > 1 menandakan larutan sesaat memiliki gula berlebih yang akan mengkristal.

Aplikasi menampilkan suhu dalam K dan °C, air dalam L dan mL, massa gula dalam g, serta jumlah zat dalam mol. Konversi suhu menggunakan `K = °C + 273,15`; volume menggunakan `1 L = 1000 mL`. Konstanta gas ideal universal `R = 8,314462618 J mol⁻¹ K⁻¹` digunakan dalam pendekatan van't Hoff untuk pengaruh suhu terhadap kelarutan.

## Membuat berkas EXE di Windows

Jalankan `build_exe.bat` pada Windows dengan Python terpasang dan koneksi internet. Skrip memasang PyInstaller bila belum tersedia, lalu menghasilkan:

`dist\KesetimbanganKimia.exe`

Berkas EXE bersifat mandiri dan dapat dijalankan pada Windows tanpa memasang Python. Pembuatan EXE harus dilakukan pada Windows.

## Asumsi model

Model menganggap sukrosa dan air ideal, menggunakan kelarutan pendekatan 2040 g/L pada 25 °C dan entalpi pelarutan efektif sekitar 10 kJ/mol pada persamaan van't Hoff. Ini merupakan penyederhanaan edukasi, bukan data eksperimen presisi. Visualisasi partikel bersifat ilustratif, bukan representasi skala molekuler.
