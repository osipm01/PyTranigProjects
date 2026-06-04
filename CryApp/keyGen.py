#!/usr/bin/env python3
"""
Генератор ключей для приложения шифрования файлов
Совместим с CryptoCore из Core.py
"""

import os
import sys
import argparse
import secrets
from datetime import datetime
from Crypto.Hash import SHA256


class KeyGenerator:
    """Класс для генерации криптографических ключей"""
    
    @staticmethod
    def generate_random_key(length: int = 32) -> bytes:
        """Генерирует случайный ключ заданной длины"""
        return secrets.token_bytes(length)
    
    @staticmethod
    def generate_from_password(password: str) -> bytes:
        """Генерирует ключ из пароля (хеширует SHA-256)"""
        return SHA256.new(password.encode('utf-8')).digest()
    
    @staticmethod
    def generate_human_readable(length: int = 32) -> str:
        """Генерирует человеко-читаемый ключ (hex-строку)"""
        return secrets.token_hex(length)
    
    @staticmethod
    def save_key_to_file(key_data: bytes, filename: str):
        """Сохраняет ключ в файл"""
        with open(filename, 'wb') as f:
            f.write(key_data)
    
    @staticmethod
    def load_key_from_file(filename: str) -> bytes:
        """Загружает ключ из файла"""
        with open(filename, 'rb') as f:
            return f.read()
    
    @staticmethod
    def get_key_info(key_data: bytes) -> dict:
        """Возвращает информацию о ключе"""
        return {
            'size_bytes': len(key_data),
            'size_bits': len(key_data) * 8,
            'hex_preview': key_data[:16].hex() + ('...' if len(key_data) > 16 else ''),
            'is_random': len(key_data) >= 16
        }


