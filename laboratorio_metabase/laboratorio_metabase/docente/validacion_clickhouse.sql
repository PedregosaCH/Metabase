-- Ejecutar como analista. Resultados esperados en resultados_esperados.json.
SELECT count() AS filas, sum(importe) AS facturacion FROM analitica.ventas_lake;
SELECT toYear(fecha) AS anio, count() AS filas, sum(importe) AS facturacion FROM analitica.ventas_lake GROUP BY anio ORDER BY anio;
SELECT categoria, sum(importe) AS facturacion FROM analitica.ventas_lake GROUP BY categoria ORDER BY facturacion DESC;
