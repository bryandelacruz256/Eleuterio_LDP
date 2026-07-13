# Diseño e Implementación de un Sistema de Software Multilenguaje utilizando Scala, Prolog y Python para la Gestión de Abarrotes Eleuterio

## Resumen
El presente proyecto propone el diseño y desarrollo de un sistema de software que integra tres paradigmas de programación distintos mediante el uso de los lenguajes Scala, Prolog y Python. Scala es empleado para la lógica principal y el procesamiento funcional, Prolog para la gestión del conocimiento y razonamiento lógico, y Python como lenguaje de integración, orquestación del backend (API HTTP) y soporte para el procesamiento de datos. Además, se integra Supabase como base de datos en la nube (PostgreSQL) para persistir la información. Esta arquitectura multilenguaje permite aprovechar las fortalezas específicas de cada tecnología, promoviendo un sistema modular, extensible y eficiente orientado a la gestión de inventario, proveedores y ventas para el negocio Abarrotes Eleuterio. El proyecto se orienta a aplicaciones en el ámbito de la inteligencia artificial y los sistemas expertos empresariales.

**Palabras clave:** Programación multilenguaje, Scala, Prolog, Python, Supabase, Sistemas expertos, Gestión de inventario.

## Introducción
En el desarrollo moderno de software, la complejidad de los problemas exige el uso de múltiples paradigmas de programación. Ningún lenguaje, por sí solo, resulta óptimo para resolver todas las necesidades de un sistema complejo. En este contexto, la integración de lenguajes se presenta como una alternativa eficaz para maximizar el rendimiento, expresividad y mantenibilidad del software.

Este proyecto aborda la construcción de un sistema que combina programación funcional, lógica y scripting, utilizando Scala, Prolog y Python respectivamente. Además, se incorpora persistencia en la nube utilizando Supabase. La propuesta busca demostrar que una arquitectura multilenguaje adecuadamente estructurada puede mejorar la claridad del diseño y facilitar la resolución de problemas complejos, tanto analíticos como lógicos en el contexto de una tienda comercial.

## Objetivos

### Objetivo General
Diseñar e implementar un sistema de software multilenguaje que integre Scala, Prolog, Python y Supabase, aplicando principios de modularidad y separación de responsabilidades para la gestión eficiente de Abarrotes Eleuterio.

### Objetivos Específicos
- Implementar la lógica principal y analítica del sistema utilizando Scala para procesar volúmenes de datos financieros.
- Desarrollar un módulo de razonamiento lógico mediante Prolog para la toma de decisiones empresariales (evaluación de stock, alertas de vencimiento, descuentos).
- Utilizar Python como orquestador central (servidor HTTP), lenguaje de integración, y mediador con bases de datos relacionales en la nube (Supabase).
- Definir una estructura de carpetas clara y extensible para el proyecto.
- Establecer mecanismos de comunicación entre los distintos lenguajes mediante archivos compartidos JSON, APIs internas y procesos de sincronización automática.

## Alcance del Proyecto
El proyecto contempla:
- El diseño de la arquitectura del sistema.
- La definición de módulos independientes por lenguaje.
- La integración funcional entre Scala, Prolog, Python y la plataforma de base de datos Supabase.
- La creación de una interfaz de usuario web estática e interactiva para interactuar con la lógica del sistema.
- La documentación técnica del sistema.

No se contempla:
- La implementación de interfaces gráficas nativas complejas (se emplea interfaz web pura).
- El despliegue de componentes en arquitecturas de microservicios productivos de gran escala.

## Marco Teórico

### Scala
Lenguaje multiparadigma que combina programación funcional y orientada a objetos, ideal para sistemas concurrentes y escalables. Permite el procesamiento intensivo de colecciones y abstracción de datos.

### Prolog
Lenguaje declarativo basado en lógica de predicados, ampliamente utilizado en sistemas expertos, inferencia lógica y creación de reglas de negocio dinámicas basadas en hechos.

### Python
Lenguaje interpretado de alto nivel, empleado en este proyecto para la integración rápida de sistemas, exposición de la API REST, servir contenido web estático y manejar la persistencia de datos a bajo nivel.

### Supabase
Plataforma Backend-as-a-Service de código abierto fundamentada en PostgreSQL. Permite contar con una base de datos relacional robusta en la nube, garantizando que el sistema experto persistirá la información comercial de manera íntegra.

## Arquitectura del Sistema
El sistema se organiza en módulos independientes según el lenguaje utilizado, comunicándose entre sí mediante interfaces bien definidas.

- **Módulo Python**: Orquestador principal que gestiona datos de la UI, expone la API REST, se comunica bidireccionalmente con Supabase y sincroniza los hechos lógicos hacia Prolog, además de ejecutar la integración con Scala.
- **Módulo Prolog**: Módulo de razonamiento y sistema experto que contiene la base de conocimiento y evalúa reglas de inventario, descuentos por vencimiento y bloqueos lógicos antes de transacciones.
- **Módulo Scala**: Módulo analítico diseñado para compilarse como servicio funcional. Calcula el valor de inventario, balances y métricas de reportes de alta fidelidad.

