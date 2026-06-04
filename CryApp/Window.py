import tkinter as tk
from tkinter import messagebox, scrolledtext
from tkinter import filedialog
import os
from Core import CryptoCore


class MainWindow:

    def __init__(self, root):
        self.root = root
        self.root.title("Шифрование файлов")
        self.root.geometry("1000x750")
        
        # Переменные для хранения путей к файлам и ключа
        self.key_content = None  # Содержимое ключа (байты)
        self.file_path = None
        self.current_crypto = None  # Экземпляр CryptoCore
        
        # Панель для кнопок (слева)
        self.button_frame = tk.Frame(root)
        self.button_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        # Создание кнопок
        self.btn_load_key = tk.Button(self.button_frame, text="Загрузить ключ", command=self.load_key)
        self.btn_load_key.pack(pady=10, fill=tk.X)

        self.btn_load_file = tk.Button(self.button_frame, text="Загрузить файл", command=self.load_file)
        self.btn_load_file.pack(pady=10, fill=tk.X)

        self.btn_encrypt = tk.Button(self.button_frame, text="Зашифровать", command=self.encrypt_file)
        self.btn_encrypt.pack(pady=10, fill=tk.X)

        self.btn_decrypt = tk.Button(self.button_frame, text="Расшифровать", command=self.decrypt_file)
        self.btn_decrypt.pack(pady=10, fill=tk.X)
        
        # Кнопка для сохранения расшифрованного содержимого
        self.btn_save_decrypted = tk.Button(self.button_frame, text="Сохранить расшифрованное", command=self.save_decrypted_content)
        self.btn_save_decrypted.pack(pady=10, fill=tk.X)
        
        # Панель для текстового поля (справа)
        self.text_frame = tk.Frame(root)
        self.text_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Метка над текстовым полем
        self.lbl_text = tk.Label(self.text_frame, text="Содержимое расшифрованного файла:")
        self.lbl_text.pack(anchor=tk.W)

        # Текстовое поле с полосой прокрутки
        self.text_area = scrolledtext.ScrolledText(self.text_frame, wrap=tk.WORD)
        self.text_area.pack(fill=tk.BOTH, expand=True, pady=5)

    def load_key(self):
        """Загрузка ключа из файла"""
        file_selected = filedialog.askopenfilename(
            title="Выберите файл ключа",
            filetypes=[("Файлы ключей", "*.key"), ("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
        )
        if file_selected:
            try:
                with open(file_selected, 'rb') as f:
                    self.key_content = f.read()
                
                # Проверяем, что ключ не пустой
                if not self.key_content:
                    raise ValueError("Файл ключа пуст")
                
                messagebox.showinfo("Успех", f"Ключ успешно загружен:\n{file_selected}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить ключ:\n{str(e)}")
                self.key_content = None

    def load_file(self):
        """Загрузка файла для шифрования/расшифровки"""
        file_selected = filedialog.askopenfilename(
            title="Выберите файл для работы",
            filetypes=[("Текстовые файлы", "*.txt"), ("Зашифрованные файлы", "*.enc"), ("Все файлы", "*.*")]
        )
        if file_selected:
            self.file_path = file_selected
            messagebox.showinfo("Успех", f"Файл успешно загружен:\n{self.file_path}")

    def encrypt_file(self):
        """Шифрование файла"""
        if not self.file_path:
            messagebox.showwarning("Ошибка", "Сначала выберите файл!")
            return
        
        if not self.key_content:
            messagebox.showwarning("Ошибка", "Сначала загрузите ключ!")
            return
        
        try:
            # Создаем экземпляр CryptoCore
            crypto = CryptoCore(self.key_content, self.file_path)
            
            # Шифруем файл
            encrypted_data = crypto.code()
            
            # Сохраняем зашифрованный файл
            encrypted_file_path = self.file_path + '.enc'
            with open(encrypted_file_path, 'wb') as f:
                f.write(encrypted_data)
            
            messagebox.showinfo("Успех", 
                f"Файл успешно зашифрован!\n"
                f"Исходный файл: {self.file_path}\n"
                f"Зашифрованный файл: {encrypted_file_path}")
            
            # Очищаем текстовое поле
            self.text_area.delete("1.0", tk.END)
            self.text_area.insert(tk.END, f"[Файл зашифрован и сохранен как]\n{encrypted_file_path}")
            
        except FileNotFoundError as e:
            messagebox.showerror("Ошибка", f"Файл не найден:\n{str(e)}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при шифровании:\n{str(e)}")

    def decrypt_file(self):
        """Расшифровка файла"""
        if not self.file_path:
            messagebox.showwarning("Ошибка", "Сначала выберите файл!")
            return
        
        if not self.key_content:
            messagebox.showwarning("Ошибка", "Сначала загрузите ключ!")
            return
        
        try:
            # Читаем зашифрованный файл
            with open(self.file_path, 'rb') as f:
                encrypted_data = f.read()
            
            # Создаем экземпляр CryptoCore
            crypto = CryptoCore(self.key_content)
            
            # Расшифровываем данные
            decrypted_data = crypto.decode(encrypted_data)
            
            # Пытаемся декодировать как текст
            try:
                decrypted_text = decrypted_data.decode('utf-8')
            except UnicodeDecodeError:
                # Если это не текст, показываем HEX
                decrypted_text = f"[Бинарные данные, длина: {len(decrypted_data)} байт]\n\nHEX представление первых 100 байт:\n{decrypted_data[:100].hex()}"
                if len(decrypted_data) > 100:
                    decrypted_text += "..."
            
            # Отображаем расшифрованное содержимое
            self.text_area.delete("1.0", tk.END)
            self.text_area.insert(tk.END, decrypted_text)
            
            # Сохраняем расшифрованные данные для возможного сохранения
            self.decrypted_data = decrypted_data
            
            messagebox.showinfo("Успех", "Файл успешно расшифрован!")
            
        except FileNotFoundError as e:
            messagebox.showerror("Ошибка", f"Файл не найден:\n{str(e)}")
        except ValueError as e:
            messagebox.showerror("Ошибка", f"Ошибка расшифровки:\n{str(e)}\n\nВозможно, неверный ключ или файл поврежден.")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Критическая ошибка:\n{str(e)}")

    def save_decrypted_content(self):
        """Сохранение расшифрованного содержимого в файл"""
        if not hasattr(self, 'decrypted_data') or not self.decrypted_data:
            messagebox.showwarning("Ошибка", "Нет расшифрованных данных для сохранения!\nСначала выполните расшифровку файла.")
            return
        
        # Предлагаем сохранить файл
        save_path = filedialog.asksaveasfilename(
            title="Сохранить расшифрованный файл как",
            defaultextension=".txt",
            filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")]
        )
        
        if save_path:
            try:
                with open(save_path, 'wb') as f:
                    f.write(self.decrypted_data)
                messagebox.showinfo("Успех", f"Расшифрованные данные сохранены в:\n{save_path}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить файл:\n{str(e)}")


