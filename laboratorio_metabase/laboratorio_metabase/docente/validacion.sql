SELECT 'clientes' tabla,COUNT(*) total FROM clientes UNION ALL SELECT 'productos',COUNT(*) FROM productos UNION ALL SELECT 'pedidos',COUNT(*) FROM pedidos UNION ALL SELECT 'lineas_pedido',COUNT(*) FROM lineas_pedido;
SELECT estado,COUNT(*) FROM pedidos GROUP BY estado;
SELECT SUM(l.cantidad*l.precio_unitario) facturacion, COUNT(DISTINCT p.id) pedidos, ROUND(SUM(l.cantidad*l.precio_unitario)/COUNT(DISTINCT p.id),2) ticket, SUM(l.cantidad) unidades FROM pedidos p JOIN lineas_pedido l ON l.pedido_id=p.id WHERE p.estado='completado';
SELECT DATE_TRUNC('month',p.fecha AT TIME ZONE 'UTC') mes,SUM(l.cantidad*l.precio_unitario) facturacion FROM pedidos p JOIN lineas_pedido l ON l.pedido_id=p.id WHERE p.estado='completado' GROUP BY 1 ORDER BY 1;
