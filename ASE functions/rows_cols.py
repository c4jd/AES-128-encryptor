from sbox import gf_mult


def add_round_key(state: list[list[int]], rk: list[list[int]]) -> list[list[int]]:
    return [[state[r][c] ^ rk[r][c] for c in range(4)] for r in range(4)]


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


if __name__ == "__main__":
    def print_state(title: str, state: list[list[int]]) -> None:
        print(f"\n[{title}]")
        for r in range(4):
            print("  " + " ".join(f"{state[r][c]:02X}" for c in range(4)))

    sample = [
        [0xD4, 0xE0, 0xB8, 0x1E],
        [0x27, 0xBF, 0xB4, 0x41],
        [0x11, 0x98, 0x5D, 0x52],
        [0xAE, 0xF1, 0xE5, 0x30],
    ]

    sr = shift_rows(sample)
    mc = mix_columns(sr)
    imc = inv_mix_columns(mc)
    isr = inv_shift_rows(imc)

    print_state("Input State", sample)
    print_state("After ShiftRows", sr)
    print_state("After MixColumns", mc)
    print_state("After InvMixColumns", imc)
    print_state("After InvShiftRows (Recovered)", isr)

    assert isr == sample
    print("\nShiftRows and MixColumns checks passed!")