SELECT
    p.productId,
    p.productName,
    c.categoryName,
    p.unitPrice AS harga_jual,
    SUM(od.quantity) AS jumlah_terjual,
    SUM(od.unitPrice * od.quantity * (1 - od.discount)) AS total_penjualan,
    AVG(od.discount) * 100 AS rata_rata_diskon_persen,
    SUM(CASE WHEN YEAR(so.orderDate) = 2006 THEN od.quantity ELSE 0 END) AS tahun_2006,
    SUM(CASE WHEN YEAR(so.orderDate) = 2007 THEN od.quantity ELSE 0 END) AS tahun_2007,
    SUM(CASE WHEN YEAR(so.orderDate) = 2008 THEN od.quantity ELSE 0 END) AS tahun_2008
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
ORDER BY jumlah_terjual DESC;