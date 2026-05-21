import type { AuthPublicKeyResponse } from "@denkoge/contracts";

import { apiRequest } from "@/lib/api";

function pemToArrayBuffer(pem: string) {
  const base64 = pem
    .replace("-----BEGIN PUBLIC KEY-----", "")
    .replace("-----END PUBLIC KEY-----", "")
    .replace(/\s+/g, "");
  const raw = window.atob(base64);
  const bytes = new Uint8Array(raw.length);

  for (let index = 0; index < raw.length; index += 1) {
    bytes[index] = raw.charCodeAt(index);
  }

  return bytes.buffer;
}

function bytesToBase64(bytes: Uint8Array) {
  let binary = "";

  bytes.forEach((byte) => {
    binary += String.fromCharCode(byte);
  });

  return window.btoa(binary);
}

async function fetchPublicKey() {
  return apiRequest<AuthPublicKeyResponse>("/auth/public-key");
}

async function importPublicKey(publicKeyPem: string) {
  if (!window.crypto?.subtle) {
    throw new Error("当前浏览器不支持安全加密登录");
  }

  return window.crypto.subtle.importKey(
    "spki",
    pemToArrayBuffer(publicKeyPem),
    {
      name: "RSA-OAEP",
      hash: "SHA-256"
    },
    false,
    ["encrypt"]
  );
}

async function encryptText(publicKey: CryptoKey, value: string) {
  const encoded = new TextEncoder().encode(value);
  const encrypted = await window.crypto.subtle.encrypt(
    { name: "RSA-OAEP" },
    publicKey,
    encoded
  );

  return bytesToBase64(new Uint8Array(encrypted));
}

export async function encryptAuthSecrets(email: string, password: string) {
  const { keyId, publicKeyPem } = await fetchPublicKey();
  const publicKey = await importPublicKey(publicKeyPem);

  return {
    keyId,
    encryptedEmail: await encryptText(publicKey, email),
    encryptedPassword: await encryptText(publicKey, password)
  };
}
