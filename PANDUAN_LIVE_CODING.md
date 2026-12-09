# Panduan Belajar & Live Coding: Sistem Rental PS ("Rental Sak Karepmu")

> **Cara terbaik memakai panduan ini:**
> Buka **`sakkarepmu.py`** di sebelah kiri layar dan **`PANDUAN_LIVE_CODING.md`** ini di sebelah kanan layar. Semua nomor baris di panduan ini mengacu persis ke `sakkarepmu.py`.

---

## 1. Gambaran Besar (Analogi Bahasa Awam)

Bayangkan kamu diminta membuat **program mesin kasir untuk rental PlayStation**.
Di tempat rental ini ada aturan bisnis sederhana:
1. Ada 2 jenis konsol: **PS4** dan **PS5**.
2. Keduanya sama-sama punya **ID Unit** (misal `PS4-01`) dan **Biaya Sewa per Jam**.
3. Tiap jenis PS punya fitur tambahan yang beda:
   - **PS4** bisa tambah **VR** (+Rp10.000/jam).
   - **PS5** bisa tambah **Mode 4K** (+Rp20.000/jam).
4. Kalau penyewanya **Member**, dia dapat **diskon** tergantung lama mainnya:
   - 3–4 jam: diskon **10%**
   - 5–7 jam: diskon **15%**
   - 8 jam ke atas: diskon **20%**

Daripada menulis semuanya campur aduk, soal praktikum mewajibkan kita memakai **4 Pilar PBO (Pemrograman Berorientasi Objek)**. Berikut peta hubungannya dengan kode kita:

```text
                 ┌───────────────────────────┐
                 │      UnitPS (Induk)       │  --> 1. ABSTRACTION (Kerangka/Kontrak Dasar)
                 │ - __id_unit               │  --> 2. ENCAPSULATION (Data dikunci pakai __
                 │ - __biaya_per_jam         │      dan dijaga satpam @property)
                 └─────────────┬─────────────┘
                               │ mewarisi (3. INHERITANCE)
               ┌───────────────┴───────────────┐
               ▼                               ▼
     ┌───────────────────┐           ┌───────────────────┐
     │    PS4 (Anak)     │           │    PS5 (Anak)     │
     │ + __fasilitas_vr  │           │ + __fitur_4k      │
     │ hitung_total()    │           │ hitung_total()    │ --> 4a. POLYMORPHISM: OVERRIDING
     └───────────────────┘           └───────────────────┘     (Nama fungsi sama, rumus beda)

     ┌───────────────────────────────────────────────────┐
     │                    Transaksi                      │
     │ - hitung_total_biaya(jam)          -> harga asli  │ --> 4b. POLYMORPHISM: OVERLOADING
     │ - hitung_total_biaya(jam, diskon)  -> potong disc │     (1 fungsi bisa 2 cara panggil)
     └───────────────────────────────────────────────────┘
```

---

## 2. Bedah Kode Baris demi Baris (`sakkarepmu.py`)

### Bagian A: Persiapan Alat Abstraksi (Baris 20)
```python
from abc import ABC, abstractmethod
```
* **Artinya secara awam:** Kita meminjam cetakan resmi dari Python bernama `ABC` (*Abstract Base Class*) dan stempel `@abstractmethod`.
* **Kenapa butuh ini?** Untuk membuat kelas induk yang sifatnya hanya **"aturan/kontrak"**, tidak boleh disewakan langsung (karena di dunia nyata tidak ada konsol bernama "UnitPS umum" — yang ada pasti wujud nyatanya, yaitu PS4 atau PS5).

---

### Bagian B: Kelas Induk `UnitPS` — *Abstraction & Encapsulation* (Baris 26–72)

