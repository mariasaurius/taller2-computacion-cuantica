"""Taller 2 -- La caja fuerte: prueba piloto en hardware cuántico de IBM (punto 3.1).

Uso:
    python punto_3_1.py --simulado    # ensayo local con un simulador con ruido (no gasta QPU)
    python punto_3_1.py               # ejecución en un procesador cuántico de IBM
    python punto_3_1.py --trabajo ID  # consultar el uso de QPU de un trabajo ya ejecutado

Antes de la ejecución real hay que guardar una sola vez la cuenta de IBM Quantum en el
propio computador (el token no se escribe en este archivo):
    from qiskit_ibm_runtime import QiskitRuntimeService
    QiskitRuntimeService.save_account(channel="ibm_quantum_platform", token="...", instance="...")
"""

import argparse
import json
from qiskit.transpiler import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
from punto_2_1 import construir_caja
from punto_2_2 import circuito_descubrir

# ---- Decisiones de la prueba piloto (se fijan ANTES de enviar el trabajo) ----
CRITERIO = 0.80      # fracción mínima de aciertos que se considera satisfactoria
DISPAROS = 1000      # cada disparo es un intento de apertura
N, S = 4, {1, 3}     # la caja de la figura


def clave_en_bits(S, n):
    """Cadena que Qiskit reporta cuando se mide la clave S (se lee de q_{n-1} a q_0)."""
    return "".join("1" if i in S else "0" for i in range(n, 0, -1))


def main(simulado):
    if simulado:
        from qiskit_ibm_runtime.fake_provider import FakeTorino
        backend = FakeTorino()                     # copia local del ruido de un dispositivo real
    else:
        servicio = QiskitRuntimeService()
        backend = servicio.least_busy(operational=True, simulator=False, min_num_qubits=N + 1)
    print("dispositivo:", backend.name)

    qc = circuito_descubrir(construir_caja(N, S))
    pm = generate_preset_pass_manager(optimization_level=1, backend=backend)
    qc_t = pm.run(qc)                              # circuito traducido a las puertas del dispositivo
    fisicos = qc_t.layout.final_index_layout()[: N + 1]
    print("qubits físicos usados (q_0, ..., q_n):", fisicos)
    duracion = qc_t.estimate_duration(backend.target, unit="s")
    print(f"puertas tras transpilar: {dict(qc_t.count_ops())}, profundidad: {qc_t.depth()}")
    print(f"duración estimada por disparo: {duracion * 1e6:.2f} µs;  x {DISPAROS} disparos: {duracion * DISPAROS:.4f} s")

    trabajo = SamplerV2(mode=backend).run([qc_t], shots=DISPAROS)
    print("trabajo:", trabajo.job_id())
    conteos = trabajo.result()[0].data.c.get_counts()

    objetivo = clave_en_bits(S, N)
    aciertos = conteos.get(objetivo, 0)
    fraccion = aciertos / DISPAROS
    print(f"clave {sorted(S)} -> bits {objetivo}: {aciertos} de {DISPAROS} aciertos ({fraccion:.1%})")
    print(f"criterio {CRITERIO:.0%}:", "cumplido" if fraccion >= CRITERIO else "no cumplido")
    print("resultados más frecuentes:", sorted(conteos.items(), key=lambda kv: -kv[1])[:5])

    uso = None
    if not simulado:
        uso = trabajo.usage()                      # segundos de QPU que IBM cobra al presupuesto
        print(f"uso de QPU reportado: {uso} s  (si sale 0, consultar luego con --trabajo {trabajo.job_id()})")

    with open("resultados_3_1" + ("_simulado" if simulado else "") + ".json", "w") as archivo:
        json.dump({"dispositivo": backend.name, "trabajo": trabajo.job_id(), "n": N, "clave": sorted(S),
                   "disparos": DISPAROS, "criterio": CRITERIO, "aciertos": aciertos,
                   "qubits_fisicos": fisicos, "duracion_por_disparo_s": duracion, "uso_qpu_s": uso,
                   "conteos": conteos},
                  archivo, indent=2)


def consultar_uso(id_trabajo):
    """Uso de QPU de un trabajo ya ejecutado (no envía nada nuevo ni gasta presupuesto)."""
    trabajo = QiskitRuntimeService().job(id_trabajo)
    metricas = trabajo.metrics()
    print("trabajo:", id_trabajo, " estado:", trabajo.status(), " dispositivo:", trabajo.backend().name)
    print("uso de QPU (usage):", trabajo.usage(), "s")
    print("métricas de uso:", metricas.get("usage"))
    print("tiempos:", metricas.get("timestamps"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--simulado", action="store_true", help="usar un simulador con ruido local")
    parser.add_argument("--trabajo", help="consultar el uso de QPU de un trabajo ya ejecutado")
    argumentos = parser.parse_args()
    if argumentos.trabajo:
        consultar_uso(argumentos.trabajo)
    else:
        main(argumentos.simulado)
