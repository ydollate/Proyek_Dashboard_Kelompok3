-- n01 | KPI ringkasan penjualan
-- Teknik : JOIN 5 tabel, COUNT(DISTINCT), SUM, WHERE (filter dashboard)
-- Penjualan bersih = unitPrice * quantity * (1 - discount)
SELECT
    COUNT(DISTINCT o.orderId)                              AS jumlah_pesanan,
    COUNT(DISTINCT o.custId)                               AS jumlah_pelanggan,
    COALESCE(SUM(od.unitPrice * od.quantity * (1 - od.discount)), 0)                                 AS total_penjualan,
    COALESCE(SUM(od.unitPrice * od.quantity * od.discount), 0) AS total_diskon,
    COALESCE(SUM(od.quantity), 0)                          AS unit_terjual,
    COUNT(DISTINCT od.productId)                           AS jumlah_produk_terjual
FROM SalesOrder o
JOIN OrderDetail od ON od.orderId    = o.orderId
JOIN Product p      ON p.productId   = od.productId
JOIN Category cat   ON cat.categoryId = p.categoryId
JOIN Customer c     ON c.custId      = o.custId
WHERE o.orderDate >= :start AND o.orderDate < :end_excl
  AND cat.categoryName IN :categories
  AND c.country        IN :countries
  AND o.shipperid      IN :shipper_ids
