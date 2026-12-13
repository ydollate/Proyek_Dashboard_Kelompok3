SELECT
    MIN(YEAR(so.orderDate)) AS tahun_awal,
    MAX(YEAR(so.orderDate)) AS tahun_akhir,
    COUNT(DISTINCT YEAR(so.orderDate)) AS total_tahun
FROM salesorder so
JOIN customer c
    ON c.custId = so.custId
WHERE so.orderDate >= :start
    AND so.orderDate < :end_excl
    AND c.country IN :countries
    AND so.shipperid IN (SELECT shipperId FROM shipper WHERE companyName IN :shippers)
    AND EXISTS (
        SELECT 1 FROM orderdetail d
        JOIN product pr ON pr.productId = d.productId
        JOIN category k ON k.categoryId = pr.categoryId
        WHERE d.orderId = so.orderId AND k.categoryName IN :categories
    );


