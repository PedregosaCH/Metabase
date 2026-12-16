BEGIN;
CREATE TABLE clientes (id BIGINT PRIMARY KEY, nombre TEXT NOT NULL, ciudad TEXT NOT NULL, fecha_alta DATE NOT NULL);
CREATE TABLE productos (id BIGINT PRIMARY KEY, nombre TEXT NOT NULL, categoria TEXT NOT NULL, precio NUMERIC(12,2) NOT NULL CHECK(precio>=0));
CREATE TABLE pedidos (id BIGINT PRIMARY KEY, cliente_id BIGINT NOT NULL REFERENCES clientes(id), fecha TIMESTAMPTZ NOT NULL, estado TEXT NOT NULL CHECK(estado IN ('completado','cancelado','pendiente')));
CREATE TABLE lineas_pedido (id BIGINT PRIMARY KEY, pedido_id BIGINT NOT NULL REFERENCES pedidos(id), producto_id BIGINT NOT NULL REFERENCES productos(id), cantidad INTEGER NOT NULL CHECK(cantidad>0), precio_unitario NUMERIC(12,2) NOT NULL CHECK(precio_unitario>=0));
COMMIT;
