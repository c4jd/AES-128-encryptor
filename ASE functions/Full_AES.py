import argparse

MODULUS = 0x11B
RC = [0x00, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1B, 0x36]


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
    deg_b = b.bit_length() - 1
    while a != 0 and (a.bit_length() - 1) >= deg_b:
        shift = (a.bit_length() - 1) - deg_b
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


def key_expansion(key: bytes, sbox: list[int]) -> list[list[list[int]]]:
    if len(key) != 16:
        raise ValueError("AES-128 key must be 16 bytes.")
    w = [list(key[i:i + 4]) for i in range(0, 16, 4)]
    for i in range(4, 44):
        temp = w[i - 1]
        if i % 4 == 0:
            temp = [sbox[b] for b in (temp[1:] + temp[:1])]
            temp[0] ^= RC[i // 4]
        w.append([w[i - 4][j] ^ temp[j] for j in range(4)])
    return [[[w[r * 4 + c][row] for c in range(4)] for row in range(4)] for r in range(11)]


def bytes_to_state(block: bytes) -> list[list[int]]:
    return [[block[r + 4 * c] for c in range(4)] for r in range(4)]


def state_to_bytes(state: list[list[int]]) -> bytes:
    return bytes(state[r][c] for c in range(4) for r in range(4))


def add_round_key(state: list[list[int]], rk: list[list[int]]) -> list[list[int]]:
    return [[state[r][c] ^ rk[r][c] for c in range(4)] for r in range(4)]


def sub_bytes(state: list[list[int]], table: list[int]) -> list[list[int]]:
    return [[table[state[r][c]] for c in range(4)] for r in range(4)]


def shift_rows(state: list[list[int]]) -> list[list[int]]:
    return [state[r][r:] + state[r][:r] for r in range(4)]


def inv_shift_rows(state: list[list[int]]) -> list[list[int]]:
    return [state[r][-r:] + state[r][:-r] if r > 0 else state[r][:] for r in range(4)]


def mix_columns(state: list[list[int]]) -> list[list[int]]:
    out = [[0] * 4 for _ in range(4)]
    for c in range(4):
        s0, s1, s2, s3 = state[0][c], state[1][c], state[2][c], state[3][c]
        out[0][c] = gf_mult(0x02, s0) ^ gf_mult(0x03, s1) ^ s2 ^ s3
        out[1][c] = s0 ^ gf_mult(0x02, s1) ^ gf_mult(0x03, s2) ^ s3
        out[2][c] = s0 ^ s1 ^ gf_mult(0x02, s2) ^ gf_mult(0x03, s3)
        out[3][c] = gf_mult(0x03, s0) ^ s1 ^ s2 ^ gf_mult(0x02, s3)
    return out


def inv_mix_columns(state: list[list[int]]) -> list[list[int]]:
    out = [[0] * 4 for _ in range(4)]
    for c in range(4):
        s0, s1, s2, s3 = state[0][c], state[1][c], state[2][c], state[3][c]
        out[0][c] = gf_mult(0x0E, s0) ^ gf_mult(0x0B, s1) ^ gf_mult(0x0D, s2) ^ gf_mult(0x09, s3)
        out[1][c] = gf_mult(0x09, s0) ^ gf_mult(0x0E, s1) ^ gf_mult(0x0B, s2) ^ gf_mult(0x0D, s3)
        out[2][c] = gf_mult(0x0D, s0) ^ gf_mult(0x09, s1) ^ gf_mult(0x0E, s2) ^ gf_mult(0x0B, s3)
        out[3][c] = gf_mult(0x0B, s0) ^ gf_mult(0x0D, s1) ^ gf_mult(0x09, s2) ^ gf_mult(0x0E, s3)
    return out


def encrypt_block(block: bytes, round_keys: list[list[list[int]]], sbox: list[int]) -> bytes:
    state = add_round_key(bytes_to_state(block), round_keys[0])
    for r in range(1, 10):
        state = add_round_key(mix_columns(shift_rows(sub_bytes(state, sbox))), round_keys[r])
    state = add_round_key(shift_rows(sub_bytes(state, sbox)), round_keys[10])
    return state_to_bytes(state)


def decrypt_block(block: bytes, round_keys: list[list[list[int]]], inv_sbox: list[int]) -> bytes:
    state = add_round_key(bytes_to_state(block), round_keys[10])
    for r in range(9, 0, -1):
        state = inv_mix_columns(add_round_key(sub_bytes(inv_shift_rows(state), inv_sbox), round_keys[r]))
    state = add_round_key(sub_bytes(inv_shift_rows(state), inv_sbox), round_keys[0])
    return state_to_bytes(state)


def pad_pkcs7(data: bytes) -> bytes:
    pad_len = 16 - (len(data) % 16)
    return data + bytes([pad_len] * pad_len)


def unpad_pkcs7(data: bytes) -> bytes:
    pad_len = data[-1]
    if pad_len < 1 or pad_len > 16 or data[-pad_len:] != bytes([pad_len] * pad_len):
        raise ValueError("Invalid PKCS#7 padding.")
    return data[:-pad_len]


def encrypt(data: bytes, key: bytes) -> bytes:
    sbox, _ = generate_sboxes()
    round_keys = key_expansion(key, sbox)
    padded = pad_pkcs7(data)
    return b"".join(encrypt_block(padded[i:i + 16], round_keys, sbox) for i in range(0, len(padded), 16))


def decrypt(data: bytes, key: bytes) -> bytes:
    if len(data) % 16 != 0:
        raise ValueError("Ciphertext length must be a multiple of 16 bytes.")
    sbox, inv_sbox = generate_sboxes()
    round_keys = key_expansion(key, sbox)
    raw = b"".join(decrypt_block(data[i:i + 16], round_keys, inv_sbox) for i in range(0, len(data), 16))
    return unpad_pkcs7(raw)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AES-128 File Encryptor/Decryptor")
    parser.add_argument("mode", choices=["encrypt", "decrypt"])
    parser.add_argument("-i", "--input", required=True)
    parser.add_argument("-o", "--output", required=True)
    parser.add_argument("-k", "--key", required=True, help="32-character hex key")
    args = parser.parse_args()

    key = bytes.fromhex(args.key)
    with open(args.input, "rb") as f:
        data = f.read()

    out = encrypt(data, key) if args.mode == "encrypt" else decrypt(data, key)
    with open(args.output, "wb") as f:
        f.write(out)