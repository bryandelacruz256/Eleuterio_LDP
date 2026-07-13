package app.servicios

import app.modelos.{Producto, TransaccionVenta, ItemVenta}

object ReporteServicio {

  /**
   * Calcula el valor total monetario del inventario actual.
   * Utiliza foldLeft para acumular la multiplicación de stock * precio de manera funcional inmutable.
   */
  def calcularValorInventario(productos: List[Producto]): Double = {
    productos.foldLeft(0.0)((acumulador, p) => acumulador + (p.stock * p.price))
  }

  /**
   * Filtra y obtiene los productos que se encuentran con stock por debajo del umbral crítico.
   * Utiliza filter.
   */
  def obtenerProductosBajoStock(productos: List[Producto], umbral: Int = 10): List[Producto] = {
    productos.filter(p => p.stock < umbral)
  }

  /**
   * Calcula la sumatoria total de las ventas realizadas.
   * Utiliza map y sum para procesar las transacciones de manera declarativa.
   */
  def calcularVentasTotales(ventas: List[TransaccionVenta]): Double = {
    ventas.map(_.total).sum
  }

  /**
   * Genera el desglose del total vendido agrupado por categoría de producto.
   * Utiliza flatMap, groupBy y map.
   */
  def calcularVentasPorCategoria(ventas: List[TransaccionVenta], productos: List[Producto]): Map[String, Double] = {
    // Mapa de rápido acceso de Id de producto a su categoría
    val mapaCategorias = productos.map(p => p.id -> p.category).toMap

    // Obtener todos los ítems de todas las ventas
    val todosLosItems: List[ItemVenta] = ventas.flatMap(_.productos)

    // Agrupar y sumar el subtotal por categoría
    todosLosItems
      .groupBy(item => mapaCategorias.getOrElse(item.id, "Abarrotes"))
      .map { case (categoria, items) =>
        val subtotal = items.foldLeft(0.0)((sum, item) => sum + (item.qty * item.price))
        categoria -> subtotal
      }
  }
}
