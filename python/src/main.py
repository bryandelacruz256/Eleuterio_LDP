import os
import json
import re
import time
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

from utils.inicializador_datos import inicializar_almacen_datos
from integracion.comunicador_prolog import ComunicadorProlog
from integracion.comunicador_scala import ComunicadorScala
from integracion.comunicador_supabase import ComunicadorSupabase
from config.supabase_client import is_supabase_configured

# Inicializar almacenamiento de archivos JSON y base de hechos lógica
inicializar_almacen_datos()

PROD_PATH = "data/productos.json"
VENTAS_PATH = "data/ventas.json"
PROV_PATH = "data/proveedores.json"
CATEG_PATH = "data/categorias.json"
ORDERS_PATH = "data/ordenes_proveedor.json"

# Inicializar adaptadores
com_prolog = ComunicadorProlog()
com_scala = ComunicadorScala()
com_supabase = ComunicadorSupabase()

def leer_json(path):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def guardar_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def sincronizar_todo():
    """Guarda los datos en disco y actualiza la base de hechos lógica de Prolog."""
    productos = leer_json(PROD_PATH)
    proveedores = leer_json(PROV_PATH)
    com_prolog.sincronizar_hechos(productos, proveedores)

class AbarrotesEleuterioRequestHandler(BaseHTTPRequestHandler):

    def send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        # Habilitar CORS para evitar cualquier bloqueo del navegador
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(json.dumps(data, indent=2).encode('utf-8'))

    def serve_static(self, path):
        if path == "/" or path == "":
            path = "/index.html"
            
        static_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'static'))
        file_path = os.path.abspath(os.path.join(static_dir, path.lstrip('/')))
        
        # Seguridad: evitar salirse de la carpeta static
        if not file_path.startswith(static_dir):
            self.send_error(403, "Access Denied")
            return
            
        if not os.path.exists(file_path) or os.path.isdir(file_path):
            self.send_error(404, "File Not Found")
            return
            
        # Determinar el Content-Type adecuado
        content_type = "text/plain"
        if file_path.endswith(".html"):
            content_type = "text/html; charset=utf-8"
        elif file_path.endswith(".css"):
            content_type = "text/css"
        elif file_path.endswith(".js"):
            content_type = "application/javascript"
        elif file_path.endswith(".png"):
            content_type = "image/png"
        elif file_path.endswith(".jpg") or file_path.endswith(".jpeg"):
            content_type = "image/jpeg"
            
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        with open(file_path, "rb") as f:
            self.wfile.write(f.read())

    def read_json_body(self):
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length == 0:
            return {}
        body = self.rfile.read(content_length).decode('utf-8')
        try:
            return json.loads(body)
        except json.JSONDecodeError:
            return {}

    def normalize_path(self, raw_path):
        path = urlparse(raw_path).path
        if path != '/':
            path = path.rstrip('/')
        return path

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        path = self.normalize_path(self.path)
        print(f"[REQUEST] {self.command} raw={self.path} normalized={path}")
        
        if path == "/api/productos":
            if com_supabase.esta_configurado():
                try:
                    resultado = com_supabase.leer_tabla('productos')
                    productos = resultado.data if hasattr(resultado, 'data') else []
                except Exception:
                    productos = leer_json(PROD_PATH)
            else:
                productos = leer_json(PROD_PATH)
            hoy = date.today().strftime("%Y-%m-%d")
            
            # Enriquecer con reglas lógicas de Prolog
            productos_enriquecidos = []
            for p in productos:
                p_id = p['id']
                alerta_st = com_prolog.evaluar_alerta_stock(p_id)
                alerta_venc = com_prolog.evaluar_alerta_vencimiento(p_id, hoy)
                descuento = com_prolog.evaluar_descuento(p_id, hoy)
                
                pe = p.copy()
                pe['alertaStock'] = alerta_st
                pe['alertaVencimiento'] = alerta_venc
                pe['descuentoProlog'] = descuento
                productos_enriquecidos.append(pe)
                
            self.send_json(productos_enriquecidos)

        elif path == "/api/proveedores":
            if com_supabase.esta_configurado():
                try:
                    resultado = com_supabase.leer_tabla('proveedores')
                    proveedores = resultado.data if hasattr(resultado, 'data') else []
                except Exception:
                    proveedores = leer_json(PROV_PATH)
            else:
                proveedores = leer_json(PROV_PATH)
            
            # Enriquecer recomendación mediante Prolog
            proveedores_recomendados = []
            categorias_procesadas = set(prov['category'] for prov in proveedores)
            
            mapa_recomendados = {}
            for cat in categorias_procesadas:
                prov_rec = com_prolog.obtener_proveedor_recomendado(cat)
                if prov_rec:
                    mapa_recomendados[cat] = prov_rec

            for prov in proveedores:
                pe = prov.copy()
                pe['recomendadoProlog'] = (mapa_recomendados.get(prov['category']) == prov['name'])
                proveedores_recomendados.append(pe)

            self.send_json(proveedores_recomendados)

        elif path == "/api/reportes":
            if com_supabase.esta_configurado():
                try:
                    prod_res = com_supabase.leer_tabla('productos')
                    productos = prod_res.data if hasattr(prod_res, 'data') else []
                except Exception:
                    productos = leer_json(PROD_PATH)
                try:
                    ventas_res = com_supabase.leer_tabla('ventas')
                    ventas = ventas_res.data if hasattr(ventas_res, 'data') else []
                except Exception:
                    ventas = leer_json(VENTAS_PATH)
            else:
                productos = leer_json(PROD_PATH)
                ventas = leer_json(VENTAS_PATH)
            reporte = com_scala.generar_reporte(productos, ventas)
            self.send_json(reporte)

        elif path == "/api/supabase/status":
            if is_supabase_configured():
                self.send_json({
                    "supabase": "configured",
                    "message": "Supabase está listo para conexión",
                })
            else:
                self.send_json({
                    "supabase": "not_configured",
                    "required_variables": ["SUPABASE_URL", "SUPABASE_SERVICE_KEY"],
                    "message": "Configure las variables de entorno en .env y reinicie el servidor",
                }, 400)

        elif path == "/api/categorias":
            if com_supabase.esta_configurado():
                try:
                    resultado = com_supabase.leer_tabla('categorias')
                    categorias = resultado.data if hasattr(resultado, 'data') else []
                except Exception:
                    categorias = leer_json(CATEG_PATH)
            else:
                categorias = leer_json(CATEG_PATH)
            self.send_json(categorias)

        elif path == "/api/ordenes_proveedor":
            ordenes = leer_json(ORDERS_PATH)
            self.send_json(ordenes)

        elif path == "/api/supabase/productos":
            if not com_supabase.esta_configurado():
                self.send_json({
                    "error": "Supabase no está configurado o el cliente no está disponible."}, 400)
                return

            try:
                resultado = com_supabase.leer_tabla('productos')
                self.send_json({"data": resultado.data})
            except Exception as exc:
                self.send_json({"error": str(exc)}, 500)

        else:
            # Servir archivo estático (frontend)
            self.serve_static(path)

    def do_POST(self):
        path = self.normalize_path(self.path)
        print(f"[REQUEST] {self.command} raw={self.path} normalized={path}")
        
        if path == "/api/login":
            data = self.read_json_body()
            email = data.get('email')
            password = data.get('password')
            
            if email == "admin@eleuterio.com" and password == "admin123":
                self.send_json({"success": True, "token": "eleuterio_auth_token_2026", "user": "Don Eleuterio"})
            else:
                self.send_json({"success": False, "error": "Credenciales incorrectas o acceso no autorizado"}, 401)

        elif path == "/api/productos":
            data = self.read_json_body()
            if not data.get('name') or not data.get('price'):
                self.send_json({"error": "Nombre y precio son requeridos"}, 400)
                return

            productos = leer_json(PROD_PATH)
            new_id = int(time.time() * 1000)

            nuevo_prod = {
                "id": new_id,
                "name": data.get('name'),
                "presentation": data.get('presentation', ''),
                "category": data.get('category', 'Abarrotes'),
                "stock": int(data.get('stock', 0)),
                "price": float(data.get('price', 0.0)),
                "dueDate": data.get('dueDate', ''),
                "type": data.get('type', 'no retornable'),
                "img": data.get('img') or "https://lh3.googleusercontent.com/aida-public/AB6AXuCSdyoT-pWaPag0pRUqTVjyMlYIdXIzPzzhoXsfG2JLfKPlbQ08vd3Ou77DoCalL0vk8OEJS47qpO3AVgwTBVz3qHSzH1gqMQD0RHPpIWQEhwxOaq-yP5hHIbqpbKl09Pj23-DIQ3XPEUJs4MNQ-lhwgjkRohCp-_663xiJqtxhE-G65whtGywBbaypraQKPfHneDzN-eN1D65yK07NqW_wWFf1s41UbTvIPH5vXg8cKnpY2BXxtf1aWVWi4hcyFu2nfzNX-Ds2on_U"
            }
            
            productos.append(nuevo_prod)
            guardar_json(PROD_PATH, productos)
            if com_supabase.esta_configurado():
                try:
                    com_supabase.insertar_registro('productos', nuevo_prod)
                except Exception as exc:
                    print('Supabase insert error (productos):', exc)
            sincronizar_todo()
            self.send_json(nuevo_prod, 201)

        elif path == "/api/categorias":
            data = self.read_json_body()
            nombre = data.get('nombre', '').strip()
            if not nombre:
                self.send_json({"error": "El nombre de la categoría es requerido"}, 400)
                return

            categorias = leer_json(CATEG_PATH)
            new_id = max((c.get('id', 0) for c in categorias), default=0) + 1
            nombre_norm = re.sub(r'\s+', ' ', nombre).lower()
            nueva_categoria = {
                "id": new_id,
                "nombre": nombre,
                "nombre_norm": nombre_norm,
                "activo": True
            }
            categorias.append(nueva_categoria)
            guardar_json(CATEG_PATH, categorias)
            if com_supabase.esta_configurado():
                try:
                    com_supabase.insertar_registro('categorias', nueva_categoria)
                except Exception as exc:
                    print('Supabase insert error (categorias):', exc)
            self.send_json(nueva_categoria, 201)

        elif path == "/api/proveedores":
            data = self.read_json_body()
            nombre = data.get('name', '').strip()
            categoria = data.get('category', 'Abarrotes').strip()
            rating = float(data.get('rating', 0.0)) if data.get('rating') is not None else 0.0
            gasto = float(data.get('gasto', 0.0)) if data.get('gasto') is not None else 0.0

            if not nombre:
                self.send_json({"error": "El nombre del proveedor es requerido"}, 400)
                return

            proveedores = leer_json(PROV_PATH)
            existing = next((prov for prov in proveedores if prov['name'].strip().lower() == nombre.lower()), None)
            if existing:
                self.send_json({"error": "Ya existe un proveedor con ese nombre"}, 409)
                return

            new_id = int(time.time() * 1000)
            nuevo_proveedor = {
                "id": new_id,
                "name": nombre,
                "category": categoria,
                "gasto": round(gasto, 2),
                "rating": round(rating, 1)
            }
            proveedores.append(nuevo_proveedor)
            guardar_json(PROV_PATH, proveedores)
            if com_supabase.esta_configurado():
                try:
                    com_supabase.insertar_registro('proveedores', nuevo_proveedor)
                except Exception as exc:
                    print('Supabase insert error (proveedores):', exc)
            sincronizar_todo()
            self.send_json(nuevo_proveedor, 201)

        elif path == "/api/ventas":
            data = self.read_json_body()
            items_carrito = data.get('productos')
            
            if not items_carrito:
                self.send_json({"error": "El carrito está vacío"}, 400)
                return

            if com_supabase.esta_configurado():
                try:
                    res = com_supabase.leer_tabla('productos')
                    productos = res.data if hasattr(res, 'data') else res
                except Exception:
                    productos = leer_json(PROD_PATH)
            else:
                productos = leer_json(PROD_PATH)
                
            ventas = leer_json(VENTAS_PATH)

            # Validar existencias con Prolog
            for item in items_carrito:
                p_id = int(item['id'])
                qty = int(item['qty'])
                
                if not com_prolog.puede_vender(p_id, qty):
                    prod_info = next((p for p in productos if p['id'] == p_id), None)
                    name = prod_info['name'] if prod_info else f"ID {p_id}"
                    self.send_json({"error": f"Validación de Prolog falló: Stock insuficiente para '{name}'"}, 400)
                    return

            # Descontar stock y registrar
            prod_vendidos = []
            total_venta = 0.0
            hoy = date.today().strftime("%Y-%m-%d")

            for item in items_carrito:
                p_id = int(item['id'])
                qty = int(item['qty'])
                
                idx = next(i for i, p in enumerate(productos) if p['id'] == p_id)
                prod = productos[idx]
                
                descuento_porc = com_prolog.evaluar_descuento(p_id, hoy)
                precio_original = prod['price']
                precio_final = precio_original * (1 - (descuento_porc / 100.0))
                
                productos[idx]['stock'] -= qty
                subtotal = precio_final * qty
                total_venta += subtotal
                
                prod_vendidos.append({
                    "id": p_id,
                    "name": prod['name'],
                    "qty": qty,
                    "price": round(precio_final, 2),
                    "descuento_aplicado": descuento_porc
                })

            nueva_transaccion = {
                "id": str(int(time.time() * 1000)),
                "fecha": hoy,
                "productos": prod_vendidos,
                "total": round(total_venta, 2)
            }
            
            ventas.append(nueva_transaccion)
            guardar_json(PROD_PATH, productos)
            guardar_json(VENTAS_PATH, ventas)
            if com_supabase.esta_configurado():
                try:
                    com_supabase.insertar_registro('ventas', nueva_transaccion)
                except Exception as exc:
                    print('Supabase insert error (ventas transaccion):', exc)
                
                try:
                    # Sincronizar el stock de los productos vendidos hacia Supabase
                    for item in prod_vendidos:
                        idx = next((i for i, p in enumerate(productos) if p['id'] == item['id']), None)
                        if idx is not None:
                            try:
                                com_supabase.actualizar_registro('productos', {'id': item['id']}, {'stock': productos[idx]['stock']})
                            except Exception as e:
                                print(f"Venta: update by ID failed for {productos[idx]['name']}, trying by name...", e)
                                com_supabase.actualizar_registro('productos', {'name': productos[idx]['name']}, {'stock': productos[idx]['stock']})
                except Exception as exc:
                    print('Supabase update error (ventas stock):', exc)
            sincronizar_todo()
            
            self.send_json({"success": True, "transaccion": nueva_transaccion})

        elif path == "/api/proveedores/orden":
            data = self.read_json_body()
            proveedor_nombre = data.get('proveedor')
            items_orden = data.get('productos')
            fecha_recepcion = data.get('fecha') or date.today().strftime('%Y-%m-%d')

            if not items_orden:
                self.send_json({"error": "La orden de compra está vacía"}, 400)
                return

            if com_supabase.esta_configurado():
                try:
                    res_prod = com_supabase.leer_tabla('productos')
                    productos = res_prod.data if hasattr(res_prod, 'data') else res_prod
                    res_prov = com_supabase.leer_tabla('proveedores')
                    proveedores = res_prov.data if hasattr(res_prov, 'data') else res_prov
                except Exception:
                    productos = leer_json(PROD_PATH)
                    proveedores = leer_json(PROV_PATH)
            else:
                productos = leer_json(PROD_PATH)
                proveedores = leer_json(PROV_PATH)
                
            ordenes = leer_json(ORDERS_PATH)

            idx_prov = next((i for i, prov in enumerate(proveedores) if prov['name'].lower() == proveedor_nombre.lower()), None)
            total_costo_orden = 0.0
            
            productos_a_actualizar = []
            productos_a_insertar = []

            for item in items_orden:
                qty = int(item['qty'])
                cost = float(item['cost'])
                prod_name = item['name'].strip()
                total_costo_orden += (qty * cost)

                idx_prod = next((i for i, p in enumerate(productos) if p['name'].lower() == prod_name.lower()), None)
                
                if idx_prod is not None:
                    productos[idx_prod]['stock'] += qty
                    productos_a_actualizar.append(productos[idx_prod])
                else:
                    nuevo_p = {
                        "id": int(time.time() * 1000) + int(qty),
                        "name": prod_name,
                        "presentation": "proveído",
                        "category": proveedores[idx_prov]['category'] if idx_prov is not None else "Abarrotes",
                        "stock": qty,
                        "price": round(cost * 1.30, 2),
                        "dueDate": "",
                        "type": "no retornable",
                        "img": "https://lh3.googleusercontent.com/aida-public/AB6AXuCSdyoT-pWaPag0pRUqTVjyMlYIdXIzPzzhoXsfG2JLfKPlbQ08vd3Ou77DoCalL0vk8OEJS47qpO3AVgwTBVz3qHSzH1gqMQD0RHPpIWQEhwxOaq-yP5hHIbqpbKl09Pj23-DIQ3XPEUJs4MNQ-lhwgjkRohCp-_663xiJqtxhE-G65whtGywBbaypraQKPfHneDzN-eN1D65yK07NqW_wWFf1s41UbTvIPH5vXg8cKnpY2BXxtf1aWVWi4hcyFu2nfzNX-Ds2on_U"
                    }
                    productos.append(nuevo_p)
                    productos_a_insertar.append(nuevo_p)

            es_nuevo_proveedor = False
            if idx_prov is None:
                es_nuevo_proveedor = True
                nuevo_prov = {
                    "id": int(time.time() * 1000),
                    "name": proveedor_nombre,
                    "category": items_orden[0].get('category', 'Abarrotes') if items_orden else 'Abarrotes',
                    "gasto": round(total_costo_orden, 2),
                    "rating": 0.0
                }
                proveedores.append(nuevo_prov)
                idx_prov = len(proveedores) - 1
            else:
                proveedores[idx_prov]['gasto'] = round(proveedores[idx_prov].get('gasto', 0.0) + total_costo_orden, 2)

            nueva_orden = {
                "id": int(time.time() * 1000),
                "proveedor": proveedor_nombre,
                "proveedor_id": proveedores[idx_prov]['id'],
                "fecha_recepcion": fecha_recepcion,
                "costo_total": round(total_costo_orden, 2),
                "archivado": False,
                "productos": [
                    {
                        "id": int(time.time() * 1000) + idx,
                        "producto": item['name'].strip(),
                        "producto_id": next((p['id'] for p in productos if p['name'].lower() == item['name'].strip().lower()), None),
                        "cantidad_recibida": int(item['qty']),
                        "fecha_vencimiento_lote": item.get('dueDate', ''),
                        "costo_total": round(float(item['cost']) * int(item['qty']), 2)
                    }
                    for idx, item in enumerate(items_orden)
                ]
            }

            ordenes.append(nueva_orden)

            guardar_json(PROD_PATH, productos)
            guardar_json(PROV_PATH, proveedores)
            guardar_json(ORDERS_PATH, ordenes)

            if com_supabase.esta_configurado():
                # 1. Actualizar o insertar proveedor
                try:
                    if not es_nuevo_proveedor:
                        proveedor_record = proveedores[idx_prov]
                        com_supabase.actualizar_registro('proveedores', {'name': proveedor_record['name']}, proveedor_record)
                    else:
                        try:
                            com_supabase.insertar_registro('proveedores', proveedores[idx_prov])
                        except Exception as e:
                            # Si ya existe el proveedor, intentamos actualizarlo
                            print('El proveedor ya existe en Supabase, actualizando...', e)
                            com_supabase.actualizar_registro('proveedores', {'name': proveedores[idx_prov]['name']}, proveedores[idx_prov])
                except Exception as exc:
                    print('Supabase write error (proveedores):', exc)

                # 2. Insertar orden de compra
                try:
                    com_supabase.insertar_registro('ordenes_proveedor', {
                        'id': nueva_orden['id'],
                        'proveedor_id': nueva_orden['proveedor_id'],
                        'usuario_id': None,
                        'fecha_recepcion': nueva_orden['fecha_recepcion'],
                        'costo_total': nueva_orden['costo_total'],
                        'archivado': nueva_orden['archivado']
                    })
                    for item in nueva_orden['productos']:
                        com_supabase.insertar_registro('item_ordenes_proveedor', {
                            'orden_id': nueva_orden['id'],
                            'producto_id': item['producto_id'],
                            'cantidad_recibida': item['cantidad_recibida'],
                            'fecha_vencimiento_lote': item['fecha_vencimiento_lote'] or None,
                            'costo_total': item['costo_total']
                        })
                except Exception as exc:
                    print('Supabase write error (ordenes):', exc)
                        
                # 3. Sincronizar stock o nuevos productos
                try:
                    for p_actualizar in productos_a_actualizar:
                        try:
                            # Intentamos actualizar por ID
                            com_supabase.actualizar_registro('productos', {'id': p_actualizar['id']}, {'stock': p_actualizar['stock']})
                        except Exception as inner_e:
                            # Fallback a nombre si hay problema con ID
                            print(f"Update by ID failed for {p_actualizar['name']}, trying by name...", inner_e)
                            com_supabase.actualizar_registro('productos', {'name': p_actualizar['name']}, {'stock': p_actualizar['stock']})
                    
                    for p_insertar in productos_a_insertar:
                        try:
                            com_supabase.insertar_registro('productos', p_insertar)
                        except Exception as inner_e:
                            print(f"Insert failed for {p_insertar['name']}, trying update...", inner_e)
                            com_supabase.actualizar_registro('productos', {'name': p_insertar['name']}, {'stock': p_insertar['stock']})
                except Exception as exc:
                    print('Supabase write error (productos stock):', exc)

            sincronizar_todo()
            self.send_json({"success": True, "total_costo": total_costo_orden, "orden": nueva_orden})
        else:
            self.send_error(404, "Not Found")

    def do_PUT(self):
        parsed_url = urlparse(self.path)
        path = parsed_url.path
        
        match = re.match(r'^/api/productos/(\d+)$', path)
        if match:
            prod_id = int(match.group(1))
            data = self.read_json_body()
            productos = leer_json(PROD_PATH)
            
            idx = next((i for i, p in enumerate(productos) if p['id'] == prod_id), None)
            
            if idx is not None:
                productos[idx]['name'] = data.get('name', productos[idx]['name'])
                productos[idx]['presentation'] = data.get('presentation', productos[idx]['presentation'])
                productos[idx]['category'] = data.get('category', productos[idx]['category'])
                productos[idx]['price'] = float(data.get('price', productos[idx]['price']))
                productos[idx]['dueDate'] = data.get('dueDate', productos[idx]['dueDate'])
                productos[idx]['type'] = data.get('type', productos[idx]['type'])
                if 'stock' in data:
                    productos[idx]['stock'] = int(data['stock'])
                    
                guardar_json(PROD_PATH, productos)
                if com_supabase.esta_configurado():
                    try:
                        com_supabase.actualizar_registro('productos', {'id': prod_id}, productos[idx])
                    except Exception:
                        pass
                sincronizar_todo()
                self.send_json(productos[idx])
            else:
                # Fallback: si no está en JSON pero sí en Supabase
                if com_supabase.esta_configurado():
                    try:
                        update_data = {}
                        if 'name' in data: update_data['name'] = data['name']
                        if 'price' in data: update_data['price'] = float(data['price'])
                        if 'stock' in data: update_data['stock'] = int(data['stock'])
                        if 'category' in data: update_data['category'] = data['category']
                        
                        com_supabase.actualizar_registro('productos', {'id': prod_id}, update_data)
                        sincronizar_todo()
                        self.send_json({"success": True, "message": "Updated in DB only"})
                        return
                    except Exception:
                        pass
                self.send_json({"error": "Producto no encontrado"}, 404)
        else:
            self.send_error(404, "Not Found")

    def do_DELETE(self):
        parsed_url = urlparse(self.path)
        path = parsed_url.path
        
        match = re.match(r'^/api/productos/(\d+)$', path)
        if match:
            prod_id = int(match.group(1))
            productos = leer_json(PROD_PATH)
            nuevos_prod = [p for p in productos if p['id'] != prod_id]
            
            encontrado_en_json = (len(productos) != len(nuevos_prod))
            
            if encontrado_en_json:
                guardar_json(PROD_PATH, nuevos_prod)
                
            if com_supabase.esta_configurado():
                try:
                    com_supabase.eliminar_registro('productos', {'id': prod_id})
                except Exception as e:
                    print("Error deleting from Supabase:", e)
                    
            if not encontrado_en_json and not com_supabase.esta_configurado():
                self.send_json({"error": "Producto no encontrado"}, 404)
                return
                
            sincronizar_todo()
            self.send_json({"success": True})
        else:
            self.send_error(404, "Not Found")

def run(port=None):
    sincronizar_todo()
    if port is None:
        port = int(os.getenv("PORT", "5000"))
    server_address = ('', port)
    httpd = HTTPServer(server_address, AbarrotesEleuterioRequestHandler)
    print(f"Servidor HTTP corriendo en http://localhost:{port}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
        httpd.server_close()

if __name__ == '__main__':
    run()
