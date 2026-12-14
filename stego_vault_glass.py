import base64
import ctypes
import os
import random
import secrets
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import zlib

from PIL import Image, ImageDraw, ImageFilter, ImageTk
from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from tkinterdnd2 import DND_FILES, TkinterDnD


# =====================================================================
# ЛОКАЛИЗАЦИЯ / ЛОКАЛІЗАЦІЯ / LOCALIZATION (UK / RU / EN)
# =====================================================================

TRANSLATIONS = {
    "uk": {
        "app_title": "STEGO VAULT // Glassmorphism • zlib + AES-256 + LSB",
        "subtitle": "Drag & Drop • zlib + AES-256 + LSB",
        "tab_hide": "🔒  Сховати дані",
        "tab_extract": "🔓  Витягти дані",
        "hide_src_label": "1. Зображення-контейнер (перетягніть сюди або оберіть):",
        "hide_mode_label": "2. Що сховати:",
        "mode_text": "✍  Текст вручну",
        "mode_file": "📎  Файл / перетягнути",
        "btn_browse": "Огляд...",
        "cap_default": "Перетягніть картинку у вікно або оберіть через «Огляд...»",
        "cap_ready": "Контейнер {res} • Доступно: {kb} КБ ({bytes:,} Б)",
        "cap_ok": "Заповнено: {eff_kb} КБ ({eff_b:,} Б) із {max_kb} КБ ({pct:.1f}%) ✓",
        "cap_overflow": "Переповнення: {eff_kb} КБ > {max_kb} КБ — оберіть більше зображення ✕",
        "cap_err": "Помилка аналізу зображення: {err}",
        "hide_out_label": "3. Куди зберегти результат (.png / .bmp):",
        "hide_pwd_label": "4. Пароль шифрування (AES):",
        "hide_seed_label": "5. Свій сід (необов'язково):",
        "btn_hide": "ЗАШИФРУВАТИ ТА СХОВАТИ",
        "btn_hide_busy": "ШИФРУВАННЯ ТА ЗАПИС ПІКСЕЛІВ...",
        "seed_label_default": "Згенерований ключ пікселів (СІД):",
        "seed_label_unsaved": "⚠ ВАЖЛИВО: Скопіюйте сід або збережіть у .key перед закриттям!",
        "seed_label_saved": "Ключ збережено у файл: {name} ✓",
        "seed_label_copied": "Згенерований ключ пікселів (СІД) — скопійовано ✓",
        "btn_save_key": "💾 У файл .key",
        "btn_saved_key": "✓ Збережено",
        "btn_copy": "📋 Копіювати",
        "btn_copied": "✓ Скопійовано",
        "ext_img_label": "1. Зображення зі схованими даними (перетягніть .png/.bmp та .key):",
        "ext_seed_label": "2. Ключ розподілу пікселів (СІД або файл .key):",
        "btn_from_key": "📂 Із .key",
        "ext_pwd_label": "3. Пароль розшифрування (AES):",
        "ext_dir_label": "4. Папка для збереження файлу:",
        "btn_extract": "ВИТЯГТИ ТА РОЗШИФРУВАТИ",
        "btn_extract_busy": "РОЗШИФРУВАННЯ...",
        "ext_result_label": "Розшифрований текст (якщо всередині було текстове повідомлення):",
        "ext_binary_msg": "[Бінарний файл збережено на диск: {name}]",
        "dlg_no_key_title": "Немає ключа",
        "dlg_no_key_msg": "Спочатку зашифруйте дані, щоб згенерувати сід.",
        "dlg_save_key_title": "Зберегти файл ключа (.key)",
        "dlg_open_key_title": "Оберіть файл ключа (.key)",
        "dlg_key_filter": "Файл ключа Stego Vault",
        "dlg_txt_filter": "Текстові файли",
        "dlg_all_filter": "Усі файли",
        "dlg_img_filter": "Зображення",
        "dlg_png_filter": "PNG зображення",
        "dlg_bmp_filter": "BMP зображення",
        "dlg_stego_filter": "PNG / BMP зображення",
        "dlg_select_src": "Оберіть вихідне зображення",
        "dlg_select_secret": "Оберіть секретний файл",
        "dlg_save_out": "Зберегти стего-зображення",
        "dlg_select_stego": "Оберіть картинку-контейнер",
        "dlg_select_dir": "Оберіть папку для збереження",
        "dlg_write_err": "Помилка запису",
        "dlg_write_err_msg": "Не вдалося зберегти файл ключа:\n{err}",
        "dlg_read_err": "Помилка читання ключа",
        "dlg_read_err_msg": "Не вдалося прочитати файл:\n{err}",
        "dlg_empty_key": "Обраний файл ключа порожній.",
        "dlg_close_title": "Ключ (сід) не збережено!",
        "dlg_close_msg": (
            "Ви згенерували ключ пікселів:\n\n{seed}\n\n"
            "Ви ще не скопіювали його і не зберегли у файл .key. "
            "Без сіду розшифрувати картинку неможливо.\n\n"
            "Закрити програму без збереження ключа?"
        ),
        "dlg_empty_text_title": "Порожнє повідомлення",
        "dlg_empty_text_msg": "Введіть секретний текст у поле.",
        "dlg_no_file_title": "Файл не обрано",
        "dlg_no_file_msg": "Вкажіть існуючий секретний файл.",
        "dlg_missing_fields_title": "Не всі поля заповнено",
        "dlg_missing_hide_msg": "Вкажіть картинку, шлях збереження та пароль.",
        "dlg_missing_ext_msg": "Вкажіть картинку-контейнер, сід та пароль.",
        "dlg_done_title": "Готово!",
        "dlg_hide_done_msg": (
            "Дані успішно зашифровано та сховано в:\n{out}\n\n"
            "{comp}\nКлюч пікселів (сід): {seed}"
        ),
        "comp_yes": "Стиснення zlib: {orig:,} Б → {packed:,} Б (-{ratio}%)",
        "comp_no": "Розмір без стиснення: {orig:,} Б",
        "dlg_ext_done_title": "Успіх!",
        "dlg_ext_done_msg": "Дані успішно витягнуто та збережено в:\n\n{path}",
        "dlg_error_title": "Помилка",
        "err_filename_long": "Ім'я файлу занадто довге.",
        "err_corrupt_pkg": "Пошкоджений зашифрований пакет.",
        "err_bad_pwd": "Невірний пароль або зображення було пошкоджено!",
        "err_bad_ext": "Вихідний файл має бути у форматі без стиснення (.png або .bmp)!",
        "err_no_space": "Дані не вміщуються навіть після стиснення!\nПотрібно біт: {need:,}, доступно: {avail:,}.",
        "err_img_small": "Зображення занадто маленьке.",
        "err_bad_seed": "Невірний сід розподілу або зображення було стиснуто/пошкоджено.",
    },
    "ru": {
        "app_title": "STEGO VAULT // Glassmorphism • zlib + AES-256 + LSB",
        "subtitle": "Drag & Drop • zlib + AES-256 + LSB",
        "tab_hide": "🔒  Спрятать данные",
        "tab_extract": "🔓  Извлечь данные",
        "hide_src_label": "1. Исходное изображение-контейнер (перетащите сюда или выберите):",
        "hide_mode_label": "2. Что спрятать:",
        "mode_text": "✍  Текст вручную",
        "mode_file": "📎  Файл / перетащить",
        "btn_browse": "Обзор...",
        "cap_default": "Перетащите картинку в окно или выберите через «Обзор...»",
        "cap_ready": "Контейнер {res} • Доступно: {kb} КБ ({bytes:,} Б)",
        "cap_ok": "Заполнено: {eff_kb} КБ ({eff_b:,} Б) из {max_kb} КБ ({pct:.1f}%) ✓",
        "cap_overflow": "Переполнение: {eff_kb} КБ > {max_kb} КБ — выберите картинку побольше ✕",
        "cap_err": "Ошибка анализа картинки: {err}",
        "hide_out_label": "3. Куда сохранить итоговую картинку (.png / .bmp):",
        "hide_pwd_label": "4. Пароль шифрования (AES):",
        "hide_seed_label": "5. Свой сид (необязательно):",
        "btn_hide": "ЗАШИФРОВАТЬ И СПРЯТАТЬ",
        "btn_hide_busy": "ШИФРОВАНИЕ И ЗАПИСЬ ПИКСЕЛЕЙ...",
        "seed_label_default": "Сгенерированный ключ пикселей (СИД):",
        "seed_label_unsaved": "⚠ ВАЖНО: Скопируйте сид или сохраните в .key перед закрытием!",
        "seed_label_saved": "Ключ сохранен в файл: {name} ✓",
        "seed_label_copied": "Сгенерированный ключ пикселей (СИД) — скопирован ✓",
        "btn_save_key": "💾 В файл .key",
        "btn_saved_key": "✓ Сохранено",
        "btn_copy": "📋 Копировать",
        "btn_copied": "✓ Скопировано",
        "ext_img_label": "1. Изображение со скрытыми данными (перетащите .png/.bmp и .key):",
        "ext_seed_label": "2. Ключ распределения пикселей (СИД или файл .key):",
        "btn_from_key": "📂 Из .key",
        "ext_pwd_label": "3. Пароль расшифровки (AES):",
        "ext_dir_label": "4. Папка для сохранения файла:",
        "btn_extract": "ИЗВЛЕЧЬ И РАСШИФРОВАТЬ",
        "btn_extract_busy": "РАСШИФРОВКА...",
        "ext_result_label": "Расшифрованный текст (если внутри было текстовое сообщение):",
        "ext_binary_msg": "[Бинарный файл сохранен на диск: {name}]",
        "dlg_no_key_title": "Нет ключа",
        "dlg_no_key_msg": "Сначала зашифруйте данные, чтобы сгенерировать сид.",
        "dlg_save_key_title": "Сохранить файл ключа (.key)",
        "dlg_open_key_title": "Выберите файл ключа (.key)",
        "dlg_key_filter": "Файл ключа Stego Vault",
        "dlg_txt_filter": "Текстовые файлы",
        "dlg_all_filter": "Все файлы",
        "dlg_img_filter": "Изображения",
        "dlg_png_filter": "PNG изображение",
        "dlg_bmp_filter": "BMP изображение",
        "dlg_stego_filter": "PNG / BMP изображения",
        "dlg_select_src": "Выберите исходное изображение",
        "dlg_select_secret": "Выберите секретный файл",
        "dlg_save_out": "Сохранить стего-изображение",
        "dlg_select_stego": "Выберите картинку-контейнер",
        "dlg_select_dir": "Выберите папку для сохранения",
        "dlg_write_err": "Ошибка записи",
        "dlg_write_err_msg": "Не удалось сохранить файл ключа:\n{err}",
        "dlg_read_err": "Ошибка чтения ключа",
        "dlg_read_err_msg": "Не удалось прочитать файл:\n{err}",
        "dlg_empty_key": "Выбранный файл ключа пуст.",
        "dlg_close_title": "Ключ (сид) не сохранен!",
        "dlg_close_msg": (
            "Вы сгенерировали ключ пикселей:\n\n{seed}\n\n"
            "Вы еще не скопировали его и не сохранили в файл .key. "
            "Без сида расшифровать картинку невозможно.\n\n"
            "Закрыть программу без сохранения ключа?"
        ),
        "dlg_empty_text_title": "Пустое сообщение",
        "dlg_empty_text_msg": "Введите секретный текст в поле.",
        "dlg_no_file_title": "Файл не выбран",
        "dlg_no_file_msg": "Укажите существующий секретный файл.",
        "dlg_missing_fields_title": "Не все поля заполнены",
        "dlg_missing_hide_msg": "Укажите картинку, путь сохранения и пароль.",
        "dlg_missing_ext_msg": "Укажите картинку-контейнер, сид и пароль.",
        "dlg_done_title": "Готово!",
        "dlg_hide_done_msg": (
            "Данные успешно зашифрованы и спрятаны в:\n{out}\n\n"
            "{comp}\nКлюч пикселей (сид): {seed}"
        ),
        "comp_yes": "Сжатие zlib: {orig:,} Б → {packed:,} Б (-{ratio}%)",
        "comp_no": "Размер без сжатия: {orig:,} Б",
        "dlg_ext_done_title": "Успех!",
        "dlg_ext_done_msg": "Данные успешно извлечены и сохранены в:\n\n{path}",
        "dlg_error_title": "Ошибка",
        "err_filename_long": "Имя файла слишком длинное.",
        "err_corrupt_pkg": "Поврежденный зашифрованный пакет.",
        "err_bad_pwd": "Неверный пароль или изображение было повреждено!",
        "err_bad_ext": "Выходной файл должен быть в формате без сжатия (.png или .bmp)!",
        "err_no_space": "Данные не помещаются даже после сжатия!\nТребуется бит: {need:,}, доступно: {avail:,}.",
        "err_img_small": "Изображение слишком маленькое.",
        "err_bad_seed": "Неверный сид распределения или изображение было сжато/повреждено.",
    },
    "en": {
        "app_title": "STEGO VAULT // Glassmorphism • zlib + AES-256 + LSB",
        "subtitle": "Drag & Drop • zlib + AES-256 + LSB",
        "tab_hide": "🔒  Hide Data",
        "tab_extract": "🔓  Extract Data",
        "hide_src_label": "1. Source container image (drag & drop here or browse):",
        "hide_mode_label": "2. Payload to hide:",
        "mode_text": "✍  Type text",
        "mode_file": "📎  Select / drop file",
        "btn_browse": "Browse...",
        "cap_default": "Drag an image into the window or select via «Browse...»",
        "cap_ready": "Container {res} • Capacity: {kb} KB ({bytes:,} B)",
        "cap_ok": "Used: {eff_kb} KB ({eff_b:,} B) of {max_kb} KB ({pct:.1f}%) ✓",
        "cap_overflow": "Overflow: {eff_kb} KB > {max_kb} KB — choose a larger image ✕",
        "cap_err": "Image analysis error: {err}",
        "hide_out_label": "3. Output stego image path (.png / .bmp):",
        "hide_pwd_label": "4. Encryption password (AES):",
        "hide_seed_label": "5. Custom seed (optional):",
        "btn_hide": "ENCRYPT & HIDE DATA",
        "btn_hide_busy": "ENCRYPTING & WRITING PIXELS...",
        "seed_label_default": "Generated pixel distribution key (SEED):",
        "seed_label_unsaved": "⚠ IMPORTANT: Copy the seed or save to .key before closing!",
        "seed_label_saved": "Key saved to file: {name} ✓",
        "seed_label_copied": "Generated pixel key (SEED) — copied ✓",
        "btn_save_key": "💾 Save .key",
        "btn_saved_key": "✓ Saved",
        "btn_copy": "📋 Copy",
        "btn_copied": "✓ Copied",
        "ext_img_label": "1. Stego image with hidden data (drop .png/.bmp & .key here):",
        "ext_seed_label": "2. Pixel distribution key (SEED or .key file):",
        "btn_from_key": "📂 From .key",
        "ext_pwd_label": "3. Decryption password (AES):",
        "ext_dir_label": "4. Output folder for restored file:",
        "btn_extract": "EXTRACT & DECRYPT",
        "btn_extract_busy": "DECRYPTING...",
        "ext_result_label": "Decrypted text (if a text message was hidden inside):",
        "ext_binary_msg": "[Binary file saved to disk: {name}]",
        "dlg_no_key_title": "No Key",
        "dlg_no_key_msg": "Encrypt data first to generate a seed.",
        "dlg_save_key_title": "Save Key File (.key)",
        "dlg_open_key_title": "Select Key File (.key)",
        "dlg_key_filter": "Stego Vault Key File",
        "dlg_txt_filter": "Text files",
        "dlg_all_filter": "All files",
        "dlg_img_filter": "Images",
        "dlg_png_filter": "PNG image",
        "dlg_bmp_filter": "BMP image",
        "dlg_stego_filter": "PNG / BMP images",
        "dlg_select_src": "Select source image",
        "dlg_select_secret": "Select secret file",
        "dlg_save_out": "Save stego image",
        "dlg_select_stego": "Select container image",
        "dlg_select_dir": "Select output folder",
        "dlg_write_err": "Write Error",
        "dlg_write_err_msg": "Failed to save key file:\n{err}",
        "dlg_read_err": "Key Read Error",
        "dlg_read_err_msg": "Failed to read file:\n{err}",
        "dlg_empty_key": "The selected key file is empty.",
        "dlg_close_title": "Seed Key Not Saved!",
        "dlg_close_msg": (
            "You generated a pixel key:\n\n{seed}\n\n"
            "You haven't copied it or saved it to a .key file yet. "
            "Without the seed, decrypting the image is impossible.\n\n"
            "Close the app without saving the key?"
        ),
        "dlg_empty_text_title": "Empty Message",
        "dlg_empty_text_msg": "Please enter secret text in the field.",
        "dlg_no_file_title": "No File Selected",
        "dlg_no_file_msg": "Please select an existing secret file.",
        "dlg_missing_fields_title": "Missing Fields",
        "dlg_missing_hide_msg": "Please specify the image, output path, and password.",
        "dlg_missing_ext_msg": "Please specify the container image, seed, and password.",
        "dlg_done_title": "Done!",
        "dlg_hide_done_msg": (
            "Data successfully encrypted and hidden in:\n{out}\n\n"
            "{comp}\nPixel key (seed): {seed}"
        ),
        "comp_yes": "zlib compression: {orig:,} B → {packed:,} B (-{ratio}%)",
        "comp_no": "Uncompressed size: {orig:,} B",
        "dlg_ext_done_title": "Success!",
        "dlg_ext_done_msg": "Data successfully extracted and saved to:\n\n{path}",
        "dlg_error_title": "Error",
        "err_filename_long": "Filename is too long.",
        "err_corrupt_pkg": "Corrupted encrypted package.",
        "err_bad_pwd": "Wrong password or the image was corrupted!",
        "err_bad_ext": "Output file must be in a lossless format (.png or .bmp)!",
        "err_no_space": "Data does not fit even after compression!\nRequired bits: {need:,}, available: {avail:,}.",
        "err_img_small": "Image is too small.",
        "err_bad_seed": "Invalid distribution seed or image was compressed/corrupted.",
    },
}


