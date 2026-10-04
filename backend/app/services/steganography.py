"""
STEG-SHIELD Steganography Module
Module mã hóa và giấu tin vào ảnh bằng thuật toán LSB
"""
import base64
import hashlib
import json
import io
from typing import Optional, Dict, Any
from PIL import Image
import stepic
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC as PBKDF2
import os

from app.core.config import settings
from app.models.schema import EvidenceData, StegoEncodeResponse, StegoDecodeResponse


class SteganographyService:
    """
    Service mã hóa và giấu tin vào ảnh
    Sử dụng LSB Steganography + AES-256 Encryption
    """

    def __init__(self):
        self.encryption_key = self._get_encryption_key()
        self.cipher = Fernet(self.encryption_key)

    def _get_encryption_key(self) -> bytes:
        """
        Lấy hoặc tạo encryption key từ settings
        Key phải là 32 bytes cho Fernet
        """
        key = settings.ENCRYPTION_KEY.encode()
        # Derive a proper key using PBKDF2
        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'steg-shield-salt',
            iterations=100000,
        )
        derived_key = kdf.derive(key)
        return base64.urlsafe_b64encode(derived_key)

    def encode_evidence(self, evidence_data: EvidenceData, cover_image_base64: str) -> StegoEncodeResponse:
        """
        Nhúng bằng chứng vào ảnh phong cảnh

        Process:
        1. Decode cover image từ base64
        2. Serialize evidence thành JSON
        3. Encrypt JSON với AES-256
        4. Embed encrypted data vào ảnh bằng LSB
        5. Return ảnh đã nhúng tin

        Args:
            evidence_data: Dữ liệu bằng chứng
            cover_image_base64: Ảnh bìa (base64)

        Returns:
            StegoEncodeResponse với ảnh đã nhúng tin
        """
        try:
            # 1. Decode cover image
            cover_image_bytes = base64.b64decode(cover_image_base64)
            cover_image = Image.open(io.BytesIO(cover_image_bytes))

            # Convert to RGB if necessary (stepic requires RGB)
            if cover_image.mode != 'RGB':
                cover_image = cover_image.convert('RGB')

            # 2. Serialize evidence to JSON
            evidence_json = json.dumps(evidence_data.model_dump(), ensure_ascii=False)
            evidence_bytes = evidence_json.encode('utf-8')

            # 3. Encrypt data
            encrypted_data = self.cipher.encrypt(evidence_bytes)

            # 4. Embed into image using LSB
            stego_image = stepic.encode(cover_image, encrypted_data)

            # 5. Convert back to base64
            buffer = io.BytesIO()
            stego_image.save(buffer, format='PNG')
            stego_bytes = buffer.getvalue()
            stego_base64 = base64.b64encode(stego_bytes).decode('utf-8')

            # Calculate hash for verification
            image_hash = hashlib.sha256(stego_bytes).hexdigest()

            return StegoEncodeResponse(
                success=True,
                encoded_image=stego_base64,
                image_hash=image_hash
            )

        except Exception as e:
            print(f"Encoding error: {str(e)}")
            return StegoEncodeResponse(
                success=False,
                encoded_image="",
                image_hash=""
            )

    def decode_evidence(self, stego_image_base64: str) -> StegoDecodeResponse:
        """
        Trích xuất bằng chứng từ ảnh

        Process:
        1. Decode stego image từ base64
        2. Extract data bằng LSB
        3. Decrypt data
        4. Parse JSON thành EvidenceData

        Args:
            stego_image_base64: Ảnh đã nhúng tin (base64)

        Returns:
            StegoDecodeResponse với by chứng đã giải mã
        """
        try:
            # 1. Decode stego image
            stego_bytes = base64.b64decode(stego_image_base64)
            stego_image = Image.open(io.BytesIO(stego_bytes))

            # 2. Extract encrypted data using LSB
            encrypted_data = stepic.decode(stego_image)

            if not encrypted_data:
                return StegoDecodeResponse(
                    success=False,
                    evidence=None,
                    error="Không tìm thấy dữ liệu trong ảnh"
                )

            # 3. Decrypt data
            decrypted_bytes = self.cipher.decrypt(encrypted_data)
            evidence_json = decrypted_bytes.decode('utf-8')

            # 4. Parse JSON
            evidence_dict = json.loads(evidence_json)
            evidence = EvidenceData(**evidence_dict)

            return StegoDecodeResponse(
                success=True,
                evidence=evidence,
                error=None
            )

        except Exception as e:
            return StegoDecodeResponse(
                success=False,
                evidence=None,
                error=f"Lỗi giải mã: {str(e)}"
            )

    def verify_image_integrity(self, image_base64: str, expected_hash: str) -> bool:
        """
        Xác minh tính toàn vẹn của ảnh

        Args:
            image_base64: Ảnh cần kiểm tra (base64)
            expected_hash: Hash mong đợi

        Returns:
            True nếu hash khớp
        """
        try:
            image_bytes = base64.b64decode(image_base64)
            actual_hash = hashlib.sha256(image_bytes).hexdigest()
            return actual_hash == expected_hash
        except:
            return False

    def generate_placeholder_cover(self) -> str:
        """
        Tạo ảnh placeholder (phong cảnh) cho việc demo
        Trong production, nên dùng ảnh thật

        Returns:
            Base64 của ảnh placeholder
        """
        # Create a simple gradient image as placeholder
        width, height = 800, 600
        image = Image.new('RGB', (width, height))

        # Create a simple blue-green gradient (like scenery)
        for y in range(height):
            for x in range(width):
                r = int(135 * (1 - y / height))  # Sky gradient
                g = int(206 * (1 - y / height)) + 50
                b = int(235 * (1 - y / height)) + 20
                image.putpixel((x, y), (r, g, b))

        buffer = io.BytesIO()
        image.save(buffer, format='PNG')
        image_bytes = buffer.getvalue()
        return base64.b64encode(image_bytes).decode('utf-8')


# Singleton instance
steganography_service = SteganographyService()
