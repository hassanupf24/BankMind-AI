"""
Encryption Module
=================

Provides data encryption at rest and in transit using Fernet symmetric encryption.
"""

from __future__ import annotations

import base64
import hashlib
import os
from typing import Any

from cryptography.fernet import Fernet

from bank_ai_suite.core.config.settings import get_settings


class EncryptionManager:
    """
    Manages data encryption and decryption operations.
    
    Uses Fernet symmetric encryption (AES-128-CBC with HMAC-SHA256).
    Suitable for encrypting sensitive banking data at rest.
    """
    
    def __init__(self, key: str | None = None) -> None:
        """
        Initialize with an encryption key.
        
        Args:
            key: Base64-encoded 32-byte key. If None, derives from settings.
        """
        if key is None:
            settings = get_settings()
            raw_key = settings.security.encryption_key.encode()
            # Derive a proper Fernet key from the config key
            derived = hashlib.sha256(raw_key).digest()
            self._key = base64.urlsafe_b64encode(derived)
        else:
            self._key = key.encode() if isinstance(key, str) else key
        
        self._fernet = Fernet(self._key)
    
    def encrypt(self, data: str) -> str:
        """
        Encrypt a string.
        
        Args:
            data: Plaintext string to encrypt.
        
        Returns:
            Encrypted string (base64-encoded).
        """
        return self._fernet.encrypt(data.encode()).decode()
    
    def decrypt(self, encrypted_data: str) -> str:
        """
        Decrypt an encrypted string.
        
        Args:
            encrypted_data: Encrypted base64-encoded string.
        
        Returns:
            Decrypted plaintext string.
        """
        return self._fernet.decrypt(encrypted_data.encode()).decode()
    
    def encrypt_bytes(self, data: bytes) -> bytes:
        """Encrypt raw bytes."""
        return self._fernet.encrypt(data)
    
    def decrypt_bytes(self, encrypted_data: bytes) -> bytes:
        """Decrypt raw bytes."""
        return self._fernet.decrypt(encrypted_data)
    
    @staticmethod
    def generate_key() -> str:
        """Generate a new Fernet encryption key."""
        return Fernet.generate_key().decode()
    
    @staticmethod
    def hash_password(password: str, salt: str | None = None) -> tuple[str, str]:
        """
        Hash a password with a salt using SHA-256.
        
        Args:
            password: Plaintext password.
            salt: Optional salt string. Generated if not provided.
        
        Returns:
            Tuple of (hashed_password, salt).
        """
        if salt is None:
            salt = os.urandom(32).hex()
        
        hashed = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt.encode(),
            iterations=100_000,
        )
        return hashed.hex(), salt
