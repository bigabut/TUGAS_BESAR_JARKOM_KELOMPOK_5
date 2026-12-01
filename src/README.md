# Analisis Performa TCP dan UDP Menggunakan Echo Server

Proyek akhir Praktikum Jaringan Komputer Modul 11 — **Application Layer**.  
Proyek ini membangun aplikasi Echo Server menggunakan Python untuk membandingkan performa protokol **TCP** dan **UDP** berdasarkan RTT, throughput, keutuhan data, dan perilaku ketika terjadi packet loss.

## Daftar Isi

- [Gambaran Proyek](#gambaran-proyek)
- [Tujuan](#tujuan)
- [Topologi dan Konfigurasi Jaringan](#topologi-dan-konfigurasi-jaringan)
- [Teknologi yang Digunakan](#teknologi-yang-digunakan)
- [Struktur Repository](#struktur-repository)
- [Persiapan](#persiapan)
- [Menjalankan Pengujian](#menjalankan-pengujian)
  - [Pengujian TCP](#1-pengujian-tcp)
  - [Pengujian UDP](#2-pengujian-udp)
  - [Pengujian dengan Packet Loss](#3-pengujian-dengan-packet-loss)
- [Pengambilan Packet Capture dengan Wireshark](#pengambilan-packet-capture-dengan-wireshark)
- [Hasil yang Dicatat](#hasil-yang-dicatat)
- [Ringkasan Perbedaan TCP dan UDP](#ringkasan-perbedaan-tcp-dan-udp)
- [Anggota Kelompok](#anggota-kelompok)

## Gambaran Proyek

Echo Server merupakan layanan sederhana: client mengirimkan pesan kepada server, kemudian server mengirimkan kembali pesan yang sama. Karena mekanisme request-response pada TCP dan UDP dibuat setara, hasilnya dapat digunakan untuk membandingkan kedua protokol pada skenario pengujian yang sama.

Pengujian dilakukan dari dua laptop yang terhubung ke satu jaringan Wi-Fi hotspot smartphone. Pengamatan paket dilakukan menggunakan Wireshark, sedangkan simulasi packet loss dilakukan menggunakan Clumsy 0.3.

Skenario pengujian menggunakan tiga ukuran payload:

| Ukuran payload | Jumlah pesan per pengujian |
|---:|---:|
| 64 byte | 100 |
| 1024 byte | 100 |
| 8192 byte | 100 |

Setiap ukuran payload diuji pada kondisi normal dan kondisi dengan simulasi packet loss.

## Tujuan

1. Mengamati proses connection setup dan connection termination pada TCP serta sifat connectionless pada UDP.
2. Membandingkan ukuran header TCP dan UDP.
3. Mengukur dan membandingkan Round Trip Time (RTT) serta throughput.
4. Mengamati dampak packet loss terhadap keutuhan data di tingkat aplikasi.
5. Mengevaluasi karakteristik TCP dan UDP untuk layanan Echo Server.

## Topologi dan Konfigurasi Jaringan

Client dan server berada pada satu jaringan Wi-Fi yang disediakan oleh hotspot smartphone.

![Diagram topologi jaringan pengujian Echo Server TCP dan UDP](assets/topologi-jaringan.webp)

### Pengalamatan IP

| Perangkat | Peran | IP address | Subnet mask |
|---|---|---|---|
| Hotspot smartphone | Gateway / access point | `172.20.10.1` | `255.255.255.240 (/28)` |
| Laptop Abi | Server | `172.20.10.2` | `255.255.255.240 (/28)` |
| Laptop Mei | Client | `172.20.10.4` | `255.255.255.240 (/28)` |

### Port yang Digunakan

| Protokol | Port server | Keterangan |
|---|---:|---|
| TCP | `5000` | Layanan Echo Server TCP |
| UDP | `5001` | Layanan Echo Server UDP |

Port pada sisi client menggunakan *ephemeral port* yang dipilih secara otomatis oleh sistem operasi.

> **Catatan:** Alamat IP di atas merupakan konfigurasi pada saat pengujian. Jika jaringan atau alamat IP berubah, sesuaikan alamat server saat menjalankan client.

## Teknologi yang Digunakan

- **Python** — implementasi aplikasi client dan server.
- **Socket Programming** — komunikasi menggunakan TCP (`SOCK_STREAM`) dan UDP (`SOCK_DGRAM`).
- **Wireshark** — menangkap dan menganalisis paket jaringan.
- **Clumsy 0.3** — simulasi packet loss.
- **CSV** — menyimpan hasil pengukuran RTT per pesan.

Program menggunakan modul standar Python; tidak memerlukan instalasi package Python eksternal.

## Struktur Repository

```text
.
├── README.md
├── assets/
│   └── topologi-jaringan.webp
├── workload.py
├── tcp_server.py
├── tcp_client.py
├── udp_server.py
├── udp_client.py
├── rtt_tcp_64.csv
├── rtt_tcp_1024.csv
├── rtt_tcp_8192.csv
├── rtt_udp_64.csv
├── rtt_udp_1024.csv
├── rtt_udp_8192.csv
├── rtt_tcp_loss_64.csv
├── rtt_tcp_loss_1024.csv
├── rtt_tcp_loss_8192.csv
├── rtt_udp_loss_64.csv
├── rtt_udp_loss_1024.csv
├── rtt_udp_loss_8192.csv
└── *.pcapng
```

Keterangan file program:

| File | Fungsi |
|---|---|
| `workload.py` | Menyediakan parameter bersama dan fungsi `make_payload()` agar payload TCP dan UDP identik. |
| `tcp_server.py` | Menerima data TCP dan mengirimkan kembali data yang diterima (*echo*). |
| `tcp_client.py` | Mengirim pesan ke server TCP, menerima balasan, menghitung RTT dan throughput, serta menyimpan RTT ke CSV. |
| `udp_server.py` | Menerima datagram UDP dan mengirimkan kembali datagram tersebut. |
| `udp_client.py` | Mengirim datagram UDP, mengukur RTT, mendeteksi timeout, menghitung packet loss, dan menyimpan hasil ke CSV. |

File `.csv` berisi hasil pengukuran pada tingkat aplikasi. File `.pcapng` berisi packet capture untuk dianalisis menggunakan Wireshark.

## Persiapan

### 1. Siapkan perangkat

- Dua laptop yang terhubung ke jaringan Wi-Fi hotspot yang sama.
- Python terpasang pada kedua laptop.
- Wireshark terpasang pada laptop yang digunakan untuk menangkap paket.
- Clumsy 0.3 terpasang pada laptop server untuk skenario packet loss.

### 2. Siapkan file program

Tempatkan file berikut pada direktori proyek di masing-masing laptop:

```text
workload.py
tcp_server.py
tcp_client.py
udp_server.py
udp_client.py
```

Pastikan `workload.py` berada di direktori yang sama dengan file client atau server yang dijalankan. Gunakan file `workload.py` yang sama pada kedua perangkat agar format payload konsisten.

### 3. Periksa alamat IP

Pada laptop server dan client Windows, buka Command Prompt lalu jalankan:

```powershell
ipconfig
```

Pastikan laptop server dan client terhubung ke jaringan hotspot yang sama. Pada pengujian ini:

- IP server: `172.20.10.2`
- IP client: `172.20.10.4`

### 4. Atur firewall server

Izinkan koneksi masuk pada laptop server untuk:

- TCP port `5000`
- UDP port `5001`

### 5. Uji konektivitas

Dari laptop client, jalankan PowerShell:

```powershell
Test-NetConnection 172.20.10.2 -Port 5000
```

Pastikan hasil menunjukkan:

```text
TcpTestSucceeded : True
```

Pemeriksaan ini menguji konektivitas TCP ke port server. Pengujian UDP dilakukan dengan menjalankan aplikasi UDP client dan server.

## Menjalankan Pengujian

Lakukan pengujian satu per satu. Jalankan server terlebih dahulu, kemudian jalankan client dari laptop yang lain.

### 1. Pengujian TCP

**Langkah 1 — Jalankan TCP server**

Pada laptop server, buka terminal di direktori proyek:

```bash
python tcp_server.py --host 0.0.0.0 --port 5000
```

Server akan menampilkan pesan bahwa TCP echo sedang mendengarkan pada port `5000`.

**Langkah 2 — Jalankan TCP client**

Pada laptop client, buka terminal di direktori proyek dan jalankan pengujian payload 64 byte:

```bash
python tcp_client.py --host 172.20.10.2 --port 5000 --count 100 --size 64
```

Untuk payload 1024 byte:

```bash
python tcp_client.py --host 172.20.10.2 --port 5000 --count 100 --size 1024
```

Untuk payload 8192 byte:

```bash
python tcp_client.py --host 172.20.10.2 --port 5000 --count 100 --size 8192
```

**Langkah 3 — Simpan hasil**

Client akan menampilkan waktu koneksi, RTT rata-rata, RTT minimum dan maksimum, median RTT, total waktu, throughput, serta jumlah pesan rusak. Hasil RTT disimpan otomatis ke file CSV, misalnya `rtt_tcp_64.csv`.

**Langkah 4 — Hentikan server**

Setelah seluruh pengujian TCP selesai, tekan `Ctrl + C` pada terminal server.

### 2. Pengujian UDP

**Langkah 1 — Jalankan UDP server**

Pada laptop server, jalankan:

```bash
python udp_server.py --host 0.0.0.0 --port 5001
```

**Langkah 2 — Jalankan UDP client**

Pada laptop client, jalankan pengujian payload 64 byte:

```bash
python udp_client.py --host 172.20.10.2 --port 5001 --count 100 --size 64
```

Untuk payload 1024 byte:

```bash
python udp_client.py --host 172.20.10.2 --port 5001 --count 100 --size 1024
```

Untuk payload 8192 byte:

```bash
python udp_client.py --host 172.20.10.2 --port 5001 --count 100 --size 8192
```

**Langkah 3 — Simpan dan periksa hasil**

Client menampilkan jumlah pesan terkirim dan diterima, statistik RTT, total waktu, throughput, jumlah pesan rusak, jumlah pesan hilang, serta persentase packet loss. Hasil setiap pesan disimpan ke CSV.

**Langkah 4 — Hentikan server**

Setelah seluruh pengujian UDP selesai, tekan `Ctrl + C` pada terminal server.

### 3. Pengujian dengan Packet Loss

Pengujian packet loss dilakukan untuk mengamati perbedaan perilaku TCP dan UDP ketika sebagian paket dijatuhkan.

**Langkah 1 — Siapkan Clumsy pada laptop server**

Jalankan Clumsy 0.3 pada laptop server.

**Langkah 2 — Atur filter dan simulasi**

Gunakan konfigurasi berikut:

| Parameter | Nilai |
|---|---|
| Filter | `ip.SrcAddr == 172.20.10.4` |
| Module | Drop |
| Probability | 10% |
| Direction | Inbound |

Konfigurasi ini menjatuhkan sebagian paket yang berasal dari client (`172.20.10.4`) dan masuk ke laptop server. Paket balasan dari server ke client tidak menjadi sasaran aturan Drop tersebut.

**Langkah 3 — Jalankan pengujian TCP**

- Pastikan TCP server aktif.
- Aktifkan aturan Drop pada Clumsy.
- Jalankan TCP client untuk payload 64, 1024, dan 8192 byte.
- Simpan hasil menggunakan nama file khusus pengujian loss, misalnya `rtt_tcp_loss_64.csv`.
- Catat perubahan RTT dan amati retransmission pada Wireshark.

Contoh perintah:

```bash
python tcp_client.py --host 172.20.10.2 --port 5000 --count 100 --size 64 --out rtt_tcp_loss_64.csv
```

**Langkah 4 — Jalankan pengujian UDP**

- Pastikan UDP server aktif.
- Gunakan konfigurasi Drop 10% yang sama.
- Jalankan UDP client untuk payload 64, 1024, dan 8192 byte.
- Simpan hasil dengan nama file khusus pengujian loss, misalnya `rtt_udp_loss_64.csv`.
- Catat jumlah pesan `LOST` dan persentase packet loss.

Contoh perintah:

```bash
python udp_client.py --host 172.20.10.2 --port 5001 --count 100 --size 64 --out rtt_udp_loss_64.csv
```

**Langkah 5 — Akhiri simulasi**

Setelah pengujian selesai, nonaktifkan aturan Drop pada Clumsy. Pastikan pengujian kondisi normal dan kondisi packet loss disimpan dalam file yang berbeda.

> Jalankan pengujian TCP dan UDP secara terpisah agar hasil capture dan pengukuran tidak tercampur.

## Pengambilan Packet Capture dengan Wireshark

Wireshark dijalankan pada laptop server dengan memilih interface Wi-Fi yang terhubung ke hotspot.

Gunakan capture filter berikut:

| Skenario | Capture filter |
|---|---|
| TCP | `tcp port 5000` |
| UDP | `udp and host 172.20.10.4` |

Filter UDP menggunakan alamat host agar fragmen IP selain fragmen pertama tetap dapat ikut tertangkap.

Simpan setiap hasil capture dalam format `.pcapng` dan gunakan nama yang membedakan protokol, ukuran payload, serta kondisi pengujian.

### Display filter untuk analisis

**TCP**

```text
tcp.port == 5000
tcp.flags.syn == 1
tcp.flags.fin == 1
tcp.analysis.retransmission
tcp.analysis.duplicate_ack
tcp.port == 5000 && tcp.len > 0
```

Hal yang diamati:
- Three-way handshake: SYN, SYN-ACK, ACK.
- Pertukaran data dan acknowledgment.
- Sequence number dan acknowledgment number.
- Segmentasi payload berukuran besar.
- Connection termination menggunakan FIN dan ACK.
- Retransmission dan duplicate ACK ketika terjadi packet loss.

**UDP**

```text
udp.port == 5001
ip.frag_offset > 0 or ip.flags.mf == 1
```

Hal yang diamati:
- Pengiriman datagram tanpa handshake.
- Struktur header UDP.
- Fragmentasi IP untuk payload 8192 byte.
- Datagram yang tidak memperoleh balasan ketika terjadi packet loss.

## Hasil yang Dicatat

### 1. RTT

RTT (*Round Trip Time*) adalah waktu sejak client mengirim pesan sampai menerima balasan dari server. Program mencatat RTT setiap pesan dalam milidetik.

### 2. Throughput

Throughput dihitung pada tingkat aplikasi dengan rumus:

```text
Throughput = (jumlah byte terkirim x 2) / total waktu
```

Faktor `2` memperhitungkan data request dan echo response. Hasil ditampilkan dalam KB/s. Karena client menunggu balasan sebelum mengirim pesan berikutnya, pola pengiriman aplikasi bersifat *stop-and-wait*.

### 3. Packet Loss

Pada UDP, pesan yang tidak memperoleh balasan sampai batas waktu (*timeout*) dicatat sebagai `LOST`.

```text
Packet Loss = (jumlah pesan hilang / jumlah pesan dikirim) x 100%
```

TCP menggunakan acknowledgment dan retransmission. Oleh karena itu, packet loss pada jaringan tidak selalu terlihat sebagai pesan hilang di tingkat aplikasi.

### 4. Data Corrupted

Client membandingkan payload yang dikirim dengan payload balasan. Jika keduanya berbeda, pesan dihitung sebagai `CORRUPTED`.

### 5. Format CSV

| Protokol | Kolom | Keterangan |
|---|---|---|
| TCP | `seq` | Nomor urut pesan |
| TCP | `rtt_ms` | RTT dalam milidetik |
| UDP | `seq` | Nomor urut pesan |
| UDP | `rtt_ms` | RTT dalam milidetik; kosong jika tidak ada balasan |
| UDP | `status` | `OK`, `CORRUPTED`, atau `LOST` |

## Ringkasan Perbedaan TCP dan UDP

| Aspek | TCP | UDP |
|---|---|---|
| Tipe komunikasi | Connection-oriented | Connectionless |
| Handshake | Three-way handshake | Tidak ada |
| Keandalan | Menggunakan acknowledgment dan retransmission | Tidak menjamin pengiriman |
| Urutan data | Menjaga urutan byte | Tidak menjamin urutan |
| Header transport | Minimal 20 byte | 8 byte |
| Bentuk data | Byte stream | Datagram |
| Penanganan kehilangan | Ditangani oleh mekanisme TCP | Perlu ditangani aplikasi jika dibutuhkan |

## Anggota Kelompok

| No. | Nama | NIM |
|---:|---|---|
| 1 | Abi Rayhan Caesaro | 255150200111060 |
| 2 | Ida Bagus Prema Sainanda | 255150207111101 |
| 3 | Meinanda Cahyani Salsabilla | 255150201111042 |
| 4 | Stefany Nanda Tri A. S. | 255150200111064 |
| 5 | Fatimah Azzahra | 255150207111088 |
| 6 | Sidney Nurhaliza | 255150201111044 |

**Dosen Pengajar:** Reza Andria Siregar, S.T., M.Kom.  
**Laboratorium:** Laboratorium Jaringan Berbasis Informasi  
**Fakultas:** Fakultas Ilmu Komputer, Universitas Brawijaya  
**Tahun:** 2026