#### 1. Deklarasi & Konstruktor `__init__` (Baris 26–32)
```python
class UnitPS(ABC):
    def __init__(self, id_unit: str, biaya_per_jam: float):
        self.id_unit = id_unit
        self.biaya_per_jam = biaya_per_jam
```
* `class UnitPS(ABC):` menandakan `UnitPS` adalah **kelas abstrak** (karena menempelkan `ABC`).
* `__init__` adalah fungsi yang **otomatis dijalankan pertama kali** saat objek PS dibuat.
* **Detail cerdas di Baris 31–32 (Nilai Plus di Mata Dosen!):**
  Perhatikan kita menulis `self.id_unit = id_unit` (TANPA garis bawah `__`), padahal di bawahnya data disimpan di `self.__id_unit`.
  **Kenapa?** Supaya saat objek pertama kali dibuat, datanya **wajib lewat pintu pemeriksaan (`setter`)** dulu! Kalau kita tulis `self.__id_unit = id_unit` di sini, pemeriksaan bisa kebobolan waktu awal pembuatan objek.

#### 2. Enkapsulasi: Brankas `__` + Satpam `@property` (Baris 35–54)
```python
    @property
    def id_unit(self) -> str:
        return self.__id_unit

    @id_unit.setter
    def id_unit(self, nilai: str):
        if not nilai or not nilai.strip():
            raise ValueError("ID unit tidak boleh kosong.")
        self.__id_unit = nilai.strip().upper()
```
* **Apa itu `__id_unit` (dua garis bawah)?**
  Tanda `__` membuat variabel menjadi **Private** (terkunci di dalam kelas). Orang luar tidak bisa mengubah `unit.__id_unit = ""` secara paksa.
* **Apa itu `@property` (Getter) dan `@id_unit.setter` (Setter)?**
  Anggap seperti **loket bank**:
  - `@property` (**Getter**): Loket untuk **melihat/mengambil** data (`print(unit.id_unit)`).
  - `@...setter` (**Setter**): Satpam pemeriksa saat seseorang mau **mengisi/mengubah** data (`unit.id_unit = "ps4-01"`).
* **Apa yang dilakukan satpam Setter kita?**
  - Pada `id_unit` (Baris 40–43): Kalau kosong, tolak (`raise ValueError`). Kalau valid, hapus spasi berlebih (`.strip()`) dan ubah jadi huruf kapital (`.upper()`).
  - Pada `biaya_per_jam` (Baris 50–54): Kalau harganya minus (`nilai < 0`), tolak dengan `raise ValueError("Biaya per jam tidak boleh negatif.")`. Ini memenuhi syarat soal nomor 2!

#### 3. Kontrak Wajib `@abstractmethod` (Baris 57–65)
```python
    @abstractmethod
    def hitung_total_biaya(self, jam: int) -> float:
        pass

    @abstractmethod
    def info(self) -> str:
        pass
```
* Isinya cuma `pass` (kosong), karena `UnitPS` belum tahu apakah nanti ada tambahan VR atau 4K.
* Stempel `@abstractmethod` memaksa: **"Siapa pun kelas anak yang mewarisi `UnitPS` WAJIB membuat fungsi `hitung_total_biaya` dan `info` versi mereka sendiri. Kalau lupa dibuat, Python otomatis menolak jalan!"**

#### 4. Fungsi Cek Jam `@staticmethod` (Baris 68–71)
```python
    @staticmethod
    def validasi_jam(jam: int):
        if jam <= 0:
            raise ValueError("Durasi sewa harus lebih dari 0 jam.")
```
* Memastikan orang tidak bisa menyewa `0` jam atau `-3` jam.
* Dipakaikan `@staticmethod` karena fungsi ini hanya mengecek angka `jam` saja (tidak butuh melihat data `self` seperti ID unit atau harga).

---

### Bagian C: Kelas Anak `PS4` dan `PS5` — *Inheritance & Overriding* (Baris 77–135)

Mari lihat `PS4` (Baris 77–104) — kalau kamu paham `PS4`, kamu otomatis paham `PS5` karena polanya kembar 100%!

