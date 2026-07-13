% Consultas de prueba para verificar las reglas en Prolog
% Para probar estas consultas, cargue hechos.pl y reglas.pl en su intérprete de Prolog.
% Comando: [hechos, reglas].

% 1. Consultar el estado de stock de todos los productos:
% ?- alerta_stock(Id, Alerta).
% X = 1, Alerta = verde
% X = 2, Alerta = naranja ...

% 2. Verificar qué productos tienen bajo stock (alerta roja o naranja):
% ?- alerta_stock(Id, roja); alerta_stock(Id, naranja).

% 3. Consultar si un producto tiene suficiente stock para una venta de 10 unidades:
% ?- puede_vender(1, 10). % true (Inca Cola 3L tiene stock 42)
% ?- puede_vender(5, 5).  % false (Yogurt Medio Litro tiene stock 0)

% 4. Consultar las alertas de vencimiento usando una fecha base (ej. '2026-06-03'):
% Nota: Asumiendo que la función de días restantes estuviera definida en Prolog o
% ingresando los días directamente para alerta_vencimiento_dias/2:
% ?- alerta_vencimiento_dias(5, Alerta).    % Alerta = naranja
% ?- alerta_vencimiento_dias(-2, Alerta).   % Alerta = roja
% ?- alerta_vencimiento_dias(40, Alerta).   % Alerta = verde

% 5. Consultar recomendaciones de proveedores para la categoría 'Bebidas':
% ?- recomendar_proveedor('Bebidas', Proveedor).
% Proveedor = 'Embotelladora Lindley'

% 6. Consultar recomendaciones de proveedores para la categoría 'Lacteos':
% ?- recomendar_proveedor('Lacteos', Proveedor).
% Proveedor = 'Distribuidora Laive'
