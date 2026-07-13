% Reglas de negocio de Abarrotes Eleuterio

% 1. Alertas de Stock (Semáforo)
% - roja: stock es 0
% - naranja: stock es menor o igual a 10
% - verde: stock es mayor a 10
alerta_stock(Id, roja) :-
    producto(Id, _, _, Stock, _, _, _),
    Stock =:= 0.

alerta_stock(Id, naranja) :-
    producto(Id, _, _, Stock, _, _, _),
    Stock > 0,
    Stock =< 10.

alerta_stock(Id, verde) :-
    producto(Id, _, _, Stock, _, _, _),
    Stock > 10.


% 2. Alertas de Vencimiento
% - roja: producto vencido (días restantes <= 0)
% - naranja: vence pronto (días restantes entre 1 y 30)
% - verde: vence a largo plazo (días restantes > 30)
alerta_vencimiento_dias(D, roja) :-
    D =< 0.

alerta_vencimiento_dias(D, naranja) :-
    D > 0,
    D =< 30.

alerta_vencimiento_dias(D, verde) :-
    D > 30.

alerta_vencimiento(Id, Hoy, Alerta) :-
    producto(Id, _, _, _, _, Venc, _),
    dias_restantes(Venc, Hoy, D),
    alerta_vencimiento_dias(D, Alerta).


% 3. Cálculo de Descuentos por Vencimiento Próximo
% - 15% de descuento si quedan de 1 a 7 días
% - 10% de descuento si quedan de 8 a 15 días
% - 0% de descuento en cualquier otro caso
calcular_descuento_dias(D, 15) :-
    D > 0,
    D =< 7.

calcular_descuento_dias(D, 10) :-
    D > 7,
    D =< 15.

calcular_descuento_dias(D, 0) :-
    D > 15.

calcular_descuento_dias(D, 0) :-
    D =< 0.

calcular_descuento(Id, Hoy, Descuento) :-
    producto(Id, _, _, _, _, Venc, _),
    dias_restantes(Venc, Hoy, D),
    calcular_descuento_dias(D, Descuento).


% 4. Validación de Ventas (Stock disponible)
puede_vender(Id, Cantidad) :-
    producto(Id, _, _, Stock, _, _, _),
    Stock >= Cantidad.


% 5. Recomendación de Proveedores
% Recomienda proveedores para una categoría que tengan un Rating >= 4.5
recomendar_proveedor(Categoria, Nombre) :-
    proveedor(Nombre, Categoria, _, Rating),
    Rating >= 4.5.
