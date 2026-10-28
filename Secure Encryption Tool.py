import os
import base64
import requests
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import tempfile
import shutil

# Updated English strings
STRINGS = {
    "title": "Secure Encryption Tool",
    "select_file": "Browse File",
    "select_folder": "Browse Folder",
    "target_path": "Target Path:",
    "encryption_password": "Encryption Password:",
    "private_key_file": "Private Key File:",
    "import_pem": "Import PEM",
    "public_key_file": "Public Key File:",
    "import_pub": "Import Public Key",
    "telegram_id": "Telegram ID:",
    "bot_token": "Bot Token:",
    "generate_send_keys": "Generate & Send Keys",
    "encrypt": "Encrypt",
    "decrypt": "Decrypt",
    "status": "Status",
    "confirm_encrypt_folder": "Encrypt all files in folder: {path}?",
    "confirm_decrypt_folder": "Decrypt all encrypted files in folder: {path}?",
    "error_select_target": "Please select a target first",
    "error_password_required": "Password is required",
    "error_import_key_first": "Please generate or import keys first",
    "encrypted_prefix": "(encrypted)",
    "success_import_key": "Private key imported successfully from: {path}",
    "success_import_pubkey": "Public key imported successfully from: {path}",
    "success_send_keys": "Keys generated and sent via Telegram",
    "warning_send_fail": "Keys generated but Telegram send failed",
    "label_footer": "© 2026 Secure Encryption Tool",
    "log_encrypt_file": "Encrypted and securely wiped: {file}",
    "log_skip_nonfile": "Skipped non-file item: {path}",
    "log_skip_already_encrypted": "Skipped already encrypted file: {file}",
    "log_encrypt_folder_summary": "Encrypted {count} files in folder: {path}",
    "log_decrypt_file": "Decrypted: {file}",
    "log_skip_non_encrypted": "Skipped non-encrypted file: {file}",
    "log_decrypt_folder_summary": "Decrypted {count} files in folder: {path}",
    "log_error": "Error: {msg}",
    "key_generated": "Keys generated successfully",
    "sending_files": "Sending key files via Telegram...",
    "files_sent": "Key files sent successfully",
}

