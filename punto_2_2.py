"""Taller 2 -- La caja fuerte: el decodificador en Qiskit (punto 2.2)."""

from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator


def circuito_descubrir(caja):
    """Circuito del decodificador para una puerta de consulta U_f sobre n + 1 qubits.

    Botones q_0, ..., q_{n-1} en |+>, aguja q_n en |->, una consulta,
    Hadamard en los botones y medición de los botones.
    """
    n = caja.num_qubits - 1
    qc = QuantumCircuit(n + 1, n)
    qc.x(n)                           # aguja: |0> -> |1>
    qc.h(range(n + 1))                # botones: |0> -> |+>;  aguja: |1> -> |->
    qc.barrier()
    qc.append(caja, range(n + 1))     # una sola consulta, como caja negra
    qc.barrier()
    qc.h(range(n))                    # botones: |+> -> |0>,  |-> -> |1>
    qc.measure(range(n), range(n))    # el qubit q_{i-1} se guarda en el bit i-1
    return qc


def descubrir(caja):
    """Devuelve la clave, como conjunto de índices entre 1 y n, con una consulta."""
    n = caja.num_qubits - 1
    qc = circuito_descubrir(caja)
    simulador = AerSimulator()        # simulador ideal, sin ruido
    resultado = simulador.run(transpile(qc, simulador), shots=1).result()
    (bits,) = resultado.get_counts().keys()      # p. ej. '0101': se lee de q_{n-1} a q_0
    return {i for i in range(1, n + 1) if bits[n - i] == "1"}


if __name__ == "__main__":
    from itertools import product
    from punto_2_1 import construir_caja

    caja = construir_caja(4, {1, 3})
    print("clave encontrada:", descubrir(caja))
    circuito_descubrir(caja).draw("mpl", filename="circuito_descubrir.png")

    # Todas las claves posibles para n = 1, ..., 5.
    for n in range(1, 6):
        aciertos = sum(descubrir(construir_caja(n, S)) == S
                       for s in product([0, 1], repeat=n)
                       for S in [{i + 1 for i in range(n) if s[i]}])
        print(f"n = {n}: {aciertos} de {2**n} claves recuperadas con una consulta")