# =====================================================================
# ЯДРО КРИПТО-СТЕГАНОГРАФИИ (zlib + AES-Fernet + LSB)
# =====================================================================

def get_image_capacity(image_path: str) -> dict:
    with Image.open(image_path) as img:
        width, height = img.size
    total_channels = width * height * 3
    raw_lsb_bytes = total_channels // 8
    available_for_fernet = max(0, raw_lsb_bytes - 20)
    max_payload_bytes = max(0, int((available_for_fernet * 3 / 4) - 65))

    return {
        "resolution": f"{width}x{height}",
        "total_pixels": width * height,
        "max_file_bytes": max_payload_bytes,
        "max_file_kb": round(max_payload_bytes / 1024, 2),
    }


def _derive_key(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=480_000,
    )
    return base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))


def _pack_compress_and_encrypt_bytes(
    raw_bytes: bytes, virtual_filename: str, password: str, tr: dict
) -> tuple[bytes, dict]:
    filename_bytes = virtual_filename.encode("utf-8")
    if len(filename_bytes) > 65535:
        raise ValueError(tr["err_filename_long"])

    compressed_bytes = zlib.compress(raw_bytes, level=9)
    if len(compressed_bytes) < len(raw_bytes):
        compression_flag = b"\x01"
        payload_bytes = compressed_bytes
        is_compressed = True
    else:
        compression_flag = b"\x00"
        payload_bytes = raw_bytes
        is_compressed = False

    name_len_prefix = len(filename_bytes).to_bytes(2, byteorder="big")
    inner_container = compression_flag + name_len_prefix + filename_bytes + payload_bytes

    salt = os.urandom(16)
    key = _derive_key(password, salt)
    encrypted_token = Fernet(key).encrypt(inner_container)

    stats = {
        "original_size": len(raw_bytes),
        "packed_size": len(payload_bytes),
        "is_compressed": is_compressed,
        "ratio_percent": round((1 - len(payload_bytes) / max(1, len(raw_bytes))) * 100, 1),
    }
    return salt + encrypted_token, stats


