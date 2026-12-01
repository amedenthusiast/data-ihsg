# Data IHSG

Dashboard statis yang diterbitkan melalui GitHub Pages. Data diolah dari laporan resmi IDX dan KSEI. Grafik candlestick menggunakan widget TradingView untuk `IDX:COMPOSITE` dengan zona waktu Asia/Jakarta.

| Bagian | Sumber |
| --- | --- |
| Kepemilikan di atas 5% | IDX · `*-lima-persen.xlsx` |
| Kepemilikan di atas 1% | IDX · dua periode bulanan `*-satu-persen.xlsx` |
| Kepemilikan per Tipe Investor, Single Criteria dan Ringkasan | IDX · `*-tipe.xlsx` |
| Custom Screener | Kriteria Data IHSG.xlsx, nilai historis yang telah dipublikasikan, serta kriteria Tipe Investor IDX |
| Klasifikasi Investor BEI | IDX · dua periode bulanan `*-klasifikasi.xlsx` |
| Balance Position | KSEI · `BalanceposEfek*.zip` |
| Foreign Flow dan partisipasi lokal/asing IHSG | IDX · Statistik Harian `ds_*.pdf` |
| Candlestick IHSG | TradingView · `IDX:COMPOSITE` |

Porsi lokal, asing, individu, dan kelompok ≥5% pada Screener menggunakan total saham tanpa warkat sebagai penyebut. Porsi tanpa warkat menggunakan jumlah saham tercatat. Perubahan porsi asing dilaporkan dalam poin persentase. Metrik Stockbit dan model MSCI/FTSE di Custom Screener menggunakan snapshot historis situs. Kriteria yang belum memiliki nilai historis tetap tampil di daftar.

## Pembaruan GitHub Pages

Pada **Settings → Pages**, pilih **GitHub Actions**. Atur repository variable `PAGES_ENABLED=true`. Workflow berjalan pukul **00.17 dan 08.17 WIB** serta setelah push ke `main`. Jika fitur AI Assessment dipakai, pertahankan variable `ASSESSMENT_ENDPOINT`.

Workflow menemukan tautan berkas publik dari [halaman kepemilikan IDX](https://www.idx.co.id/id/perusahaan-tercatat/data-kepemilikan-saham/), [halaman statistik IDX](https://www.idx.co.id/id/data-pasar/laporan-statistik/statistik), dan [Kepemilikan Efek KSEI](https://www.ksei.co.id/id/publikasi/data-dan-statistik/kepemilikan-efek). Pada **Actions → Data IHSG Pages → Run workflow**, parameter `report_urls` menerima tautan berkas resmi jika tautannya tidak ditemukan di halaman daftar.

Respons sementara seperti HTTP 429 dan 5xx dicoba ulang secara terbatas. HTTP 401/403, format yang ditolak, dan sumber yang belum ditemukan muncul di log serta ringkasan run. Snapshot awal di `snapshots/` disusun dari salinan laporan resmi. Versi tervalidasi berikutnya disimpan di branch `idx-data-snapshots` agar deployment berikutnya mempertahankan data saat sumber tidak dapat dibaca. Cek **Periode terbit** pada ringkasan run untuk membedakan publikasi sukses dari pembaruan data.

## Sumber Google Drive untuk Custom Screener

Unggah file `Data IHSG.xlsx` yang sebenarnya. Bagikan sebagai **Viewer** ke service account Google Cloud dan aktifkan Drive API. Untuk autentikasi GitHub Actions, konfigurasi [Workload Identity Federation](https://docs.cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines) untuk repositori ini, batasi ke branch `main`, dan isi variables `WORKBOOK_FILE_ID`, `GOOGLE_WIF_PROVIDER`, dan `GOOGLE_SERVICE_ACCOUNT`.

Workflow mengunduh workbook ke direktori sementara dan membaca definisi kriteria di tab Screener. Nilai yang ditampilkan di situs berasal dari snapshot historis yang sudah dipublikasikan. Jika koneksi Drive gagal, workflow memakai daftar kriteria terakhir.

Untuk memperbarui ekstrak dari Excel lokal:

```sh
python workbook_screener.py extract /path/to/Data-IHSG.xlsx workbook-criteria.json --modified 2026-12-01
```

## Build lokal dari berkas resmi

Letakkan laporan IDX dengan nama unduhan asli di folder input. Untuk Balance Position, gunakan `BalanceposYYYYMMDD.txt` dari ZIP KSEI. Dua periode laporan bulanan diperlukan untuk tabel perbandingan. Gunakan folder output yang sudah ada.

```sh
python -m pip install openpyxl==3.1.5 PyMuPDF==1.28.0
python build_data.py /path/to/reports snapshots/dashboard.json.gz snapshots/summary.json.gz
python detail_data.py /path/to/reports snapshots/details.json.gz
python market_data.py /path/to/reports snapshots/market.json
```
