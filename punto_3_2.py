"""Taller 2 -- La caja fuerte: elección de tamaños y envío del experimento (punto 3.2).

Uso:
    python punto_3_2.py --planear              # transpila y estima, sin enviar nada
    python punto_3_2.py --enviar --ronda 1     # ronda 1 (exploración): todos los tamaños en un solo trabajo
    python punto_3_2.py --planear --ronda 2    # ronda 2 (precisión): estima sin enviar
    python punto_3_2.py --enviar --ronda 2     # ronda 2: tamaños cerca del cruce del 80 %, en un solo trabajo
    python punto_3_2.py --planear --simulado   # igual que --planear, con la copia local de ibm_marrakesh
"""

import argparse
import json
import math
from qiskit.transpiler import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
from punto_2_1 import construir_caja
from punto_2_2 import circuito_descubrir

DISPOSITIVO = "ibm_marrakesh"          # el mismo del piloto, para comparar los tamaños
# ---- Decisiones del punto 3.2: tamaño n -> número de disparos ----
# Ronda 1 (exploración): tamaños de 4 a 64, 1000 disparos cada uno.
# Ronda 2 (precisión): la ronda 1 dio 82.6 % en n=4 y 71.6 % en n=8, así que el cruce del
# criterio (80 %) está entre 4 y 8. Se miden los tamaños intermedios con 4000 disparos cada uno.
DISPAROS_POR_RONDA = {
    "1": {4: 1000, 8: 1000, 12: 1000, 16: 1000, 24: 1000, 32: 1000, 48: 1000, 64: 1000},
    "2": {4: 4000, 5: 4000, 6: 4000, 7: 4000},
}
DISPAROS = DISPAROS_POR_RONDA["1"]      # se reemplaza en main() según --ronda
USO_PILOTO_S, DISPAROS_PILOTO = 2, 1000  # consumo medido en el punto 3.1
PRESUPUESTO_RESTANTE_S = 118             # antes de la ronda 1


def clave_impar(n):
    """Clave con los botones de índice impar conectados: {1, 3, 5, ...}."""
    return set(range(1, n + 1, 2))


def clave_en_bits(S, n):
    return "".join("1" if i in S else "0" for i in range(n, 0, -1))


def probabilidad_estimada(qc_t, target):
    """Producto de (1 - error) de cada operación del circuito transpilado (modelo simple de éxito)."""
    p = 1.0
    for inst in qc_t.data:
        nombre = inst.operation.name
        if nombre in ("barrier", "delay"):
            continue
        qubits = tuple(qc_t.find_bit(q).index for q in inst.qubits)
        propiedades = target[nombre].get(qubits) if nombre in target else None
        if propiedades is not None and propiedades.error is not None:
            p *= 1 - propiedades.error
    return p


def preparar(backend):
    pm = generate_preset_pass_manager(optimization_level=3, backend=backend, seed_transpiler=2026)
    filas = []
    for n, disparos in DISPAROS.items():
        S = clave_impar(n)
        qc_t = pm.run(circuito_descubrir(construir_caja(n, S)))
        ops = qc_t.count_ops()
        filas.append({"n": n, "clave": sorted(S), "bits": clave_en_bits(S, n), "disparos": disparos,
                      "cz": ops.get("cz", 0), "profundidad": qc_t.depth(),
                      "duracion_s": qc_t.estimate_duration(backend.target, unit="s"),
                      "p_estimada": probabilidad_estimada(qc_t, backend.target), "circuito": qc_t})
    return filas


def informe(filas):
    print(f"{'n':>4} {'cz':>5} {'prof.':>6} {'dur. (µs)':>10} {'p estimada':>11} {'disparos':>9} {'error est.':>11}")
    for f in filas:
        ee = math.sqrt(max(f["p_estimada"] * (1 - f["p_estimada"]), 1e-9) / f["disparos"])
        print(f"{f['n']:>4} {f['cz']:>5} {f['profundidad']:>6} {f['duracion_s'] * 1e6:>10.2f} "
              f"{f['p_estimada']:>11.1%} {f['disparos']:>9} {ee:>11.1%}")
    total = sum(f["disparos"] for f in filas)
    circuito = sum(f["disparos"] * f["duracion_s"] for f in filas)
    estimado = USO_PILOTO_S * total / DISPAROS_PILOTO + circuito
    print(f"disparos totales: {total};  tiempo de circuito: {circuito:.3f} s")
    print(f"uso de QPU estimado (escalando el piloto): {estimado:.1f} s  (quedaban {PRESUPUESTO_RESTANTE_S} s antes de la ronda 1)")


def main(argumentos):
    global DISPAROS
    DISPAROS = DISPAROS_POR_RONDA[argumentos.ronda or "1"]
    if argumentos.simulado:
        from qiskit_ibm_runtime.fake_provider import FakeMarrakesh
        backend = FakeMarrakesh()
    else:
        backend = QiskitRuntimeService().backend(DISPOSITIVO)
    print("dispositivo:", backend.name)
    filas = preparar(backend)
    informe(filas)
    if not argumentos.enviar:
        return

    if argumentos.simulado:                    # un simulador clásico no alcanza para muchos qubits con ruido
        filas = [f for f in filas if f["n"] <= 12]
        print("simulación local: solo n <= 12")
    trabajo = SamplerV2(mode=backend).run([(f["circuito"], None, f["disparos"]) for f in filas])
    print("trabajo:", trabajo.job_id())
    resultado = trabajo.result()
    salida = {"dispositivo": backend.name, "trabajo": trabajo.job_id(), "tamanos": []}
    for f, r in zip(filas, resultado):
        conteos = r.data.c.get_counts()
        aciertos = conteos.get(f["bits"], 0)
        print(f"n = {f['n']:>3}: {aciertos} de {f['disparos']} aciertos ({aciertos / f['disparos']:.1%})")
        salida["tamanos"].append({k: v for k, v in f.items() if k != "circuito"} | {"aciertos": aciertos})
    if not argumentos.simulado:
        print(f"uso de QPU reportado: {trabajo.usage()} s  (si sale 0: python punto_3_1.py --trabajo {trabajo.job_id()})")
    nombre = "resultados_3_2" + (f"_{argumentos.ronda}" if argumentos.ronda else "") + ("_simulado" if argumentos.simulado else "")
    with open(nombre + ".json", "w") as archivo:
        json.dump(salida, archivo, indent=2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--planear", action="store_true", help="solo transpilar y estimar")
    parser.add_argument("--enviar", action="store_true", help="enviar el trabajo")
    parser.add_argument("--simulado", action="store_true", help="usar la copia local de ibm_marrakesh")
    parser.add_argument("--ronda", default="", help="nombre de la ronda para el archivo de resultados (p. ej. 1 o 2)")
    main(parser.parse_args())
