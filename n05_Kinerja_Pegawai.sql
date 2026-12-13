-- 05 Kinerja karyawan dan ketepatan pengiriman (analisis 5)
-- selisih hari = tanggal diminta tiba dikurangi tanggal dikirim
-- Positif berarti dikirim lebih awal, negatif berarti terlambat dikirim
SELECT
    e.employeeId                              AS id_karyawan,
    CONCAT(e.firstname, ' ', e.lastname)      AS nama_karyawan,
    COUNT(DISTINCT so.orderId)                AS jumlah_pesanan,
    SUM(CASE WHEN DATEDIFF(so.requiredDate, so.shippedDate) >= 0
             THEN 1 ELSE 0 END)               AS pengiriman_tepat_waktu,
    SUM(CASE WHEN DATEDIFF(so.requiredDate, so.shippedDate) < 0
             THEN 1 ELSE 0 END)               AS pengiriman_terlambat,
    ROUND(100.0 * SUM(CASE WHEN DATEDIFF(so.requiredDate, so.shippedDate) >= 0
                           THEN 1 ELSE 0 END) / COUNT(*), 1) AS persen_tepat_waktu,
    AVG(DATEDIFF(so.requiredDate, so.shippedDate)) AS rata_rata_selisih_hari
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
GROUP BY e.employeeId, e.firstname, e.lastname
ORDER BY jumlah_pesanan DESC, nama_karyawan ASC;
