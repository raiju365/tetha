# Tetha

Simulasi interaktif gerak parabola dalam dua dimensi. Anda dapat mengubah sudut, kelajuan awal, dan gravitasi, lalu mengunduh data lintasan untuk dianalisis.

Mengapa dua bola yang dilempar dengan kelajuan sama pada sudut **30° dan 60°** bisa mendarat di titik yang sama? Tetha menghubungkan lingkaran satuan dengan persamaan gerak agar Anda dapat menelusuri jawabannya, mulai dari arah kecepatan awal hingga perubahan energi selama bola berada di udara.

![Grafik lintasan pada sudut 30°, 45°, dan 60°. Kurva 30° dan 60° berakhir di titik yang sama.](docs/lintasan.svg)

*Gambar 1. Perhitungan analitik untuk kelajuan awal 10 m/s dan percepatan gravitasi 9,81 m/s². Kedua sumbu menggunakan skala yang sama.*

[Mulai simulasi](#mulai-simulasi)  |  [Eksperimen](#eksperimen-sudut-berkomplemen)  |  [Model fisika](#model-fisika)  |  [Data CSV](docs/sudut-30-60.csv)  |  [Pengujian](#pengujian)

## Mulai simulasi

1. Buka [index.html](index.html), lalu pilih **Download raw file**.
2. Buka berkas yang sudah diunduh di peramban. Seluruh simulasi berjalan secara lokal dan dapat digunakan tanpa koneksi internet.
3. Di bagian **Kondisi awal**, pilih sudut atau ketik nilainya dalam derajat, lalu tekan Enter. Geser kontrol **Kelajuan awal** dan **Gravitasi** untuk melihat pengaruhnya pada lintasan.

Tetha menampilkan komponen kecepatan awal, waktu terbang, tinggi maksimum, dan jangkauan. Geser **Waktu pengamatan** atau pilih titik pada grafik lintasan untuk memeriksa posisi bola dan perubahan energinya. Di bagian **Trigonometri**, Anda juga bisa menyeret titik pada lingkaran satuan untuk mengatur sudut.

## Eksperimen sudut berkomplemen

Pilih **Atur ulang**, kemudian **Bandingkan 30° dan 60°**. Pertahankan kelajuan awal 10 m/s dan gravitasi 9,81 m/s². Garis utuh menunjukkan lintasan 60°, sedangkan garis putus-putus menunjukkan lintasan 30°. Untuk mencoba pasangan lain, pilih sudut pertama, tekan **Simpan sebagai pembanding**, lalu pilih sudut kedua.

| Sudut awal | Waktu terbang (s) | Tinggi maksimum (m) | Jangkauan (m) |
| ---: | ---: | ---: | ---: |
| 30° | 1,0194 | 1,2742 | 8,8280 |
| 45° | 1,4416 | 2,5484 | **10,1937** |
| 60° | 1,7656 | 3,8226 | 8,8280 |

Pada sudut 60°, bola mencapai ketinggian **tiga kali** tinggi maksimum pada 30°. Bola berada lebih lama di udara, tetapi bergerak lebih lambat secara horizontal. Kedua pengaruh ini saling mengimbangi sehingga jangkauannya sama.

Coba ulangi dengan sudut 20° dan 70°. Apakah jangkauannya masih sama ketika nilai gravitasi diubah untuk kedua lintasan?

## Model fisika

Bola diperlakukan sebagai partikel yang berangkat dari titik asal dan kembali ke ketinggian awal. Sumbu $x$ positif mengarah ke kanan dan sumbu $y$ positif ke atas. Percepatan gravitasi konstan dan mengarah ke bawah. Model mengabaikan hambatan udara, angin, dan rotasi bola.

### Dari lingkaran satuan ke lintasan

Koordinat titik pada lingkaran satuan adalah $(\cos\theta,\sin\theta)$. Mengalikan kedua koordinat dengan kelajuan awal $v_0$ menghasilkan komponen kecepatan awal.

$$
v_{0x}=v_0\cos\theta,\qquad v_{0y}=v_0\sin\theta
$$

Tanpa percepatan horizontal, kecepatan sepanjang sumbu $x$ tetap. Gravitasi mengubah kecepatan vertikal menurut $v_y(t)=v_{0y}-gt$. Posisi bola pada waktu $t$ mengikuti persamaan

$$
x(t)=v_{0x}t,\qquad y(t)=v_{0y}t-\frac{1}{2}gt^2.
$$

Dari syarat $y(T)=0$ saat bola mendarat dan $v_y=0$ di puncak, kita memperoleh waktu terbang $T$, tinggi maksimum $H$, dan jangkauan $R$.

$$
T=\frac{2v_{0y}}{g},\qquad H=\frac{v_{0y}^2}{2g},\qquad R=|v_{0x}|T=\frac{v_0^2|\sin(2\theta)|}{g}
$$

Untuk lemparan ke kanan, sudut $\theta$ dan $90^\circ-\theta$ menghasilkan jangkauan yang sama karena $\sin(180^\circ-2\theta)=\sin(2\theta)$. Jangkauan mencapai maksimum pada 45° dalam kondisi model ini.

#### Batas model

Lingkaran satuan mencakup 0° hingga 360°. Lintasan di atas tanah hanya muncul ketika komponen kecepatan awal vertikal positif, yaitu untuk sudut di antara 0° dan 180°, tanpa menyertakan kedua batasnya. Pada 90°, bola bergerak vertikal. Untuk sudut lebih dari 90° dan kurang dari 180°, posisi horizontal bernilai negatif, sedangkan jangkauan tetap dinyatakan sebagai jarak.

### Pemeriksaan energi

Dengan titik nol energi potensial di permukaan tanah, energi mekanik per satuan massa memenuhi

$$
\frac{E}{m}=\frac{v_{0x}^2+v_y(t)^2}{2}+gy(t)=\frac{v_0^2}{2}.
$$

Untuk kelajuan awal 10 m/s, jumlahnya selalu **50 J/kg**. Di puncak lintasan 60°, energi kinetik per satuan massa masih sebesar 12,5 J/kg karena bola tetap bergerak secara horizontal. Sisanya, 37,5 J/kg, tersimpan sebagai energi potensial per satuan massa.

## Data dan metode

Tetha menghitung posisi langsung dari persamaan analitik. Tombol **Unduh CSV** menghasilkan 101 sampel per sudut, dari waktu awal hingga bola mendarat, dengan selang waktu $T/100$. Setiap lintasan memiliki waktu terbang sendiri. Gunakan kolom `t_s` saat membandingkan waktu absolut.

[Contoh data simulasi 30° dan 60°](docs/sudut-30-60.csv) memuat 202 baris data. Berkas menggunakan koma sebagai pemisah kolom dan titik sebagai tanda desimal. Angka pada layar dibulatkan hingga empat tempat desimal.

| Kolom | Besaran | Satuan |
| --- | --- | --- |
| `angle_deg` | Sudut awal | ° |
| `v0_m_s`, `g_m_s2` | Kelajuan awal dan percepatan gravitasi | m/s, m/s² |
| `t_s` | Waktu sejak bola dilepas | s |
| `x_m`, `y_m` | Posisi horizontal dan vertikal | m |
| `vx_m_s`, `vy_m_s` | Komponen kecepatan | m/s |
| `kinetic_J_kg`, `potential_J_kg`, `total_J_kg` | Energi kinetik, potensial, dan mekanik per satuan massa | J/kg |

## Pengujian

[Pengujian otomatis](tests/test_tetha.py) membandingkan hasil simulasi dengan persamaan analitik, memeriksa kekekalan energi pada data CSV, serta menguji kontrol dan tata letak di Chromium. Pengujian ini memeriksa konsistensi implementasi dengan model ideal. Seluruh data di repositori berasal dari simulasi.

Untuk menjalankan pengujian, siapkan Python 3 dan jalankan perintah berikut dari direktori utama repositori. Playwright dan Chromium hanya diperlukan untuk pengujian otomatis.

~~~bash
python -m pip install playwright
python -m playwright install chromium
python -m unittest discover -s tests -v
~~~

## Referensi

Persamaan gerak dan energi dalam simulasi ini mengikuti pembahasan dalam *University Physics Volume 1* karya Samuel J. Ling, Jeff Sanny, dan William Moebs (OpenStax, 2016).

- [Bagian 4.3, Projectile Motion](https://openstax.org/books/university-physics-volume-1/pages/4-3-projectile-motion)
- [Bagian 8.3, Conservation of Energy](https://openstax.org/books/university-physics-volume-1/pages/8-3-conservation-of-energy)
