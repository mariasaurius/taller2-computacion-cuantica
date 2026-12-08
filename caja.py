"""Taller 2 -- La caja fuerte: orientación final de la aguja (punto 1.2)."""

from itertools import product


def secuencia_a_vector(secuencia, n):
    """Vector x de n bits de una secuencia de botones (punto 1.1).

    x[i-1] = 1 si el botón i aparece un número impar de veces, y 0 si no.
    """
    x = [0] * n
    for boton in secuencia:
        x[boton - 1] ^= 1      # cada aparición cambia la paridad del botón
    return x


def f(s, x, b):
    """Orientación final de la aguja (0 hacia arriba, 1 hacia abajo).

    s: vector indicador de la clave, x: vector de la secuencia,
    b: orientación inicial.  Calcula b xor (s_1 and x_1) xor ... xor (s_n and x_n).
    """
    resultado = b
    for s_i, x_i in zip(s, x):
        resultado ^= s_i & x_i   # el botón i gira la aguja solo si s_i = x_i = 1
    return resultado


if __name__ == "__main__":
    # Ejemplo de la figura: S = {1, 3}, se pulsa el botón 1, la aguja parte hacia arriba.
    s = [1, 0, 1, 0]
    x = secuencia_a_vector([1], 4)
    print("x =", x, " f(s, x, 0) =", f(s, x, 0))

    # Punto 1.1: (2,1,2,3) y (3,1) dan la misma orientación para toda clave y todo b.
    x1 = secuencia_a_vector([2, 1, 2, 3], 4)
    x2 = secuencia_a_vector([3, 1], 4)
    iguales = all(f(list(s), x1, b) == f(list(s), x2, b)
                  for s in product([0, 1], repeat=4) for b in (0, 1))
    print("x1 =", x1, " x2 =", x2, " equivalentes:", iguales)
