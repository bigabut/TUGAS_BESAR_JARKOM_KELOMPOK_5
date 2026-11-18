
"""Client Echo UDP (SOCK_DGRAM) + pengukuran RTT & throughput.

Jalankan:
  python udp_client.py --host 172.20.10.2 --port 5001 --count 100 --size 64

Hasil per-pesan disimpan ke CSV.
"""

import argparse
import csv
import socket
import statistics
import time

from workload import DEFAULT_COUNT, DEFAULT_PORT_UDP, DEFAULT_SIZE, make_payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Client Echo UDP")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT_UDP)
    parser.add_argument("--count", type=int, default=DEFAULT_COUNT)
    parser.add_argument("--size", type=int, default=DEFAULT_SIZE)
    parser.add_argument("--out", default=None, help="nama file CSV output")
    parser.add_argument("--timeout", type=float, default=1.0,
                        help="timeout setiap pesan dalam detik")
    args = parser.parse_args()

    if args.count <= 0 or not 7 <= args.size <= 65507:
        parser.error("count harus > 0 dan size harus 7 sampai 65507 byte")

    if args.timeout <= 0:
        parser.error("timeout harus > 0")

    out_file = args.out or f"rtt_udp_{args.size}.csv"

    # Inisialisasi socket UDP
    client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    client.settimeout(args.timeout)

    server_addr = (socket.gethostbyname(args.host), args.port)

    rtts = []
    results = []
    corrupted = 0
    lost = 0

    t_start = time.perf_counter()

    try:
        for seq in range(args.count):
            payload = make_payload(seq, args.size)
            t0 = time.perf_counter()

            # Kirim datagram ke server
            client.sendto(payload, server_addr)

            try:
                # Terima echo dari server
                while True:
                    remaining = args.timeout - (time.perf_counter() - t0)

                    if remaining <= 0:
                        raise socket.timeout()

                    client.settimeout(remaining)
                    reply, addr = client.recvfrom(65535)

                    # Abaikan datagram dari alamat lain
                    if addr != server_addr:
                        continue

                    # Abaikan balasan dengan sequence berbeda
                    if reply[:7] != payload[:7]:
                        continue

                    # Hitung RTT
                    rtt = time.perf_counter() - t0
                    rtt_ms = rtt * 1000
                    rtts.append(rtt_ms)

                    if reply != payload:
                        corrupted += 1
                        status = "CORRUPTED"
                    else:
                        status = "OK"

                    results.append([seq, f"{rtt_ms:.4f}", status])
                    break

            except socket.timeout:
                lost += 1
                results.append([seq, "", "LOST"])

            except ConnectionResetError:
                # Tangani ICMP Port Unreachable pada Windows
                print(f"[CLIENT] Connection reset pada pesan {seq}")
                lost += 1
                results.append([seq, "", "LOST"])

    finally:
        total_time = time.perf_counter() - t_start
        client.close()

    # Simpan hasil ke CSV
    with open(out_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["seq", "rtt_ms", "status"])
        writer.writerows(results)

    # Hitung throughput berdasarkan pesan yang mendapat balasan
    received = args.count - lost
    total_bytes = received * args.size
    throughput = (total_bytes * 2) / total_time if total_time > 0 else 0

    print("=== HASIL UDP ===")
    print(f"Pesan terkirim      : {args.count} x {args.size} byte")
    print(f"Pesan diterima      : {received}")

    if rtts:
        print(f"RTT rata-rata       : {statistics.mean(rtts):.4f} ms")
        print(f"RTT min / max       : {min(rtts):.4f} / {max(rtts):.4f} ms")
        print(f"RTT median          : {statistics.median(rtts):.4f} ms")
    else:
        print("RTT                  : Tidak ada balasan")

    print(f"Total waktu         : {total_time:.4f} s")
    print(f"Throughput          : {throughput / 1024:.2f} KB/s")
    print(f"Pesan rusak         : {corrupted}")
    print(f"Pesan hilang        : {lost}")
    print(f"Packet loss         : {(lost / args.count) * 100:.2f}%")
    print(f"Data RTT disimpan di: {out_file}")


if __name__ == "__main__":
    main()
