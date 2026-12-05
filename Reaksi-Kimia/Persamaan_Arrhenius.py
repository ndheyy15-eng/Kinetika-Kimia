from Model_Goreng_Tempe import (
    AMINO_AWAL_MOL_L,
    ENERGI_AKTIVASI,
    FAKTOR_FREKUENSI,
    GLUKOSA_AWAL_MOL_L,
    R_UNIVERSAL,
    SUHU_AWAL_C,
    hukum_laju,
    langkah_simulasi,
    turunan_laju,
)

SUHU_MINYAK_C = 170.0
KETEBALAN_TEMPE_CM = 1.0
LAMA_SIMULASI_S = 600


def main():
    suhu_tempe_c = SUHU_AWAL_C
    glukosa = GLUKOSA_AWAL_MOL_L
    amino = AMINO_AWAL_MOL_L
    produk = 0.0
    air_ekuivalen = 0.0

    print("Model edukatif tahap awal reaksi Maillard saat menggoreng tempe")
    print("Glukosa + R-NH2 -> N-glikosilamina + H2O (skema efektif)")
    print("Hukum laju: r = k[G][N]")
    print(f"R = {R_UNIVERSAL:.9f} J/(mol K)")
    print(
        f"Ea = {ENERGI_AKTIVASI / 1000:.1f} kJ/mol "
        f"({ENERGI_AKTIVASI:.0f} J/mol)"
    )
    print(
        f"A = {FAKTOR_FREKUENSI:.2e} L/(mol s), "
        f"[G]0 = {glukosa * 1000:.1f} mmol/L, "
        f"[N]0 = {amino * 1000:.1f} mmol/L"
    )
    print(
        f"Minyak = {SUHU_MINYAK_C:.0f} C, "
        f"ketebalan = {KETEBALAN_TEMPE_CM:.1f} cm\n"
    )
    print(
        "Waktu (menit) | Suhu tempe (C/K) | [G] mmol/L | [N] mmol/L | "
        "[P] mmol/L | r mmol/(L s)"
    )

    for waktu_s in range(LAMA_SIMULASI_S + 1):
        if waktu_s % 60 == 0:
            suhu_k = suhu_tempe_c + 273.15
            laju = hukum_laju(glukosa, amino, suhu_tempe_c)
            print(
                f"{waktu_s / 60:13.0f} | {suhu_tempe_c:6.1f}/{suhu_k:6.1f} | "
                f"{glukosa * 1000:10.3f} | {amino * 1000:10.3f} | "
                f"{produk * 1000:10.3f} | {laju * 1000:12.4g}"
            )
        suhu_tempe_c, keadaan, _laju_langkah = langkah_simulasi(
            suhu_tempe_c,
            glukosa,
            amino,
            produk,
            air_ekuivalen,
            SUHU_MINYAK_C,
            KETEBALAN_TEMPE_CM,
            1.0,
        )
        glukosa, amino, produk, air_ekuivalen = keadaan

    laju = hukum_laju(glukosa, amino, suhu_tempe_c)
    turunan = turunan_laju(glukosa, amino, suhu_tempe_c)
    print(
        "\nTurunan akhir (mol/(L s)): "
        f"d[G]/dt={turunan[0]:.4g}, d[N]/dt={turunan[1]:.4g}, "
        f"d[P]/dt={turunan[2]:.4g}, d[H2O]/dt={turunan[3]:.4g}"
    )
    print(f"Laju akhir r = {laju:.4g} mol/(L s)")
    print(
        "\nA, Ea, konsentrasi awal, dan stoikiometri adalah asumsi ilustratif. "
        "Produk yang dimodelkan ialah intermediat awal, bukan pigmen cokelat "
        "atau ukuran kematangan."
    )


if __name__ == "__main__":
    main()
