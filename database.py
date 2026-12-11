"""Lapisan database SQLite untuk Rental Sak Karepmu (terpisah dari sakkarepmu.py)."""
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

from sakkarepmu import PS4, PS5, UnitPS

DB_PATH = Path(__file__).with_name("rental.db")
FMT = "%Y-%m-%d %H:%M:%S"

# Data awal: sama persis dengan daftar_unit di main() sakkarepmu.py
SEED_UNIT = [
    ("PS4-01", "PS4", 15_000), ("PS4-02", "PS4", 15_000), ("PS4-03", "PS4", 18_000),
    ("PS5-01", "PS5", 25_000), ("PS5-02", "PS5", 25_000), ("PS5-03", "PS5", 30_000),
]


def _conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    return c


def init_db():
    with _conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS unit (
            id_unit TEXT PRIMARY KEY,
            jenis TEXT NOT NULL CHECK (jenis IN ('PS4','PS5')),
            biaya_per_jam REAL NOT NULL CHECK (biaya_per_jam >= 0)
        );
        CREATE TABLE IF NOT EXISTS penyewa (
            id_penyewa INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS transaksi (
            id_transaksi INTEGER PRIMARY KEY AUTOINCREMENT,
            id_penyewa INTEGER NOT NULL REFERENCES penyewa(id_penyewa),
            id_unit TEXT NOT NULL REFERENCES unit(id_unit),
            fasilitas_tambahan INTEGER NOT NULL DEFAULT 0,
            durasi_jam INTEGER NOT NULL CHECK (durasi_jam > 0),
            is_member INTEGER NOT NULL DEFAULT 0,
            diskon REAL NOT NULL DEFAULT 0,
            total_normal REAL NOT NULL,
            total_bayar REAL NOT NULL,
            waktu_mulai TEXT NOT NULL,
            waktu_selesai TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'AKTIF' CHECK (status IN ('AKTIF','SELESAI'))
        );
        """)
        if c.execute("SELECT COUNT(*) FROM unit").fetchone()[0] == 0:
            c.executemany("INSERT INTO unit VALUES (?,?,?)", SEED_UNIT)


def _auto_selesai(c):
    """Sewa yang waktunya habis otomatis ditandai SELESAI."""
    c.execute("UPDATE transaksi SET status='SELESAI' WHERE status='AKTIF' AND waktu_selesai <= ?",
              (datetime.now().strftime(FMT),))


def daftar_unit() -> list:
    """Return list (objek UnitPS, booking aktif atau None)."""
    with _conn() as c:
        _auto_selesai(c)
        hasil = []
        for r in c.execute("SELECT * FROM unit ORDER BY id_unit"):
            unit = PS4(r["id_unit"], r["biaya_per_jam"]) if r["jenis"] == "PS4" \
                else PS5(r["id_unit"], r["biaya_per_jam"])
            b = c.execute("""SELECT t.*, p.nama FROM transaksi t JOIN penyewa p USING(id_penyewa)
                             WHERE t.id_unit=? AND t.status='AKTIF'""", (r["id_unit"],)).fetchone()
            hasil.append((unit, dict(b) if b else None))
        return hasil


def simpan_transaksi(unit: UnitPS, nama: str, tambahan: bool, jam: int,
                     member: bool, diskon: float, total_normal: float, total_bayar: float) -> int:
    mulai = datetime.now()
    selesai = mulai + timedelta(hours=jam)
    with _conn() as c:
        _auto_selesai(c)
        if c.execute("SELECT 1 FROM transaksi WHERE id_unit=? AND status='AKTIF'",
                     (unit.id_unit,)).fetchone():
            raise ValueError(f"Unit {unit.id_unit} sedang dibooking/dipakai.")
        c.execute("INSERT OR IGNORE INTO penyewa(nama) VALUES (?)", (nama,))
        pid = c.execute("SELECT id_penyewa FROM penyewa WHERE nama=?", (nama,)).fetchone()[0]
        cur = c.execute("""INSERT INTO transaksi (id_penyewa,id_unit,fasilitas_tambahan,durasi_jam,
                is_member,diskon,total_normal,total_bayar,waktu_mulai,waktu_selesai)
                VALUES (?,?,?,?,?,?,?,?,?,?)""",
                        (pid, unit.id_unit, int(tambahan), jam, int(member), diskon,
                         total_normal, total_bayar, mulai.strftime(FMT), selesai.strftime(FMT)))
        return cur.lastrowid


def selesaikan_sewa(id_unit: str):
    with _conn() as c:
        c.execute("UPDATE transaksi SET status='SELESAI' WHERE id_unit=? AND status='AKTIF'", (id_unit,))


def riwayat(limit: int = 200) -> list:
    with _conn() as c:
        _auto_selesai(c)
        return [dict(r) for r in c.execute("""
            SELECT t.*, p.nama FROM transaksi t JOIN penyewa p USING(id_penyewa)
            ORDER BY t.id_transaksi DESC LIMIT ?""", (limit,))]

