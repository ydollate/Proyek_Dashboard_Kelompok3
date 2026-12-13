SELECT
    c.custId,
    c.companyName,
    COUNT(DISTINCT so.orderId) AS jumlah_transaksi
FROM customer c
JOIN salesorder so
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
    )
GROUP BY c.custId, c.companyName
ORDER BY jumlah_transaksi DESC, c.custId;