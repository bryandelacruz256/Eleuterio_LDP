import os
from datetime import date
from integracion.motor_prolog import PrologEngine

class ComunicadorProlog:
    def __init__(self, hechos_path="prolog/hechos.pl", reglas_path="prolog/reglas.pl"):
        self.hechos_path = hechos_path
        self.reglas_path = reglas_path
        self.engine = None
        self.inicializar_motor()

    def inicializar_motor(self):
        """Carga hechos y reglas en el motor Prolog."""
        self.engine = PrologEngine()
        if os.path.exists(self.hechos_path):
            self.engine.consult_file(self.hechos_path)
        if os.path.exists(self.reglas_path):
            self.engine.consult_file(self.reglas_path)

    def sincronizar_hechos(self, productos, proveedores):
        """
        Regenera el archivo hechos.pl a partir de los datos dinámicos del sistema,
        asegurando que las consultas lógicas siempre se evalúen sobre datos actualizados.
        """
        lines = [
            "% Base de hechos de Abarrotes Eleuterio",
            "% Generado automáticamente por el adaptador Python-Prolog",
            ""
        ]

        # Escribir hechos de productos
        for p in productos:
            name_esc = p['name'].replace("'", "\\'")
            cat_esc = p['category'].replace("'", "\\'")
            due_date = p.get('dueDate') or "2099-12-31"
            p_type = p.get('type') or "no retornable"
            p_type_esc = p_type.replace("'", "\\'")
            presentation = p.get('presentation') or ""
            # Combinamos presentación en el nombre del hecho para simplificar
            fullName = f"{name_esc} {presentation}".strip()
            
            lines.append(
                f"producto({p['id']}, '{fullName}', '{cat_esc}', {p['stock']}, {p['price']}, '{due_date}', '{p_type_esc}')."
            )

        lines.append("")
        
        # Escribir hechos de proveedores
        for prov in proveedores:
            name_esc = prov['name'].replace("'", "\\'")
            cat_esc = prov['category'].replace("'", "\\'")
            gasto = prov.get('gasto', 0.0)
            rating = prov.get('rating', 5.0)
            lines.append(
                f"proveedor('{name_esc}', '{cat_esc}', {gasto}, {rating})."
            )

        # Crear carpeta si no existe
        os.makedirs(os.path.dirname(self.hechos_path), exist_ok=True)
        with open(self.hechos_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        # Recargar el motor para reflejar los nuevos hechos
        self.inicializar_motor()

    def evaluar_alerta_stock(self, product_id):
        """Determina el color del semáforo de stock (roja, naranja, verde)."""
        query_str = f"alerta_stock({product_id}, Alerta)."
        res = self.engine.query(query_str)
        if res:
            return res[0].get('Alerta', 'verde')
        return 'verde'

    def evaluar_alerta_vencimiento(self, product_id, hoy_str=None):
        """Determina el color de la alerta de vencimiento (roja, naranja, verde)."""
        if not hoy_str:
            hoy_str = date.today().strftime("%Y-%m-%d")
        query_str = f"alerta_vencimiento({product_id}, '{hoy_str}', Alerta)."
        res = self.engine.query(query_str)
        if res:
            return res[0].get('Alerta', 'verde')
        return 'verde'

    def evaluar_descuento(self, product_id, hoy_str=None):
        """Determina el porcentaje de descuento aplicable al producto."""
        if not hoy_str:
            hoy_str = date.today().strftime("%Y-%m-%d")
        query_str = f"calcular_descuento({product_id}, '{hoy_str}', Descuento)."
        res = self.engine.query(query_str)
        if res:
            try:
                return float(res[0].get('Descuento', 0))
            except ValueError:
                return 0.0
        return 0.0

    def puede_vender(self, product_id, cantidad):
        """Determina si hay suficiente stock disponible para realizar la venta."""
        query_str = f"puede_vender({product_id}, {cantidad})."
        res = self.engine.query(query_str)
        # Si la consulta devuelve soluciones (lista no vacía), la regla se satisface
        return len(res) > 0

    def obtener_proveedor_recomendado(self, categoria):
        """Busca el proveedor recomendado para una categoría en particular."""
        cat_esc = categoria.replace("'", "\\'")
        query_str = f"recomendar_proveedor('{cat_esc}', Proveedor)."
        res = self.engine.query(query_str)
        if res:
            # Retorna el primer proveedor recomendado encontrado
            return res[0].get('Proveedor')
        return None
