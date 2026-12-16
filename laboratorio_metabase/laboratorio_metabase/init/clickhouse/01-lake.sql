CREATE DATABASE IF NOT EXISTS analitica;
CREATE USER IF NOT EXISTS analista IDENTIFIED WITH sha256_password BY 'Dam2ReadLocal2026';
CREATE VIEW IF NOT EXISTS analitica.ventas_lake
DEFINER = laboratorio SQL SECURITY DEFINER
AS SELECT * FROM s3(rustfs_lectura);
GRANT SELECT ON analitica.* TO analista;
