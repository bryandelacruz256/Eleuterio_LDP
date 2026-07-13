package app.modelos

import upickle.default.{ReadWriter => RW, macroRW}

case class Producto(
  id: Long,
  name: String,
  category: String,
  stock: Int,
  price: Double,
  dueDate: String,
  presentation: Option[String] = None,
  `type`: Option[String] = None
)

object Producto {
  implicit val rw: RW[Producto] = macroRW
}

case class ItemVenta(
  id: Long,
  name: String,
  qty: Int,
  price: Double
)

object ItemVenta {
  implicit val rw: RW[ItemVenta] = macroRW
}

case class TransaccionVenta(
  id: String,
  fecha: String,
  productos: List[ItemVenta],
  total: Double
)

object TransaccionVenta {
  implicit val rw: RW[TransaccionVenta] = macroRW
}