def _decrypt_and_unpack(encrypted_payload: bytes, password: str, tr: dict) -> tuple[str, bytes]:
    if len(encrypted_payload) < 18:
        raise ValueError(tr["err_corrupt_pkg"])

    salt = encrypted_payload[:16]
    token = encrypted_payload[16:]
    key = _derive_key(password, salt)

    try:
        inner_container = Fernet(key).decrypt(token)
    except InvalidToken:
        raise ValueError(tr["err_bad_pwd"])

    compression_flag = inner_container[0]
    name_len = int.from_bytes(inner_container[1:3], byteorder="big")
    original_filename = inner_container[3 : 3 + name_len].decode("utf-8", errors="replace")
    stored_bytes = inner_container[3 + name_len :]

    file_bytes = zlib.decompress(stored_bytes) if compression_flag == 1 else stored_bytes
    return original_filename, file_bytes


def _bytes_to_bits(data: bytes) -> str:
    length_prefix = len(data).to_bytes(4, byteorder="big")
    full_payload = length_prefix + data
    return "".join(f"{byte:08b}" for byte in full_payload)


def _bits_to_bytes(bits: str) -> bytes:
    return bytes(int(bits[i : i + 8], 2) for i in range(0, len(bits), 8) if len(bits[i : i + 8]) == 8)


def hide_payload_in_image(
    image_path: str,
    raw_bytes: bytes,
    virtual_filename: str,
    output_image_path: str,
    password: str,
    seed: str | None = None,
    tr: dict | None = None,
) -> tuple[str, dict]:
    tr = tr or TRANSLATIONS["en"]
    ext = os.path.splitext(output_image_path)[1].lower()
    if ext not in (".png", ".bmp"):
        raise ValueError(tr["err_bad_ext"])

    encrypted_bytes, stats = _pack_compress_and_encrypt_bytes(
        raw_bytes, virtual_filename, password, tr
    )
    bits = _bytes_to_bits(encrypted_bytes)

    img = Image.open(image_path).convert("RGB")
    pixels = list(img.getdata())
    flat_channels = [channel for pixel in pixels for channel in pixel]

    if len(bits) > len(flat_channels):
        raise ValueError(tr["err_no_space"].format(need=len(bits), avail=len(flat_channels)))

    if not seed:
        seed = secrets.token_hex(8)

    rng = random.Random(seed)
    all_indices = list(range(len(flat_channels)))
    rng.shuffle(all_indices)

    for bit_char, channel_idx in zip(bits, all_indices[: len(bits)]):
        flat_channels[channel_idx] = (flat_channels[channel_idx] & ~1) | int(bit_char)

    new_pixels = [
        tuple(flat_channels[i : i + 3]) for i in range(0, len(flat_channels), 3)
    ]
    stego_img = Image.new("RGB", img.size)
    stego_img.putdata(new_pixels)
    stego_img.save(output_image_path)

    return seed, stats


def extract_payload_from_image(
    stego_image_path: str, seed: str, password: str, output_dir: str, tr: dict | None = None
) -> tuple[str, str | None]:
    tr = tr or TRANSLATIONS["en"]
    img = Image.open(stego_image_path).convert("RGB")
    pixels = list(img.getdata())
    flat_channels = [channel for pixel in pixels for channel in pixel]

    if len(flat_channels) < 32:
        raise ValueError(tr["err_img_small"])

    rng = random.Random(seed)
    all_indices = list(range(len(flat_channels)))
    rng.shuffle(all_indices)

    length_bits = "".join(str(flat_channels[idx] & 1) for idx in all_indices[:32])
    payload_byte_length = int(length_bits, 2)
    total_payload_bits = payload_byte_length * 8

    if 32 + total_payload_bits > len(all_indices):
        raise ValueError(tr["err_bad_seed"])

    payload_bits = "".join(
        str(flat_channels[idx] & 1)
        for idx in all_indices[32 : 32 + total_payload_bits]
    )
    encrypted_bytes = _bits_to_bytes(payload_bits)
    original_filename, file_bytes = _decrypt_and_unpack(encrypted_bytes, password, tr)

    os.makedirs(output_dir, exist_ok=True)
    restored_path = os.path.join(output_dir, f"restored_{original_filename}")
    with open(restored_path, "wb") as f:
        f.write(file_bytes)

    decoded_text = None
    if original_filename == "secret_message.txt" or original_filename.endswith(".txt"):
        try:
            decoded_text = file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            decoded_text = None

    return restored_path, decoded_text


