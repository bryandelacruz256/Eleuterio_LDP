import os
import json

INITIAL_PRODUCTS = [
    {
        "id": 1,
        "name": "Inca Cola",
        "presentation": "3 litros retornable",
        "category": "Bebidas",
        "stock": 42,
        "price": 10.50,
        "dueDate": "2026-10-15",
        "type": "retornable",
        "img": "https://lh3.googleusercontent.com/aida-public/AB6AXuCSdyoT-pWaPag0pRUqTVjyMlYIdXIzPzzhoXsfG2JLfKPlbQ08vd3Ou77DoCalL0vk8OEJS47qpO3AVgwTBVz3qHSzH1gqMQD0RHPpIWQEhwxOaq-yP5hHIbqpbKl09Pj23-DIQ3XPEUJs4MNQ-lhwgjkRohCp-_663xiJqtxhE-G65whtGywBbaypraQKPfHneDzN-eN1D65yK07NqW_wWFf1s41UbTvIPH5vXg8cKnpY2BXxtf1aWVWi4hcyFu2nfzNX-Ds2on_U"
    },
    {
        "id": 2,
        "name": "Frugo",
        "presentation": "personal",
        "category": "Bebidas",
        "stock": 5,
        "price": 1.50,
        "dueDate": "2026-06-01",
        "type": "no retornable",
        "img": "https://lh3.googleusercontent.com/aida-public/AB6AXuB3pLoVfn_cHSGBAgLCawkMy9JF3RpoavMJXPq5bE8ekikGRPBw-hgvId76H2HYoI97_xtHbBWdaKnWdERXhZMLy4TLo9zDUAa0h27fZ6bQeHXR6AToMIccogByWEoB_I8g2jMY76vP4BnJRelFRDzTSG3WJ53wtI_D2WPkXeFgZr5gkn_AlS0VL3KzfPQtYT2k88Ci1rIKhwbaisYKy6GgOucKRUR-g3x3kHHc4RlXcG3G43038Fqgx0gquIa8-79CT5mhviWSnqLh"
    },
    {
        "id": 3,
        "name": "Cerveza Pilsen",
        "presentation": "botella",
        "category": "Bebidas alcoholicas",
        "stock": 120,
        "price": 6.50,
        "dueDate": "2026-12-31",
        "type": "vidrio retornable",
        "img": "https://lh3.googleusercontent.com/aida-public/AB6AXuGkVkKE_tfawwqwEkLX-lyRmdSXUCTFajYQOShvl7TNY262UdpLieZNgN9sXz1dUYIKGVhRhj5EEMJ8UYvUh8arGs1ct8MkPl0dGY1ZqXvEpOOkOeq5FwLRDdswjmBFO302bIyTw9v7DditPXHjYE20AROaQ7J2lKF7CIIAcnzzZoGbCMcFc6Wd7lsJH58R2cHWieLPptQaijka01eZRuIvn6XljFNwF4Ugts08BdrOxZZvd-Rk28hQ3SEp27WW_oI4-X8CeZk46s54"
    },
    {
        "id": 4,
        "name": "Yogurt",
        "presentation": "litro",
        "category": "Lacteos",
        "stock": 15,
        "price": 6.80,
        "dueDate": "2026-05-18",
        "type": "no retornable",
        "img": "https://lh3.googleusercontent.com/aida-public/AB6AXuCujcMaJvzpK3auTF3xe0sscuwFryBw5EvP0seUXe1Ju_OBxqbafAZqGARER-FNnJw_qpTt5mYP-kLBmGcJnP2ANYoKUB_rlJlxBrMd0rxnzPHBWx5cVplYG6QC1Zrz-_QfAz5jlvtYniSoU9ri1lqA5t6kq5u7LHyfaQOvKl1p7phDKer-X28gjU5u202eCJitPLhmnXYJuVIdUF5rfdvS2sP8vZtJQn5opeM1pGKGENUqTIWKnb09A2BJxeJAQO5sNgb6wwxvcJTL"
    },
    {
        "id": 5,
        "name": "Yogurt",
        "presentation": "medio litro",
        "category": "Lacteos",
        "stock": 0,
        "price": 3.50,
        "dueDate": "2026-05-10",
        "type": "no retornable",
        "img": "https://lh3.googleusercontent.com/aida-public/AB6AXuC1mh0Jx1RSSNoJX9cfmnxHdhJ5uuyS-SUH3G-1UTH397BNLUEXm8fv1lwLOBOGhzwlNePQoEmitg7KzSvNU32xu0pSA3J1utH_08B387W1zKcRrnNv7jJpIx7o0XQWKNtVHrXOlBwWZC9XI9E0Ho7D152uBg1qEcKXeXmYp4sBPjLa8Wij0_JKcvxIsn4WHOUk5CvgI6DqgeSK0kMR5Mbs4AkISLLl4cgCiL2mXi_gUYKSxSgwDreIfjtuBfx5DNCRdN9LpxkICK1B"
    },
    {
        "id": 6,
        "name": "Inca Cola",
        "presentation": "personal",
        "category": "Bebidas",
        "stock": 8,
        "price": 3.50,
        "dueDate": "2026-09-20",
        "type": "no retornable",
        "img": "https://lh3.googleusercontent.com/aida-public/AB6AXuC1mh0Jx1RSSNoJX9cfmnxHdhJ5uuyS-SUH3G-1UTH397BNLUEXm8fv1lwLOBOGhzwlNePQoEmitg7KzSvNU32xu0pSA3J1utH_08B387W1zKcRrnNv7jJpIx7o0XQWKNtVHrXOlBwWZC9XI9E0Ho7D152uBg1qEcKXeXmYp4sBPjLa8Wij0_JKcvxIsn4WHOUk5CvgI6DqgeSK0kMR5Mbs4AkISLLl4cgCiL2mXi_gUYKSxSgwDreIfjtuBfx5DNCRdN9LpxkICK1B"
    }
]

