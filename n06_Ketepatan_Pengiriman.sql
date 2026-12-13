-- 06 Ketepatan pengiriman per pesanan (analisis 5)
-- Hanya pesanan yang sudah dikirim, yang paling terlambat tampil paling atas
SELECT
    so.orderId                            AS no_order,
    CONCAT(e.firstname, ' ', e.lastname)  AS nama_karyawan,
    cu.companyName                        AS nama_pelanggan,
    DATE(so.requiredDate)                 AS tanggal_diminta,
    DATE(so.shippedDate)                  AS tanggal_dikirim,
    DATEDIFF(so.requiredDate, so.shippedDate) AS selisih_hari
FROM salesorder so
JOIN employee e  ON so.employeeId = e.employeeId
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
          AND c.categoryName IN :categories)
  AND so.shippedDate IS NOT NULL
ORDER BY selisih_hari ASC, no_order ASC;
