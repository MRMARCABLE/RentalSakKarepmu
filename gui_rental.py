"""GUI Rental Sak Karepmu (tkinter). Memakai kelas dari sakkarepmu.py tanpa mengubahnya.

Jalankan:  python3 gui_rental.py
Flow sama dengan CLI: nama -> pilih unit -> VR/4K -> durasi -> member -> nota.
"""
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk

import database as db
from sakkarepmu import PS4, PS5, Transaksi, rupiah

# Palet warna
BG, CARD, DARK, ACCENT = "#f4f6fb", "#ffffff", "#1e2a4a", "#3b6cf6"
OK, BAD, MUTED = "#1f9d55", "#d64545", "#6b7280"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Rental Sak Karepmu")
        self.geometry("1020x680")
        self.minsize(940, 620)
        self.configure(bg=BG)
        self._style()
        self.unit_terpilih = None
        self._header()

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        self.tab_sewa = ttk.Frame(nb, style="Bg.TFrame")
        self.tab_riwayat = ttk.Frame(nb, style="Bg.TFrame")
        nb.add(self.tab_sewa, text="  Sewa Baru  ")
        nb.add(self.tab_riwayat, text="  Riwayat  ")
        self._build_sewa()
        self._build_riwayat()
        self.refresh()
        self._tick()

    # ---------------- tampilan dasar ----------------
    def _style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("Bg.TFrame", background=BG)
        s.configure("Card.TFrame", background=CARD)
        s.configure("TNotebook", background=BG, borderwidth=0)
        s.configure("TNotebook.Tab", padding=(14, 8), font=("Helvetica", 11, "bold"))
        s.configure("Treeview", rowheight=30, font=("Helvetica", 11), borderwidth=0)
        s.configure("Treeview.Heading", font=("Helvetica", 10, "bold"), background=DARK, foreground="white")
        s.map("Treeview", background=[("selected", ACCENT)])
        s.configure("Accent.TButton", background=ACCENT, foreground="white",
                    font=("Helvetica", 12, "bold"), padding=10)
        s.map("Accent.TButton", background=[("active", "#2a55d4"), ("disabled", "#b6c3ee")])
        s.configure("TButton", padding=6, font=("Helvetica", 10))

    def _header(self):
        h = tk.Frame(self, bg=DARK, height=70)
        h.pack(fill="x", padx=0, pady=(0, 12))
        tk.Label(h, text="🎮  RENTAL SAK KAREPMU", bg=DARK, fg="white",
                 font=("Helvetica", 20, "bold")).pack(side="left", padx=24, pady=16)
        self.lbl_jam = tk.Label(h, bg=DARK, fg="#aab6d8", font=("Helvetica", 12))
        self.lbl_jam.pack(side="right", padx=24)

    def _tick(self):
        self.lbl_jam.config(text=datetime.now().strftime("%A, %d %b %Y   %H:%M:%S"))
        self.after(1000, self._tick)

    def _card(self, parent, judul):
        f = tk.Frame(parent, bg=CARD, highlightbackground="#e2e6f0", highlightthickness=1)
        tk.Label(f, text=judul, bg=CARD, fg=DARK, font=("Helvetica", 13, "bold")).pack(
            anchor="w", padx=16, pady=(12, 6))
        return f

    # ---------------- tab sewa ----------------
    def _build_sewa(self):
        t = self.tab_sewa
        t.columnconfigure(0, weight=3)
        t.columnconfigure(1, weight=2)
        t.rowconfigure(0, weight=1)

        # Kiri: langkah 1 pilih unit
        kiri = self._card(t, "① Pilih Unit")
        kiri.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=8)
        cols = ("id", "jenis", "tarif", "status")
        self.tree = ttk.Treeview(kiri, columns=cols, show="headings", selectmode="browse")
        for c, txt, w in (("id", "ID Unit", 90), ("jenis", "Jenis", 60),
                          ("tarif", "Tarif/jam", 110), ("status", "Status", 230)):
            self.tree.heading(c, text=txt)
            self.tree.column(c, width=w, anchor="w")
        self.tree.tag_configure("kosong", foreground=OK)
        self.tree.tag_configure("terpakai", foreground=BAD, background="#fdf0f0")
        self.tree.pack(fill="both", expand=True, padx=16, pady=(0, 8))
        self.tree.bind("<<TreeviewSelect>>", self._pilih_unit)
        row = tk.Frame(kiri, bg=CARD)
        row.pack(fill="x", padx=16, pady=(0, 6))
        ttk.Button(row, text="↻ Refresh", command=self.refresh).pack(side="left")
        ttk.Button(row, text="Selesaikan sewa unit ini", command=self._selesaikan).pack(side="left", padx=8)
        tk.Label(kiri, text="Tambahan: PS4 + VR = Rp10.000/jam  |  PS5 + 4K = Rp20.000/jam\n"
                            "Diskon member: 3-4 jam 10%  |  5-7 jam 15%  |  ≥8 jam 20%",
                 bg=CARD, fg=MUTED, justify="left", font=("Helvetica", 9)).pack(anchor="w", padx=16, pady=(0, 12))

        # Kanan: langkah 2-4 + ringkasan
        kanan = self._card(t, "② Data Penyewaan")
        kanan.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=8)

        def lbl(txt):
            tk.Label(kanan, text=txt, bg=CARD, fg=MUTED, font=("Helvetica", 10)).pack(anchor="w", padx=16, pady=(8, 0))

        lbl("Nama penyewa")
        self.var_nama = tk.StringVar()
        ttk.Entry(kanan, textvariable=self.var_nama, font=("Helvetica", 12)).pack(fill="x", padx=16)

        lbl("Unit terpilih")
        self.lbl_unit = tk.Label(kanan, text="— belum dipilih —", bg=CARD, fg=ACCENT, font=("Helvetica", 12, "bold"))
        self.lbl_unit.pack(anchor="w", padx=16)

        self.var_opsi = tk.BooleanVar()
        self.chk_opsi = ttk.Checkbutton(kanan, text="Fasilitas tambahan", variable=self.var_opsi,
                                        command=self._hitung, state="disabled")
        self.chk_opsi.pack(anchor="w", padx=16, pady=(10, 0))

        lbl("Durasi sewa (jam)")
        self.var_jam = tk.IntVar(value=1)
        ttk.Spinbox(kanan, from_=1, to=24, textvariable=self.var_jam, width=6, font=("Helvetica", 12),
                    command=self._hitung).pack(anchor="w", padx=16)
        self.var_jam.trace_add("write", lambda *_: self._hitung())

        self.var_member = tk.BooleanVar()
        ttk.Checkbutton(kanan, text="Member (dapat diskon)", variable=self.var_member,
                        command=self._hitung).pack(anchor="w", padx=16, pady=(10, 0))

        self.lbl_ringkas = tk.Label(kanan, text="", bg="#f0f4ff", fg=DARK, justify="left",
                                    font=("Courier", 11), anchor="w", padx=12, pady=10)
        self.lbl_ringkas.pack(fill="x", padx=16, pady=14)

        self.btn_proses = ttk.Button(kanan, text="③ PROSES & CETAK NOTA", style="Accent.TButton",
                                     command=self._proses, state="disabled")
        self.btn_proses.pack(fill="x", padx=16, pady=(0, 16))

    def refresh(self):
        pilihan = self.unit_terpilih.id_unit if self.unit_terpilih else None
        self.data_unit = {}
        self.tree.delete(*self.tree.get_children())
        for unit, booking in db.daftar_unit():
            self.data_unit[unit.id_unit] = (unit, booking)
            if booking:
                status, tag = f"⛔ Dipakai {booking['nama']} s/d {booking['waktu_selesai'][11:16]}", "terpakai"
            else:
                status, tag = "✅ Tersedia", "kosong"
            self.tree.insert("", "end", iid=unit.id_unit, tags=(tag,),
                             values=(unit.id_unit, type(unit).__name__, rupiah(unit.biaya_per_jam), status))
        if pilihan and pilihan in self.data_unit:
            self.tree.selection_set(pilihan)
        else:
            self.unit_terpilih = None
            self._pilih_unit()
        self._refresh_riwayat()

    def _pilih_unit(self, _=None):
        sel = self.tree.selection()
        if not sel:
            self.unit_terpilih = None
            self.lbl_unit.config(text="— belum dipilih —")
            self.chk_opsi.config(state="disabled", text="Fasilitas tambahan")
            self.var_opsi.set(False)
        else:
            unit, booking = self.data_unit[sel[0]]
            self.unit_terpilih = unit
            self.lbl_unit.config(text=f"{unit.id_unit}  ({type(unit).__name__})")
            teks = "Pakai fasilitas VR (+Rp10.000/jam)" if isinstance(unit, PS4) else "Pakai mode 4K (+Rp20.000/jam)"
            self.chk_opsi.config(state="normal", text=teks)
        self._hitung()

    def _baca_jam(self):
        try:
            return int(self.var_jam.get())
        except (tk.TclError, ValueError):
            return None

    def _hitung(self):
        """Hitung pratinjau memakai kelas OOP asli (flow identik dengan CLI)."""
        unit = self.unit_terpilih
        jam = self._baca_jam()
        booking = self.data_unit.get(unit.id_unit, (None, None))[1] if unit else None
        if not unit or jam is None or jam <= 0:
            self.lbl_ringkas.config(text="Pilih unit dan isi durasi\nuntuk melihat total.")
            self.btn_proses.config(state="disabled")
            return
        if isinstance(unit, PS4):
            unit.fasilitas_vr = self.var_opsi.get()
        else:
            unit.fitur_4k = self.var_opsi.get()
        trx = Transaksi(unit, "-")
        normal = trx.hitung_total_biaya(jam)
        persen = Transaksi.tentukan_diskon(jam) if self.var_member.get() else 0.0
        bayar = trx.hitung_total_biaya(jam, persen)
        self.lbl_ringkas.config(text=f"Total normal : {rupiah(normal)}\n"
                                     f"Diskon       : {persen * 100:.0f}%\n"
                                     f"TOTAL BAYAR  : {rupiah(bayar)}")
        self.btn_proses.config(state="disabled" if booking else "normal")
        self._hasil = (trx, jam, persen, normal, bayar)

    def _proses(self):
        nama = self.var_nama.get().strip() or "Pelanggan"
        try:
            trx, jam, persen, normal, bayar = self._hasil
            trx.nama_penyewa = nama
            db.simpan_transaksi(self.unit_terpilih, nama, self.var_opsi.get(), jam,
                                self.var_member.get(), persen, normal, bayar)
        except ValueError as e:  # sama seperti CLI: tangkap ValueError
            messagebox.showerror("Input tidak valid", str(e))
            self.refresh()
            return
        self._nota(trx, jam, persen, normal, bayar)
        self.var_nama.set("")
        self.var_opsi.set(False)
        self.var_member.set(False)
        self.var_jam.set(1)
        self.refresh()

    def _selesaikan(self):
        if not self.unit_terpilih:
            return messagebox.showinfo("Info", "Pilih unit dulu.")
        if not self.data_unit[self.unit_terpilih.id_unit][1]:
            return messagebox.showinfo("Info", "Unit ini sedang tidak dipakai.")
        if messagebox.askyesno("Konfirmasi", f"Selesaikan sewa {self.unit_terpilih.id_unit} sekarang?"):
            db.selesaikan_sewa(self.unit_terpilih.id_unit)
            self.refresh()

    def _nota(self, trx, jam, persen, normal, bayar):
        w = tk.Toplevel(self)
        w.title("Nota Persewaan")
        w.configure(bg=CARD)
        w.resizable(False, False)
        w.transient(self)
        w.grab_set()
        isi = ("=" * 52 + "\n" + "NOTA PERSEWAAN".center(52) + "\n" + "=" * 52 + "\n"
               f"Penyewa       : {trx.nama_penyewa}\n"
               f"Unit          : {trx.unit.info()}\n"
               f"Durasi        : {jam} jam\n"
               f"Total normal  : {rupiah(normal)}\n"
               f"Diskon member : {persen * 100:.0f}%\n"
               f"TOTAL BAYAR   : {rupiah(bayar)}\n" + "=" * 52)
        tk.Label(w, text=isi, bg=CARD, fg=DARK, justify="left", font=("Courier", 11), padx=20, pady=20).pack()
        ttk.Button(w, text="Tutup", style="Accent.TButton", command=w.destroy).pack(pady=(0, 16), padx=20, fill="x")

    # ---------------- tab riwayat ----------------
    def _build_riwayat(self):
        cols = ("id", "nama", "unit", "jam", "member", "diskon", "total", "mulai", "status")
        self.tree_r = ttk.Treeview(self.tab_riwayat, columns=cols, show="headings")
        for c, txt, w in (("id", "#", 40), ("nama", "Penyewa", 130), ("unit", "Unit", 80),
                          ("jam", "Jam", 50), ("member", "Member", 70), ("diskon", "Diskon", 70),
                          ("total", "Total Bayar", 110), ("mulai", "Mulai", 140), ("status", "Status", 80)):
            self.tree_r.heading(c, text=txt)
            self.tree_r.column(c, width=w, anchor="w")
        self.tree_r.pack(fill="both", expand=True, padx=8, pady=8)

    def _refresh_riwayat(self):
        self.tree_r.delete(*self.tree_r.get_children())
        for r in db.riwayat():
            self.tree_r.insert("", "end", values=(
                r["id_transaksi"], r["nama"], r["id_unit"], r["durasi_jam"],
                "Ya" if r["is_member"] else "Tidak", f"{r['diskon'] * 100:.0f}%",
                rupiah(r["total_bayar"]), r["waktu_mulai"], r["status"]))


if __name__ == "__main__":
    db.init_db()
    App().mainloop()

