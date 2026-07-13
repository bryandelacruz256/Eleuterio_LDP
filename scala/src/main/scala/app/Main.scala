package app

import app.modelos.{Producto, TransaccionVenta}
import app.servicios.ReporteServicio
import java.nio.file.{Paths, Files}
import java.nio.charset.StandardCharsets
import upickle.default._

object Main {
  def main(args: Array[String]): Unit = {
    println("=== Iniciando Procesador Analítico en Scala ===")

    // Definición de rutas relativas
    val rutaProductos = Paths.get("data", "entrada", "productos.json")
    val rutaVentas = Paths.get("data", "entrada", "ventas.json")
    val rutaSalida = Paths.get("data", "salida", "reporte_calculado.json")

    try {
      // 1. Leer y parsear productos
      if (!Files.exists(rutaProductos)) {
        println(s"Error: No existe el archivo de productos en $rutaProductos")
        System.exit(1)
      }
      val jsonProductos = new String(Files.readAllBytes(rutaProductos), StandardCharsets.UTF_8)
      val productos = read[List[Producto]](jsonProductos)
      println(s"Cargados ${productos.size} productos para análisis.")

      // 2. Leer y parsear ventas
      val ventas = if (Files.exists(rutaVentas)) {
        val jsonVentas = new String(Files.readAllBytes(rutaVentas), StandardCharsets.UTF_8)
        read[List[TransaccionVenta]](jsonVentas)
      } else {
        println("Aviso: No se encontró histórico de ventas, iniciando con lista vacía.")
        List.empty[TransaccionVenta]
      }
      println(s"Cargadas ${ventas.size} transacciones de venta para análisis.")

      // 3. Ejecutar cálculos funcionales
      val valorInventario = ReporteServicio.calcularValorInventario(productos)
      val bajoStock = ReporteServicio.obtenerProductosBajoStock(productos, umbral = 10)
      val ventasTotales = ReporteServicio.calcularVentasTotales(ventas)
      val ventasPorCat = ReporteServicio.calcularVentasPorCategoria(ventas, productos)

      // 4. Formatear salida en JSON
      val bajoStockJson = bajoStock.map(p =>
        ujson.Obj("id" -> p.id, "name" -> p.name, "stock" -> p.stock)
      )

      val categoriasJson = ventasPorCat.map { case (cat, total) =>
        cat -> ujson.Num(total)
      }

      val reporteConsolidado = ujson.Obj(
        "valor_total_inventario" -> ujson.Num(valorInventario),
        "ventas_totales_dia" -> ujson.Num(ventasTotales),
        "cantidad_ventas" -> ujson.Num(ventas.size),
        "productos_bajo_stock" -> ujson.Arr(bajoStockJson: _*),
        "ventas_por_categoria" -> ujson.Obj.from(categoriasJson)
      )

      // Asegurar existencia del directorio de salida
      Files.createDirectories(rutaSalida.getParent)

      // Escribir reporte de salida
      val jsonSalida = ujson.write(reporteConsolidado, indent = 2)
      Files.write(rutaSalida, jsonSalida.getBytes(StandardCharsets.UTF_8))

      println(s"Análisis completado exitosamente. Reporte escrito en $rutaSalida")
    } catch {
      case e: Exception =>
        println(s"Error durante el procesamiento del reporte: ${e.getMessage}")
        e.printStackTrace()
        System.exit(1)
    }
  }
}
