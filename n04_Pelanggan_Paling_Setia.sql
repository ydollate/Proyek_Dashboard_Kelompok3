-- 04 Pelanggan paling setia = frekuensi transaksi terbanyak (analisis 3)
-- Jika frekuensi sama, urut berdasarkan total belanja
SELECT
    cu.custId                  AS id_pelanggan,
    cu.companyName             AS nama_pelanggan,
    cu.country                 AS negara,
    COUNT(DISTINCT so.orderId) AS frekuensi_transaksi,
    SUM(od.quantity)           AS total_barang_dibeli,
    SUM(od.quantity * od.unitPrice * (1 - od.discount)) AS total_belanja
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
GROUP BY cu.custId, cu.companyName, cu.country
ORDER BY frekuensi_transaksi DESC, total_belanja DESC, nama_pelanggan ASC;