import os
from Crypto.Cipher import AES
from Crypto.Hash import SHA256
from Crypto.Util.Padding import pad, unpad

class CryptoCore:
    def __init__(self, _key, file=None):
        self.file = file
        self._key = _key

    # --- GETTERS & SETTERS ---
    @property
    def file(self):
        return self._file

    @file.setter
    def file(self, value):
        if value is not None and not isinstance(value, str):
            raise TypeError("Путь к файлу должен быть строкой или None")
        self._file = value if value else ""

    @property
    def _key(self):
        return self.__key

    @_key.setter
    def _key(self, value):
        if not value or not isinstance(value, (str, bytes)):
            raise ValueError("Ключ не может быть пустым и должен быть строкой или байтами")
        
        # Хешируем ключ в SHA-256 для гарантированной длины 32 байта (AES-256)
        if isinstance(value, str):
            value = value.encode('utf-8')
        self.__key = SHA256.new(value).digest()

    # --- CRYPTO METHODS ---
    def code(self) -> bytes:
        """Шифрует файл и возвращает IV + ciphertext (или выкидывает ошибку)"""
        if not self.file or not os.path.exists(self.file):
            raise FileNotFoundError(f"Файл для шифрования не найден: {self.file}")
        
        try:
            with open(self.file, 'rb') as f:
                raw_data = f.read()
            
            cipher = AES.new(self.__key, AES.MODE_CBC)
            padded_data = pad(raw_data, AES.block_size)
            ciphertext = cipher.encrypt(padded_data)
            
            return cipher.iv + ciphertext
        except Exception as e:
            raise RuntimeError(f"Ошибка при шифровании: {e}")

    def decode(self, encrypted_data: bytes) -> bytes:
        """Дешифрует переданные байты и возвращает исходные данные"""
        if not isinstance(encrypted_data, bytes) or len(encrypted_data) < 17:
            raise ValueError("Некорректные зашифрованные данные")
            
        try:
            iv = encrypted_data[:16]
            ciphertext = encrypted_data[16:]
            
            cipher = AES.new(self.__key, AES.MODE_CBC, iv=iv)
            padded_data = cipher.decrypt(ciphertext)
            
            return unpad(padded_data, AES.block_size)
        except (ValueError, KeyError) as e:
            raise ValueError("Ошибка дешифрования: неверный ключ или поврежденные данные") from e
        except Exception as e:
            raise RuntimeError(f"Критическая ошибка дешифрования: {e}")

