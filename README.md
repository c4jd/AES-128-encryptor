# AES-128 File Encryptor & Decryptor

A from-scratch Python implementation of the **AES-128** block cipher built with zero external cryptography dependencies. It includes a standalone CLI tool for encrypting and decrypting local files using **PKCS#7 padding**, alongside modular helper scripts that demonstrate each internal AES step.

> **Educational Disclaimer:** This project was built to study finite field arithmetic and symmetric cipher internals. It uses ECB mode without authentication (no IV or GCM tag) and is not intended for securing production or sensitive data.

---

## Repository Structure

| File | Description |
| :--- | :--- |
| `Full_AES.py` | Complete self-contained AES-128 CLI tool (`encrypt` / `decrypt`) with PKCS#7 padding. |
| `sbox.py` | Implements $\text{GF}(2^8)$ polynomial math modulo $x^8 + x^4 + x^3 + x + 1$ (`0x11B`), Extended Euclidean multiplicative inverses, and dynamic S-Box / Inverse S-Box generation. |
| `roundkey.py` | Implements AES-128 key expansion generating 44 32-bit words (`W0`–`W43`) across 11 round keys. |
| `rows_cols.py` | Implements state matrix operations: `AddRoundKey`, `ShiftRows`, `MixColumns`, and their inverses, with built-in round-trip verification. |

---

## Requirements

- **Python 3.10+** (uses standard library only—no `pip install` needed)

---

## Usage

### 1. Encrypt a File
Provide a **32-character hexadecimal key** (128 bits / 16 bytes):

```bash
python Full_AES.py encrypt -i secret.txt -o secret.enc -k 2b7e151628aed2a6abf7158809cf4f3c
```

### 2. Decrypt a File
Use the same 16-byte hex key to recover the original file:

```bash
python Full_AES.py decrypt -i secret.enc -o recovered.txt -k 2b7e151628aed2a6abf7158809cf4f3c
```

### 3. Run the Step-by-Step Inspection Scripts
Each module can also be executed directly to print intermediate AES tables and verify math:

```bash
python sbox.py        # Prints GF(2^8) inverses, S-Box, and Inverse S-Box
python roundkey.py    # Prints expanded round keys W0–W43 for a sample key
python rows_cols.py   # Runs ShiftRows/MixColumns forward and inverse assert checks
```

---

## Core Concepts Implemented

- **Finite Field Arithmetic ($\text{GF}(2^8)$):** Polynomial multiplication, division with remainder, and Extended Euclidean Algorithm inversion modulo `0x11B`.
- **Key Schedule:** Byte rotation (`RotWord`), S-Box substitution (`SubWord`), and round constant XOR (`Rcon`) across 10 rounds.
- **State Transformations:** `SubBytes`, `ShiftRows`, `MixColumns`, and `AddRoundKey` (plus all inverse transforms for decryption).
- **Padding:** PKCS#7 padding and validation for arbitrary file sizes.

---

## Author

- **Joseph Dix** — [GitHub](https://github.com/c4jd)