```python
class PS4(UnitPS):
    BIAYA_VR = 10_000

    def __init__(self, id_unit: str, biaya_per_jam: float, fasilitas_vr: bool = False):
        super().__init__(id_unit, biaya_per_jam)
        self.fasilitas_vr = fasilitas_vr
```
* `class PS4(UnitPS):` -> **Inheritance (Pewarisan)**. Artinya `PS4` adalah anak dari `UnitPS`, sehingga otomatis punya `id_unit`, `biaya_per_jam`, dan `validasi_jam` tanpa perlu menulis ulang!
* `10_000` -> Garis bawah pada angka di Python hanyalah pemisah ribuan agar mata kita tidak salah baca nol (`10_000` = `10000`).
* `super().__init__(id_unit, biaya_per_jam)` -> `super()` artinya **"panggil kelas Induk (`UnitPS`)"**. Kita menyerahkan urusan penyimpanan `id_unit` dan `biaya_per_jam` ke Induk, lalu `PS4` cukup mengurus fitur khasnya sendiri, yaitu `self.fasilitas_vr` (default `False` alias awalnya tidak pakai VR).
* **Baris 84–92:** Getter & Setter untuk `__fasilitas_vr`, memastikan isinya benar-benar `True` atau `False` (`isinstance(nilai, bool)`).
* **Baris 95–100 (Overriding `hitung_total_biaya`):**
  ```python
  def hitung_total_biaya(self, jam: int) -> float:
      self.validasi_jam(jam)
      tarif = self.biaya_per_jam
      if self.fasilitas_vr:
          tarif += self.BIAYA_VR
      return tarif * jam
  ```
  Inilah **Polymorphism — Overriding**: nama fungsinya sama persis dengan yang ada di `UnitPS`, tapi isinya disesuaikan khusus untuk `PS4` (ditambah `10_000`/jam kalau `fasilitas_vr` bernilai `True`).
* **Baris 107–135 (`class PS5`):** Kembar dengan `PS4`! Bedanya hanya:
  - `BIAYA_4K = 20_000`
  - Atributnya `fitur_4k`

---

### Bagian D: Kelas `Transaksi` — *Polymorphism: Overloading* (Baris 140–170)

#### 1. Penyimpan Data Sewa & Aturan Diskon (Baris 146–159)
```python
    @staticmethod
    def tentukan_diskon(jam: int) -> float:
        if jam >= 8:
            return 0.20   # 20%
        elif jam >= 5:
            return 0.15   # 15%
        elif jam >= 3:
            return 0.10   # 10%
        return 0.0
```
* **Hati-hati urutan `if` saat live coding!** Harus dicek dari yang **paling besar (`>= 8`) ke kecil (`>= 3`)**. Kalau `if jam >= 3:` ditaruh paling atas, orang yang sewa 10 jam akan dianggap memenuhi `>= 3` dan cuma dapat diskon 10%!

#### 2. Trik *Overloading* di Python (Baris 161–169) — *Sering Ditanya Dosen!*
```python
    def hitung_total_biaya(self, jam: int, diskon: float = None) -> float:
        total = self.unit.hitung_total_biaya(jam)
        if diskon is None:
            return total
        if not 0 <= diskon <= 1:
            raise ValueError("Diskon harus antara 0 dan 1 (contoh 0.1 = 10%).")
        return total - (total * diskon)
```
* **Apa itu Overloading?** Membuat fungsi dengan nama yang sama, tapi bisa dipanggil dengan jumlah input (parameter) yang berbeda.
* **Kenapa di Python pakai `diskon: float = None`?**
  Di bahasa seperti Java/C++, kita menulis 2 fungsi terpisah bernama sama. Tapi **Python tidak punya overloading gaya Java** (kalau kita menulis 2 fungsi bernama sama, fungsi kedua akan menimpa/menghapus fungsi pertama).
  Maka di Python, *overloading* diwujudkan dengan **parameter default `diskon = None`**:
  1. Dipanggil `transaksi.hitung_total_biaya(5)` -> `diskon` otomatis `None` -> keluar **harga normal** (Baris 229).
  2. Dipanggil `transaksi.hitung_total_biaya(5, 0.15)` -> `diskon` terisi `0.15` -> keluar **harga setelah diskon** (Baris 231).

---

### Bagian E: Fungsi Pembantu & Program Utama `main()` (Baris 175–249)

