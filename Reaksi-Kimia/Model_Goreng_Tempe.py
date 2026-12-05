import math

R_UNIVERSAL = 8.314462618  # J/(mol K)
FAKTOR_FREKUENSI = 1.0e8  # L/(mol s), asumsi model
ENERGI_AKTIVASI = 80_000.0  # J/mol, asumsi model
SUHU_AWAL_C = 25.0
GLUKOSA_AWAL_MOL_L = 0.020
AMINO_AWAL_MOL_L = 0.010

# Skema efektif tahap awal Maillard; koefisien bukan stoikiometri universal tempe.
STOIKIOMETRI = (-1, -1, 1, 1)


def konstanta_laju_arrhenius(suhu_c):
    suhu_k = suhu_c + 273.15
    if suhu_k <= 0:
        raise ValueError("Suhu mutlak harus lebih besar dari 0 K.")
    return FAKTOR_FREKUENSI * math.exp(
        -ENERGI_AKTIVASI / (R_UNIVERSAL * suhu_k)
    )


def hukum_laju(glukosa_mol_l, amino_mol_l, suhu_c):
    k = konstanta_laju_arrhenius(suhu_c)
    return k * max(0.0, glukosa_mol_l) * max(0.0, amino_mol_l)


def turunan_laju(glukosa_mol_l, amino_mol_l, suhu_c):
    laju = hukum_laju(glukosa_mol_l, amino_mol_l, suhu_c)
    return tuple(koefisien * laju for koefisien in STOIKIOMETRI)


def langkah_simulasi(
    suhu_tempe_c,
    glukosa_mol_l,
    amino_mol_l,
    produk_mol_l,
    air_ekuivalen_mol_l,
    suhu_minyak_c,
    ketebalan_cm,
    durasi_s,
):
    if ketebalan_cm <= 0 or durasi_s < 0:
        raise ValueError("Ketebalan harus positif dan durasi tidak negatif.")

    ketebalan_m = ketebalan_cm / 100.0
    konstanta_waktu_s = 40.0 * (ketebalan_m / 0.01) ** 2
    fraksi_pemanasan = 1.0 - math.exp(-durasi_s / konstanta_waktu_s)
    suhu_baru_c = suhu_tempe_c + (
        suhu_minyak_c - suhu_tempe_c
    ) * fraksi_pemanasan

    suhu_reaksi_c = (suhu_tempe_c + suhu_baru_c) / 2.0
    turunan = turunan_laju(glukosa_mol_l, amino_mol_l, suhu_reaksi_c)
    laju = -turunan[0]
    kemajuan = min(laju * durasi_s, glukosa_mol_l, amino_mol_l)
    perubahan = tuple(nu * kemajuan for nu in STOIKIOMETRI)

    keadaan_baru = (
        max(0.0, glukosa_mol_l + perubahan[0]),
        max(0.0, amino_mol_l + perubahan[1]),
        produk_mol_l + perubahan[2],
        air_ekuivalen_mol_l + perubahan[3],
    )
    return suhu_baru_c, keadaan_baru, laju
