#!/bin/sh
set -eu
RC=/usr/bin/rc
n=0
until "$RC" alias set lake http://rustfs:9000 "$RUSTFS_ACCESS_KEY" "$RUSTFS_SECRET_KEY" >/dev/null 2>&1 && "$RC" ls lake >/dev/null 2>&1; do
  n=$((n+1)); [ "$n" -lt 120 ] || { echo 'RustFS no disponible'; exit 1; }; sleep 2
done
"$RC" mb --ignore-existing lake/ecommerce
for year in 2024 2025; do
  if ! "$RC" stat "lake/ecommerce/ventas/ventas_${year}.parquet" >/dev/null 2>&1; then
    "$RC" cp "/out/ventas_${year}.parquet" "lake/ecommerce/ventas/ventas_${year}.parquet"
  fi
done
if ! "$RC" admin user info lake dam2reader >/dev/null 2>&1; then
  "$RC" admin user add lake dam2reader Dam2S3ReadLocal2026
fi
# La politica incorporada readonly no incluye s3:ListBucket.
# Crear o actualizar una politica propia, limitada al bucket del laboratorio.
"$RC" admin policy create lake ecommerce-ventas-readonly --file /init/ecommerce-readonly.json
"$RC" admin policy attach lake ecommerce-ventas-readonly --user dam2reader
# Migrar instalaciones de la primera version del laboratorio.
if "$RC" admin user info lake dam2reader | grep -qw readonly; then
  "$RC" admin policy detach lake readonly --user dam2reader
fi
"$RC" alias set lake-read http://rustfs:9000 dam2reader Dam2S3ReadLocal2026
# Validar con la identidad que utiliza ClickHouse, nunca con el administrador.
n=0
until "$RC" ls lake-read/ecommerce/ventas/; do
  n=$((n+1))
  [ "$n" -lt 15 ] || { echo 'ERROR: dam2reader no puede listar los objetos del bucket ecommerce'; exit 4; }
  sleep 2
done
check_dir=$(mktemp -d)
trap 'rm -rf "$check_dir"' EXIT
for year in 2024 2025; do
  "$RC" cp "lake-read/ecommerce/ventas/ventas_${year}.parquet" "$check_dir/ventas_${year}.parquet"
  test -s "$check_dir/ventas_${year}.parquet"
done
echo 'LISTO: objetos Parquet y acceso de lectura verificados'
