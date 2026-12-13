-- 09 Sepuluh daerah (negara dan kota) dengan penjualan tertinggi (analisis 4)
SELECT
    cu.country                 AS negara,
    cu.city                    AS kota,
    COUNT(DISTINCT so.orderId) AS jumlah_transaksi,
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
GROUP BY cu.country, cu.city
ORDER BY total_penjualan DESC
LIMIT 10;