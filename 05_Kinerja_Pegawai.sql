SELECT
    e.employeeId,
    CONCAT(e.firstname, ' ', e.lastname) AS nama_karyawan,
    COUNT(DISTINCT so.orderId) AS jumlah_pesanan,
    SUM(CASE
        WHEN so.shippedDate <= so.requiredDate THEN 1
        ELSE 0
    END) AS pengiriman_tepat_waktu,
    SUM(CASE
        WHEN so.shippedDate > so.requiredDate THEN 1
        ELSE 0
    END) AS pengiriman_terlambat,
    AVG(DATEDIFF(so.shippedDate, so.requiredDate)) AS rata_rata_selisih_hari
FROM salesorder so
JOIN employee e
    ON so.employeeId = e.employeeId
JOIN customer c
    ON c.custId = so.custId
WHERE so.orderDate >= :start
    AND so.orderDate < :end_excl
    AND c.country IN :countries
    AND so.shipperid IN (SELECT shipperId FROM shipper WHERE companyName IN :shippers)
    AND so.shippedDate IS NOT NULL
    AND EXISTS (
        SELECT 1 FROM orderdetail d
        JOIN product pr ON pr.productId = d.productId
        JOIN category k ON k.categoryId = pr.categoryId
        WHERE d.orderId = so.orderId AND k.categoryName IN :categories
    )
GROUP BY
    e.employeeId,
    e.firstname,
    e.lastname
ORDER BY jumlah_pesanan DESC;
