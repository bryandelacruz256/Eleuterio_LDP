import os
import sys

# Agregar src al path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from integracion.motor_prolog import PrologEngine
from integracion.comunicador_prolog import ComunicadorProlog
from integracion.comunicador_scala import ComunicadorScala

def test_motor_prolog_puro():
    print("--- Test 1: Motor Prolog Puro ---")
    engine = PrologEngine()
    
    # Agregar hechos simples
    engine.add_rule("producto(1, 'Inca Cola', 'Bebidas', 42, 10.50, '2026-10-15', 'retornable').")
    engine.add_rule("producto(2, 'Frugo', 'Bebidas', 5, 1.50, '2026-06-01', 'no retornable').")
    
    # Agregar reglas
    engine.add_rule("alerta_stock(Id, roja) :- producto(Id, _, _, Stock, _, _, _), Stock =:= 0.")
    engine.add_rule("alerta_stock(Id, naranja) :- producto(Id, _, _, Stock, _, _, _), Stock > 0, Stock =< 10.")
    engine.add_rule("alerta_stock(Id, verde) :- producto(Id, _, _, Stock, _, _, _), Stock > 10.")
    engine.add_rule("puede_vender(Id, Cantidad) :- producto(Id, _, _, Stock, _, _, _), Stock >= Cantidad.")
    
    # Consultas
    res_stock1 = engine.query("alerta_stock(1, Alerta).")
    print("Alerta Producto 1 (Esperado: verde):", res_stock1)
    assert res_stock1 and res_stock1[0]['Alerta'] == 'verde', "Fallo alerta_stock(1)"

    res_stock2 = engine.query("alerta_stock(2, Alerta).")
    print("Alerta Producto 2 (Esperado: naranja):", res_stock2)
    assert res_stock2 and res_stock2[0]['Alerta'] == 'naranja', "Fallo alerta_stock(2)"

    res_vender1 = engine.query("puede_vender(1, 10).")
    print("¿Puede vender 10 unidades del Producto 1? (Esperado: Sí [soluciones > 0]):", res_vender1)
    assert len(res_vender1) > 0, "Fallo puede_vender(1, 10)"

    res_vender2 = engine.query("puede_vender(2, 10).")
    print("¿Puede vender 10 unidades del Producto 2? (Esperado: No [vacío]):", res_vender2)
    assert len(res_vender2) == 0, "Fallo puede_vender(2, 10)"

    # Test dias_restantes built-in
    res_dias = engine.query("dias_restantes('2026-06-10', '2026-06-03', D).")
    print("Días restantes entre 2026-06-10 y 2026-06-03 (Esperado: 7):", res_dias)
    assert res_dias and res_dias[0]['D'] == 7, "Fallo dias_restantes"

    print("Test de Motor Prolog Puro: OK\n")

def test_comunicadores_e_integracion():
    print("--- Test 2: Adaptadores de Integración ---")
    
    # Crear comunicadores apuntando a los archivos generados
    cp = ComunicadorProlog(hechos_path="prolog/hechos.pl", reglas_path="prolog/reglas.pl")
    
    # Probar alertas
    alerta_st1 = cp.evaluar_alerta_stock(1)
    print("Alerta stock Producto 1 en hechos.pl:", alerta_st1)
    
    descuento_p4 = cp.evaluar_descuento(4, "2026-05-10") # Yogurt Litro vence 2026-05-18, hoy es 2026-05-10, quedan 8 días
    print("Descuento Producto 4 el 2026-05-10 (Esperado: 10%):", descuento_p4)
    assert descuento_p4 == 10.0, "Fallo descuento en Integración Prolog"

    prov_rec = cp.obtener_proveedor_recomendado("Bebidas")
    print("Proveedor recomendado Bebidas (Esperado: Embotelladora Lindley):", prov_rec)
    assert prov_rec == 'Embotelladora Lindley', "Fallo recomendación de proveedor"

    # Probar adaptador Scala (simulación/ejecución)
    cs = ComunicadorScala()
    prod_mock = [{"id": 1, "name": "Test P1", "category": "Abarrotes", "stock": 4, "price": 5.0}]
    ventas_mock = [{"id": "1", "total": 20.0, "productos": [{"id": 1, "qty": 4, "price": 5.0}]}]
    
    reporte = cs.generar_reporte(prod_mock, ventas_mock)
    print("Reporte analítico generado:", reporte)
    assert reporte['valor_total_inventario'] == 20.0, "Fallo valor inventario Scala"
    assert len(reporte['productos_bajo_stock']) == 1, "Fallo filtro de stock Scala"

    print("Test de Adaptadores de Integración: OK\n")

if __name__ == "__main__":
    try:
        test_motor_prolog_puro()
        test_comunicadores_e_integracion()
        print("¡TODAS LAS PRUEBAS SE COMPLETARON CON ÉXITO!")
    except AssertionError as e:
        print("ERROR DE ASERCIÓN:", e)
        sys.exit(1)
    except Exception as e:
        print("ERROR INESPERADO:", e)
        sys.exit(1)