INITIAL_SUPPLIERS = [
    {"id": 1, "name": "Distribuidora Laive", "category": "Lacteos", "gasto": 8450.00, "rating": 4.8},
    {"id": 2, "name": "Alicorp S.A.A.", "category": "Abarrotes", "gasto": 12200.50, "rating": 4.6},
    {"id": 3, "name": "Backus & Johnston", "category": "Bebidas alcoholicas", "gasto": 5490.15, "rating": 4.7},
    {"id": 4, "name": "Embotelladora Lindley", "category": "Bebidas", "gasto": 3200.00, "rating": 4.9},
    {"id": 5, "name": "Distribuidora Gloria", "category": "Lacteos", "gasto": 4500.00, "rating": 4.2}
]

INITIAL_CATEGORIES = [
    {"id": 1, "nombre": "Bebidas", "nombre_norm": "bebidas", "activo": True},
    {"id": 2, "nombre": "Lacteos", "nombre_norm": "lacteos", "activo": True},
    {"id": 3, "nombre": "Bebidas alcoholicas", "nombre_norm": "bebidas alcoholicas", "activo": True},
    {"id": 4, "nombre": "Abarrotes", "nombre_norm": "abarrotes", "activo": True}
]

def inicializar_almacen_datos(data_dir="data", prolog_dir="prolog"):
    prod_path = os.path.join(data_dir, "productos.json")
    ventas_path = os.path.join(data_dir, "ventas.json")
    suppliers_path = os.path.join(data_dir, "proveedores.json")
    categories_path = os.path.join(data_dir, "categorias.json")
    orders_path = os.path.join(data_dir, "ordenes_proveedor.json")

    os.makedirs(data_dir, exist_ok=True)
    os.makedirs(prolog_dir, exist_ok=True)

    # 1. Crear productos.json si no existe
    if not os.path.exists(prod_path):
        with open(prod_path, "w", encoding="utf-8") as f:
            json.dump(INITIAL_PRODUCTS, f, indent=2)
        print(f"[Inicializador] Creado almacén inicial de productos en {prod_path}")

    # 2. Crear ventas.json si no existe
    if not os.path.exists(ventas_path):
        with open(ventas_path, "w", encoding="utf-8") as f:
            json.dump([], f, indent=2)
        print(f"[Inicializador] Creado historial de ventas vacío en {ventas_path}")

    # 3. Crear proveedores.json si no existe
    if not os.path.exists(suppliers_path):
        with open(suppliers_path, "w", encoding="utf-8") as f:
            json.dump(INITIAL_SUPPLIERS, f, indent=2)
        print(f"[Inicializador] Creado registro de proveedores en {suppliers_path}")

    # 4. Crear categorias.json si no existe
    if not os.path.exists(categories_path):
        with open(categories_path, "w", encoding="utf-8") as f:
            json.dump(INITIAL_CATEGORIES, f, indent=2)
        print(f"[Inicializador] Creado registro de categorías en {categories_path}")

    # 5. Crear ordenes de proveedor vacío si no existe
    if not os.path.exists(orders_path):
        with open(orders_path, "w", encoding="utf-8") as f:
            json.dump([], f, indent=2)
        print(f"[Inicializador] Creado registro de órdenes de proveedor en {orders_path}")

    # Cargar datos actuales
    with open(prod_path, "r", encoding="utf-8") as f:
        productos = json.load(f)
    with open(suppliers_path, "r", encoding="utf-8") as f:
        proveedores = json.load(f)

    # 6. Generar hechos.pl inicial en base a los datos actuales
    from integracion.comunicador_prolog import ComunicadorProlog
    com_prolog = ComunicadorProlog(
        hechos_path=os.path.join(prolog_dir, "hechos.pl"),
        reglas_path=os.path.join(prolog_dir, "reglas.pl")
    )
    com_prolog.sincronizar_hechos(productos, proveedores)
    print(f"[Inicializador] Base de hechos lógica sincronizada correctamente.")
