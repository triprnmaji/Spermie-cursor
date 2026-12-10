# Spermie - Custom Animated Desktop Cursor & ClickFX (Windows)

Full cursor pack berformat `.ani` (13 action berbeda) + **ClickFX** (efek ripple air & percikan gelembung saat klik / double-click).

![Preview Animasi Full Pack](preview.gif)

---

## Cara Pasang (1-Click Ready)

### Opsi A: One-File App (`dist/Spermie.exe`, cukup kirim 1 file!)
Download & double-click **[dist/Spermie.exe](dist/Spermie.exe)**:
- Tidak perlu Python atau ekstrak folder (26 file `.ani` + ClickFX sudah tertanam di dalam 1 `.exe`).
- Pilih tema **White Classic** / **Neon Cyan**, ukuran (`32`–`56 px`), toggle **ClickFX**, lalu klik **Pasang Kursor Sekarang** (atau **Reset Default** kapan saja).

### Opsi B: Langsung via `.bat` di Folder Ini
Buka folder ini di File Explorer lalu **double-click**:

1. **`1_Pasang_White.bat`** : Pasang Full Pack tema **White** (13 action: Arrow putih, Hand cyan excited + click ring, Wait muter ngejar ekor, IBeam, No merah, dll).
2. **`2_Pasang_Cyan.bat`** : Pasang Full Pack tema **Cyan** (13 action: Arrow neon cyan, Hand magenta excited, dll).
3. **`3_Reset_Default.bat`** : Kembalikan semua kursor & ukuran ke setelan awal Windows (dan matikan ClickFX).
4. **`4_Nyalakan_ClickFX.bat`** : Nyalakan efek klik & double-click (berjalan ringan di System Tray).
5. **`5_Matikan_ClickFX.bat`** : Matikan efek klik kapan saja.

> Backup otomatis semua setelan awal disimpan di `scripts\backup_cursors.json` sebelum pertama kali diubah.

---

## Efek ClickFX (Single Click, Double Click & Right Click)

- **Single Click:** 1 cincin *ripple* air tipis + 3 percikan kecil menyebar cepat (~250ms), tidak menghalangi klik.
- **Double Click:** **Double ripple** (2 cincin berurutan) + **7 percikan gelembung** warna aksen.
- **Right Click:** Efek **muncrat** (2 *splash ring* + **10 tetesan air** menyembur keluar).
- **System Tray:** Klik kanan ikon tadpole di pojok kanan bawah taskbar untuk **Pause**, **Ganti Tema (White/Cyan)**, **Test Efek**, atau **Keluar**.
- **Hemat CPU:** Saat tidak ada animasi klik, timer mati total (0% CPU) dan window overlay disembunyikan.

---

## Daftar 13 Action

| Key Windows | Visual & Animasi |
| :--- | :--- |
| `Arrow` | Tadpole utama, ekor goyang santai (20 FPS) |
| `Hand` | Berubah warna aksen + cincin klik berdenyut + goyang lebih cepat (30 FPS) |
| `Wait` | Berenang memutar membentuk lingkaran mengejar ekornya |
| `AppStarting` | Tadpole utama + anak tadpole mini berputar di kanan bawah |
| `IBeam` | Garis `I` ramping dengan kepala mini di atas & goyangan mikro |
| `No` | Tadpole coral-merah getar cepat + badge larangan |
| `Help` | Tadpole utama + tanda tanya `?` glowing mengambang |
| `Crosshair` | Crosshair minimalis dengan titik tengah berdenyut |
| `SizeNS` / `SizeWE` / `SizeNWSE` / `SizeNESW` | Dua tadpole mini saling membelakangi sesuai arah resize |
| `SizeAll` | 4 tadpole mini mengarah ke 4 penjuru |
