#!/bin/bash
set -euo pipefail
for year in 2024 2025; do
  clickhouse local --query "SELECT * FROM file('/seed/ventas_${year}.csv', 'CSVWithNames', 'linea_id UInt64, pedido_id UInt64, cliente_id UInt64, producto_id UInt64, fecha DateTime(\\'UTC\\'), ciudad String, producto String, categoria String, cantidad UInt32, precio_unitario Decimal(12,2), importe Decimal(14,2)') FORMAT Parquet" > "/out/ventas_${year}.parquet.tmp"
  test -s "/out/ventas_${year}.parquet.tmp"
  mv "/out/ventas_${year}.parquet.tmp" "/out/ventas_${year}.parquet"
done
echo 'LISTO: Parquet generados'
