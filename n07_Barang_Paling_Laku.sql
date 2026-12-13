-- 07 Sepuluh barang paling laku berdasarkan jumlah unit, dengan rincian per tahun (analisis 2)
SELECT
    p.productId,
    p.productName,
    c.categoryName,
    SUM(CASE WHEN YEAR(so.orderDate) = 2006 THEN od.quantity ELSE 0 END) AS tahun_2006,
    SUM(CASE WHEN YEAR(so.orderDate) = 2007 THEN od.quantity ELSE 0 END) AS tahun_2007,
    SUM(CASE WHEN YEAR(so.orderDate) = 2008 THEN od.quantity ELSE 0 END) AS tahun_2008,
    SUM(od.quantity)                     AS jumlah_terjual,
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
GROUP BY p.productId, p.productName, c.categoryName
ORDER BY jumlah_terjual DESC, p.productName ASC
LIMIT 10;
