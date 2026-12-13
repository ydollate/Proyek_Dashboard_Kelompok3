-- f03 | Opsi filter: negara pelanggan yang pernah memesan
SELECT DISTINCT c.country AS negara
FROM Customer c
JOIN SalesOrder o ON o.custId = c.custId
ORDER BY c.country
