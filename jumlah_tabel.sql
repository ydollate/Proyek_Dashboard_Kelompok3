-- Jumlah tabel dasar pada database aktif
SELECT COUNT(*) AS jumlah_tabel
FROM information_schema.tables
WHERE table_schema = DATABASE()
  AND table_type = 'BASE TABLE'
