"""Taller 2 -- La caja fuerte: comparación clásica (punto 3.4).

Uso:
    python punto_3_4.py            # mide, predice el umbral de latencia y lo comprueba con time.sleep
    python punto_3_4.py --rapido   # menos repeticiones, para ensayar

No usa IBM: corre todo en este computador. Las duraciones cuánticas por disparo y las
fracciones de aciertos son las del punto 3.3 (ibm_marrakesh).
"""

import argparse
import json
import platform
import statistics
import sys
import time
from punto_1_2 import f
from punto_1_3 import descubrir_clasico, crear_caja

# ---- Datos del punto 3.3: n -> (duración estimada por disparo en s, aciertos, disparos) ----
CUANTICO = {
    4: (2.96e-6, 3605, 4000), 5: (3.03e-6, 3383, 4000), 6: (3.03e-6, 3302, 4000),
    7: (3.34e-6, 3064, 4000), 8: (3.42e-6, 716, 1000), 12: (4.38e-6, 542, 1000),
    16: (4.97e-6, 463, 1000), 24: (6.86e-6, 109, 1000), 32: (9.89e-6, 4, 1000),
    48: (11.37e-6, 0, 1000), 64: (16.42e-6, 0, 1000),
}
ESPERAS = [1e-7, 1e-6, 1e-5, 1e-4, 1e-3]   # latencias d (s) que se ensayan con time.sleep


def clave_impar(n):
    return set(range(1, n + 1, 2))


def crear_caja_con_espera(S, n, d):
    """Igual que crear_caja del punto 1.3, pero cada consulta espera d segundos."""
    s = [1 if i in S else 0 for i in range(1, n + 1)]
    contador = [0]

    def consultar(x, b):
        contador[0] += 1
        time.sleep(d)            # latencia adicional de la consulta
        return f(s, x, b)

    return consultar, contador


def tiempo_por_apertura(n, consultar, repeticiones, rondas):
    """Mediana, sobre varias rondas, del tiempo medio de una apertura clásica.

    Mide solo la llamada a descubrir_clasico (las n consultas y la lógica del decodificador);
    la caja ya está construida y no se cuenta el arranque de Python.
    """
    medias = []
    for _ in range(rondas):
        inicio = time.perf_counter()
        for _ in range(repeticiones):
            descubrir_clasico(n, consultar)
        medias.append((time.perf_counter() - inicio) / repeticiones)
    return statistics.median(medias)


def main(argumentos):
    rondas = 3 if argumentos.rapido else 7
    print(f"Python {platform.python_version()} en {platform.system()} {platform.release()} "
          f"({platform.processor() or platform.machine()})")

    # 1. Sin espera: consultas, recuperación y tiempo por apertura.
    filas = []
    print(f"\n{'n':>4} {'consultas':>9} {'recupera':>9} {'clásico (µs)':>13} {'cuántico (µs)':>14} "
          f"{'aciertos Q':>11} {'d* (µs)':>9}")
    for n, (t_q, aciertos, disparos) in CUANTICO.items():
        S = clave_impar(n)
        consultar, contador = crear_caja(S, n)
        recupera = descubrir_clasico(n, consultar) == S
        consultas = contador[0]
        repeticiones = max(100, (2000 if argumentos.rapido else 20000) // n)
        t_c = tiempo_por_apertura(n, consultar, repeticiones, rondas)
        # Con latencia d, una apertura clásica tarda t_c + n d; supera a t_q cuando d > (t_q - t_c)/n.
        d_umbral = max(0.0, (t_q - t_c) / n)
        filas.append({"n": n, "consultas_clasicas": consultas, "recupera_clasico": recupera,
                      "t_clasico_s": t_c, "t_cuantico_s": t_q, "aciertos_cuanticos": aciertos,
                      "disparos": disparos, "d_umbral_s": d_umbral, "ensayos": {}})
        print(f"{n:>4} {consultas:>9} {str(recupera):>9} {t_c * 1e6:>13.2f} {t_q * 1e6:>14.2f} "
              f"{aciertos / disparos:>11.1%} {d_umbral * 1e6:>9.3f}")

    # 2. Con espera: comprobar el umbral con time.sleep(d) dentro de consultar.
    print("\nTiempo por apertura clásica con espera d (µs); * = supera el disparo cuántico")
    print(f"{'n':>4} " + " ".join(f"{'d=' + format(d, '.0e'):>12}" for d in ESPERAS) + f" {'menor d':>10}")
    for fila in filas:
        n, t_q = fila["n"], fila["t_cuantico_s"]
        S = clave_impar(n)
        celdas, menor = [], None
        for d in ESPERAS:
            consultar, _ = crear_caja_con_espera(S, n, d)
            t = tiempo_por_apertura(n, consultar, 3 if argumentos.rapido else 10, 3)
            cruza = t > t_q
            fila["ensayos"][f"{d:.0e}"] = {"t_s": t, "cruza": cruza}
            if cruza and menor is None:
                menor = d
            celdas.append(f"{t * 1e6:>11.1f}{'*' if cruza else ' '}")
        fila["menor_d_cruce_s"] = menor
        print(f"{n:>4} " + " ".join(celdas) + f" {format(menor, '.0e') if menor else '-':>10}")
        sys.stdout.flush()

    # 3. Resolución real de time.sleep en este computador.
    muestras = []
    for _ in range(200):
        inicio = time.perf_counter()
        time.sleep(1e-7)
        muestras.append(time.perf_counter() - inicio)
    piso = statistics.median(muestras)
    print(f"\ntime.sleep(1e-7) tarda en realidad {piso * 1e6:.1f} µs (mediana de 200)")

    with open("resultados_3_4.json", "w") as archivo:
        json.dump({"python": platform.python_version(), "sistema": platform.platform(),
                   "procesador": platform.processor(), "piso_sleep_s": piso, "tamanos": filas},
                  archivo, indent=2)
    print("resultados guardados en resultados_3_4.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rapido", action="store_true", help="menos repeticiones")
    main(parser.parse_args())
