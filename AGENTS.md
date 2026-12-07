# Panduan Pengembangan Odoo (AI Harness Rules)

Proyek ini menggunakan Odoo 18.0 Community Edition dalam Docker.

## Aturan Kode & Arsitektur
1. Semua modul kustom harus diletakkan di dalam folder `./addons/`.
2. Ikuti struktur standar Odoo: `__manifest__.py`, `models/`, `views/`, `security/ir.model.access.csv`, dan `tests/`.
3. Setiap fitur baru wajib disertai minimal 1 unit test menggunakan `TransactionCase` di folder `tests/`.
4. Gunakan bahasa Inggris untuk penamaan teknis (model, field, XML ID), dan gunakan konvensi penamaan Odoo (OCA guidelines).
5. Jangan pernah mengubah file inti Odoo di dalam container; lakukan semua kustomisasi melalui *inheritance* (`_inherit`) di modul kustom.