CREATE DATABASE IF NOT EXISTS analitica;
CREATE USER IF NOT EXISTS analista IDENTIFIED WITH sha256_password BY 'Dam2ReadLocal2026';
CREATE VIEW IF NOT EXISTS analitica.ventas_lake
DEFINER = laboratorio SQL SECURITY DEFINER
AS SELECT * FROM s3('http://rustfs:9000/ecommerce/ventas/*.parquet', 'dam2reader', 'Dam2S3ReadLocal2026', 'Parquet');
GRANT SELECT ON analitica.* TO analista;