# =====================================================================
# ДВИЖОК GLASSMORPHISM (AURORA MESH + FROSTED GLASS CARDS)
# =====================================================================

def _enable_windows_dark_titlebar(window: tk.Tk):
    """Включает темную системную рамку окна на Windows 10/11."""
    if sys.platform != "win32":
        return
    try:
        window.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(window.winfo_id())
        DWMWA_USE_IMMERSIVE_DARK_MODE = 20
        value = ctypes.c_int(1)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, DWMWA_USE_IMMERSIVE_DARK_MODE, ctypes.byref(value), ctypes.sizeof(value)
        )
    except Exception:
        pass


def create_aurora_background(width: int, height: int) -> Image.Image:
    """Создает глубокий космический градиент с мягкими светящимися сферами."""
    base = Image.new("RGBA", (width, height), (10, 14, 28, 255))
    draw = ImageDraw.Draw(base)

    # Мягкие светящиеся пятна (Violet, Cyan, Magenta, Emerald)
    orbs = [
        ((-120, -100, 380, 360), (124, 58, 237, 155)),   # Violet top-left
        ((420, -60, 860, 380), (14, 165, 233, 130)),     # Cyan top-right
        ((240, 320, 760, 820), (16, 185, 129, 115)),     # Emerald bottom-right
        ((-80, 440, 360, 840), (168, 85, 247, 110)),     # Purple bottom-left
    ]
    for bbox, color in orbs:
        layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        ldraw = ImageDraw.Draw(layer)
        ldraw.ellipse(bbox, fill=color)
        layer = layer.filter(ImageFilter.GaussianBlur(radius=95))
        base = Image.alpha_composite(base, layer)

    return base.convert("RGB")


def render_frosted_panel(
    bg_img: Image.Image,
    x: int,
    y: int,
    w: int,
    h: int,
    radius: int = 20,
    tint: tuple = (255, 255, 255, 24),
    border_color: tuple = (255, 255, 255, 62),
) -> ImageTk.PhotoImage:
    """Вырезает область фона, размывает и накладывает эффект матового стекла со светящейся рамкой."""
    crop = bg_img.crop((x, y, x + w, y + h)).convert("RGBA")
    blurred = crop.filter(ImageFilter.GaussianBlur(radius=14))

    # Маска со скругленными углами
    mask = Image.new("L", (w, h), 0)
    mdraw = ImageDraw.Draw(mask)
    mdraw.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)

    # Полупрозрачный слой стекла
    glass_overlay = Image.new("RGBA", (w, h), tint)
    frosted = Image.alpha_composite(blurred, glass_overlay)

    # Собираем на исходном кропе (чтобы углы за радиусом идеально совпадали с фоном)
    result = crop.copy()
    result.paste(frosted, (0, 0), mask)

    # Светящаяся стеклянная рамка 1px
    border_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bdraw = ImageDraw.Draw(border_layer)
    bdraw.rounded_rectangle(
        (0, 0, w - 1, h - 1), radius=radius, outline=border_color, width=1
    )
    result = Image.alpha_composite(result, border_layer)

    return ImageTk.PhotoImage(result.convert("RGB"))


# =====================================================================
# ГРАФИЧЕСКИЙ ИНТЕРФЕЙС (GLASSMORPHISM + 3 LANGUAGES + DND)
# =====================================================================

