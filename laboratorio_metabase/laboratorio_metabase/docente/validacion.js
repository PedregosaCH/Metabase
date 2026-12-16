const d=db.getSiblingDB('ecommerce_web');
printjson({eventos:d.eventos.countDocuments({}),fechas:d.eventos.countDocuments({fecha:{$type:'date'}})});
printjson(d.eventos.aggregate([{$group:{_id:'$tipo_evento',total:{$sum:1}}},{$sort:{total:-1}}]).toArray());
printjson(d.eventos.aggregate([{$group:{_id:'$sesion_id'}},{$count:'sesiones'}]).toArray());
printjson(d.eventos.aggregate([{$match:{tipo_evento:'purchase'}},{$group:{_id:'$sesion_id'}},{$count:'sesiones_con_purchase'}]).toArray());
