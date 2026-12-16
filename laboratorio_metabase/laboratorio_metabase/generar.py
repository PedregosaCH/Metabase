from pathlib import Path
import random,csv,json,datetime as dt,collections,decimal
R=random.Random(486); root=Path(__file__).parent
for folder in ('postgres','mongo','docente'): (root/folder).mkdir(exist_ok=True)
def write_csv(name,header,rows):
 with (root/'postgres'/f'{name}.csv').open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
start=dt.datetime(2024,1,1,tzinfo=dt.timezone.utc); end=dt.datetime(2026,1,1,tzinfo=dt.timezone.utc)
cities=['Madrid','Barcelona','Valencia','Sevilla','Bilbao','Zaragoza','Málaga']; cats=['Informática','Gaming','Telefonía','Accesorios','Hogar']
clients=[(i,f'Cliente {i:04}',R.choices(cities,[32,23,14,10,8,7,6])[0],(start-dt.timedelta(days=R.randrange(1,730))).date().isoformat()) for i in range(1,2001)]
products=[]
for i in range(1,251):
 c=cats[(i-1)%5]; low,high=[(4000,150000),(1500,80000),(8000,120000),(500,15000),(1000,40000)][(i-1)%5]; products.append((i,f'{c} {i:03}',c,R.randrange(low,high)/100))