* **Baris 175–176 (`rupiah`):** Mengubah angka `191250` menjadi teks `"Rp191,250"`, lalu `.replace(",", ".")` mengubah komanya jadi titik ala Indonesia: `"Rp191.250"`.
* **Baris 179–186 (`input_ya_tidak`):** Mengulang pertanyaan (`while True`) sampai pengguna mengetik `y`/`ya` (hasil `True`) atau `t`/`n`/`tidak` (hasil `False`).
* **Baris 191–198 (`daftar_unit`):** Menyimpan 6 objek konsol siap sewa di dalam satu `list`.
* **Baris 205–206 (`for no, unit in enumerate(daftar_unit, start=1):`):** Mencetak nomor urut 1 sampai 6 beserta `unit.info()`. Perhatikan: meskipun dipanggil sama-sama `unit.info()`, baris PS4 otomatis mencetak info VR dan baris PS5 otomatis mencetak info 4K (*Polymorphism* beraksi!).
* **Baris 212 & 244 (`try ... except ValueError as e:`):** Jaring pengaman. Kalau user mengetik huruf saat diminta angka jam, atau memasukkan jam `-5`, program tidak meledak dengan pesan error bahasa Inggris yang panjang, melainkan ditangkap dengan sopan: `[ERROR] Input tidak valid: ...`.
* **Baris 220–223 (`isinstance`):**
  ```python
  if isinstance(unit, PS4):
      unit.fasilitas_vr = input_ya_tidak("Pakai fasilitas VR? (y/t)   : ")
  elif isinstance(unit, PS5):
      unit.fitur_4k = input_ya_tidak("Pakai mode 4K? (y/t)        : ")
  ```
  Mengecek jenis konsol yang dipilih pelanggan: kalau objeknya `PS4`, tawarkan VR; kalau `PS5`, tawarkan 4K.
* **Baris 248–249 (`if __name__ == "__main__": main()`):** Tombol *Start* standar di Python agar fungsi `main()` langsung jalan saat kita mengetik `python3 sakkarepmu.py` di terminal.

---

## 3. Simulasi Alur Angka Nyata (Biar Langsung Kebayang!)

Misalkan kita menjalankan:
```bash
python3 "/home/mrmarc/PYTHON_STUDY/RentalSakKarepmu/sakkarepmu.py"
```
Lalu kita mengisi:
- Nama: `Budi`
- Pilih unit: `4` (`PS5-01`, tarif dasar `Rp25.000/jam`)
- Pakai mode 4K?: `y` (`True`)
- Durasi sewa: `5` jam
- Member?: `y` (`True`)

**Apa yang terjadi di balik layar kode kita?**
1. `unit = daftar_unit[4 - 1]` mengambil objek `PS5("PS5-01", 25_000)` (karena index list Python mulai dari `0`, pilihan ke-4 ada di index `3`).
2. `isinstance(unit, PS5)` bernilai `True` -> setter `unit.fitur_4k = True` dijalankan.
3. `transaksi = Transaksi(unit, "Budi")` dibuat.
4. **Baris 229:** `transaksi.hitung_total_biaya(5)` (versi 1 parameter, tanpa diskon):
   - Masuk ke `PS5.hitung_total_biaya(5)`:
   - Cek `validasi_jam(5)` -> aman (`> 0`).
   - Tarif = `25.000 + 20.000 (BIAYA_4K)` = `Rp45.000/jam`.
   - Total normal = `45.000 * 5` = **`Rp225.000`**.
5. **Baris 230:** Karena member `True`, `Transaksi.tentukan_diskon(5)` mengecek `jam >= 5` -> dapat diskon **`0.15` (15%)**.
6. **Baris 231:** `transaksi.hitung_total_biaya(5, 0.15)` (versi 2 parameter, dengan diskon):
   - `225.000 - (225.000 * 0.15)` = `225.000 - 33.750` = **`Rp191.250`**.
7. Nota tercetak rapi di layar!

---

## 4. Urutan Mengetik Saat Live Coding dari Nol (6 Langkah Anti-Panik)

Kalau besok dosen meminta **mengetik dari layar kosong**, **JANGAN** mengetik sambil menghafal baris per baris dari atas ke bawah tanpa ngetes. Gunakan **6 langkah bertahap** ini:

