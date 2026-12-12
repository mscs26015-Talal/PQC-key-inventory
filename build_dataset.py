"""
Generate a labeled dataset of public keys.

Each key is generated with the cryptography library, serialized as SPKI DER,
and reduced to structural features. Labels: family (RSA, ECC, PQC) and config
(the exact algorithm and size). Output: data/dataset.csv and one example PEM per config.
"""
import os
import pandas as pd
from cryptography.hazmat.primitives import serialization as ser
from cryptography.hazmat.primitives.asymmetric import rsa, ec, mlkem, mldsa
from features import features_from_der, FEATURE_COLUMNS

KEYS_PER_CONFIG = 100
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
EXAMPLES = os.path.join(HERE, "examples")

CONFIGS = {
    # config name: (family, generator)
    "RSA-2048": ("RSA", lambda: rsa.generate_private_key(65537, 2048)),
    "RSA-3072": ("RSA", lambda: rsa.generate_private_key(65537, 3072)),
    "RSA-4096": ("RSA", lambda: rsa.generate_private_key(65537, 4096)),
    "ECC-P256": ("ECC", lambda: ec.generate_private_key(ec.SECP256R1())),
    "ECC-P384": ("ECC", lambda: ec.generate_private_key(ec.SECP384R1())),
    "ECC-P521": ("ECC", lambda: ec.generate_private_key(ec.SECP521R1())),
    "ML-KEM-768": ("PQC", lambda: mlkem.MLKEM768PrivateKey.generate()),
    "ML-KEM-1024": ("PQC", lambda: mlkem.MLKEM1024PrivateKey.generate()),
    "ML-DSA-44": ("PQC", lambda: mldsa.MLDSA44PrivateKey.generate()),
    "ML-DSA-65": ("PQC", lambda: mldsa.MLDSA65PrivateKey.generate()),
    "ML-DSA-87": ("PQC", lambda: mldsa.MLDSA87PrivateKey.generate()),
}


def spki_der(private_key) -> bytes:
    return private_key.public_key().public_bytes(
        ser.Encoding.DER, ser.PublicFormat.SubjectPublicKeyInfo)


def spki_pem(private_key) -> bytes:
    return private_key.public_key().public_bytes(
        ser.Encoding.PEM, ser.PublicFormat.SubjectPublicKeyInfo)


def main():
    os.makedirs(DATA, exist_ok=True)
    os.makedirs(EXAMPLES, exist_ok=True)
    rows = []
    for config, (family, make) in CONFIGS.items():
        for i in range(KEYS_PER_CONFIG):
            key = make()
            der = spki_der(key)
            if i == 0:
                with open(os.path.join(EXAMPLES, f"{config}.pem"), "wb") as f:
                    f.write(spki_pem(key))
            row = {"config": config, "family": family}
            row.update(features_from_der(der))
            rows.append(row)
        print(f"{config}: {KEYS_PER_CONFIG:,} keys")
    df = pd.DataFrame(rows, columns=["config", "family"] + FEATURE_COLUMNS)
    df.to_csv(os.path.join(DATA, "dataset.csv"), index=False)
    print(f"\nTotal keys: {len(df):,}")
    print(df.groupby("config")[FEATURE_COLUMNS].agg(["min", "max"]).to_string())


if __name__ == "__main__":
    main()
