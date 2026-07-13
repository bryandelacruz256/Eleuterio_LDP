-- ============================================================
-- ABARROTES ELEUTERIO — Base de Datos PostgreSQL (Supabase)
-- Versión adaptada completa con tablas de inventario, proveedores, ventas y órdenes
-- ============================================================

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

CREATE TABLE IF NOT EXISTS categorias (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    nombre_norm VARCHAR(100) NOT NULL UNIQUE,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS productos (
    id BIGINT PRIMARY KEY,
    categoria_id INTEGER REFERENCES categorias(id) ON DELETE SET NULL,
    name TEXT NOT NULL,
    presentation TEXT,
    category TEXT,
    stock INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    price NUMERIC(12,2) NOT NULL DEFAULT 0 CHECK (price >= 0),
    "dueDate" DATE,
    "type" TEXT,
    img TEXT,
    "alertaStock" TEXT,
    "alertaVencimiento" TEXT,
    "descuentoProlog" NUMERIC(6,2) NOT NULL DEFAULT 0 CHECK ("descuentoProlog" >= 0),
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    contador_ventas INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_productos_category ON productos(category);
CREATE INDEX IF NOT EXISTS idx_productos_nombre ON productos USING GIN (to_tsvector('spanish', name));
CREATE INDEX IF NOT EXISTS idx_productos_categoria_id ON productos(categoria_id);
CREATE INDEX IF NOT EXISTS idx_productos_activo ON productos(activo);

CREATE TABLE IF NOT EXISTS lote_productos (
    id SERIAL PRIMARY KEY,
    producto_id BIGINT NOT NULL REFERENCES productos(id) ON DELETE CASCADE,
    cantidad INTEGER NOT NULL DEFAULT 0 CHECK (cantidad >= 0),
    fecha_venc DATE,
    costo_unitario NUMERIC(10,2),
    creado_en TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_lote_productos_producto ON lote_productos(producto_id);
CREATE INDEX IF NOT EXISTS idx_lote_productos_fecha_venc ON lote_productos(fecha_venc);

CREATE TABLE IF NOT EXISTS usuarios (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    nombre VARCHAR(100) NOT NULL DEFAULT 'Don Eleuterio',
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    ultimo_acceso TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS ventas (
    id TEXT PRIMARY KEY,
    fecha DATE,
    productos JSONB,
    total NUMERIC(14,2) NOT NULL DEFAULT 0,
    metadata JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_ventas_fecha ON ventas(fecha);

CREATE TABLE IF NOT EXISTS venta_items (
    id SERIAL PRIMARY KEY,
    venta_id TEXT NOT NULL REFERENCES ventas(id) ON DELETE CASCADE,
    producto_id BIGINT NOT NULL REFERENCES productos(id),
    cantidad INTEGER NOT NULL CHECK (cantidad > 0),
    precio_unitario NUMERIC(10,2) NOT NULL,
    subtotal NUMERIC(10,2) NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_venta_items_venta ON venta_items(venta_id);
CREATE INDEX IF NOT EXISTS idx_venta_items_producto ON venta_items(producto_id);

CREATE TABLE IF NOT EXISTS proveedores (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    category TEXT,
    gasto NUMERIC(14,2) DEFAULT 0,
    rating NUMERIC(3,2),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_proveedores_category ON proveedores(category);

CREATE TABLE IF NOT EXISTS ordenes_proveedor (
    id SERIAL PRIMARY KEY,
    proveedor_id BIGINT REFERENCES proveedores(id),
    usuario_id INTEGER REFERENCES usuarios(id),
    fecha_recepcion DATE NOT NULL DEFAULT CURRENT_DATE,
    costo_total NUMERIC(10,2) NOT NULL DEFAULT 0 CHECK (costo_total >= 0),
    archivado BOOLEAN NOT NULL DEFAULT FALSE,
    creado_en TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_ordenes_proveedor_fecha ON ordenes_proveedor(fecha_recepcion);
CREATE INDEX IF NOT EXISTS idx_ordenes_proveedor_proveedor ON ordenes_proveedor(proveedor_id);

CREATE TABLE IF NOT EXISTS item_ordenes_proveedor (
    id SERIAL PRIMARY KEY,
    orden_id INTEGER NOT NULL REFERENCES ordenes_proveedor(id) ON DELETE CASCADE,
    producto_id BIGINT NOT NULL REFERENCES productos(id),
    cantidad_recibida INTEGER NOT NULL CHECK (cantidad_recibida > 0),
    fecha_vencimiento_lote DATE,
    costo_total NUMERIC(10,2) NOT NULL CHECK (costo_total > 0)
);

CREATE INDEX IF NOT EXISTS idx_item_ordenes_proveedor ON item_ordenes_proveedor(orden_id);

CREATE OR REPLACE FUNCTION normalizar_texto(texto TEXT)
RETURNS TEXT AS $$
BEGIN
    RETURN lower(
        translate(texto,
            'áéíóúÁÉÍÓÚàèìòùÀÈÌÒÙäëïöüÄËÏÖÜâêîôûÂÊÎÔÛñÑ',
            'aeiouAEIOUaeiouAEIOUaeiouAEIOUaeiouAEIOUnN'
        )
    );
END;
$$ LANGUAGE plpgsql IMMUTABLE;

CREATE OR REPLACE FUNCTION trigger_set_timestamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS productos_set_timestamp ON productos;
CREATE TRIGGER productos_set_timestamp
BEFORE UPDATE ON productos
FOR EACH ROW
EXECUTE FUNCTION trigger_set_timestamp();

DROP TRIGGER IF EXISTS proveedores_set_timestamp ON proveedores;
CREATE TRIGGER proveedores_set_timestamp
BEFORE UPDATE ON proveedores
FOR EACH ROW
EXECUTE FUNCTION trigger_set_timestamp();

CREATE OR REPLACE FUNCTION generar_numero_boleta()
RETURNS VARCHAR AS $$
DECLARE
    v_ultimo INTEGER;
    v_nuevo VARCHAR(20);
BEGIN
    SELECT COALESCE(MAX(
        CAST(SUBSTRING(numero_boleta FROM 6) AS INTEGER)
    ), 524000)
    INTO v_ultimo
    FROM ventas
    WHERE numero_boleta LIKE 'B002-%';

    v_nuevo := 'B002-' || LPAD((v_ultimo + 1)::TEXT, 6, '0');
    RETURN v_nuevo;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE VIEW vista_productos_inventario AS
SELECT
    p.id,
    p.name AS nombre,
    p.presentation AS presentacion,
    p."type" AS tipo,
    c.nombre AS categoria,
    p.stock AS stock_actual,
    p.stock AS stock_minimo,
    p.price AS precio,
    p.img AS imagen_url,
    p.contador_ventas,
    p.activo,
    (SELECT MIN(l.fecha_venc)
     FROM lote_productos l
     WHERE l.producto_id = p.id AND l.cantidad > 0 AND l.fecha_venc IS NOT NULL
    ) AS fecha_vencimiento,
    CASE
        WHEN p.stock = 0 THEN 'AGOTADO'
        WHEN p.stock <= 10 THEN 'CRITICO'
        ELSE 'OK'
    END AS estado_stock
FROM productos p
LEFT JOIN categorias c ON p.categoria_id = c.id
WHERE p.activo = TRUE
ORDER BY p.name;

CREATE OR REPLACE VIEW vista_gastos_proveedor_mes AS
SELECT
    pr.name AS proveedor,
    COUNT(op.id) AS total_ordenes,
    COALESCE(SUM(op.costo_total), 0) AS gasto_mensual
FROM proveedores pr
LEFT JOIN ordenes_proveedor op ON pr.id = op.proveedor_id
    AND DATE_TRUNC('month', op.fecha_recepcion) = DATE_TRUNC('month', CURRENT_DATE)
WHERE pr.name IS NOT NULL
GROUP BY pr.id, pr.name
ORDER BY gasto_mensual DESC;

ALTER TABLE categorias            ENABLE ROW LEVEL SECURITY;
ALTER TABLE productos             ENABLE ROW LEVEL SECURITY;
ALTER TABLE lote_productos        ENABLE ROW LEVEL SECURITY;
ALTER TABLE usuarios              ENABLE ROW LEVEL SECURITY;
ALTER TABLE ventas                ENABLE ROW LEVEL SECURITY;
ALTER TABLE venta_items           ENABLE ROW LEVEL SECURITY;
ALTER TABLE proveedores           ENABLE ROW LEVEL SECURITY;
ALTER TABLE ordenes_proveedor     ENABLE ROW LEVEL SECURITY;
ALTER TABLE item_ordenes_proveedor ENABLE ROW LEVEL SECURITY;

DO $$ BEGIN
    CREATE POLICY service_role_all_categorias ON categorias FOR ALL USING (true) WITH CHECK (true);
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
    CREATE POLICY service_role_all_productos ON productos FOR ALL USING (true) WITH CHECK (true);
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
    CREATE POLICY service_role_all_lote_productos ON lote_productos FOR ALL USING (true) WITH CHECK (true);
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
    CREATE POLICY service_role_all_usuarios ON usuarios FOR ALL USING (true) WITH CHECK (true);
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
    CREATE POLICY service_role_all_ventas ON ventas FOR ALL USING (true) WITH CHECK (true);
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
    CREATE POLICY service_role_all_venta_items ON venta_items FOR ALL USING (true) WITH CHECK (true);
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
    CREATE POLICY service_role_all_proveedores ON proveedores FOR ALL USING (true) WITH CHECK (true);
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
    CREATE POLICY service_role_all_ordenes_proveedor ON ordenes_proveedor FOR ALL USING (true) WITH CHECK (true);
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
    CREATE POLICY service_role_all_item_ordenes_proveedor ON item_ordenes_proveedor FOR ALL USING (true) WITH CHECK (true);
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

GRANT USAGE ON SCHEMA public TO service_role;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO service_role;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO service_role;
