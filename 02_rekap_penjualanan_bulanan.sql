SELECT
    YEAR(so.orderDate) AS tahun,
    MONTH(so.orderDate) AS bulan,
    COUNT(DISTINCT so.orderId) AS jumlah_pesanan,
    SUM(od.quantity) AS jumlah_barang_terjual,
    SUM(od.unitPrice * od.quantity * (1 - od.discount)) AS total_penjualan
FROM salesorder so
JOIN orderdetail od
    ON so.orderId = od.orderId
JOIN customer c
    ON c.custId = so.custId
JOIN product p
    ON p.productId = od.productId
JOIN category cat
    ON cat.categoryId = p.categoryId
WHERE so.orderDate >= :start
    AND so.orderDate < :end_excl
    AND c.country IN :countries
    AND so.shipperid IN (SELECT shipperId FROM shipper WHERE companyName IN :shippers)
    AND cat.categoryName IN :categories
GROUP BY
    YEAR(so.orderDate),
    MONTH(so.orderDate)
ORDER BY
    tahun ASC,
    bulan ASC;