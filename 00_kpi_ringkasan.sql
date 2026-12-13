-- Angka KPI di bagian atas dashboard (file tambahan)
SELECT
    COUNT(DISTINCT o.orderNumber) AS jumlah_pesanan,
    COUNT(DISTINCT o.customerNumber) AS jumlah_pelanggan,
    SUM(od.quantityOrdered * od.priceEach) AS total_penjualan,
    SUM(od.quantityOrdered * (od.priceEach - p.buyPrice)) AS laba_kotor
FROM orders o
JOIN customers c
    ON c.customerNumber = o.customerNumber
JOIN orderdetails od
    ON od.orderNumber = o.orderNumber
JOIN products p
    ON p.productCode = od.productCode
WHERE o.orderDate >= :start
    AND o.orderDate < :end_excl
    AND c.country IN :countries
    AND o.status IN :statuses
    AND p.productLine IN :lines;