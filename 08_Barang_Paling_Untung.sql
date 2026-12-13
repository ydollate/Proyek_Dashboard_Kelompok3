SELECT
    p.productId,
    p.productName,
    c.categoryName,
    p.unitPrice AS harga_jual,
    SUM(od.quantity) AS jumlah_terjual,
    SUM(od.unitPrice * od.quantity * (1 - od.discount)) AS total_penjualan
FROM product p
JOIN category c
    ON p.categoryId = c.categoryId
JOIN orderdetail od
    ON p.productId = od.productId
JOIN salesorder so
    ON so.orderId = od.orderId
JOIN customer cu
    ON cu.custId = so.custId
WHERE so.orderDate >= :start
    AND so.orderDate < :end_excl
    AND cu.country IN :countries
    AND so.shipperid IN (SELECT shipperId FROM shipper WHERE companyName IN :shippers)
    AND c.categoryName IN :categories
GROUP BY
    p.productId,
    p.productName,
    c.categoryName,
    p.unitPrice
ORDER BY total_penjualan DESC;
