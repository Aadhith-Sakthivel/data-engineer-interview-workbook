import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

def wrap(kek, data_key):
    nonce = os.urandom(12)
    return nonce + AESGCM(kek).encrypt(nonce, data_key, None)

def unwrap(kek, blob):
    return AESGCM(kek).decrypt(blob[:12], blob[12:], None)

# Key-encryption key (KEK): held by a key service, never stored
# with the data. Data key: one per file, stored only wrapped.
kek_v1 = AESGCM.generate_key(bit_length=256)
data_key = AESGCM.generate_key(bit_length=256)
nonce = os.urandom(12)
file_ct = AESGCM(data_key).encrypt(nonce, b"order 5001,2400.00",
                                   None)
stored = {"ciphertext": file_ct, "nonce": nonce,
          "wrapped_key": wrap(kek_v1, data_key)}

# Rotate the KEK: re-wrap the small data key, not the file.
kek_v2 = AESGCM.generate_key(bit_length=256)
dk = unwrap(kek_v1, stored["wrapped_key"])
stored["wrapped_key"] = wrap(kek_v2, dk)

dk = unwrap(kek_v2, stored["wrapped_key"])
plain = AESGCM(dk).decrypt(stored["nonce"],
                           stored["ciphertext"], None)
print("decrypted after rotation:", plain.decode())
print("file ciphertext unchanged by rotation:",
      stored["ciphertext"] == file_ct)
try:
    unwrap(kek_v1, stored["wrapped_key"])
except Exception as e:
    print("old KEK no longer opens it:", type(e).__name__)
