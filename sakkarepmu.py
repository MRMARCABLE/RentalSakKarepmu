"""
Tugas Praktikum PBO ke-9
Sistem Rental "Rental Sak Karepmu"

Struktur kelas:
    UnitPS (abstract class)          -> ABSTRACTION
     |-- PS4  (+ fasilitas_vr)       -> INHERITANCE
     |-- PS5  (+ fitur_4k)           -> INHERITANCE
    Transaksi                        -> OVERLOADING (hitung_total_biaya)

Pilar PBO:
    1. Abstraction    : UnitPS (ABC) + abstract method hitung_total_biaya()
    2. Encapsulation  : atribut private (_xxx) + getter/setter ber-validasi (@property)
    3. Inheritance    : PS4 dan PS5 mewarisi UnitPS
    4. Polymorphism   : - Overriding  : hitung_total_biaya() di PS4 & PS5
                        - Overloading : Transaksi.hitung_total_biaya(jam) dan
                                        Transaksi.hitung_total_biaya(jam, diskon)
"""

from abc import ABC, abstractmethod


# =====================================================================
# 1. ABSTRACTION + 2. ENCAPSULATION
# =====================================================================
class UnitPS(ABC):
    """Kelas abstrak yang merepresentasikan unit konsol PlayStation secara umum."""

    def __init__(self, id_unit: str, biaya_per_jam: float):
        # Lewat setter, supaya validasi tetap jalan saat objek dibuat
        self.id_unit = id_unit
        self.biaya_per_jam = biaya_per_jam

    # ---------- Getter & Setter id_unit ----------
    @property
    def id_unit(self) -> str:
        return self.__id_unit

    @id_unit.setter
    def id_unit(self, nilai: str):
        if not nilai or not nilai.strip():
            raise ValueError("ID unit tidak boleh kosong.")
        self.__id_unit = nilai.strip().upper()

    # ---------- Getter & Setter biaya_per_jam ----------
    @property
    def biaya_per_jam(self) -> float:
        return self.__biaya_per_jam

    @biaya_per_jam.setter
    def biaya_per_jam(self, nilai: float):
        if nilai < 0:
            raise ValueError("Biaya per jam tidak boleh negatif.")
        self.__biaya_per_jam = nilai

    # ---------- Abstract method ----------
    @abstractmethod
    def hitung_total_biaya(self, jam: int) -> float:
        """Menghitung biaya sewa berdasarkan durasi (jam). Wajib di-override."""
        pass

    @abstractmethod
    def info(self) -> str:
        """Ringkasan data unit (untuk ditampilkan di daftar)."""
        pass

    # Validasi durasi dipakai bersama oleh semua subclass
    @staticmethod
    def validasi_jam(jam: int):
        if jam <= 0:
            raise ValueError("Durasi sewa harus lebih dari 0 jam.")


# =====================================================================
# 3. INHERITANCE  (+ 4a. POLYMORPHISM: OVERRIDING)
# =====================================================================
class PS4(UnitPS):
    BIAYA_VR = 10_000  # tambahan per jam jika memakai VR

    def __init__(self, id_unit: str, biaya_per_jam: float, fasilitas_vr: bool = False):
        super().__init__(id_unit, biaya_per_jam)
        self.fasilitas_vr = fasilitas_vr

    @property
    def fasilitas_vr(self) -> bool:
        return self.__fasilitas_vr

    @fasilitas_vr.setter
    def fasilitas_vr(self, nilai: bool):
        if not isinstance(nilai, bool):
            raise ValueError("fasilitas_vr harus bernilai True/False.")
        self.__fasilitas_vr = nilai

    # OVERRIDING
    def hitung_total_biaya(self, jam: int) -> float:
        self.validasi_jam(jam)
        tarif = self.biaya_per_jam
        if self.fasilitas_vr:
            tarif += self.BIAYA_VR
        return tarif * jam

    def info(self) -> str:
        vr = "Ya" if self.fasilitas_vr else "Tidak"
        return f"{self.id_unit:<8}| PS4 | Rp{self.biaya_per_jam:>8,.0f}/jam | VR: {vr}"


class PS5(UnitPS):
    BIAYA_4K = 20_000  # tambahan per jam jika memakai mode 4K

    def __init__(self, id_unit: str, biaya_per_jam: float, fitur_4k: bool = False):
        super().__init__(id_unit, biaya_per_jam)
        self.fitur_4k = fitur_4k

    @property
    def fitur_4k(self) -> bool:
        return self.__fitur_4k

    @fitur_4k.setter
    def fitur_4k(self, nilai: bool):
        if not isinstance(nilai, bool):
            raise ValueError("fitur_4k harus bernilai True/False.")
        self.__fitur_4k = nilai

    # OVERRIDING
    def hitung_total_biaya(self, jam: int) -> float:
        self.validasi_jam(jam)
        tarif = self.biaya_per_jam
        if self.fitur_4k:
            tarif += self.BIAYA_4K
        return tarif * jam

    def info(self) -> str:
        k4 = "Ya" if self.fitur_4k else "Tidak"
        return f"{self.id_unit:<8}| PS5 | Rp{self.biaya_per_jam:>8,.0f}/jam | 4K: {k4}"


