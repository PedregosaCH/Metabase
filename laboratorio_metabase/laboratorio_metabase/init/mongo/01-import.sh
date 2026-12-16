#!/bin/bash
set -e
mongoimport --host 127.0.0.1 --port 27017 --db ecommerce_web --collection eventos --file /seed/eventos.jsonl --stopOnError
mongosh --quiet --host 127.0.0.1 --port 27017 ecommerce_web <<'JS'
if (db.eventos.countDocuments({}) !== 66574) throw Error('Recuento incorrecto');
db.eventos.createIndex({fecha:1});
db.eventos.createIndex({tipo_evento:1});
db.eventos.createIndex({sesion_id:1});
db.createUser({user:'analista',pwd:'Dam2ReadLocal2026',roles:[{role:'read',db:'ecommerce_web'}]});
JS
