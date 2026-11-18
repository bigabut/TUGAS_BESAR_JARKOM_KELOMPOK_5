
"""Echo Server UDP (SOCK_DGRAM).

Jalankan:
  python udp_server.py --host 0.0.0.0 --port 5001
"""

import argparse
import socket

from workload import DEFAULT_PORT_UDP


def main() -> None:
    parser = argparse.ArgumentParser(description="Echo Server UDP")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT_UDP)
    args = parser.parse_args()

    # Inisialisasi socket UDP
    server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server.bind((args.host, args.port))

    print(f"[SERVER] UDP echo mendengarkan di {args.host}:{args.port}")

    total = 0

    try:
        while True:
            try:
                # Terima datagram dari client
                data, addr = server.recvfrom(65535)

                # Echo kembali ke alamat client
                server.sendto(data, addr)

                total += len(data)

            except ConnectionResetError:
                # Abaikan ICMP Port Unreachable dari Windows
                print("[SERVER] Connection reset diterima, server tetap berjalan")
                continue

    except KeyboardInterrupt:
        print("\n[SERVER] dihentikan")
        print(f"[SERVER] Total {total} byte di-echo")

    finally:
        server.close()


if __name__ == "__main__":
    main()