# =====================================================================
# 4b. POLYMORPHISM: OVERLOADING
# =====================================================================
class Transaksi:
    """
    Python tidak mendukung overloading seperti Java, jadi ditiru dengan
    parameter default: hitung_total_biaya(jam) dan hitung_total_biaya(jam, diskon).
    """

    def __init__(self, unit: UnitPS, nama_penyewa: str):
        self.unit = unit
        self.nama_penyewa = nama_penyewa

    @staticmethod
    def tentukan_diskon(jam: int) -> float:
        """Diskon member berdasarkan durasi sewa."""
        if jam >= 8:
            return 0.20   # 8 jam ke atas  -> 20%
        elif jam >= 5:
            return 0.15   # 5 - 7 jam      -> 15%
        elif jam >= 3:
            return 0.10   # 3 - 4 jam      -> 10%
        return 0.0        # kurang dari 3 jam -> tanpa diskon

    def hitung_total_biaya(self, jam: int, diskon: float = None) -> float:
        # Versi 1: hitung_total_biaya(jam)         -> tanpa diskon
        # Versi 2: hitung_total_biaya(jam, diskon) -> setelah dipotong diskon
        total = self.unit.hitung_total_biaya(jam)
        if diskon is None:
            return total
        if not 0 <= diskon <= 1:
            raise ValueError("Diskon harus antara 0 dan 1 (contoh 0.1 = 10%).")
        return total - (total * diskon)


# =====================================================================
# PROGRAM UTAMA
# =====================================================================
def rupiah(angka: float) -> str:
    return f"Rp{angka:,.0f}".replace(",", ".")


def input_ya_tidak(pesan: str) -> bool:
    while True:
        jawab = input(pesan).strip().lower()
        if jawab in ("y", "ya"):
            return True
        if jawab in ("t", "n", "tidak"):
            return False
        print("  Jawab dengan y/t.")


def main():
    # ---- Daftar unit (LIST objek) ----
    daftar_unit = [
        PS4("PS4-01", 15_000),
        PS4("PS4-02", 15_000),
        PS4("PS4-03", 18_000),
        PS5("PS5-01", 25_000),
        PS5("PS5-02", 25_000),
        PS5("PS5-03", 30_000),
    ]

    print("=" * 60)
    print("        RENTAL SAK KAREPMU - SISTEM PERSEWAAN PS")
    print("=" * 60)
    print("DAFTAR UNIT TERSEDIA")
    print("-" * 60)
    for no, unit in enumerate(daftar_unit, start=1):
        print(f"{no}. {unit.info()}")
    print("-" * 60)
    print("Tambahan: PS4 + VR = Rp10.000/jam | PS5 + 4K = Rp20.000/jam")
    print("Diskon member: 3-4 jam 10% | 5-7 jam 15% | >=8 jam 20%")
    print("=" * 60)

    try:
        nama = input("Nama penyewa              : ").strip() or "Pelanggan"
        pilih = int(input(f"Pilih unit (1-{len(daftar_unit)})        : "))
        if not 1 <= pilih <= len(daftar_unit):
            raise ValueError("Nomor unit tidak ada dalam daftar.")
        unit = daftar_unit[pilih - 1]

        # Opsi tambahan sesuai jenis unit (polimorfisme sederhana lewat isinstance)
        if isinstance(unit, PS4):
            unit.fasilitas_vr = input_ya_tidak("Pakai fasilitas VR? (y/t)   : ")
        elif isinstance(unit, PS5):
            unit.fitur_4k = input_ya_tidak("Pakai mode 4K? (y/t)        : ")

        jam = int(input("Durasi sewa (jam)         : "))
        member = input_ya_tidak("Member? (y/t)              : ")

        transaksi = Transaksi(unit, nama)
        total_normal = transaksi.hitung_total_biaya(jam)
        persen = Transaksi.tentukan_diskon(jam) if member else 0.0
        total_bayar = transaksi.hitung_total_biaya(jam, persen)

        print("\n" + "=" * 60)
        print("                      NOTA PERSEWAAN")
        print("=" * 60)
        print(f"Penyewa        : {transaksi.nama_penyewa}")
        print(f"Unit           : {unit.info()}")
        print(f"Durasi         : {jam} jam")
        print(f"Total normal   : {rupiah(total_normal)}")
        print(f"Diskon member  : {persen * 100:.0f}%")
        print(f"TOTAL BAYAR    : {rupiah(total_bayar)}")
        print("=" * 60)

    except ValueError as e:
        print(f"\n[ERROR] Input tidak valid: {e}")


if __name__ == "__main__":
    main()