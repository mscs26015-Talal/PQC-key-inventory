"""
Feature extraction for public-key files.

The features come only from the DER structure of a SubjectPublicKeyInfo (SPKI):

    SEQUENCE {                      <- outer, total_len
        SEQUENCE {                  <- AlgorithmIdentifier, alg_id_len
            OBJECT IDENTIFIER       <- oid_len (the algorithm's name, its length only)
            [parameters]            <- params_len (e.g. NULL for RSA, curve name for ECC)
        }
        BIT STRING                  <- bitstring_len (the public key itself)
    }

No algorithm name is read as a label; the classifier sees only these four numbers.
"""
import base64

FEATURE_COLUMNS = ["total_len", "oid_len", "params_len", "bitstring_len"]


def _read_tlv(buf: bytes, i: int):
    """Return (tag, value_start, value_length) for the DER element starting at i."""
    tag = buf[i]
    i += 1
    length = buf[i]
    i += 1
    if length & 0x80:
        n = length & 0x7F
        length = int.from_bytes(buf[i:i + n], "big")
        i += n
    return tag, i, length


def features_from_der(der: bytes) -> dict:
    """Extract the four structural features from a DER-encoded SPKI."""
    tag, start, total_len = _read_tlv(der, 0)
    if tag != 0x30:
        raise ValueError("Not a DER SEQUENCE: expected a SubjectPublicKeyInfo")
    body = der[start:start + total_len]

    alg_tag, alg_start, alg_len = _read_tlv(body, 0)
    if alg_tag != 0x30:
        raise ValueError("Missing AlgorithmIdentifier SEQUENCE")
    alg = body[alg_start:alg_start + alg_len]

    oid_tag, oid_start, oid_len = _read_tlv(alg, 0)
    if oid_tag != 0x06:
        raise ValueError("Missing algorithm OBJECT IDENTIFIER")
    params_len = alg_len - (oid_start + oid_len)

    bits_tag, _, bitstring_len = _read_tlv(body, alg_start + alg_len)
    if bits_tag != 0x03:
        raise ValueError("Missing subjectPublicKey BIT STRING")

    return {
        "total_len": total_len,
        "oid_len": oid_len,
        "params_len": params_len,
        "bitstring_len": bitstring_len,
    }


def load_key_bytes(path: str) -> bytes:
    """Read a public key file in PEM or DER form and return its DER bytes."""
    with open(path, "rb") as f:
        raw = f.read()
    if raw.lstrip().startswith(b"-----BEGIN"):
        lines = [ln for ln in raw.strip().splitlines() if not ln.startswith(b"-----")]
        return base64.b64decode(b"".join(lines))
    return raw