## Estructura del Proyecto

```text
proyecto-software-multilenguaje/
│
├── data/                       # Archivos JSON locales de intercambio y persistencia local
│   ├── categorias.json
│   ├── ordenes_proveedor.json
│   ├── productos.json
│   ├── proveedores.json
│   ├── ventas.json
│   └── salida/
│       └── reporte_calculado.json
│
├── prolog/                     # Lógica declarativa y conocimiento experto
│   ├── consultas.pl
│   ├── hechos.pl
│   └── reglas.pl
│
├── python/                     # Orquestador e Integración Multilenguaje
│   ├── requirements.txt
│   └── src/
│       ├── main.py             # Servidor HTTP y enrutador de API principal
│       ├── config/
│       │   └── supabase_client.py
│       ├── integracion/
│       │   ├── comunicador_prolog.py
│       │   ├── comunicador_scala.py
│       │   ├── comunicador_supabase.py
│       │   └── motor_prolog.py
│       ├── static/             # Frontend web HTML/CSS/JS puro
│       │   ├── index.html
│       │   ├── css/
│       │   └── js/
│       └── utils/
│           ├── inicializador_datos.py
│           └── test_motores.py
│
├── scala/                      # Lógica funcional orientada a objetos (Analítica)
│   ├── build.sbt
│   └── src/main/scala/app/
│       ├── Main.scala
│       ├── modelos/
│       │   └── Producto.scala
│       └── servicios/
│           └── ReporteServicio.scala
│
├── sql/                        # Esquemas de Base de Datos para despliegue
│   └── supabase_schema.sql
│
├── README.md
└── .env
```

## Descripción de los Componentes

### Módulo Scala
Encargado de coordinar la ejecución general del sistema en el ámbito del análisis financiero y de rendimiento, aplicando la lógica de negocio orientada a procesamiento masivo de inventarios y métricas.

### Módulo Prolog
Contiene la base de conocimientos, hechos dinámicamente generados y reglas necesarias para realizar inferencias lógicas (ej. decidir si se detiene una venta por falta de stock o si se aplica un descuento especial de temporada).

### Módulo Python
Funciona como intermediario entre Scala, Prolog, Supabase y el Usuario (UI). Recibe las peticiones web de la tienda, valida la información, decide cuándo sincronizar la lógica, y ejecuta consultas remotoras hacia la base de datos central en la nube.

## Metodología de Desarrollo
Se adopta una metodología incremental, permitiendo implementar y probar cada módulo de manera independiente antes de su integración final, empezando por la API en Python, expandiendo al modelo analítico de Scala y al modelo deductivo en Prolog, para culminar integrando todo a Supabase.

## Instrucciones de Instalación y Ejecución Local

1. **Requisitos Previos:**
   - **Python 3.10 o superior.**
   - Opcional: Java JDK 17 o superior para compilar el módulo Scala nativamente (el sistema cuenta con un fallback/emulador funcional en Python de no contar con ello).

2. **Configuración del Entorno:**
   ```bash
   # Dentro de la raíz del proyecto
   copy .env.example .env
   # En Linux/macOS usar: cp .env.example .env
   ```
   Rellena el archivo `.env` con las credenciales correspondientes a tu clúster de Supabase (`SUPABASE_URL` y `SUPABASE_SERVICE_KEY`) para asegurar la conectividad con la nube.

3. **Instalación de Dependencias Python:**
   ```bash
   pip install -r python/requirements.txt
   ```

4. **Levantando el Servidor de Orquestación:**
   ```bash
   # Ejecuta el archivo principal (desde la raíz)
   python python/src/main.py
   ```

5. **Acceso a la Interfaz de Usuario:**
   - Ingresa en el navegador de tu preferencia: `http://localhost:5000`
   - **Correo de acceso:** admin@eleuterio.com
   - **Contraseña:** admin123

## Equipo de Desarrollo
* **Connery Diaz** - Product Owner
* **Carlos Atahua** - Scrum Master
* **Ricardo De La Cruz** - Desarrollador

## Conclusiones
El uso de una arquitectura multilenguaje permite aprovechar las fortalezas particulares de cada paradigma de programación. La correcta estructuración del proyecto facilita la integración, el mantenimiento y la escalabilidad del sistema, permitiendo que Python sirva de amalgama para unir bases de datos ultra modernas (Supabase) con la abstracción lógica formal de Prolog y la velocidad analítica de Scala. Este proyecto demuestra plenamente la viabilidad técnica de este enfoque para aplicaciones académicas, de investigación y empresariales.

## Referencias
- Bratko, I. *Prolog Programming for Artificial Intelligence.*
- Odersky, M. *Programming in Scala.*
- Lutz, M. *Learning Python.*
- Supabase Documentation. *https://supabase.com/docs*
