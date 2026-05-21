from __future__ import annotations

import base64
import hashlib
from dataclasses import dataclass

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

from app.core.config import settings


def _decode_pem_env(value: str) -> bytes:
    if "BEGIN" in value:
        return value.encode("utf-8")
    return base64.b64decode(value)


@dataclass(frozen=True)
class AuthKeyMaterial:
    key_id: str
    public_key_pem: str
    private_key: rsa.RSAPrivateKey


def _load_private_key() -> rsa.RSAPrivateKey:
    configured = settings.auth_transport_private_key
    if configured:
        return serialization.load_pem_private_key(
            _decode_pem_env(configured),
            password=None,
        )

    return rsa.generate_private_key(public_exponent=65537, key_size=4096)


def _build_material() -> AuthKeyMaterial:
    private_key = _load_private_key()
    public_key = private_key.public_key()
    public_key_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("utf-8")
    key_id = hashlib.sha256(public_key_pem.encode("utf-8")).hexdigest()[:16]
    return AuthKeyMaterial(
        key_id=key_id,
        public_key_pem=public_key_pem,
        private_key=private_key,
    )


_KEY_MATERIAL = _build_material()


def public_key_payload() -> dict[str, str]:
    return {
        "keyId": _KEY_MATERIAL.key_id,
        "algorithm": "RSA-OAEP-256",
        "publicKeyPem": _KEY_MATERIAL.public_key_pem,
    }


def decrypt_secret(ciphertext_b64: str, key_id: str | None = None) -> str:
    if key_id and key_id != _KEY_MATERIAL.key_id:
        raise ValueError("登录加密公钥已刷新，请重试")

    ciphertext = base64.b64decode(ciphertext_b64)
    plaintext = _KEY_MATERIAL.private_key.decrypt(
        ciphertext,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
    return plaintext.decode("utf-8")
