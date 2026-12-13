-- Struktur kolom satu tabel: nama kolom, tipe data, boleh NULL, dan jenis kunci
SELECT
    column_name AS kolom,
    column_type AS tipe_data,
    CASE is_nullable WHEN 'YES' THEN 'Ya' ELSE 'Tidak' END AS boleh_kosong,
    CASE column_key
        WHEN 'PRI' THEN 'Primary key'
        WHEN 'UNI' THEN 'Unik'
        WHEN 'MUL' THEN 'Indeks (umumnya foreign key)'
        ELSE ''
    END AS kunci
FROM information_schema.columns
WHERE table_schema = DATABASE()
  AND table_name = :tabel
ORDER BY ordinal_position
