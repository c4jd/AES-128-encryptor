from sbox import generate_sboxes

RC = [0x00, 0x01, 0x02, 0x04, 0x08, 0x10, 0x20, 0x40, 0x80, 0x1B, 0x36]


def key_expansion(key: bytes, sbox: list[int]) -> tuple[list[list[int]], list[list[list[int]]]]:
    if len(key) != 16:
        raise ValueError("AES-128 key must be 16 bytes.")
    w = [list(key[i:i + 4]) for i in range(0, 16, 4)]
    for i in range(4, 44):
        temp = w[i - 1]
        if i % 4 == 0:
            temp = [sbox[b] for b in (temp[1:] + temp[:1])]
            temp[0] ^= RC[i // 4]
        w.append([w[i - 4][j] ^ temp[j] for j in range(4)])

    round_keys = [
        [[w[r * 4 + c][row] for c in range(4)] for row in range(4)]
        for r in range(11)
    ]
    return w, round_keys


if __name__ == "__main__":
    sbox, _ = generate_sboxes()
    key = bytes.fromhex("2b7e151628aed2a6abf7158809cf4f3c")
    w, _ = key_expansion(key, sbox)

    print("\n[Round Keys W0 to W43]")
    for r in range(11):
        line = "  ".join(
            f"W{r * 4 + j:02d}=" + "".join(f"{b:02X}" for b in w[r * 4 + j])
            for j in range(4)
        )
        print(f"  Round {r:02d}: {line}")