1. **Langkah 1 — Buat Kerangka Induk `UnitPS`:**
   Ketik `from abc import ABC, abstractmethod`, lalu buat `class UnitPS(ABC):` berisi `__init__`, `@property` + `setter` untuk `id_unit` & `biaya_per_jam`, `@abstractmethod` `hitung_total_biaya` & `info`, serta `validasi_jam`.
2. **Langkah 2 — Buat Kelas Anak `PS4`:**
   Ketik `class PS4(UnitPS):`, tambahkan `BIAYA_VR = 10_000`, `super().__init__(...)`, `@property` `fasilitas_vr`, lalu isi `hitung_total_biaya` dan `info`.
   *(Tes cepat: buat `p = PS4("PS4-01", 15000, True); print(p.hitung_total_biaya(2))` -> kalau keluar `50000`, berarti Induk & Anak sudah sukses 100%!)*
3. **Langkah 3 — Duplikat Pola `PS4` menjadi `PS5`:**
   Salin struktur `PS4`, ganti `PS4` -> `PS5`, `BIAYA_VR = 10_000` -> `BIAYA_4K = 20_000`, dan `fasilitas_vr` -> `fitur_4k`. Hemat waktu separuh!
4. **Langkah 4 — Buat Kelas `Transaksi`:**
   Ketik `__init__(self, unit, nama_penyewa)`, `tentukan_diskon(jam)`, dan `hitung_total_biaya(self, jam, diskon=None)`.
5. **Langkah 5 — Buat `main()` Sederhana Dulu:**
   Buat list `daftar_unit`, tampilkan pakai loop `for`, minta `input()` nama, pilihan unit, opsi VR/4K, jam, member, lalu cetak totalnya.
6. **Langkah 6 — Poles Kalau Masih Ada Waktu:**
   Tambahkan fungsi pemanis `rupiah()`, `input_ya_tidak()`, dan bungkus input dengan `try ... except ValueError`.

> **Tips Darurat Kalau Waktu Live Coding Sangat Singkat:**
> Fungsi `rupiah()` dan `input_ya_tidak()` itu pemanis tampilan (tidak diminta wajib di soal PDF). Kalau waktu mepet, kamu boleh pakai `input("Pakai VR? (y/t): ") == "y"` langsung dan `print(f"Rp{total_bayar:,.0f}")` — semua syarat 4 Pilar PBO tetap terpenuhi 100%!

---

## 5. Contekan Modifikasi Cepat (Kalau Dosen Minta Ubah Kode di Tempat!)

Saat live coding, dosen sering menguji apakah kita benar-benar paham dengan menyuruh mengubah sedikit kode. Ini 3 skenario paling umum beserta jawabannya:

### Skenario 1: *"Coba tambahkan konsol baru, misalnya `NintendoSwitch` atau `PS3`!"*
Letakkan tepat di bawah `class PS5`, cukup ikuti cetakan `PS4`/`PS5`:
```python
class PS3(UnitPS):
    BIAYA_STIK_EKSTRA = 5_000

    def __init__(self, id_unit: str, biaya_per_jam: float, stik_ekstra: bool = False):
        super().__init__(id_unit, biaya_per_jam)
        self.stik_ekstra = stik_ekstra

    @property
    def stik_ekstra(self) -> bool:
        return self.__stik_ekstra

    @stik_ekstra.setter
    def stik_ekstra(self, nilai: bool):
        if not isinstance(nilai, bool):
            raise ValueError("stik_ekstra harus True/False.")
        self.__stik_ekstra = nilai

    def hitung_total_biaya(self, jam: int) -> float:
        self.validasi_jam(jam)
        tarif = self.biaya_per_jam + (self.BIAYA_STIK_EKSTRA if self.stik_ekstra else 0)
        return tarif * jam

    def info(self) -> str:
        stik = "Ya" if self.stik_ekstra else "Tidak"
        return f"{self.id_unit:<8}| PS3 | Rp{self.biaya_per_jam:>8,.0f}/jam | Stik+: {stik}"
```
Lalu tinggal tambahkan `PS3("PS3-01", 10_000)` ke dalam `daftar_unit` di `main()`, dan tambahkan `elif isinstance(unit, PS3):` di bagian pertanyaan input!

