-- Daftar tabel dasar pada database aktif (untuk tab Tabel Database)
SELECT table_name AS tabel
FROM information_schema.tables
WHERE table_schema = DATABASE()
  AND table_type = 'BASE TABLE'
ORDER BY table_name
