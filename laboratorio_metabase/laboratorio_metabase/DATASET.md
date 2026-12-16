# Ecommerce Analytics · DAM2
Datos sintéticos, reproducibles con Python 3 (sin dependencias). Histórico 2024–2025 UTC. PostgreSQL: 2.000 clientes, 250 productos, 6.168 pedidos y 15.341 líneas. MongoDB: 66.574 eventos en 18.000 sesiones. Cada evento purchase referencia un pedido real del dataset, aunque el pedido puede acabar cancelado o pendiente. Todos los nombres son ficticios. No se necesitan credenciales incluidas.

## Importar PostgreSQL
Crea una base VACÍA llamada ecommerce en tu servidor de prácticas (no ejecutar sobre una base existente). Para el Compose de este laboratorio, el puerto del ordenador es 15432. Desde la raíz descomprimida, con psql instalado:

```bash
createdb -h localhost -p 15432 -U postgres ecommerce
psql -h localhost -p 15432 -U postgres -d ecommerce -v ON_ERROR_STOP=1 -f postgres/ecommerce.sql
```

Alternativa: abre y ejecuta ecommerce.sql completo en DBeaver/pgAdmin sobre la base vacía. Contiene esquema, registros e índices en una transacción. Los CSV y 01_schema.sql son una alternativa, no una segunda carga: importa CSV con cabecera UTF-8 en orden clientes, productos, pedidos, lineas_pedido. Usa tipos del esquema SQL.

## Importar MongoDB
Con MongoDB Database Tools instalado, ejecuta desde la raíz descomprimida (para el Compose de este laboratorio, el puerto del ordenador es 27018; adapta host/autenticación si es necesario):

```bash
mongoimport --uri "mongodb://localhost:27018" --db ecommerce_web --collection eventos --file mongo/eventos.jsonl --stopOnError
```

Usa una colección vacía; no repitas la importación sobre ella. JSON Lines, un documento por línea (no uses --jsonArray). Las fechas están en Extended JSON y deben importarse como BSON Date. En Compass, crea ecommerce_web/eventos e importa el archivo JSON si tu versión admite JSON por líneas y Extended JSON; comprueba el tipo Date. Si no, utiliza mongoimport.

En mongosh:

```javascript
use ecommerce_web
db.eventos.createIndex({fecha:1})
db.eventos.createIndex({sesion_id:1})
db.eventos.createIndex({producto_id:1})
db.eventos.countDocuments({})
db.eventos.countDocuments({fecha:{$type:'date'}})
```

Ambos recuentos deben ser 66574.

## Metabase
Añade conexiones de solo lectura a ecommerce (PostgreSQL) y ecommerce_web (MongoDB); nombres visibles Ecommerce Ventas y Ecommerce Web. Si están en Docker, localhost desde Metabase no apunta a los otros contenedores: usa su host accesible o nombre de servicio en la red compartida. Configura zona horaria de informes UTC para reproducir los controles mensuales. Sincroniza metadatos. Comprueba permisos SQL nativo, preguntas y dashboards antes de clase. No se incluye una instalación nueva de Metabase: se reutiliza tu infraestructura.

## Diccionario
PostgreSQL: clientes(id,nombre,ciudad,fecha_alta); productos(id,nombre,categoria,precio); pedidos(id,cliente_id,fecha,estado); lineas_pedido(id,pedido_id,producto_id,cantidad,precio_unitario). PK id en cada tabla; FK declaradas. Precio actual del catálogo no equivale al histórico. Facturación = suma de cantidad × precio_unitario exclusivamente para pedidos completados, EUR sin impuestos ni devoluciones adicionales.
MongoDB: eventos(_id,sesion_id,cliente_id,tipo_evento,dispositivo,canal,fecha,producto_id?,categoria?,pedido_id?). Una fila/documento = un evento. Producto y categoría faltan en page_view; pedido_id solo en purchase. IDs de cliente/producto/pedido corresponden a PostgreSQL; un purchase registra la creación del pedido, no su liquidación. Una sesión puede contener varias vistas; no confundir eventos con sesiones.

## Controles docentes
Consulta docente/resultados_esperados.json (no es necesario distribuirlo a alumnos). Contiene totales y series mensuales UTC calculadas al generar el dataset. Ejecuta docente/validacion.sql en PostgreSQL y docente/validacion.js en mongosh para contrastarlos. No se han ejecutado contra servidores reales en el entorno de generación. Los CSV y JSONL pueden reutilizarse en DuckDB, ETL, Airflow y ClickHouse.

Guía del alumnado: https://app.notion.com/p/4360f679a69a81c5b7c9db24bb93bb89?pvs=204
