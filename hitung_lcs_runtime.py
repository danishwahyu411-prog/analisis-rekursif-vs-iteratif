
import csv
import time
import math
import statistics
from pathlib import Path

try:
    import matplotlib.pyplot as plt
except ImportError:
    raise SystemExit(
        "Matplotlib belum terpasang. Jalankan: pip install matplotlib"
    )

BASE = Path(r"D:\SEMESTER INI\AKA\TUBES")
HASIL = BASE / "hasil"

FILE_USER_1 = HASIL / "sequence_user_1250.txt"
FILE_USER_2 = HASIL / "sequence_user_34218.txt"

FILE_CSV = HASIL / "analisis_waktu_lcs.csv"
FILE_GRAFIK = HASIL / "grafik_running_time_lcs.png"
FILE_GRAFIK_LOG = HASIL / "grafik_running_time_lcs_log.png"
FILE_ANALISIS = HASIL / "analisis_kompleksitas_lcs.txt"

SIZES = [
    1, 10, 20, 50, 100, 200,
    500, 1000, 2000, 5000, 10000
]

REPEAT = 3

def baca_sequence(lokasi):

    if not lokasi.exists():
        raise FileNotFoundError(
            f"File tidak ditemukan: {lokasi}"
        )

    with open(lokasi, "r", encoding="utf-8") as file:
        sequence = file.read().strip()

    if not set(sequence).issubset({"P", "L", "C"}):
        raise ValueError(
            "Sequence mengandung karakter yang tidak valid."
        )

    return sequence

def lcs_iteratif(a, b):
    
    if len(b) > len(a):
        a, b = b, a

    mask = {}

    for posisi, karakter in enumerate(b):
        mask[karakter] = (
            mask.get(karakter, 0) | (1 << posisi)
        )

    d = 0

    for karakter in a:

        x = mask.get(karakter, 0) | d
        y = (d << 1) | 1

        d = x & ~(x - y)

    return d.bit_count()

def hitung_prefix_lcs(a, b):

    if not b:
        return [0]

    mask = {}

    for posisi, karakter in enumerate(b):
        mask[karakter] = (
            mask.get(karakter, 0) | (1 << posisi)
        )

    d = 0

    for karakter in a:

        x = mask.get(karakter, 0) | d
        y = (d << 1) | 1

        d = x & ~(x - y)

    posisi_bit = []

    while d:

        bit_terkecil = d & -d
        posisi = bit_terkecil.bit_length() - 1

        posisi_bit.append(posisi)

        d ^= bit_terkecil

    hasil = [0] * (len(b) + 1)

    jumlah = 0
    indeks = 0

    for posisi in range(len(b)):

        if (
            indeks < len(posisi_bit)
            and posisi_bit[indeks] == posisi
        ):
            jumlah += 1
            indeks += 1

        hasil[posisi + 1] = jumlah

    return hasil

def lcs_rekursif(a, b):

    if not a or not b:
        return ""

    if len(a) == 1:

        if a[0] in b:
            return a[0]

        return ""

    if len(b) == 1:

        if b[0] in a:
            return b[0]

        return ""

    tengah = len(a) // 2

    bagian_kiri = a[:tengah]
    bagian_kanan = a[tengah:]

    nilai_kiri = hitung_prefix_lcs(
        bagian_kiri,
        b
    )

    nilai_kanan = hitung_prefix_lcs(
        bagian_kanan[::-1],
        b[::-1]
    )

    panjang_b = len(b)

    nilai_terbaik = -1
    titik_bagi = 0

    for posisi in range(panjang_b + 1):

        nilai = (
            nilai_kiri[posisi]
            + nilai_kanan[panjang_b - posisi]
        )

        if nilai > nilai_terbaik:
            nilai_terbaik = nilai
            titik_bagi = posisi

    b_kiri = b[:titik_bagi]
    b_kanan = b[titik_bagi:]

    hasil_kiri = lcs_rekursif(
        bagian_kiri,
        b_kiri
    )

    hasil_kanan = lcs_rekursif(
        bagian_kanan,
        b_kanan
    )

    return hasil_kiri + hasil_kanan

