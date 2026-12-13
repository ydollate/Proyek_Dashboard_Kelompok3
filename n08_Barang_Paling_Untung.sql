-- 08 Semua barang diurutkan berdasarkan nilai penjualan bersih (analisis 2)
-- Tanpa LIMIT, karena dashboard memakai hasil ini untuk total penjualan, total diskon, dan donut kategori
-- Database Northwind tidak punya harga pokok, jadi laba tidak bisa dihitung. Ukurannya adalah penjualan setelah diskon
SELECT
    p.productId,
    p.productName,
    c.categoryName,
    p.unitPrice                              AS harga_jual,
    SUM(od.quantity)                         AS jumlah_terjual,
    SUM(od.quantity * od.unitPrice * (1 - od.discount)) AS total_penjualan,
    SUM(od.quantity * od.unitPrice * od.discount)       AS total_diskon,
    AVG(od.discount) * 100                   AS rata_rata_diskon_persen
FROM salesorder so
JOIN customer cu    ON so.custId = cu.custId
JOIN orderdetail od ON so.orderId = od.orderId
JOIN product p      ON od.productId = p.productId
JOIN category c     ON p.categoryId = c.categoryId
WHERE so.orderDate >= :start
  AND so.orderDate <  :end_excl
  AND c.categoryName IN :categories
  AND cu.country     IN :countries
  AND so.shipperId IN (SELECT sh.shipperId FROM shipper sh
                       WHERE sh.companyName IN :shippers)
GROUP BY p.productId, p.productName, c.categoryName, p.unitPrice
ORDER BY total_penjualan DESC, p.productName ASC;