"""Membuat ERD.svg lalu mengonversinya ke ERD.jpg (butuh rsvg-convert dan ffmpeg)."""
import subprocess

W, H = 1400, 760
ROW, HEAD = 34, 44

TABEL = {
    "UNIT": (60, 150, "#3b6cf6", [
        ("PK", "id_unit", "TEXT"), ("", "jenis", "TEXT  (PS4/PS5)"), ("", "biaya_per_jam", "REAL")]),
    "TRANSAKSI": (520, 80, "#1f9d55", [
        ("PK", "id_transaksi", "INTEGER"), ("FK", "id_penyewa", "INTEGER"), ("FK", "id_unit", "TEXT"),
        ("", "fasilitas_tambahan", "INTEGER (VR/4K)"), ("", "durasi_jam", "INTEGER"),
        ("", "is_member", "INTEGER"), ("", "diskon", "REAL"), ("", "total_normal", "REAL"),
        ("", "total_bayar", "REAL"), ("", "waktu_mulai", "TEXT"), ("", "waktu_selesai", "TEXT"),
        ("", "status", "TEXT (AKTIF/SELESAI)")]),
    "PENYEWA": (1060, 150, "#d97706", [
        ("PK", "id_penyewa", "INTEGER"), ("", "nama (unik)", "TEXT")]),
}
TW = 300

out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
       f'font-family="DejaVu Sans, Arial, sans-serif">',
       f'<rect width="{W}" height="{H}" fill="#f4f6fb"/>',
       f'<text x="{W/2}" y="48" text-anchor="middle" font-size="30" font-weight="bold" fill="#1e2a4a">'
       'ERD - Rental Sak Karepmu</text>']

pos = {}
for nama, (x, y, warna, kolom) in TABEL.items():
    tinggi = HEAD + ROW * len(kolom)
    pos[nama] = (x, y, tinggi)
    out.append(f'<rect x="{x}" y="{y}" width="{TW}" height="{tinggi}" rx="10" fill="white" '
               f'stroke="{warna}" stroke-width="2.5"/>')
    out.append(f'<path d="M{x},{y+10} a10,10 0 0 1 10,-10 h{TW-20} a10,10 0 0 1 10,10 v{HEAD-10} h-{TW} z" fill="{warna}"/>')
    out.append(f'<text x="{x+TW/2}" y="{y+29}" text-anchor="middle" font-size="19" font-weight="bold" fill="white">{nama}</text>')
    for i, (kunci, kol, tipe) in enumerate(kolom):
        cy = y + HEAD + ROW * i
        if i % 2:
            out.append(f'<rect x="{x+2}" y="{cy}" width="{TW-4}" height="{ROW}" fill="#f4f6fb"/>')
        if kunci:
            out.append(f'<text x="{x+14}" y="{cy+22}" font-size="13" font-weight="bold" fill="{warna}">{kunci}</text>')
        out.append(f'<text x="{x+48}" y="{cy+22}" font-size="15" fill="#1e2a4a">{kol}</text>')
        out.append(f'<text x="{x+TW-12}" y="{cy+22}" text-anchor="end" font-size="12" fill="#6b7280">{tipe}</text>')


def garis(x1, y1, x2, y2, label_atas):
    out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#1e2a4a" stroke-width="2.5"/>')
    # sisi "1" : dua garis tegak
    sg = 1 if x2 > x1 else -1
    out.append(f'<line x1="{x1+sg*14}" y1="{y1-10}" x2="{x1+sg*14}" y2="{y1+10}" stroke="#1e2a4a" stroke-width="2.5"/>')
    out.append(f'<line x1="{x1+sg*22}" y1="{y1-10}" x2="{x1+sg*22}" y2="{y1+10}" stroke="#1e2a4a" stroke-width="2.5"/>')
    # sisi "banyak" : crow's foot
    for dy in (-12, 0, 12):
        out.append(f'<line x1="{x2}" y1="{y2+dy}" x2="{x2-sg*20}" y2="{y2}" stroke="#1e2a4a" stroke-width="2.5"/>')
    out.append(f'<line x1="{x2-sg*26}" y1="{y2-12}" x2="{x2-sg*26}" y2="{y2+12}" stroke="#1e2a4a" stroke-width="2.5"/>')
    mx = (x1 + x2) / 2
    out.append(f'<text x="{mx}" y="{y1-18}" text-anchor="middle" font-size="15" font-style="italic" fill="#1e2a4a">{label_atas}</text>')


ux, uy, uh = pos["UNIT"]
tx, ty, th = pos["TRANSAKSI"]
px, py, ph = pos["PENYEWA"]
# UNIT (1) ---- TRANSAKSI (N) sejajar baris id_unit
garis(ux + TW, ty + HEAD + ROW * 2 + ROW / 2, tx, ty + HEAD + ROW * 2 + ROW / 2, "disewa dalam")
# PENYEWA (1) ---- TRANSAKSI (N) sejajar baris id_penyewa
garis(px, ty + HEAD + ROW * 1 + ROW / 2, tx + TW, ty + HEAD + ROW * 1 + ROW / 2, "melakukan")

# fix arah: garis() menggambar sisi 1 di (x1,y1) dan sisi banyak di (x2,y2)
out.append(f'<text x="{W/2}" y="{H-62}" text-anchor="middle" font-size="15" fill="#1e2a4a">'
           'Satu UNIT dan satu PENYEWA dapat memiliki banyak TRANSAKSI (1 : N).</text>')
out.append(f'<text x="{W/2}" y="{H-36}" text-anchor="middle" font-size="15" fill="#6b7280">'
           'Satu unit hanya boleh punya satu transaksi berstatus AKTIF pada satu waktu (logika booking).</text>')
out.append('</svg>')

with open("ERD.svg", "w", encoding="utf-8") as f:
    f.write("\n".join(out))
subprocess.run(["rsvg-convert", "-z", "1.5", "-o", "ERD.png", "ERD.svg"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "ERD.png", "-q:v", "2", "ERD.jpg"], check=True)
print("ERD.jpg dibuat")