class EncryptionApp:
    def __init__(self, root):
        self.root = root
        self.setup_ui()
        self.initialize_variables()

    def setup_ui(self):
        self.root.title(STRINGS["title"])
        self.root.geometry("850x700")  # increased height for new field
        self.root.resizable(False, False)

        # Configure style
        self.style = ttk.Style()
        self.style.configure('TFrame', background='#f5f5f5')
        self.style.configure('TLabel', background='#f5f5f5', font=('Segoe UI', 9))
        self.style.configure('TButton', font=('Segoe UI', 9))
        self.style.configure('Header.TLabel', font=('Segoe UI', 14, 'bold'), foreground='#2c3e50')
        self.style.configure('Red.TButton', foreground='#e74c3c')
        self.style.configure('Green.TButton', foreground='#27ae60')
        self.style.configure('Blue.TButton', foreground='#3498db')
        self.style.configure('TEntry', padding=5)
        self.style.configure('TLabelframe', font=('Segoe UI', 10, 'bold'))
        self.style.configure('Status.TFrame', background='#34495e')
        
        # Main container
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header
        header_frame = ttk.Frame(main_frame)
        header_frame.grid(row=0, column=0, columnspan=4, pady=(0, 20))
        ttk.Label(header_frame, text=STRINGS["title"], style='Header.TLabel').pack()

        # Target selection
        ttk.Label(main_frame, text=STRINGS["target_path"]).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.path_entry = ttk.Entry(main_frame, width=50)
        self.path_entry.grid(row=1, column=1, padx=5, pady=5, sticky=tk.EW)
        ttk.Button(main_frame, text=STRINGS["select_file"], command=lambda: self.browse_path('file'), 
                  style='Blue.TButton').grid(row=1, column=2, pady=5, padx=(0, 5))
        ttk.Button(main_frame, text=STRINGS["select_folder"], command=lambda: self.browse_path('folder'), 
                  style='Blue.TButton').grid(row=1, column=3, pady=5)

        self.path_type_label = ttk.Label(main_frame, text="", foreground="gray")
        self.path_type_label.grid(row=2, column=1, sticky=tk.W, pady=(0, 10))

        # Password
        ttk.Label(main_frame, text=STRINGS["encryption_password"]).grid(row=3, column=0, sticky=tk.W, pady=5)
        self.password_entry = ttk.Entry(main_frame, show="*", width=50)
        self.password_entry.grid(row=3, column=1, padx=5, pady=5, sticky=tk.EW)

        # Key management section
        keys_frame = ttk.LabelFrame(main_frame, text="Key Management", padding=10)
        keys_frame.grid(row=4, column=0, columnspan=4, sticky="ew", pady=10)
        keys_frame.columnconfigure(1, weight=1)

        # Private key
        ttk.Label(keys_frame, text=STRINGS["private_key_file"]).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.priv_key_entry = ttk.Entry(keys_frame, width=40)
        self.priv_key_entry.grid(row=0, column=1, padx=5, pady=5, sticky=tk.EW)
        ttk.Button(keys_frame, text=STRINGS["import_pem"], command=self.import_private_pem, 
                  style='Green.TButton').grid(row=0, column=2, pady=5, padx=5)

        # Public key
        ttk.Label(keys_frame, text=STRINGS["public_key_file"]).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.pub_key_entry = ttk.Entry(keys_frame, width=40)
        self.pub_key_entry.grid(row=1, column=1, padx=5, pady=5, sticky=tk.EW)
        ttk.Button(keys_frame, text=STRINGS["import_pub"], command=self.import_public_pem, 
                  style='Green.TButton').grid(row=1, column=2, pady=5, padx=5)

        # Telegram ID
        ttk.Label(keys_frame, text=STRINGS["telegram_id"]).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.telegram_entry = ttk.Entry(keys_frame, width=40)
        self.telegram_entry.grid(row=2, column=1, padx=5, pady=5, sticky=tk.EW)
        
        # Bot Token
        ttk.Label(keys_frame, text=STRINGS["bot_token"]).grid(row=3, column=0, sticky=tk.W, pady=5)
        self.bot_token_entry = ttk.Entry(keys_frame, width=40, show="*")
        self.bot_token_entry.grid(row=3, column=1, padx=5, pady=5, sticky=tk.EW)

        ttk.Button(keys_frame, text=STRINGS["generate_send_keys"], command=self.generate_keys, 
                  style='Red.TButton').grid(row=2, column=2, rowspan=2, pady=5, padx=5)

        # Action buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=4, pady=20)

        self.encrypt_button = ttk.Button(button_frame, text=STRINGS["encrypt"], command=self.encrypt, 
                                        width=15, style='Green.TButton')
        self.encrypt_button.pack(side=tk.LEFT, padx=10)

        self.decrypt_button = ttk.Button(button_frame, text=STRINGS["decrypt"], command=self.decrypt, 
                                        width=15, style='Blue.TButton')
        self.decrypt_button.pack(side=tk.LEFT, padx=10)

        # Status area
        status_frame = ttk.LabelFrame(main_frame, text=STRINGS["status"], padding=10)
        status_frame.grid(row=6, column=0, columnspan=4, sticky="ew", pady=10)

        self.status_text = tk.Text(status_frame, height=10, width=80, state=tk.DISABLED, 
                                 bg='#2c3e50', fg='#ecf0f1', insertbackground='white')
        self.status_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(status_frame, orient="vertical", command=self.status_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.status_text.config(yscrollcommand=scrollbar.set)

        # Progress bar
        self.progress = ttk.Progressbar(main_frame, orient="horizontal", length=400, mode="determinate")
        self.progress.grid(row=7, column=0, columnspan=4, pady=10)

        # Footer
        footer_frame = ttk.Frame(main_frame, style='Status.TFrame')
        footer_frame.grid(row=8, column=0, columnspan=4, sticky="ew", pady=(10, 0))
        ttk.Label(footer_frame, text=STRINGS["label_footer"], foreground='white', 
                 font=('Segoe UI', 8)).pack(pady=5)
        
        main_frame.columnconfigure(1, weight=1)

    def initialize_variables(self):
        self.target_path = tk.StringVar()
        self.password = tk.StringVar()
        self.telegram_id = tk.StringVar()
        self.bot_token = tk.StringVar()
        self.priv_key = None
        self.pub_key = None
        self.is_file = False
        self.priv_key_file = tk.StringVar()
        self.pub_key_file = tk.StringVar()

        self.path_entry.config(textvariable=self.target_path)
        self.password_entry.config(textvariable=self.password)
        self.telegram_entry.config(textvariable=self.telegram_id)
        self.bot_token_entry.config(textvariable=self.bot_token)
        self.priv_key_entry.config(textvariable=self.priv_key_file)
        self.pub_key_entry.config(textvariable=self.pub_key_file)

    def browse_path(self, selection_type):
        try:
            path = ""
            if selection_type == 'file':
                path = filedialog.askopenfilename()
                if path:
                    self.is_file = True
                    self.path_type_label.config(text="File selected", foreground="green")
            else:
                path = filedialog.askdirectory()
                if path:
                    self.is_file = False
                    self.path_type_label.config(text="Folder selected", foreground="blue")
            if not path:
                self.path_type_label.config(text="", foreground="gray")
                return
            self.target_path.set(path)
            self.log_status(f"Selected path: {path}")
        except Exception as e:
            self.log_status(STRINGS["log_error"].format(msg=str(e)))
            messagebox.showerror("Error", STRINGS["log_error"].format(msg=str(e)))

    def import_private_pem(self):
        try:
            file_path = filedialog.askopenfilename(
                title=STRINGS["private_key_file"],
                filetypes=[("PEM Files", "*.pem"), ("All Files", "*")]
            )
            if not file_path:
                return
            self.priv_key_file.set(file_path)
            if not self.password.get():
                messagebox.showerror("Error", STRINGS["error_password_required"])
                return
            # Use direct password bytes
            with open(file_path, "rb") as key_file:
                self.priv_key = serialization.load_pem_private_key(
                    key_file.read(),
                    password=self.password.get().encode(),
                    backend=default_backend()
                )
            self.pub_key = self.priv_key.public_key()
            self.log_status(STRINGS["success_import_key"].format(path=file_path))
            messagebox.showinfo("Success", STRINGS["success_import_key"].format(path=file_path))
        except Exception as e:
            self.log_status(STRINGS["log_error"].format(msg=str(e)))
            messagebox.showerror("Error", STRINGS["log_error"].format(msg=str(e)))

    def import_public_pem(self):
        try:
            file_path = filedialog.askopenfilename(
                title=STRINGS["public_key_file"],
                filetypes=[("PEM Files", "*.pem"), ("All Files", "*")]
            )
            if not file_path:
                return
            self.pub_key_file.set(file_path)
            with open(file_path, "rb") as key_file:
                self.pub_key = serialization.load_pem_public_key(
                    key_file.read(),
                    backend=default_backend()
                )
            self.log_status(STRINGS["success_import_pubkey"].format(path=file_path))
            messagebox.showinfo("Success", STRINGS["success_import_pubkey"].format(path=file_path))
        except Exception as e:
            self.log_status(STRINGS["log_error"].format(msg=str(e)))
            messagebox.showerror("Error", STRINGS["log_error"].format(msg=str(e)))

    def generate_keys(self):
        if not self.password.get():
            messagebox.showerror("Error", STRINGS["error_password_required"])
            return
        try:
            # توليد زوج المفاتيح
            self.priv_key = rsa.generate_private_key(public_exponent=65537, key_size=2048, backend=default_backend())
            self.pub_key = self.priv_key.public_key()
            pwd_bytes = self.password.get().encode()

            # تحديد المسار لحفظ الملفات
            key_path = os.path.dirname(self.target_path.get()) if self.target_path.get() else ""
            if not key_path:
                key_path = os.getcwd()
            priv_key_path = os.path.join(key_path, "private.pem")
            pub_key_path = os.path.join(key_path, "public.pem")

            # حفظ المفتاح الخاص
            priv_pem = self.priv_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.BestAvailableEncryption(pwd_bytes)
            )
            with open(priv_key_path, "wb") as f:
                f.write(priv_pem)

            # حفظ المفتاح العام
            pub_pem = self.pub_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
            with open(pub_key_path, "wb") as f:
                f.write(pub_pem)

            self.priv_key_file.set(priv_key_path)
            self.pub_key_file.set(pub_key_path)

            # Check bot token if Telegram ID provided
            bot_token = self.bot_token.get().strip()
            tg_id = self.telegram_id.get().strip()
            if tg_id and not bot_token:
                messagebox.showerror("Error", "Bot token is required to send via Telegram")
                return

            # إرسال عبر تيليجرام إذا وُجد المعرف
            if tg_id:
                self.log_status(STRINGS["sending_files"])
                self.root.update()
                with tempfile.TemporaryDirectory() as tmpdir:
                    tmp_priv = os.path.join(tmpdir, "private.pem")
                    tmp_pub = os.path.join(tmpdir, "public.pem")
                    shutil.copy(priv_key_path, tmp_priv)
                    shutil.copy(pub_key_path, tmp_pub)

                    # إرسال المفتاح الخاص
                    with open(tmp_priv, 'rb') as priv_file:
                        files = {'document': priv_file}
                        data = {'chat_id': tg_id, 'caption': 'Encrypted Private Key'}
                        response_priv = requests.post(
                            f"https://api.telegram.org/bot{bot_token}/sendDocument",
                            files=files,
                            data=data
                        )

                    # إرسال المفتاح العام
                    with open(tmp_pub, 'rb') as pub_file:
                        files = {'document': pub_file}
                        data = {'chat_id': tg_id, 'caption': 'Public Key'}
                        response_pub = requests.post(
                            f"https://api.telegram.org/bot{bot_token}/sendDocument",
                            files=files,
                            data=data
                        )

                    # إرسال كلمة المرور
                    text_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
                    text_params = {
                        'chat_id': tg_id,
                        'text': f"🔑 Password for the private key: {self.password.get()}\n\n"
                                "Note: This password is required to use the private key. "
                                "Keep it secure and do not share it with anyone."
                    }
                    response_text = requests.post(text_url, params=text_params)

                    # التحقق من الاستجابات
                    if (response_priv.status_code == 200 and
                        response_pub.status_code == 200 and
                        response_text.status_code == 200):
                        self.log_status(STRINGS["success_send_keys"])
                        self.log_status(STRINGS["files_sent"])
                        messagebox.showinfo("Success", STRINGS["success_send_keys"])
                    else:
                        self.log_status(STRINGS["warning_send_fail"])
                        error_details = (
                            f"Private Key: {response_priv.status_code}, "
                            f"Public Key: {response_pub.status_code}, "
                            f"Message: {response_text.status_code}"
                        )
                        self.log_status(f"Telegram API responses: {error_details}")
                        messagebox.showwarning("Warning", STRINGS["warning_send_fail"])

                # بعد الإرسال (سواء نجح أو فشل)، نحذف الملفات المحلية بشكل آمن
                try:
                    if os.path.exists(priv_key_path):
                        self.secure_wipe(priv_key_path)
                        self.log_status(f"Securely wiped private key file: {priv_key_path}")
                    if os.path.exists(pub_key_path):
                        self.secure_wipe(pub_key_path)
                        self.log_status(f"Securely wiped public key file: {pub_key_path}")
                except Exception as wipe_err:
                    self.log_status(STRINGS["log_error"].format(msg=f"Secure wipe failed: {wipe_err}"))

            else:
                # إذا لم يُدخل المستخدم معرف تيليجرام، نكتفي بالتوليد
                self.log_status(STRINGS["key_generated"])
                messagebox.showinfo("Success", STRINGS["key_generated"])
                # يمكن حذف الملفات هنا إذا رغب المستخدم، لكن عادة يحتفظ بها

        except Exception as e:
            self.log_status(STRINGS["log_error"].format(msg=str(e)))
            messagebox.showerror("Error", STRINGS["log_error"].format(msg=str(e)))

    def encrypt(self):
        if not self.validate_operation('encrypt'):
            return
        try:
            path = self.target_path.get()
            if not path:
                messagebox.showerror("Error", STRINGS["error_select_target"])
                return
            if self.is_file:
                self.encrypt_file(path)
            else:
                if not messagebox.askyesno("Confirm", STRINGS["confirm_encrypt_folder"].format(path=path)):
                    return
                total_files = sum([len(files) for _, _, files in os.walk(path)])
                self.progress["maximum"] = total_files
                processed = 0
                for root, _, files in os.walk(path):
                    for file in files:
                        fp = os.path.join(root, file)
                        if self.encrypt_file(fp):
                            processed += 1
                            self.progress["value"] = processed
                            self.root.update_idletasks()
                self.log_status(STRINGS["log_encrypt_folder_summary"].format(count=processed, path=path))
                messagebox.showinfo("Success", STRINGS["log_encrypt_folder_summary"].format(count=processed, path=path))
        except Exception as e:
            self.log_status(STRINGS["log_error"].format(msg=str(e)))
            messagebox.showerror("Error", STRINGS["log_error"].format(msg=str(e)))
        finally:
            self.progress["value"] = 0

    def decrypt(self):
        if not self.validate_operation('decrypt'):
            return
        try:
            path = self.target_path.get()
            if not path:
                messagebox.showerror("Error", STRINGS["error_select_target"])
                return
            if self.is_file:
                self.decrypt_file(path)
            else:
                if not messagebox.askyesno("Confirm", STRINGS["confirm_decrypt_folder"].format(path=path)):
                    return
                total_files = sum([len(files) for _, _, files in os.walk(path)])
                self.progress["maximum"] = total_files
                processed = 0
                for root, _, files in os.walk(path):
                    for file in files:
                        if file.startswith(STRINGS["encrypted_prefix"]):
                            fp = os.path.join(root, file)
                            if self.decrypt_file(fp):
                                processed += 1
                                self.progress["value"] = processed
                                self.root.update_idletasks()
                self.log_status(STRINGS["log_decrypt_folder_summary"].format(count=processed, path=path))
                messagebox.showinfo("Success", STRINGS["log_decrypt_folder_summary"].format(count=processed, path=path))
        except Exception as e:
            self.log_status(STRINGS["log_error"].format(msg=str(e)))
            messagebox.showerror("Error", STRINGS["log_error"].format(msg=str(e)))
        finally:
            self.progress["value"] = 0

    def validate_operation(self, op_type):
        if not self.target_path.get():
            messagebox.showerror("Error", STRINGS["error_select_target"])
            return False
            
        if op_type == 'encrypt':
            if not self.pub_key:
                messagebox.showerror("Error", "Public key required for encryption")
                return False
                
        elif op_type == 'decrypt':
            if not self.priv_key:
                messagebox.showerror("Error", "Private key required for decryption")
                return False
            if not self.password.get():
                messagebox.showerror("Error", STRINGS["error_password_required"])
                return False
                
        return True

    def secure_wipe(self, path):
        try:
            with open(path, "ba+") as f:
                length = f.tell()
                for _ in range(3):
                    f.seek(0)
                    f.write(os.urandom(length))
                    f.flush()
                    os.fsync(f.fileno())
            os.remove(path)
            # محاولة إعادة التسمية ثم الحذف لضمان المسح
            dir_path, file_name = os.path.split(path)
            temp_path = os.path.join(dir_path, os.urandom(8).hex())
            if os.path.exists(path):
                os.rename(path, temp_path)
                os.remove(temp_path)
            return True
        except Exception as e:
            raise Exception(STRINGS["log_error"].format(msg=str(e)))

    def encrypt_file(self, file_path):
        try:
            if not os.path.isfile(file_path):
                self.log_status(STRINGS["log_skip_nonfile"].format(path=file_path))
                return False
            chunksize = 64 * 1024
            dir_path = os.path.dirname(file_path)
            file_name = os.path.basename(file_path)
            prefix = STRINGS["encrypted_prefix"]
            if file_name.startswith(prefix):
                self.log_status(STRINGS["log_skip_already_encrypted"].format(file=file_name))
                return False
            out_file = os.path.join(dir_path, prefix + file_name)
            key = os.urandom(32)
            iv = os.urandom(16)
            encrypted_key = self.pub_key.encrypt(
                key,
                padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA1()),
                             algorithm=hashes.SHA1(),
                             label=None)
            )
            cipher_key = base64.b64encode(encrypted_key)
            key_len_bytes = str(len(cipher_key)).zfill(10).encode()
            with open(file_path, "rb") as infile, open(out_file, "wb") as outfile:
                outfile.write(str(os.path.getsize(file_path)).zfill(16).encode())
                outfile.write(key_len_bytes)
                outfile.write(cipher_key)
                outfile.write(iv)
                cipher = Cipher(algorithms.AES(key), modes.CTR(iv), backend=default_backend())
                encryptor = cipher.encryptor()
                while True:
                    chunk = infile.read(chunksize)
                    if not chunk:
                        break
                    # في وضع CTR لا حاجة padding، لكن نقوم بقص/ملء ليتوافق مع filesize عند الفك إن لزم
                    if len(chunk) % 16 != 0:
                        chunk += b' ' * (16 - (len(chunk) % 16))
                    outfile.write(encryptor.update(chunk))
                outfile.write(encryptor.finalize())
            try:
                self.secure_wipe(file_path)
                self.log_status(STRINGS["log_encrypt_file"].format(file=file_name))
                return True
            except Exception as wipe_error:
                os.remove(out_file)
                raise Exception(STRINGS["log_error"].format(msg=str(wipe_error)))
        except Exception as e:
            self.log_status(STRINGS["log_error"].format(msg=str(e)))
            return False

    def decrypt_file(self, file_path):
        try:
            if not os.path.isfile(file_path):
                self.log_status(STRINGS["log_skip_nonfile"].format(path=file_path))
                return False
            file_name = os.path.basename(file_path)
            prefix = STRINGS["encrypted_prefix"]
            if not file_name.startswith(prefix):
                self.log_status(STRINGS["log_skip_non_encrypted"].format(file=file_name))
                return False

            with open(file_path, "rb") as infile:
                header = infile.read(16)
                try:
                    filesize = int(header)
                except ValueError:
                    raise Exception(f"Invalid filesize header: {header!r}")
                key_len_bytes = infile.read(10)
                try:
                    key_len = int(key_len_bytes)
                except ValueError:
                    raise Exception(f"Invalid key length header: {key_len_bytes!r}")
                self.log_status(f"Debug: filesize={filesize}, key_len={key_len}")
                cipher_key_b64 = infile.read(key_len)
                if len(cipher_key_b64) != key_len:
                    raise Exception(f"Expected {key_len} bytes for base64 key, got {len(cipher_key_b64)}")
                try:
                    cipher_key = base64.b64decode(cipher_key_b64)
                except Exception as e:
                    raise Exception(f"Base64 decode failed: {e}")
                iv = infile.read(16)
                if len(iv) != 16:
                    raise Exception(f"Expected 16 bytes IV, got {len(iv)}")
                self.log_status(f"Debug: Read IV ({len(iv)} bytes)")

                try:
                    key = self.priv_key.decrypt(
                        cipher_key,
                        padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA1()),
                                     algorithm=hashes.SHA1(),
                                     label=None)
                    )
                except Exception as e:
                    raise Exception(f"Private key decryption failed: {e}")

                dir_path = os.path.dirname(file_path)
                out_file = os.path.join(dir_path, file_name[len(prefix):])
                self.log_status(f"Debug: Decrypting to {out_file}")

                cipher = Cipher(algorithms.AES(key), modes.CTR(iv), backend=default_backend())
                decryptor = cipher.decryptor()
                total_written = 0
                with open(out_file, "wb") as outfile:
                    while True:
                        chunk = infile.read(64 * 1024)
                        if not chunk:
                            break
                        data = decryptor.update(chunk)
                        if total_written + len(data) > filesize:
                            data = data[:filesize - total_written]
                        outfile.write(data)
                        total_written += len(data)
                    try:
                        final_data = decryptor.finalize()
                    except Exception as e:
                        raise Exception(f"Decryptor finalize error: {e}")
                    if total_written < filesize:
                        remaining = filesize - total_written
                        outfile.write(final_data[:remaining])

            os.remove(file_path)
            self.log_status(STRINGS["log_decrypt_file"].format(file=file_name))
            return True

        except Exception as e:
            error_msg = str(e)
            self.log_status(STRINGS["log_error"].format(msg=error_msg))
            messagebox.showerror("Decryption Error", error_msg)
            return False

    def log_status(self, message):
        self.status_text.config(state=tk.NORMAL)
        self.status_text.insert(tk.END, message + "\n")
        self.status_text.see(tk.END)
        self.status_text.config(state=tk.DISABLED)
        self.root.update()

if __name__ == "__main__":
    root = tk.Tk()
    app = EncryptionApp(root)
    root.mainloop()
