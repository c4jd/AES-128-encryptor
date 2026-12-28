MODULUS = 0x11B


def poly_degree(a: int) -> int:
    return -1 if a == 0 else a.bit_length() - 1


def poly_mul(a: int, b: int) -> int:
    res = 0
    while b:
        if b & 1:
            res ^= a
        a <<= 1
        b >>= 1
    return res


def poly_divmod(a: int, b: int) -> tuple[int, int]:
    q = 0
    deg_b = poly_degree(b)
    while poly_degree(a) >= deg_b:
        shift = poly_degree(a) - deg_b
        q ^= (1 << shift)
        a ^= (b << shift)
    return q, a


def gf_mult(a: int, b: int, m: int = MODULUS) -> int:
    return poly_divmod(poly_mul(a, b), m)[1]


def gf_inv(a: int, m: int = MODULUS) -> int:
    if a == 0:
        return 0
    r0, r1 = m, a
    t0, t1 = 0, 1
    while r1 != 0:
        q, r2 = poly_divmod(r0, r1)
        r0, r1 = r1, r2
        t0, t1 = t1, t0 ^ poly_mul(q, t1)
    return t0


def rotl8(byte: int, shift: int) -> int:
    return ((byte << shift) | (byte >> (8 - shift))) & 0xFF


def generate_sboxes() -> tuple[list[int], list[int]]:
    sbox, inv_sbox = [], []
    for x in range(256):
        inv = gf_inv(x)
        sbox.append(inv ^ rotl8(inv, 1) ^ rotl8(inv, 2) ^ rotl8(inv, 3) ^ rotl8(inv, 4) ^ 0x63)
        b = rotl8(x, 1) ^ rotl8(x, 3) ^ rotl8(x, 6) ^ 0x05
        inv_sbox.append(gf_inv(b))
    return sbox, inv_sbox


def sub_bytes(state: list[list[int]], table: list[int]) -> list[list[int]]:
    return [[table[state[r][c]] for c in range(4)] for r in range(4)]


if __name__ == "__main__":
    def print_table(title: str, table: list[int]) -> None:
        print(f"\n{title}")
        print("    " + " ".join(f"{c:02X}" for c in range(16)))
        print("   " + "-" * 48)
        for r in range(16):
            print(f"{r:X} | " + " ".join(f"{table[r * 16 + c]:02X}" for c in range(16)))

    inv_table = [gf_inv(x) for x in range(256)]
    sbox, inv_sbox = generate_sboxes()

    print_table("Modular Inverses over m(x)=0x11B", inv_table)
    print_table("AES S-Box (Encryption)", sbox)
    print_table("AES Inverse S-Box (Decryption)", inv_sbox)