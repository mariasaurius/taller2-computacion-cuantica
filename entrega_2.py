"""Taller 2 -- La caja fuerte: prueba reproducible de la entrega de la sección 2.

Usa la misma clave para la estrategia clásica (punto 1.3) y la cuántica (punto 2.2),
comprueba que ambas la recuperan y cuenta las consultas de cada una.
"""

import random
from punto_1_3 import descubrir_clasico, crear_caja
from punto_2_1 import construir_caja
from punto_2_2 import circuito_descubrir, descubrir


def consultas_cuanticas(caja, ejecuciones=1):
    """Aplicaciones de la puerta U_f en el circuito del decodificador, por ejecución."""
    por_ejecucion = sum(1 for inst in circuito_descubrir(caja).data
                        if getattr(inst.operation, "label", None) == "U_f")
    return por_ejecucion * ejecuciones


def comparar(n, S):
    consultar, contador = crear_caja(S, n)            # caja clásica con la clave S
    clave_clasica = descubrir_clasico(n, consultar)
    caja = construir_caja(n, S)                       # caja cuántica con la misma clave
    clave_cuantica = descubrir(caja)
    print(f"n = {n}, clave S = {sorted(S)}")
    print(f"  clásica : {sorted(clave_clasica)}  recupera S: {clave_clasica == S}  consultas: {contador[0]}")
    print(f"  cuántica: {sorted(clave_cuantica)}  recupera S: {clave_cuantica == S}  consultas: {consultas_cuanticas(caja)}")


if __name__ == "__main__":
    comparar(4, {1, 3})                               # la caja de la figura

    generador = random.Random(2026)                   # semilla fija: la prueba es reproducible
    n = 10
    S = {i for i in range(1, n + 1) if generador.random() < 0.5}
    comparar(n, S)
