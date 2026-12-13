-- f01 | Opsi filter: rentang tanggal pesanan yang tersedia di database
SELECT MIN(orderDate) AS tanggal_awal, MAX(orderDate) AS tanggal_akhir
FROM SalesOrder