class StegoVaultGlassApp(TkinterDnD.Tk):
    WIN_W = 740
    WIN_H = 745

    def __init__(self):
        super().__init__()
        self.lang = "uk"  # Default: Ukrainian (uk / ru / en)
        self.active_tab = "hide"
        self.seed_saved = True
        self.seed_status_mode = "default"  # default | unsaved | saved | copied
        self.saved_key_filename = ""

        # Цветовая палитра Glassmorphism
        self.glass_bg = "#161E35"       # Внутренний фон виджетов на стекле
        self.glass_inner = "#12182B"    # Вложенная стеклянная карточка
        self.input_bg = "#0E1426"       # Поля ввода
        self.input_border = "#334166"   # Тонкая рамка полей
        self.btn_glass = "#232F4D"      # Кнопка-стекло
        self.btn_glass_hover = "#314169"
        self.fg_text = "#F1F5F9"
        self.fg_muted = "#94A3B8"
        self.accent = "#7C3AED"
        self.accent_hover = "#6D28D9"
        self.cyan = "#38BDF8"
        self.teal = "#10B981"
        self.teal_hover = "#059669"
        self.amber = "#FBBF24"
        self.danger = "#F43F5E"

        self.geometry(f"{self.WIN_W}x{self.WIN_H}")
        self.resizable(False, False)
        self.attributes("-alpha", 0.97)
        self._center_window()

        # Переменные состояния
        self.payload_mode = tk.StringVar(value="text")
        self.hide_img_var = tk.StringVar()
        self.hide_secret_var = tk.StringVar()
        self.hide_out_var = tk.StringVar()
        self.hide_pwd_var = tk.StringVar()
        self.hide_seed_var = tk.StringVar()
        self.generated_seed_var = tk.StringVar(value="—")
        self.capacity_text_var = tk.StringVar()

        self.ext_img_var = tk.StringVar()
        self.ext_seed_var = tk.StringVar()
        self.ext_pwd_var = tk.StringVar()
        self.ext_dir_var = tk.StringVar(value=os.getcwd())

        self._setup_styles()
        self._build_glass_canvas()
        self._register_drag_and_drop()
        self._apply_language()

        self.protocol("WM_DELETE_WINDOW", self._on_closing)
        self.after(50, lambda: _enable_windows_dark_titlebar(self))

    @property
    def tr(self) -> dict:
        return TRANSLATIONS[self.lang]

    def _center_window(self):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = max(0, (sw - self.WIN_W) // 2)
        y = max(0, (sh - self.WIN_H) // 2 - 20)
        self.geometry(f"{self.WIN_W}x{self.WIN_H}+{x}+{y}")

    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(
            "GlassCap.Horizontal.TProgressbar",
            troughcolor=self.input_bg,
            background=self.teal,
            borderwidth=0,
            thickness=9,
        )
        style.configure(
            "GlassDanger.Horizontal.TProgressbar",
            troughcolor=self.input_bg,
            background=self.danger,
            borderwidth=0,
            thickness=9,
        )

    def _build_glass_canvas(self):
        # 1. Фон Aurora Mesh
        self.bg_pil = create_aurora_background(self.WIN_W, self.WIN_H)
        self.bg_photo = ImageTk.PhotoImage(self.bg_pil)

        self.canvas = tk.Canvas(
            self, width=self.WIN_W, height=self.WIN_H, highlightthickness=0, bd=0
        )
        self.canvas.pack(fill="both", expand=True)
        self.canvas.create_image(0, 0, anchor="nw", image=self.bg_photo)

        # 2. Верхняя стеклянная панель (Header + Language Switcher)
        self.hdr_x, self.hdr_y, self.hdr_w, self.hdr_h = 24, 18, self.WIN_W - 48, 66
        self.hdr_glass_img = render_frosted_panel(
            self.bg_pil, self.hdr_x, self.hdr_y, self.hdr_w, self.hdr_h, radius=18,
            tint=(255, 255, 255, 22), border_color=(255, 255, 255, 70)
        )
        self.canvas.create_image(self.hdr_x, self.hdr_y, anchor="nw", image=self.hdr_glass_img)

        self.canvas.create_text(
            self.hdr_x + 22, self.hdr_y + 23,
            text="STEGO VAULT",
            fill="#FFFFFF",
            font=("Segoe UI", 16, "bold"),
            anchor="w",
        )
        self.subtitle_id = self.canvas.create_text(
            self.hdr_x + 22, self.hdr_y + 47,
            text="",
            fill=self.cyan,
            font=("Segoe UI", 9),
            anchor="w",
        )

        # Переключатель языков (UA | RU | EN)
        lang_frame = tk.Frame(self, bg=self.input_bg, highlightbackground="#3B4D75", highlightthickness=1)
        self.canvas.create_window(
            self.hdr_x + self.hdr_w - 18, self.hdr_y + self.hdr_h // 2,
            window=lang_frame, anchor="e"
        )
        self.lang_buttons = {}
        for code, label in (("uk", "UA"), ("ru", "RU"), ("en", "EN")):
            btn = tk.Button(
                lang_frame,
                text=label,
                command=lambda c=code: self._set_language(c),
                font=("Segoe UI", 9, "bold"),
                relief="flat",
                bd=0,
                padx=11,
                pady=4,
                cursor="hand2",
            )
            btn.pack(side="left", padx=2, pady=2)
            self.lang_buttons[code] = btn

        # 3. Переключатель вкладок (Segmented Glass Pills)
        tab_y = 98
        tab_bar = tk.Frame(self, bg=self.input_bg, highlightbackground="#3B4D75", highlightthickness=1)
        self.canvas.create_window(self.WIN_W // 2, tab_y + 20, window=tab_bar, width=self.WIN_W - 48, height=42)

        self.btn_tab_hide = tk.Button(
            tab_bar,
            command=lambda: self._switch_tab("hide"),
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            bd=0,
            cursor="hand2",
        )
        self.btn_tab_hide.pack(side="left", fill="both", expand=True, padx=(3, 2), pady=3)

        self.btn_tab_extract = tk.Button(
            tab_bar,
            command=lambda: self._switch_tab("extract"),
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            bd=0,
            cursor="hand2",
        )
        self.btn_tab_extract.pack(side="right", fill="both", expand=True, padx=(2, 3), pady=3)

        # 4. Основная стеклянная карточка контента
        self.card_x, self.card_y = 24, 152
        self.card_w, self.card_h = self.WIN_W - 48, self.WIN_H - 174
        self.card_glass_img = render_frosted_panel(
            self.bg_pil, self.card_x, self.card_y, self.card_w, self.card_h, radius=22,
            tint=(16, 23, 44, 155), border_color=(255, 255, 255, 65)
        )
        self.canvas.create_image(self.card_x, self.card_y, anchor="nw", image=self.card_glass_img)

        # Контейнер внутри стеклянной карточки
        self.content_holder = tk.Frame(self, bg=self.glass_bg)
        self.canvas.create_window(
            self.card_x + 18, self.card_y + 16,
            window=self.content_holder,
            anchor="nw",
            width=self.card_w - 36,
            height=self.card_h - 32,
        )

        self.tab_hide = tk.Frame(self.content_holder, bg=self.glass_bg)
        self.tab_extract = tk.Frame(self.content_holder, bg=self.glass_bg)

        self._build_hide_tab(self.tab_hide)
        self._build_extract_tab(self.tab_extract)
        self._switch_tab("hide")

    def _make_entry(self, parent, textvariable, show=""):
        wrap = tk.Frame(
            parent, bg=self.input_bg, highlightbackground=self.input_border, highlightthickness=1
        )
        entry = tk.Entry(
            wrap,
            textvariable=textvariable,
            bg=self.input_bg,
            fg="#FFFFFF",
            insertbackground=self.cyan,
            relief="flat",
            bd=0,
            font=("Consolas", 9),
            show=show,
        )
        entry.pack(fill="both", expand=True, padx=8, pady=6)
        return wrap, entry

    def _make_glass_button(self, parent, command, padx=12, pady=5, bg=None, fg="#FFFFFF", hover=None):
        b_bg = bg or self.btn_glass
        b_hover = hover or self.btn_glass_hover
        btn = tk.Button(
            parent,
            command=command,
            bg=b_bg,
            fg=fg,
            activebackground=b_hover,
            activeforeground=fg,
            relief="flat",
            bd=0,
            font=("Segoe UI", 9, "bold"),
            padx=padx,
            pady=pady,
            cursor="hand2",
        )
        btn.bind("<Enter>", lambda e: btn.configure(bg=b_hover) if btn["state"] == "normal" else None)
        btn.bind("<Leave>", lambda e: btn.configure(bg=b_bg) if btn["state"] == "normal" else None)
        return btn

    def _create_file_row(self, parent, text_var, btn_cmd, show_char=""):
        frame = tk.Frame(parent, bg=self.glass_bg)
        frame.pack(fill="x", pady=(0, 10))

        lbl = tk.Label(
            frame, text="", font=("Segoe UI", 9, "bold"), fg=self.fg_text, bg=self.glass_bg
        )
        lbl.pack(anchor="w", pady=(0, 4))

        row = tk.Frame(frame, bg=self.glass_bg)
        row.pack(fill="x")

        wrap, _ = self._make_entry(row, text_var, show=show_char)
        wrap.pack(side="left", fill="x", expand=True, padx=(0, 8 if btn_cmd else 0))

        btn = None
        if btn_cmd:
            btn = self._make_glass_button(row, btn_cmd, padx=14, pady=6)
            btn.pack(side="right")

        return lbl, btn

    # --- ВКЛАДКА 1: СПРЯТАТЬ ---
    def _build_hide_tab(self, parent):
        self.lbl_hide_src, self.btn_hide_src = self._create_file_row(
            parent, self.hide_img_var, self._select_source_image
        )

        # Переключатель режима (Текст / Файл)
        mode_header = tk.Frame(parent, bg=self.glass_bg)
        mode_header.pack(fill="x", pady=(2, 6))

        self.lbl_hide_mode = tk.Label(
            mode_header, text="", font=("Segoe UI", 9, "bold"), fg=self.fg_text, bg=self.glass_bg
        )
        self.lbl_hide_mode.pack(side="left")

        pill_wrap = tk.Frame(
            mode_header, bg=self.input_bg, highlightbackground=self.input_border, highlightthickness=1
        )
        pill_wrap.pack(side="right")

        self.btn_mode_text = tk.Button(
            pill_wrap,
            command=lambda: self._set_payload_mode("text"),
            font=("Segoe UI", 8, "bold"),
            relief="flat",
            bd=0,
            padx=10,
            pady=3,
            cursor="hand2",
        )
        self.btn_mode_text.pack(side="left", padx=2, pady=2)

        self.btn_mode_file = tk.Button(
            pill_wrap,
            command=lambda: self._set_payload_mode("file"),
            font=("Segoe UI", 8, "bold"),
            relief="flat",
            bd=0,
            padx=10,
            pady=3,
            cursor="hand2",
        )
        self.btn_mode_file.pack(side="left", padx=2, pady=2)

        # Контейнер полезной нагрузки
        self.payload_container = tk.Frame(parent, bg=self.glass_bg)
        self.payload_container.pack(fill="x", pady=(0, 8))

        self.text_input_frame = tk.Frame(
            self.payload_container,
            bg=self.input_bg,
            highlightbackground=self.input_border,
            highlightthickness=1,
        )
        self.secret_textbox = tk.Text(
            self.text_input_frame,
            height=4,
            bg=self.input_bg,
            fg="#FFFFFF",
            insertbackground=self.cyan,
            relief="flat",
            bd=0,
            font=("Consolas", 9),
            wrap="word",
            padx=8,
            pady=6,
        )
        self.secret_textbox.pack(fill="x")
        self.secret_textbox.bind("<KeyRelease>", lambda e: self._update_capacity_indicator())

        self.file_input_frame = tk.Frame(self.payload_container, bg=self.glass_bg)
        file_row = tk.Frame(self.file_input_frame, bg=self.glass_bg)
        file_row.pack(fill="x", pady=(2, 0))
        wrap_sec, _ = self._make_entry(file_row, self.hide_secret_var)
        wrap_sec.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.btn_hide_secret = self._make_glass_button(
            file_row, self._select_secret_file, padx=14, pady=6
        )
        self.btn_hide_secret.pack(side="right")

        self.text_input_frame.pack(fill="x")
        self._style_mode_pills()

        # Индикатор емкости (вложенная стеклянная карточка)
        cap_box = tk.Frame(
            parent,
            bg=self.glass_inner,
            highlightbackground="#2E3B5E",
            highlightthickness=1,
            padx=12,
            pady=8,
        )
        cap_box.pack(fill="x", pady=(2, 10))

        tk.Label(
            cap_box,
            textvariable=self.capacity_text_var,
            font=("Segoe UI", 9),
            fg=self.fg_text,
            bg=self.glass_inner,
        ).pack(anchor="w", pady=(0, 5))

        self.cap_progress = ttk.Progressbar(
            cap_box,
            style="GlassCap.Horizontal.TProgressbar",
            orient="horizontal",
            mode="determinate",
            maximum=100,
            value=0,
        )
        self.cap_progress.pack(fill="x")

        self.lbl_hide_out, self.btn_hide_out = self._create_file_row(
            parent, self.hide_out_var, self._select_output_image
        )

        # Пароль + Свой сид
        creds_row = tk.Frame(parent, bg=self.glass_bg)
        creds_row.pack(fill="x", pady=(0, 12))

        left_col = tk.Frame(creds_row, bg=self.glass_bg)
        left_col.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.lbl_hide_pwd = tk.Label(
            left_col, text="", font=("Segoe UI", 9, "bold"), fg=self.fg_text, bg=self.glass_bg
        )
        self.lbl_hide_pwd.pack(anchor="w", pady=(0, 4))
        wrap_pwd, _ = self._make_entry(left_col, self.hide_pwd_var, show="•")
        wrap_pwd.pack(fill="x")

        right_col = tk.Frame(creds_row, bg=self.glass_bg)
        right_col.pack(side="right", fill="x", expand=True, padx=(8, 0))
        self.lbl_hide_seed = tk.Label(
            right_col, text="", font=("Segoe UI", 9, "bold"), fg=self.fg_muted, bg=self.glass_bg
        )
        self.lbl_hide_seed.pack(anchor="w", pady=(0, 4))
        wrap_seed, _ = self._make_entry(right_col, self.hide_seed_var)
        wrap_seed.pack(fill="x")

        # Главная кнопка действия
        self.btn_hide_run = self._make_glass_button(
            parent,
            self._run_hide_thread,
            padx=12,
            pady=10,
            bg=self.accent,
            fg="#FFFFFF",
            hover=self.accent_hover,
        )
        self.btn_hide_run.configure(font=("Segoe UI", 10, "bold"))
        self.btn_hide_run.pack(fill="x", pady=(2, 10))

        # Карточка сгенерированного сида
        res_frame = tk.Frame(
            parent,
            bg=self.glass_inner,
            highlightbackground="#2E3B5E",
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        res_frame.pack(fill="x")

        self.seed_status_label = tk.Label(
            res_frame, text="", font=("Segoe UI", 8, "bold"), fg=self.fg_muted, bg=self.glass_inner
        )
        self.seed_status_label.pack(anchor="w")

        seed_row = tk.Frame(res_frame, bg=self.glass_inner)
        seed_row.pack(fill="x", pady=(6, 0))

        seed_wrap = tk.Frame(
            seed_row, bg=self.input_bg, highlightbackground=self.input_border, highlightthickness=1
        )
        seed_wrap.pack(side="left", fill="x", expand=True, padx=(0, 8))
        tk.Entry(
            seed_wrap,
            textvariable=self.generated_seed_var,
            state="readonly",
            readonlybackground=self.input_bg,
            fg=self.teal,
            relief="flat",
            bd=0,
            font=("Consolas", 11, "bold"),
        ).pack(fill="x", padx=8, pady=5)

        self.btn_save_key = self._make_glass_button(
            seed_row, self._save_seed_to_keyfile, padx=10, pady=6
        )
        self.btn_save_key.pack(side="right", padx=(6, 0))

        self.btn_copy = self._make_glass_button(seed_row, self._copy_seed, padx=10, pady=6)
        self.btn_copy.pack(side="right")

    # --- ВКЛАДКА 2: ИЗВЛЕЧЬ ---
    def _build_extract_tab(self, parent):
        self.lbl_ext_img, self.btn_ext_img = self._create_file_row(
            parent, self.ext_img_var, self._select_stego_image
        )
        self.lbl_ext_seed, self.btn_ext_key = self._create_file_row(
            parent, self.ext_seed_var, self._load_seed_from_keyfile
        )
        self.lbl_ext_pwd, _ = self._create_file_row(
            parent, self.ext_pwd_var, None, show_char="•"
        )
        self.lbl_ext_dir, self.btn_ext_dir = self._create_file_row(
            parent, self.ext_dir_var, self._select_output_dir
        )

        self.btn_ext_run = self._make_glass_button(
            parent,
            self._run_extract_thread,
            padx=12,
            pady=11,
            bg=self.teal,
            fg="#071318",
            hover=self.teal_hover,
        )
        self.btn_ext_run.configure(font=("Segoe UI", 10, "bold"))
        self.btn_ext_run.pack(fill="x", pady=(10, 14))

        self.lbl_ext_res = tk.Label(
            parent, text="", font=("Segoe UI", 9, "bold"), fg=self.fg_muted, bg=self.glass_bg
        )
        self.lbl_ext_res.pack(anchor="w", pady=(2, 5))

        txt_wrap = tk.Frame(
            parent, bg=self.input_bg, highlightbackground=self.input_border, highlightthickness=1
        )
        txt_wrap.pack(fill="both", expand=True)

        self.extracted_textbox = tk.Text(
            txt_wrap,
            height=7,
            bg=self.input_bg,
            fg=self.teal,
            relief="flat",
            bd=0,
            font=("Consolas", 9),
            wrap="word",
            padx=10,
            pady=8,
            state="disabled",
        )
        self.extracted_textbox.pack(fill="both", expand=True)

    # --- ПЕРЕКЛЮЧЕНИЕ ЯЗЫКОВ И ВКЛАДОК ---
    def _set_language(self, lang_code: str):
        if lang_code not in TRANSLATIONS:
            return
        self.lang = lang_code
        self._apply_language()

    def _apply_language(self):
        t = self.tr
        self.title(t["app_title"])
        self.canvas.itemconfigure(self.subtitle_id, text=t["subtitle"])

        for code, btn in self.lang_buttons.items():
            if code == self.lang:
                btn.configure(bg=self.accent, fg="#FFFFFF", activebackground=self.accent_hover)
            else:
                btn.configure(bg=self.input_bg, fg=self.fg_muted, activebackground=self.btn_glass)

        self.btn_tab_hide.configure(text=t["tab_hide"])
        self.btn_tab_extract.configure(text=t["tab_extract"])

        self.lbl_hide_src.configure(text=t["hide_src_label"])
        self.btn_hide_src.configure(text=t["btn_browse"])
        self.lbl_hide_mode.configure(text=t["hide_mode_label"])
        self.btn_mode_text.configure(text=t["mode_text"])
        self.btn_mode_file.configure(text=t["mode_file"])
        self.btn_hide_secret.configure(text=t["btn_browse"])
        self.lbl_hide_out.configure(text=t["hide_out_label"])
        self.btn_hide_out.configure(text=t["btn_browse"])
        self.lbl_hide_pwd.configure(text=t["hide_pwd_label"])
        self.lbl_hide_seed.configure(text=t["hide_seed_label"])
        if self.btn_hide_run["state"] == "normal":
            self.btn_hide_run.configure(text=t["btn_hide"])

        self._refresh_seed_status_label()
        self.btn_save_key.configure(text=t["btn_save_key"])
        self.btn_copy.configure(text=t["btn_copy"])

        self.lbl_ext_img.configure(text=t["ext_img_label"])
        self.btn_ext_img.configure(text=t["btn_browse"])
        self.lbl_ext_seed.configure(text=t["ext_seed_label"])
        self.btn_ext_key.configure(text=t["btn_from_key"])
        self.lbl_ext_pwd.configure(text=t["ext_pwd_label"])
        self.lbl_ext_dir.configure(text=t["ext_dir_label"])
        self.btn_ext_dir.configure(text=t["btn_browse"])
        if self.btn_ext_run["state"] == "normal":
            self.btn_ext_run.configure(text=t["btn_extract"])
        self.lbl_ext_res.configure(text=t["ext_result_label"])

        if not self.hide_img_var.get().strip():
            self.capacity_text_var.set(t["cap_default"])
        else:
            self._update_capacity_indicator()

    def _refresh_seed_status_label(self):
        t = self.tr
        if self.seed_status_mode == "unsaved":
            self.seed_status_label.configure(text=t["seed_label_unsaved"], fg=self.amber)
        elif self.seed_status_mode == "saved":
            self.seed_status_label.configure(
                text=t["seed_label_saved"].format(name=self.saved_key_filename), fg=self.teal
            )
        elif self.seed_status_mode == "copied":
            self.seed_status_label.configure(text=t["seed_label_copied"], fg=self.teal)
        else:
            self.seed_status_label.configure(text=t["seed_label_default"], fg=self.fg_muted)

    def _switch_tab(self, tab_name: str):
        self.active_tab = tab_name
        if tab_name == "hide":
            self.tab_extract.pack_forget()
            self.tab_hide.pack(fill="both", expand=True)
            self.btn_tab_hide.configure(
                bg=self.accent, fg="#FFFFFF", activebackground=self.accent_hover
            )
            self.btn_tab_extract.configure(
                bg=self.input_bg, fg=self.fg_muted, activebackground=self.btn_glass
            )
        else:
            self.tab_hide.pack_forget()
            self.tab_extract.pack(fill="both", expand=True)
            self.btn_tab_extract.configure(
                bg=self.teal, fg="#071318", activebackground=self.teal_hover
            )
            self.btn_tab_hide.configure(
                bg=self.input_bg, fg=self.fg_muted, activebackground=self.btn_glass
            )

    def _set_payload_mode(self, mode: str):
        self.payload_mode.set(mode)
        self._style_mode_pills()
        self._toggle_payload_mode()

    def _style_mode_pills(self):
        if self.payload_mode.get() == "text":
            self.btn_mode_text.configure(bg=self.accent, fg="#FFFFFF")
            self.btn_mode_file.configure(bg=self.input_bg, fg=self.fg_muted)
        else:
            self.btn_mode_file.configure(bg=self.accent, fg="#FFFFFF")
            self.btn_mode_text.configure(bg=self.input_bg, fg=self.fg_muted)

    # --- DRAG-AND-DROP ---
    def _register_drag_and_drop(self):
        self.drop_target_register(DND_FILES)
        self.dnd_bind("<<Drop>>", self._on_drop_global)

    def _parse_dropped_files(self, event_data: str) -> list[str]:
        return list(self.tk.splitlist(event_data))

    def _on_drop_global(self, event):
        if self.active_tab == "hide":
            self._on_drop_hide_tab(event)
        else:
            self._on_drop_extract_tab(event)

    def _on_drop_hide_tab(self, event):
        files = self._parse_dropped_files(event.data)
        if not files:
            return

        for file_path in files:
            if not os.path.isfile(file_path):
                continue
            ext = os.path.splitext(file_path)[1].lower()
            if ext in (".png", ".bmp", ".jpg", ".jpeg") and len(files) == 1:
                self.hide_img_var.set(file_path)
                if not self.hide_out_var.get():
                    base_dir = os.path.dirname(file_path)
                    self.hide_out_var.set(os.path.join(base_dir, "stego_container.png"))
            else:
                self._set_payload_mode("file")
                self.hide_secret_var.set(file_path)

        self._update_capacity_indicator()

    def _on_drop_extract_tab(self, event):
        files = self._parse_dropped_files(event.data)
        if not files:
            return

        for file_path in files:
            if not os.path.isfile(file_path):
                continue
            ext = os.path.splitext(file_path)[1].lower()
            if ext in (".png", ".bmp"):
                self.ext_img_var.set(file_path)
            elif ext in (".key", ".txt"):
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        seed_content = f.read().strip()
                    if seed_content:
                        self.ext_seed_var.set(seed_content)
                except Exception as e:
                    messagebox.showerror(
                        self.tr["dlg_read_err"], self.tr["dlg_read_err_msg"].format(err=e)
                    )

    # --- ОБРАБОТЧИКИ ---
    def _save_seed_to_keyfile(self):
        t = self.tr
        seed_val = self.generated_seed_var.get()
        if not seed_val or seed_val == "—":
            messagebox.showinfo(t["dlg_no_key_title"], t["dlg_no_key_msg"])
            return

        out_img = self.hide_out_var.get().strip()
        initial_dir = os.path.dirname(out_img) if out_img else os.getcwd()
        base_name = os.path.splitext(os.path.basename(out_img))[0] if out_img else "stego_secret"

        key_path = filedialog.asksaveasfilename(
            title=t["dlg_save_key_title"],
            initialdir=initial_dir,
            initialfile=f"{base_name}.key",
            defaultextension=".key",
            filetypes=[(t["dlg_key_filter"], "*.key"), (t["dlg_all_filter"], "*.*")],
        )
        if not key_path:
            return

        try:
            with open(key_path, "w", encoding="utf-8") as f:
                f.write(seed_val)

            self.seed_saved = True
            self.seed_status_mode = "saved"
            self.saved_key_filename = os.path.basename(key_path)
            self._refresh_seed_status_label()

            self.btn_save_key.configure(text=t["btn_saved_key"], bg=self.teal, fg="#071318")
            self.after(
                1800,
                lambda: self.btn_save_key.configure(
                    text=self.tr["btn_save_key"], bg=self.btn_glass, fg="#FFFFFF"
                ),
            )
        except Exception as e:
            messagebox.showerror(t["dlg_write_err"], t["dlg_write_err_msg"].format(err=e))

    def _load_seed_from_keyfile(self):
        t = self.tr
        key_path = filedialog.askopenfilename(
            title=t["dlg_open_key_title"],
            filetypes=[
                (t["dlg_key_filter"], "*.key"),
                (t["dlg_txt_filter"], "*.txt"),
                (t["dlg_all_filter"], "*.*"),
            ],
        )
        if not key_path:
            return

        try:
            with open(key_path, "r", encoding="utf-8") as f:
                seed_content = f.read().strip()
            if not seed_content:
                raise ValueError(t["dlg_empty_key"])
            self.ext_seed_var.set(seed_content)
        except Exception as e:
            messagebox.showerror(t["dlg_read_err"], t["dlg_read_err_msg"].format(err=e))

    def _copy_seed(self):
        t = self.tr
        seed_val = self.generated_seed_var.get()
        if seed_val and seed_val != "—":
            self.clipboard_clear()
            self.clipboard_append(seed_val)
            self.update()

            self.seed_saved = True
            self.seed_status_mode = "copied"
            self._refresh_seed_status_label()

            self.btn_copy.configure(text=t["btn_copied"], bg=self.teal, fg="#071318")
            self.after(
                1800,
                lambda: self.btn_copy.configure(
                    text=self.tr["btn_copy"], bg=self.btn_glass, fg="#FFFFFF"
                ),
            )

    def _on_closing(self):
        if not self.seed_saved:
            t = self.tr
            seed_val = self.generated_seed_var.get()
            answer = messagebox.askyesno(
                t["dlg_close_title"],
                t["dlg_close_msg"].format(seed=seed_val),
                icon="warning",
            )
            if not answer:
                return
        self.destroy()

    def _toggle_payload_mode(self):
        if self.payload_mode.get() == "text":
            self.file_input_frame.pack_forget()
            self.text_input_frame.pack(fill="x")
        else:
            self.text_input_frame.pack_forget()
            self.file_input_frame.pack(fill="x")
        self._update_capacity_indicator()

    def _select_source_image(self):
        t = self.tr
        path = filedialog.askopenfilename(
            title=t["dlg_select_src"],
            filetypes=[(t["dlg_img_filter"], "*.png *.bmp *.jpg *.jpeg"), (t["dlg_all_filter"], "*.*")],
        )
        if path:
            self.hide_img_var.set(path)
            if not self.hide_out_var.get():
                base_dir = os.path.dirname(path)
                self.hide_out_var.set(os.path.join(base_dir, "stego_container.png"))
            self._update_capacity_indicator()

    def _select_secret_file(self):
        path = filedialog.askopenfilename(title=self.tr["dlg_select_secret"])
        if path:
            self.hide_secret_var.set(path)
            self._update_capacity_indicator()

    def _select_output_image(self):
        t = self.tr
        path = filedialog.asksaveasfilename(
            title=t["dlg_save_out"],
            defaultextension=".png",
            filetypes=[(t["dlg_png_filter"], "*.png"), (t["dlg_bmp_filter"], "*.bmp")],
        )
        if path:
            self.hide_out_var.set(path)

    def _select_stego_image(self):
        t = self.tr
        path = filedialog.askopenfilename(
            title=t["dlg_select_stego"],
            filetypes=[(t["dlg_stego_filter"], "*.png *.bmp"), (t["dlg_all_filter"], "*.*")],
        )
        if path:
            self.ext_img_var.set(path)

    def _select_output_dir(self):
        folder = filedialog.askdirectory(title=self.tr["dlg_select_dir"])
        if folder:
            self.ext_dir_var.set(folder)

    def _update_capacity_indicator(self):
        t = self.tr
        img_path = self.hide_img_var.get().strip()
        if not img_path or not os.path.exists(img_path):
            return

        try:
            cap = get_image_capacity(img_path)
            max_bytes = cap["max_file_bytes"]

            if self.payload_mode.get() == "text":
                raw_text = self.secret_textbox.get("1.0", "end-1c")
                if not raw_text:
                    self.capacity_text_var.set(
                        t["cap_ready"].format(
                            res=cap["resolution"], kb=cap["max_file_kb"], bytes=max_bytes
                        )
                    )
                    self.cap_progress["value"] = 0
                    self.cap_progress.configure(style="GlassCap.Horizontal.TProgressbar")
                    return
                raw_bytes = raw_text.encode("utf-8")
            else:
                sec_path = self.hide_secret_var.get().strip()
                if not sec_path or not os.path.exists(sec_path):
                    self.capacity_text_var.set(
                        t["cap_ready"].format(
                            res=cap["resolution"], kb=cap["max_file_kb"], bytes=max_bytes
                        )
                    )
                    self.cap_progress["value"] = 0
                    self.cap_progress.configure(style="GlassCap.Horizontal.TProgressbar")
                    return
                with open(sec_path, "rb") as f:
                    raw_bytes = f.read()

            raw_size = len(raw_bytes)
            comp_size = len(zlib.compress(raw_bytes, level=6))
            effective_size = min(raw_size, comp_size)

            percent = min(100.0, (effective_size / max(1, max_bytes)) * 100)
            self.cap_progress["value"] = percent

            eff_kb = round(effective_size / 1024, 2)
            if effective_size <= max_bytes:
                self.cap_progress.configure(style="GlassCap.Horizontal.TProgressbar")
                self.capacity_text_var.set(
                    t["cap_ok"].format(
                        eff_kb=eff_kb, eff_b=effective_size, max_kb=cap["max_file_kb"], pct=percent
                    )
                )
            else:
                self.cap_progress.configure(style="GlassDanger.Horizontal.TProgressbar")
                self.capacity_text_var.set(
                    t["cap_overflow"].format(eff_kb=eff_kb, max_kb=cap["max_file_kb"])
                )
        except Exception as e:
            self.capacity_text_var.set(t["cap_err"].format(err=e))

    def _run_hide_thread(self):
        t = self.tr
        src = self.hide_img_var.get().strip()
        out = self.hide_out_var.get().strip()
        pwd = self.hide_pwd_var.get().strip()
        custom_seed = self.hide_seed_var.get().strip() or None

        if self.payload_mode.get() == "text":
            text_content = self.secret_textbox.get("1.0", "end-1c")
            if not text_content.strip():
                messagebox.showwarning(t["dlg_empty_text_title"], t["dlg_empty_text_msg"])
                return
            raw_bytes = text_content.encode("utf-8")
            virtual_name = "secret_message.txt"
        else:
            sec_path = self.hide_secret_var.get().strip()
            if not sec_path or not os.path.exists(sec_path):
                messagebox.showwarning(t["dlg_no_file_title"], t["dlg_no_file_msg"])
                return
            with open(sec_path, "rb") as f:
                raw_bytes = f.read()
            virtual_name = os.path.basename(sec_path)

        if not all([src, out, pwd]):
            messagebox.showwarning(t["dlg_missing_fields_title"], t["dlg_missing_hide_msg"])
            return

        self.btn_hide_run.configure(state="disabled", text=t["btn_hide_busy"])
        threading.Thread(
            target=self._hide_worker,
            args=(src, raw_bytes, virtual_name, out, pwd, custom_seed, dict(t)),
            daemon=True,
        ).start()

    def _hide_worker(self, src, raw_bytes, virtual_name, out, pwd, custom_seed, tr_snapshot):
        try:
            used_seed, stats = hide_payload_in_image(
                src, raw_bytes, virtual_name, out, pwd, custom_seed, tr=tr_snapshot
            )
            self.after(0, lambda: self._on_hide_success(used_seed, stats, out))
        except Exception as e:
            self.after(0, lambda err=str(e): self._on_error(err, is_hide=True))

    def _on_hide_success(self, used_seed, stats, out_path):
        t = self.tr
        self.btn_hide_run.configure(state="normal", text=t["btn_hide"])
        self.generated_seed_var.set(used_seed)

        self.seed_saved = False
        self.seed_status_mode = "unsaved"
        self._refresh_seed_status_label()

        comp_info = (
            t["comp_yes"].format(
                orig=stats["original_size"],
                packed=stats["packed_size"],
                ratio=stats["ratio_percent"],
            )
            if stats["is_compressed"]
            else t["comp_no"].format(orig=stats["original_size"])
        )
        messagebox.showinfo(
            t["dlg_done_title"],
            t["dlg_hide_done_msg"].format(out=out_path, comp=comp_info, seed=used_seed),
        )

    def _run_extract_thread(self):
        t = self.tr
        stego = self.ext_img_var.get().strip()
        seed = self.ext_seed_var.get().strip()
        pwd = self.ext_pwd_var.get().strip()
        out_dir = self.ext_dir_var.get().strip() or "."

        if not all([stego, seed, pwd]):
            messagebox.showwarning(t["dlg_missing_fields_title"], t["dlg_missing_ext_msg"])
            return

        self.btn_ext_run.configure(state="disabled", text=t["btn_extract_busy"])
        threading.Thread(
            target=self._extract_worker,
            args=(stego, seed, pwd, out_dir, dict(t)),
            daemon=True,
        ).start()

    def _extract_worker(self, stego, seed, pwd, out_dir, tr_snapshot):
        try:
            restored_path, decoded_text = extract_payload_from_image(
                stego, seed, pwd, out_dir, tr=tr_snapshot
            )
            self.after(0, lambda: self._on_extract_success(restored_path, decoded_text))
        except Exception as e:
            self.after(0, lambda err=str(e): self._on_error(err, is_hide=False))

    def _on_extract_success(self, restored_path, decoded_text):
        t = self.tr
        self.btn_ext_run.configure(state="normal", text=t["btn_extract"])

        self.extracted_textbox.configure(state="normal")
        self.extracted_textbox.delete("1.0", "end")
        if decoded_text is not None:
            self.extracted_textbox.insert("1.0", decoded_text)
        else:
            self.extracted_textbox.insert(
                "1.0", t["ext_binary_msg"].format(name=os.path.basename(restored_path))
            )
        self.extracted_textbox.configure(state="disabled")

        messagebox.showinfo(
            t["dlg_ext_done_title"], t["dlg_ext_done_msg"].format(path=restored_path)
        )

    def _on_error(self, err_msg, is_hide=True):
        t = self.tr
        if is_hide:
            self.btn_hide_run.configure(state="normal", text=t["btn_hide"])
        else:
            self.btn_ext_run.configure(state="normal", text=t["btn_extract"])
        messagebox.showerror(t["dlg_error_title"], err_msg)


if __name__ == "__main__":
    app = StegoVaultGlassApp()
    app.mainloop()
