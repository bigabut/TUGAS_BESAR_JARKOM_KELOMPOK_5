"""Echo Server TCP (SOCK_STREAM).

Jalankan:  python tcp_server.py [--host 0.0.0.0] [--port 5000]
"""
import argparse
import socket

from workload import DEFAULT_PORT_TCP


def handle_client(conn: socket.socket, addr) -> None:
    total = 0
    with conn:
        while True:
            data = conn.recv(65536)
            if not data:          # client menutup koneksi (FIN)
                break
            conn.sendall(data)    # echo balik
            total += len(data)
    print(f"[SERVER] {addr} selesai, total {total} byte di-echo")


def main() -> None:
    parser = argparse.ArgumentParser(description="Echo Server TCP")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT_TCP)
    args = parser.parse_args()

    # Inisialisasi socket TCP
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((args.host, args.port))
    server.listen(5)
    print(f"[SERVER] TCP echo mendengarkan di {args.host}:{args.port}")

    try:
        while True:
            conn, addr = server.accept()   # 3-way handshake selesai di sini
            print(f"[SERVER] koneksi dari {addr}")
            handle_client(conn, addr)
    except KeyboardInterrupt:
        print("\n[SERVER] dihentikan")
    finally:
        server.close()


if __name__ == "__main__":
    main()