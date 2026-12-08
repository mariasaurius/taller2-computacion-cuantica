"""Taller 2 -- La caja fuerte: estrategia clásica (punto 1.3)."""

from itertools import product
from punto_1_2 import f


def descubrir_clasico(n, consultar):
    """Devuelve el conjunto de botones conectados usando n consultas.

    En la consulta i se pulsa solo el botón i con la aguja hacia arriba (b = 0);
    la respuesta es s_i, es decir, 1 si el botón i está conectado.
    """
    clave = set()
    for i in range(1, n + 1):
        x = [0] * n
        x[i - 1] = 1                  # pulsar solo el botón i
        if consultar(x, 0) == 1:      # la aguja terminó hacia abajo
            clave.add(i)
    return clave


def crear_caja(S, n):
    """Caja con clave S: devuelve la función consultar(x, b) y un contador de consultas."""
    s = [1 if i in S else 0 for i in range(1, n + 1)]
    contador = [0]

    def consultar(x, b):
        contador[0] += 1
        return f(s, x, b)

    return consultar, contador


if __name__ == "__main__":
    # Ejemplo de la figura: S = {1, 3} con n = 4.
    consultar, contador = crear_caja({1, 3}, 4)
    print("clave encontrada:", descubrir_clasico(4, consultar), " consultas:", contador[0])

    # Todas las claves posibles para n = 1, ..., 6.
    for n in range(1, 7):
        aciertos, consultas = 0, set()
        for s in product([0, 1], repeat=n):
            S = {i + 1 for i in range(n) if s[i]}
            consultar, contador = crear_caja(S, n)
            aciertos += descubrir_clasico(n, consultar) == S
            consultas.add(contador[0])
        print(f"n = {n}: {aciertos} de {2**n} claves recuperadas, consultas por clave: {consultas}")
