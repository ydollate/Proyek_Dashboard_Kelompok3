SELECT
    CONCAT(e.firstname, ' ', e.lastname) AS nama_karyawan,
    c.companyName AS nama_pelanggan,
    so.orderId AS no_order,
    DATE(so.requiredDate) AS tanggal_diminta,
    DATE(so.shippedDate) AS tanggal_dikirim,
    DATEDIFF(so.shippedDate, so.requiredDate) AS selisih_hari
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
ORDER BY selisih_hari DESC;