def ukur_waktu(fungsi, a, b):

    waktu = []
    hasil = None

    for _ in range(REPEAT):

        mulai = time.perf_counter()

        hasil = fungsi(a, b)

        selesai = time.perf_counter()

        durasi = selesai - mulai

        waktu.append(durasi)

    waktu_median = statistics.median(waktu)

    return waktu_median, hasil

def hitung_eksponen(sizes, times):

    data = [
        (n, t)
        for n, t in zip(sizes, times)
        if n >= 100 and t > 0
    ]

    if len(data) < 2:
        return None

    x = [math.log(n) for n, t in data]
    y = [math.log(t) for n, t in data]

    rata_x = statistics.mean(x)
    rata_y = statistics.mean(y)

    pembilang = sum(
        (a - rata_x) * (b - rata_y)
        for a, b in zip(x, y)
    )

    penyebut = sum(
        (a - rata_x) ** 2
        for a in x
    )

    if penyebut == 0:
        return None

    return pembilang / penyebut

def main():

    print("=" * 65)
    print("ANALISIS RUNNING TIME ALGORITMA LCS")
    print("=" * 65)

    print("\nMembaca sequence pengguna...")

    user_1250 = baca_sequence(FILE_USER_1)
    user_34218 = baca_sequence(FILE_USER_2)

    panjang_maksimum = min(
        len(user_1250),
        len(user_34218)
    )

    for n in SIZES:

        if n > panjang_maksimum:
            raise ValueError(
                f"Ukuran {n} melebihi panjang sequence."
            )

    print("Panjang User 1250 :", len(user_1250))
    print("Panjang User 34218:", len(user_34218))

    print("\nMulai pengujian running time...")
    print("Setiap ukuran diuji sebanyak", REPEAT, "kali.")

    hasil_pengujian = []

    ukuran_teruji = []
    waktu_iteratif = []
    waktu_rekursif = []

    for n in SIZES:

        print("\n" + "-" * 65)
        print("Ukuran masukan:", n)

        a = user_1250[:n]
        b = user_34218[:n]

        waktu_i, hasil_i = ukur_waktu(
            lcs_iteratif,
            a,
            b
        )

        waktu_r, hasil_r = ukur_waktu(
            lcs_rekursif,
            a,
            b
        )

        panjang_r = len(hasil_r)

        if hasil_i != panjang_r:

            raise RuntimeError(
                f"Hasil LCS berbeda pada ukuran {n}."
            )

        print("Panjang LCS:", hasil_i)

        print(
            f"Waktu iteratif : {waktu_i * 1000:.6f} ms"
        )

        print(
            f"Waktu rekursif : {waktu_r * 1000:.6f} ms"
        )

        print("Hasil LCS sama :", hasil_i == panjang_r)

        ukuran_teruji.append(n)
        waktu_iteratif.append(waktu_i)
        waktu_rekursif.append(waktu_r)

        hasil_pengujian.append({
            "ukuran_input": n,
            "panjang_lcs": hasil_i,
            "waktu_iteratif_ms": waktu_i * 1000,
            "waktu_rekursif_ms": waktu_r * 1000
        })


    print("\nMenyimpan hasil pengujian...")

    with open(
        FILE_CSV,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        kolom = [
            "ukuran_input",
            "panjang_lcs",
            "waktu_iteratif_ms",
            "waktu_rekursif_ms"
        ]

        penulis = csv.DictWriter(
            file,
            fieldnames=kolom
        )

        penulis.writeheader()
        penulis.writerows(hasil_pengujian)


    print("Membuat grafik running time...")

    plt.figure(figsize=(10, 6))

    plt.plot(
        ukuran_teruji,
        [t * 1000 for t in waktu_iteratif],
        marker="o",
        label="Iteratif (Bit-parallel)"
    )

    plt.plot(
        ukuran_teruji,
        [t * 1000 for t in waktu_rekursif],
        marker="s",
        label="Rekursif (Hirschberg)"
    )

    plt.xlabel("Ukuran Input (N)")
    plt.ylabel("Running Time (milidetik)")
    plt.title("Perbandingan Running Time Algoritma LCS")

    plt.grid(True)
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        FILE_GRAFIK,
        dpi=300
    )

    plt.close()

    plt.figure(figsize=(10, 6))

    plt.loglog(
        ukuran_teruji,
        waktu_iteratif,
        marker="o",
        label="Iteratif (Bit-parallel)"
    )

    plt.loglog(
        ukuran_teruji,
        waktu_rekursif,
        marker="s",
        label="Rekursif (Hirschberg)"
    )

    ukuran_maksimum = ukuran_teruji[-1]

    waktu_acuan = [
        waktu_iteratif[-1] * (n / ukuran_maksimum) ** 2
        for n in ukuran_teruji
    ]

    plt.loglog(
        ukuran_teruji,
        waktu_acuan,
        linestyle="--",
        label="Garis acuan O(N²)"
    )

    plt.xlabel("Ukuran Input (N) - Log")
    plt.ylabel("Running Time (detik) - Log")
    plt.title("Grafik Log-Log Running Time Algoritma LCS")

    plt.grid(True, which="both")
    plt.legend()
    plt.tight_layout()

    plt.savefig(
        FILE_GRAFIK_LOG,
        dpi=300
    )

    plt.close()

    eksponen_i = hitung_eksponen(
        ukuran_teruji,
        waktu_iteratif
    )

    eksponen_r = hitung_eksponen(
        ukuran_teruji,
        waktu_rekursif
    )

    with open(
        FILE_ANALISIS,
        "w",
        encoding="utf-8"
    ) as file:

        file.write("ANALISIS KOMPLEKSITAS ALGORITMA LCS\n")
        file.write("=" * 55 + "\n\n")

        file.write("1. ALGORITMA ITERATIF\n")
        file.write(
            "Metode: Bit-parallel menggunakan perulangan.\n"
        )

        file.write(
            "Kompleksitas waktu: O(n * ceil(m/w)) "
            "operasi word.\n"
        )

        file.write(
            "Dalam Big-O dengan ukuran word konstan: O(nm).\n\n"
        )

        file.write("2. ALGORITMA REKURSIF\n")
        file.write(
            "Metode: Hirschberg dengan pembagian masalah "
            "secara rekursif.\n"
        )

        file.write(
            "Kompleksitas waktu: O(nm) secara asimtotik.\n\n"
        )

        file.write("3. PENGUJIAN EKSPERIMEN\n")

        file.write(
            "Kedua sequence diuji dengan panjang yang sama.\n"
        )

        file.write(
            "Ukuran input: " +
            ", ".join(map(str, ukuran_teruji)) +
            "\n\n"
        )

        file.write(
            f"Estimasi eksponen iteratif: {eksponen_i:.4f}\n"
        )

        file.write(
            f"Estimasi eksponen rekursif: {eksponen_r:.4f}\n\n"
        )

        file.write(
            "Untuk input dengan panjang kedua sequence sama "
            "(n = m = N), kelas kompleksitas waktu teoritis "
            "kedua implementasi adalah O(N^2), dengan "
            "peningkatan faktor praktis dari bit-parallel.\n"
        )

    print("\n" + "=" * 65)
    print("RINGKASAN HASIL PENGUJIAN")
    print("=" * 65)

    print(
        f"{'Ukuran':>10} "
        f"{'Iteratif (ms)':>18} "
        f"{'Rekursif (ms)':>18}"
    )

    for n, ti, tr in zip(
        ukuran_teruji,
        waktu_iteratif,
        waktu_rekursif
    ):

        print(
            f"{n:>10} "
            f"{ti * 1000:>18.6f} "
            f"{tr * 1000:>18.6f}"
        )

    print("\nEstimasi eksponen empiris:")

    print(
        f"Iteratif : {eksponen_i:.4f}"
    )

    print(
        f"Rekursif : {eksponen_r:.4f}"
    )

    print("\nKompleksitas teoritis:")
    print("Iteratif : O(nm), bit-parallel")
    print("Rekursif : O(nm), Hirschberg")
    print("Jika n = m = N, keduanya O(N^2).")

    print("\n" + "=" * 65)
    print("PENGUJIAN SELESAI")
    print("=" * 65)

    print("CSV              :", FILE_CSV)
    print("Grafik linear    :", FILE_GRAFIK)
    print("Grafik log-log   :", FILE_GRAFIK_LOG)
    print("Analisis         :", FILE_ANALISIS)


if __name__ == "__main__":
    main()
