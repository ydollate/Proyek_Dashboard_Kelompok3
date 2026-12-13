-- 02 Perkembangan penjualan dari waktu ke waktu (analisis 1)
-- total_penjualan = nilai bersih setelah diskon
SELECT
    YEAR(so.orderDate)                  AS tahun,
    MONTH(so.orderDate)                 AS bulan,
    COUNT(DISTINCT so.orderId)          AS jumlah_pesanan,
    SUM(od.quantity)                    AS jumlah_barang_terjual,
    SUM(od.quantity * od.unitPrice * (1 - od.discount)) AS total_penjualan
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
GROUP BY
    YEAR(so.orderDate),
    MONTH(so.orderDate)
ORDER BY
    tahun ASC,
    bulan ASC;