### Skenario 2: *"Coba buktikan kalau `UnitPS` memang Abstract Class!"*
Ketik 1 baris ini di `main()`:
```python
tes = UnitPS("PS-00", 10000)
```
Saat dijalankan, Python akan langsung menolak dengan:
`TypeError: Can't instantiate abstract class UnitPS without an implementation for abstract methods...`
Jelaskan ke dosen: *"Ini bukti Abstraction bekerja, Pak/Bu — kelas abstrak tidak bisa dibuat objeknya secara langsung."*

### Skenario 3: *"Coba buktikan kalau Encapsulation & Validasinya jalan!"*
1. Bukti atribut private terkunci: ketik `print(unit.__biaya_per_jam)` -> akan muncul `AttributeError` karena `__biaya_per_jam` bersifat *private* dan hanya bisa diakses lewat getter `unit.biaya_per_jam`.
2. Bukti setter menolak angka negatif: ketik `unit.biaya_per_jam = -5000` -> setter langsung menghadang dengan `ValueError: Biaya per jam tidak boleh negatif.`

---

## 6. Tanya-Jawab Lisan Dosen (Kalimat Jawaban Siap Pakai)

| Pertanyaan Dosen | Jawaban Lisan Singkat, Jelas, & Tepat |
| :--- | :--- |
| **"Tunjukkan di mana letak 4 pilar PBO di kodemu!"** | *"1) **Abstraction** ada di `UnitPS(ABC)` dengan `@abstractmethod` `hitung_total_biaya`. 2) **Encapsulation** ada pada atribut private `__id_unit`, `__biaya_per_jam`, dll. yang diakses lewat `@property` getter & setter bervalidasi. 3) **Inheritance** ada pada `PS4(UnitPS)` dan `PS5(UnitPS)` yang mewarisi `UnitPS`. 4) **Polymorphism** ada dua: **Overriding** `hitung_total_biaya` di `PS4` & `PS5`, serta **Overloading** `hitung_total_biaya(jam, diskon=None)` di kelas `Transaksi`."* |
| **"Apa bedanya satu garis bawah `_x` dan dua garis bawah `__x` di Python?"** | *"Satu garis bawah `_x` itu tanda *protected* (kesepakatan bahwa atribut hanya untuk internal kelas & turunannya). Dua garis bawah `__x` itu *private* — Python mengaktifkan *name mangling* sehingga atribut tidak bisa diakses langsung dari luar kelas."* |
| **"Kenapa di Python harus pakai `@property`, tidak bikin fungsi `get_biaya()` dan `set_biaya()` saja?"** | *"`@property` adalah cara standar (Pythonic) untuk membuat getter dan setter. Cara memakainya tetap bersih seperti mengakses variabel biasa (`unit.biaya_per_jam = 20000`), tapi di belakang layar otomatis melewati fungsi validasi setter."* |
| **"Apa gunanya `super().__init__(...)` di dalam `PS4` dan `PS5`?"** | *"Untuk memanggil konstruktor kelas induk `UnitPS`, supaya inisialisasi dan validasi `id_unit` serta `biaya_per_jam` tetap ditangani oleh kelas induk tanpa perlu menulis ulang kodenya di kelas anak."* |
| **"Apa bedanya Overriding dan Overloading di programmu?"** | *"**Overriding** terjadi antar kelas induk dan anak (`PS4` dan `PS5` menulis ulang rumus `hitung_total_biaya` milik `UnitPS` sesuai fitur VR/4K). Sedangkan **Overloading** ada di satu kelas (`Transaksi`), di mana `hitung_total_biaya` bisa dipanggil tanpa parameter diskon (harga normal) atau dengan parameter diskon (harga member) menggunakan default parameter `diskon=None`."* |
| **"Kenapa `validasi_jam` dan `tentukan_diskon` memakai `@staticmethod`?"** | *"Karena kedua fungsi itu murni menghitung/mengecek dari parameter `jam` yang dikirim saja, tidak membutuhkan atau mengubah atribut `self` milik objek tertentu."* |
