"""Taller 2 -- La caja fuerte: el codificador en Qiskit (punto 2.1)."""

from itertools import product
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from punto_1_2 import f


def construir_caja(n, S):
    """Puerta U_f de la caja con clave S, sobre n + 1 qubits.

    El botón i es el qubit q_{i-1} y la aguja es el qubit q_n.
    Cumple U_f |x>|b> = |x>|f(s, x, b)>.
    """
    c = QuantumCircuit(n + 1)
    for i in sorted(S):
        c.cx(i - 1, n)                # el botón i controla la aguja
    return c.to_gate(label="U_f")


def etiqueta(x, b):
    """Etiqueta de Qiskit del estado |x>|b>: se escribe de q_n a q_0."""
    return str(b) + "".join(str(xi) for xi in reversed(x))


def aplicar_caja(caja, x, b):
    """Aplica la puerta a |x>|b> y devuelve (x, aguja) del estado resultante."""
    n = len(x)
    c = QuantumCircuit(n + 1)
    c.append(caja, range(n + 1))
    final = Statevector.from_label(etiqueta(x, b)).evolve(c)
    (resultado,) = final.probabilities_dict().keys()   # un único estado de la base
    return [int(d) for d in reversed(resultado[1:])], int(resultado[0])


if __name__ == "__main__":
    n, S = 4, {1, 3}
    caja = construir_caja(n, S)

    # Ejemplo: se pulsa solo el botón 1, con las dos orientaciones iniciales.
    for b in (0, 1):
        print(f"x = (1, 0, 0, 0), b = {b}  ->", aplicar_caja(caja, [1, 0, 0, 0], b))

    # Todas las claves, entradas x y orientaciones b para n = 3.
    s_todas = list(product([0, 1], repeat=3))
    correcto = all(
        aplicar_caja(construir_caja(3, {i + 1 for i in range(3) if s[i]}), list(x), b) == (list(x), f(s, x, b))
        for s in s_todas for x in s_todas for b in (0, 1))
    print("n = 3: U_f|x>|b> = |x>|f(s,x,b)> para todo s, x, b:", correcto)

    # Superposición de "pulsar el botón 1" y "pulsar el botón 2", con la aguja arriba.
    entrada = (Statevector.from_label(etiqueta([1, 0, 0, 0], 0))
               + Statevector.from_label(etiqueta([0, 1, 0, 0], 0))) / 2 ** 0.5
    c = QuantumCircuit(n + 1)
    c.append(caja, range(n + 1))
    for estado, amplitud in entrada.evolve(c).to_dict().items():
        x = "".join(reversed(estado[1:]))
        print(f"  {amplitud.real:+.4f} |{x}>|{estado[0]}>")
