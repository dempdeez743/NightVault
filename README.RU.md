# NightVault — Менеджер паролей

Тёмный офлайн-менеджер паролей для Windows. Шифрование AES-256-GCM, ключ из мастер-пароля через PBKDF2 (600 000 итераций). Никаких облаков и сетевых запросов.

!\[Python](https://img.shields.io/badge/python-3.10%2B-blue)
!\[License](https://img.shields.io/badge/license-MIT-green)
!\[Platform](https://img.shields.io/badge/platform-Windows-lightgrey)

## Возможности

* Тёмный современный интерфейс (customtkinter)
* Шифрование AES-256-GCM, PBKDF2-SHA256 (600k итераций)
* Локальное хранение: `%APPDATA%\\\\NightVault\\\\nightvault.dat`
* Атомарная запись файла (не повредится при сбое)
* Генератор паролей с индикатором надёжности
* Автоочистка буфера обмена через 20 секунд
* Русский / English (выбор при первом запуске)
* Анимации: пульсация статуса, hover строк, toast-уведомления
* Сборка в один `.exe` через PyInstaller
* Иконка-ромб в заголовке и на панели задач (без внешних файлов)

## Скриншот

*!\[NightVault](screenshot.png)*

## Запуск из исходников

Требуется Python 3.10+.

```bat
py -m pip install -r requirements.txt
py password\\\_manager.py


