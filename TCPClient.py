"""Client Echo TCP (SOCK_STREAM) + pengukuran RTT & throughput.

Jalankan:
  python tcp_client.py --host 127.0.0.1 --port 5000 --count 500 --size 64
Hasil per-pesan disimpan ke CSV (default: rtt_tcp_<size>.csv).
"""
import argparse
import csv
import socket
import statistics
import time

from workload import DEFAULT_COUNT, DEFAULT_PORT_TCP, DEFAULT_SIZE, make_payload


def recv_exact(sock: socket.socket, n: int) -> bytes:
    """TCP adalah byte stream, jadi baca sampai tepat n byte diterima."""
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("koneksi ditutup server sebelum data lengkap")
        buf.extend(chunk)
    return bytes(buf)


def main() -> None:
    parser = argparse.ArgumentParser(description="Client Echo TCP")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT_TCP)
    parser.add_argument("--count", type=int, default=DEFAULT_COUNT)
    parser.add_argument("--size", type=int, default=DEFAULT_SIZE)
    parser.add_argument("--out", default=None, help="nama file CSV output")
    args = parser.parse_args()
    out_file = args.out or f"rtt_tcp_{args.size}.csv"

    # Inisialisasi socket TCP
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    t_conn = time.perf_counter()
    client.connect((args.host, args.port))        # 3-way handshake
    connect_time = time.perf_counter() - t_conn

    rtts = []
    corrupted = 0
    t_start = time.perf_counter()
    for seq in range(args.count):
        payload = make_payload(seq, args.size)
        t0 = time.perf_counter()
        client.sendall(payload)
        reply = recv_exact(client, len(payload))
        rtt = time.perf_counter() - t0
        rtts.append(rtt * 1000)                   # ms
        if reply != payload:
            corrupted += 1
    total_time = time.perf_counter() - t_start

    client.close()                                # FIN (termination)

    with open(out_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["seq", "rtt_ms"])
        for i, r in enumerate(rtts):
            writer.writerow([i, f"{r:.4f}"])

    total_bytes = args.count * args.size
    throughput = (total_bytes * 2) / total_time   # kirim + terima, byte/detik
    print("=== HASIL TCP ===")
    print(f"Pesan terkirim      : {args.count} x {args.size} byte")
    print(f"Waktu connect       : {connect_time * 1000:.4f} ms")
    print(f"RTT rata-rata       : {statistics.mean(rtts):.4f} ms")
    print(f"RTT min / max       : {min(rtts):.4f} / {max(rtts):.4f} ms")
    print(f"RTT median          : {statistics.median(rtts):.4f} ms")
    print(f"Total waktu         : {total_time:.4f} s")
    print(f"Throughput          : {throughput / 1024:.2f} KB/s")
    print(f"Pesan rusak         : {corrupted}")
    print(f"Pesan hilang        : 0 (TCP menjamin pengiriman)")
    print(f"Data RTT disimpan di: {out_file}")


if __name__ == "__main__":
    main()