write_csv('clientes',['id','nombre','ciudad','fecha_alta'],clients);write_csv('productos',['id','nombre','categoria','precio'],products)
orders=[]; lines=[]; events=[]; session_count=18000; order_id=0; line_id=0; event_id=0; totals=collections.Counter(); event_types=collections.Counter(); states=collections.Counter(); month_sales=collections.Counter(); month_events=collections.Counter(); devices=collections.Counter(); purchased_sessions=0
weights=[1.0,0.9,1.05,1,1.1,1.15,.85,.7,1.05,1.2,1.9,1.7]*2
months=[dt.datetime(2024+i//12,1+i%12,1,tzinfo=dt.timezone.utc) for i in range(24)]
with (root/'mongo'/'eventos.jsonl').open('w',encoding='utf-8') as f:
 for sid in range(1,session_count+1):
  mi=R.choices(range(24),weights)[0]; m=months[mi]; nxt=months[mi+1] if mi<23 else end
  # leave enough room for event sequence within same month
  t=m+dt.timedelta(seconds=R.randrange(int((nxt-m).total_seconds())-1800)); cid=R.randrange(1,1901); device=R.choices(['mobile','desktop','tablet'],[62,32,6])[0]; channel=R.choices(['organic','paid','direct','email'],[42,26,22,10])[0]; pid=R.randrange(1,241)
  seq=[('page_view',None),('view_product',pid)];
  if R.random()<.35: seq.append(('view_product',pid))
  if R.random()<.58:
   seq.append(('add_to_cart',pid))
   if R.random()<.73:
    seq.append(('checkout',pid))
    if R.random()<.81: seq.append(('purchase',pid))
  oid=None
  if seq[-1][0]=='purchase':
   purchased_sessions+=1;order_id+=1;oid=order_id; state=R.choices(['completado','cancelado','pendiente'],[89,8,3])[0];states[state]+=1
   order_time=t+dt.timedelta(seconds=60*(len(seq)-1)); orders.append((oid,cid,order_time.isoformat(),state))
   for p in [pid]+R.sample([x for x in range(1,241) if x!=pid],R.randrange(0,4)):
    line_id+=1; qty=R.choices([1,2,3,4],[70,20,8,2])[0]; cents=round(products[p-1][3]*100); cents=round(cents*R.choice([.85,.9,1,1,1,1.05]));lines.append((line_id,oid,p,qty,f'{cents/100:.2f}'))
    if state=='completado': totals['facturacion_centimos']+=qty*cents; totals['unidades']+=qty; month_sales[m.strftime('%Y-%m')]+=qty*cents
  for j,(typ,p) in enumerate(seq):
   event_id+=1; stamp=t+dt.timedelta(seconds=j*60); d={'_id':event_id,'sesion_id':f'S{sid:06}','cliente_id':cid,'tipo_evento':typ,'dispositivo':device,'canal':channel,'fecha':{'$date':stamp.isoformat().replace('+00:00','Z')}}
   if p is not None:d.update(producto_id=p,categoria=products[p-1][2])
   if typ=='purchase':d['pedido_id']=oid
   f.write(json.dumps(d,ensure_ascii=False)+'\n');event_types[typ]+=1;devices[device]+=1;month_events[m.strftime('%Y-%m')]+=1
write_csv('pedidos',['id','cliente_id','fecha','estado'],orders);write_csv('lineas_pedido',['id','pedido_id','producto_id','cantidad','precio_unitario'],lines)
# Portable SQL with INSERT batches, no psql-specific commands.
schema='''BEGIN;
CREATE TABLE clientes (id BIGINT PRIMARY KEY, nombre TEXT NOT NULL, ciudad TEXT NOT NULL, fecha_alta DATE NOT NULL);
CREATE TABLE productos (id BIGINT PRIMARY KEY, nombre TEXT NOT NULL, categoria TEXT NOT NULL, precio NUMERIC(12,2) NOT NULL CHECK(precio>=0));
CREATE TABLE pedidos (id BIGINT PRIMARY KEY, cliente_id BIGINT NOT NULL REFERENCES clientes(id), fecha TIMESTAMPTZ NOT NULL, estado TEXT NOT NULL CHECK(estado IN ('completado','cancelado','pendiente')));
CREATE TABLE lineas_pedido (id BIGINT PRIMARY KEY, pedido_id BIGINT NOT NULL REFERENCES pedidos(id), producto_id BIGINT NOT NULL REFERENCES productos(id), cantidad INTEGER NOT NULL CHECK(cantidad>0), precio_unitario NUMERIC(12,2) NOT NULL CHECK(precio_unitario>=0));
'''
(root/'postgres'/'01_schema.sql').write_text(schema+'COMMIT;\n',encoding='utf-8')
def sqlval(x):return str(x) if isinstance(x,(int,float)) else "'"+str(x).replace("'","''")+"'"
with (root/'postgres'/'ecommerce.sql').open('w',encoding='utf-8') as f:
 f.write(schema)
 for name,rows in [('clientes',clients),('productos',products),('pedidos',orders),('lineas_pedido',lines)]:
  for i in range(0,len(rows),500):f.write(f'INSERT INTO {name} VALUES\n'+',\n'.join('('+','.join(map(sqlval,row))+')' for row in rows[i:i+500])+';\n')
 f.write('CREATE INDEX pedidos_fecha_idx ON pedidos(fecha);\nCREATE INDEX pedidos_cliente_idx ON pedidos(cliente_id);\nCREATE INDEX lineas_pedido_idx ON lineas_pedido(pedido_id);\nCREATE INDEX lineas_producto_idx ON lineas_pedido(producto_id);\nCOMMIT;\nANALYZE;\n')
expected={'clientes':len(clients),'productos':len(products),'pedidos':len(orders),'lineas_pedido':len(lines),'eventos':event_id,'sesiones':session_count,'sesiones_con_purchase':purchased_sessions,'estados':dict(states),'eventos_por_tipo':dict(event_types),'eventos_por_dispositivo':dict(devices),'facturacion_eur':f"{totals['facturacion_centimos']/100:.2f}",'ticket_medio_eur':f"{totals['facturacion_centimos']/100/states['completado']:.2f}",'unidades_vendidas':totals['unidades'],'facturacion_mensual_eur':{k:f'{v/100:.2f}' for k,v in sorted(month_sales.items())},'eventos_mensuales':dict(sorted(month_events.items()))}
(root/'docente'/'resultados_esperados.json').write_text(json.dumps(expected,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(expected,ensure_ascii=False))
