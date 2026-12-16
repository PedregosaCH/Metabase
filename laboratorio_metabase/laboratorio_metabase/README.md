# Laboratorio Metabase · DAM2

## Arranque único

Descomprime `laboratorio_metabase.zip`, abre la carpeta `laboratorio_metabase` (contiene `compose.yaml`) y ejecuta:

```bash
docker compose up -d
docker compose ps -a
```

Necesitas Docker Desktop o Docker Engine + Compose v2 en marcha, conexión a Internet la primera vez, espacio para las imágenes y aproximadamente 6–8 GB de RAM disponibles para Docker. Los cinco servicios permanentes se enlazan únicamente a 127.0.0.1. Los servicios `parquet-init` y `rustfs-init` generan los Parquet y los suben al bucket automáticamente, y deben terminar con código 0. No hay que instalar Python, importar CSV o ejecutar SQL a mano.

PostgreSQL y MongoDB se pueblan al crear sus volúmenes. ClickHouse publica una vista sobre los archivos Parquet de RustFS. **Metabase arranca sin configurar**: crea tu cuenta inicial y registra las tres fuentes desde Administración → Bases de datos. No hay bootstrap de Metabase. El nombre del proyecto Compose cambia respecto al ZIP anterior para no reutilizar los volúmenes de la instancia ya configurada. Los puertos publicados en el ordenador usan números alternativos para convivir con otros proyectos; las comunicaciones entre contenedores conservan los puertos estándar.

## Interfaces web

| Servicio | URL | Acceso |
|---|---|---|
| Metabase | http://localhost:13000 | Crea tu propia cuenta |
| RustFS | http://localhost:19001 | `dam2admin` / `Dam2RustLocal2026` (consola local; no modificar objetos) |
| ClickHouse SQL | http://localhost:18123/play | `laboratorio` / `Dam2ClickLocal2026` para la demostración S3; `analista` / `Dam2ReadLocal2026` para la vista |

## Registrar las fuentes en Metabase

| Parámetro | PostgreSQL | MongoDB | ClickHouse |
|---|---|---|---|
| Nombre visible | Ecommerce Ventas | Ecommerce Web | Ecommerce Analytics |
| Host | postgres | mongo | clickhouse |
| Puerto | 5432 | 27017 | 8123 |
| Base de datos | ecommerce | ecommerce_web | analitica |
| Usuario | analista | analista | analista |
| Contraseña | Dam2ReadLocal2026 | Dam2ReadLocal2026 | Dam2ReadLocal2026 |
| Base autenticación | — | ecommerce_web | — |

SSL/TLS desactivado en el laboratorio local. Desde clientes de escritorio usa `localhost`: PostgreSQL `15432`, MongoDB `27018`, ClickHouse HTTP `18123` (nativo `19009`) y RustFS S3 `19000`. Para servicios dentro de Docker, usa los nombres de servicio y puertos estándar de la tabla anterior; el endpoint S3 interno es `http://rustfs:9000`. Las credenciales son ficticias y exclusivas para este laboratorio local, no para producción.

### Prueba de ClickHouse

En el editor web `/play` con `laboratorio`, ejecuta:

```sql
SELECT * FROM s3(rustfs_lectura) LIMIT 10;
```

La colección de conexión apunta a `http://rustfs:9000/ecommerce/ventas/*.parquet` y utiliza una identidad S3 de lectura. El usuario `analista` accede a la vista sin necesidad de conocer las claves S3:

```sql
SELECT count(), sum(importe) FROM analitica.ventas_lake;
```

El resultado esperado sin filtros es 13560 líneas de pedidos completados y 7067296.80 EUR. Cada objeto contiene una instantánea del histórico; no se sincroniza automáticamente con futuros cambios en PostgreSQL. Los CSV de `lake` son el material de partida, los Parquet se crean y suben en el arranque. Los datos originales incluyen 2.000 clientes, 250 productos, 6.168 pedidos, 15.341 líneas y 66.574 eventos (2024–2025).

## Parar y solucionar incidencias

`docker compose down` conserva datos y trabajo; `docker compose up -d` reanuda. No ejecutes `docker compose down -v` salvo para un reinicio TOTAL: borra cuentas, consultas, dashboards y datos. Si hay conflictos de puerto, detén el laboratorio anterior o cambia solo el puerto del anfitrión (lado izquierdo) y adapta las URLs.

```bash
docker compose logs parquet-init rustfs-init
docker compose logs clickhouse metabase
```

Si algún servicio de inicialización no termina con código 0, consulta los logs antes de continuar. El servicio ClickHouse comprueba la lectura de la vista como `analista` antes de que arranque Metabase.

Guía: https://app.notion.com/p/4360f679a69a81c5b7c9db24bb93bb89

`DATASET.md` describe el dataset original. `docente/` contiene validaciones y resultados esperados: reservar para el profesor. `generar.py` reproduce los datos originales; no es necesario ejecutarlo para la práctica. Si regeneras los datos, deberás regenerar también los CSV del lago; no se hace automáticamente. Los tags de RustFS y su cliente son flotantes; el arranque completo debe probarse con Docker antes de clase.

## Actualización del inicializador RustFS (error 403)

La política integrada `readonly` no permite `s3:ListBucket`. El inicializador crea una política explícita `ecommerce-ventas-readonly`, asigna permisos de listado al bucket y lectura a los objetos del prefijo `ventas/`, y comprueba el listado y la descarga de ambos Parquet con el usuario `dam2reader`. ClickHouse conserva sus credenciales de solo lectura. Se fijan las imágenes RustFS 1.0.7 y rc v0.1.29 (etiquetas publicadas; prueba de integración pendiente).

Si ya arrancaste la versión anterior, sustituye `compose.yaml` e `init/rustfs/` en la carpeta original con los de esta versión, sin borrar volúmenes. Ejecuta `docker compose up -d` y después `docker compose ps -a`. Si el inicializador falla, consulta `docker compose logs rustfs-init`. No ejecutes `docker compose down -v`.
