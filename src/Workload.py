"""Workload bersama untuk versi TCP dan UDP (WAJIB identik di kedua versi).

Prema: pakai file ini apa adanya di versi UDP supaya perbandingannya apple-to-apple.
"""

DEFAULT_PORT_TCP = 5000
DEFAULT_PORT_UDP = 5001
DEFAULT_COUNT = 500      # jumlah pesan per pengujian
DEFAULT_SIZE = 64        # ukuran payload (byte); coba juga 1024 dan 8192


def make_payload(seq: int, size: int) -> bytes:
    """Payload deterministik: 6 digit nomor urut + pola berulang, panjang pas `size`."""
    header = f"{seq:06d}|".encode()
    body = (b"ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789" * (size // 36 + 1))
    return (header + body)[:size]