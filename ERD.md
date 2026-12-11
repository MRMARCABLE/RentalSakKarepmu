# ERD Rental Sak Karepmu

```mermaid
erDiagram
    PENYEWA ||--o{ TRANSAKSI : "melakukan"
    UNIT    ||--o{ TRANSAKSI : "disewa dalam"

    UNIT {
        TEXT  id_unit PK "contoh PS4-01"
        TEXT  jenis "PS4 atau PS5"
        REAL  biaya_per_jam "tidak boleh negatif"
    }
    PENYEWA {
        INTEGER id_penyewa PK
        TEXT    nama UK
    }
    TRANSAKSI {
        INTEGER id_transaksi PK
        INTEGER id_penyewa FK
        TEXT    id_unit FK
        INTEGER fasilitas_tambahan "VR (PS4) atau 4K (PS5)"
        INTEGER durasi_jam "lebih dari 0"
        INTEGER is_member
        REAL    diskon "0 sampai 1"
        REAL    total_normal
        REAL    total_bayar
        TEXT    waktu_mulai
        TEXT    waktu_selesai
        TEXT    status "AKTIF atau SELESAI"
    }
```

## Relasi
- Satu **PENYEWA** bisa punya banyak **TRANSAKSI** (1 : N).
- Satu **UNIT** bisa muncul di banyak **TRANSAKSI** dari waktu ke waktu (1 : N).
- Satu unit hanya boleh punya **satu** transaksi berstatus `AKTIF` pada satu waktu. Itulah logika "sudah dibooking".

## Pemetaan ke kelas OOP
| Tabel | Kelas di `sakkarepmu.py` |
|---|---|
| UNIT | `UnitPS` → `PS4` / `PS5` (kolom `jenis` menentukan kelas) |
| TRANSAKSI | `Transaksi` (+ `tentukan_diskon`, `hitung_total_biaya`) |
| PENYEWA | atribut `nama_penyewa` di `Transaksi`, dijadikan tabel sendiri |