def main():
    parser = argparse.ArgumentParser(
        description='Генератор ключей для приложения шифрования файлов',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  %(prog)s --random --output mykey.key          # Сгенерировать случайный ключ
  %(prog)s --password "мой супер пароль"        # Сгенерировать ключ из пароля
  %(prog)s --human-readable --length 64         # HEX-ключ длиной 64 символа
  %(prog)s --interactive                        # Интерактивный режим
  %(prog)s --info keyfile.key                   # Показать информацию о ключе
        """
    )
    
    parser.add_argument('-r', '--random', action='store_true',
                        help='Сгенерировать случайный ключ (AES-256)')
    parser.add_argument('-p', '--password', type=str, metavar='PASSWORD',
                        help='Сгенерировать ключ из пароля')
    parser.add_argument('-hr', '--human-readable', action='store_true',
                        help='Сгенерировать человеко-читаемый HEX-ключ')
    parser.add_argument('-l', '--length', type=int, default=32, metavar='BYTES',
                        help='Длина ключа в байтах (для --random и --human-readable, по умолчанию: 32)')
    parser.add_argument('-o', '--output', type=str, default='key.key', metavar='FILE',
                        help='Выходной файл для сохранения ключа (по умолчанию: key.key)')
    parser.add_argument('-i', '--interactive', action='store_true',
                        help='Интерактивный режим с меню')
    parser.add_argument('--info', type=str, metavar='KEYFILE',
                        help='Показать информацию о ключе из файла')
    parser.add_argument('--text', action='store_true',
                        help='Сохранить ключ как текст (HEX) вместо бинарного')
    parser.add_argument('-q', '--quiet', action='store_true',
                        help='Не выводить лишней информации')
    
    args = parser.parse_args()
    
    # Режим показа информации о ключе
    if args.info:
        try:
            key_data = KeyGenerator.load_key_from_file(args.info)
            info = KeyGenerator.get_key_info(key_data)
            print(f"\n📋 Информация о ключе: {args.info}")
            print(f"   Размер: {info['size_bytes']} байт ({info['size_bits']} бит)")
            print(f"   HEX (первые 16 байт): {info['hex_preview']}")
            print(f"   Тип: {'Случайный' if info['is_random'] else 'Неизвестный'}")
        except Exception as e:
            print(f"❌ Ошибка при чтении ключа: {e}")
            sys.exit(1)
        return
    
    # Интерактивный режим
    if args.interactive:
        interactive_mode()
        return
    
    # Режимы генерации
    key_data = None
    key_type = ""
    
    try:
        if args.random:
            key_data = KeyGenerator.generate_random_key(args.length)
            key_type = f"случайный ключ ({args.length} байт)"
            
        elif args.password:
            key_data = KeyGenerator.generate_from_password(args.password)
            key_type = f"ключ из пароля (SHA-256)"
            
        elif args.human_readable:
            hex_key = KeyGenerator.generate_human_readable(args.length)
            key_data = hex_key.encode('utf-8')
            key_type = f"HEX-ключ ({args.length * 2} символов)"
            
        else:
            # По умолчанию - случайный ключ
            key_data = KeyGenerator.generate_random_key(32)
            key_type = "случайный ключ (AES-256, 32 байта)"
        
        # Сохранение ключа
        if args.text:
            # Сохраняем как текст (HEX)
            hex_representation = key_data.hex() if isinstance(key_data, bytes) else key_data.decode()
            with open(args.output, 'w') as f:
                f.write(hex_representation)
            save_format = "текстовом (HEX)"
        else:
            # Сохраняем как бинарный
            if isinstance(key_data, str):
                key_data = key_data.encode('utf-8')
            KeyGenerator.save_key_to_file(key_data, args.output)
            save_format = "бинарном"
        
        if not args.quiet:
            print(f"\n✅ Ключ успешно сгенерирован!")
            print(f"   Тип: {key_type}")
            print(f"   Сохранен в: {args.output}")
            print(f"   Формат: {save_format}")
            print(f"   Размер: {len(key_data)} байт")
            
            # Показываем превью ключа (только для текстовых форматов)
            if args.text:
                preview = key_data.decode()[:64]
                if len(key_data) > 64:
                    preview += "..."
                print(f"   Превью: {preview}")
        
    except Exception as e:
        print(f"❌ Ошибка при генерации ключа: {e}")
        sys.exit(1)


def interactive_mode():
    """Интерактивный режим с меню"""
    print("\n" + "="*50)
    print("   ГЕНЕРАТОР КЛЮЧЕЙ - ИНТЕРАКТИВНЫЙ РЕЖИМ")
    print("="*50)
    
    while True:
        print("\nВыберите тип генерации:")
        print("  1. Случайный ключ (AES-256)")
        print("  2. Из пароля")
        print("  3. Человеко-читаемый HEX-ключ")
        print("  4. Показать информацию о существующем ключе")
        print("  5. Выйти")
        
        choice = input("\nВаш выбор (1-5): ").strip()
        
        if choice == '1':
            try:
                length = int(input("Длина ключа в байтах (по умолчанию 32): ") or "32")
                key_data = KeyGenerator.generate_random_key(length)
                filename = input("Имя файла для сохранения (по умолчанию random.key): ") or "random.key"
                save_format = input("Сохранить как текст? (y/n): ").strip().lower()
                
                if save_format == 'y':
                    with open(filename, 'w') as f:
                        f.write(key_data.hex())
                    print(f"✅ Ключ сохранен в {filename} (HEX-текст)")
                else:
                    KeyGenerator.save_key_to_file(key_data, filename)
                    print(f"✅ Ключ сохранен в {filename} (бинарный)")
                    
                print(f"   Размер: {len(key_data)} байт")
                print(f"   HEX (первые 32 символа): {key_data[:16].hex()}...")
                
            except ValueError:
                print("❌ Ошибка: длина должна быть числом")
            except Exception as e:
                print(f"❌ Ошибка: {e}")
                
        elif choice == '2':
            password = input("Введите пароль: ")
            if not password:
                print("❌ Пароль не может быть пустым")
                continue
                
            confirm = input("Подтвердите пароль: ")
            if password != confirm:
                print("❌ Пароли не совпадают")
                continue
                
            key_data = KeyGenerator.generate_from_password(password)
            filename = input("Имя файла для сохранения (по умолчанию password.key): ") or "password.key"
            KeyGenerator.save_key_to_file(key_data, filename)
            print(f"✅ Ключ из пароля сохранен в {filename}")
            print(f"   Размер: {len(key_data)} байт (SHA-256 хеш)")
            
        elif choice == '3':
            try:
                length = int(input("Длина HEX-ключа в байтах (по умолчанию 32): ") or "32")
                hex_key = KeyGenerator.generate_human_readable(length)
                filename = input("Имя файла для сохранения (по умолчанию hex.key): ") or "hex.key"
                
                with open(filename, 'w') as f:
                    f.write(hex_key)
                print(f"✅ HEX-ключ сохранен в {filename}")
                print(f"   Длина: {len(hex_key)} символов")
                print(f"   Ключ: {hex_key[:64]}{'...' if len(hex_key) > 64 else ''}")
                
            except ValueError:
                print("❌ Ошибка: длина должна быть числом")
                
        elif choice == '4':
            filename = input("Введите путь к файлу ключа: ")
            try:
                # Пробуем прочитать как бинарный
                try:
                    with open(filename, 'rb') as f:
                        key_data = f.read()
                except:
                    # Если не получилось, пробуем как текст
                    with open(filename, 'r') as f:
                        hex_data = f.read().strip()
                        key_data = bytes.fromhex(hex_data)
                
                info = KeyGenerator.get_key_info(key_data)
                print(f"\n📋 Информация о ключе:")
                print(f"   Файл: {filename}")
                print(f"   Размер: {info['size_bytes']} байт ({info['size_bits']} бит)")
                print(f"   HEX (первые 32 символа): {info['hex_preview']}")
            except Exception as e:
                print(f"❌ Ошибка при чтении ключа: {e}")
                
        elif choice == '5':
            print("До свидания!")
            break
        else:
            print("❌ Неверный выбор. Попробуйте снова.")


if __name__ == "__main__":
    # Если запущен без аргументов, показываем справку
    if len(sys.argv) == 1:
        print("Утилита генерации ключей для шифрования файлов\n")
        print("Используйте --help для получения справки")
        print("Или запустите с --interactive для интерактивного режима\n")
        
        # Быстрый режим - генерируем ключ по умолчанию
        response = input("Сгенерировать ключ по умолчанию (random.key)? (y/n): ")
        if response.lower() == 'y':
            key = KeyGenerator.generate_random_key(32)
            KeyGenerator.save_key_to_file(key, "random.key")
            print(f"✅ Сгенерирован ключ random.key (32 байта)")
            print(f"   HEX: {key.hex()}")
    else:
        main()