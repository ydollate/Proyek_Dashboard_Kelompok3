SELECT
    c.custId,
    c.companyName,
    SUM(od.quantity * od.unitPrice * (1 - od.discount)) AS total_pembelian
FROM customer c
JOIN salesorder so
    ON c.custId = so.custId
JOIN orderdetail od
    ON so.orderId = od.orderId
JOIN product p
    ON p.productId = od.productId
JOIN category cat
    ON cat.categoryId = p.categoryId
WHERE so.orderDate >= :start
    AND so.orderDate < :end_excl
    AND c.country IN :countries
    AND so.shipperid IN (SELECT shipperId FROM shipper WHERE companyName IN :shippers)
    AND cat.categoryName IN :categories
GROUP BY c.custId, c.companyName
ORDER BY total_pembelian DESC;