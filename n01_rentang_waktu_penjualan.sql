-- 01 Rentang waktu penjualan sesuai filter dashboard
SELECT
    MIN(YEAR(so.orderDate))            AS tahun_awal,
    MAX(YEAR(so.orderDate))            AS tahun_akhir,
    COUNT(DISTINCT YEAR(so.orderDate)) AS total_tahun
FROM salesorder so
JOIN customer cu ON so.custId = cu.custId
WHERE so.orderDate >= :start
  AND so.orderDate <  :end_excl
  AND cu.country     IN :countries
  AND so.shipperId IN (SELECT sh.shipperId FROM shipper sh
                       WHERE sh.companyName IN :shippers)
  AND EXISTS (
        SELECT 1
        FROM orderdetail od
        JOIN product p  ON od.productId = p.productId
        JOIN category c ON p.categoryId = c.categoryId
        WHERE od.orderId = so.orderId
          AND c.categoryName IN :categories);