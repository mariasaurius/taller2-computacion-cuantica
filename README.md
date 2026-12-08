# La caja fuerte

Página interactiva del **Taller 2** de *Introducción a la Computación Cuántica*
(Universidad Nacional de Colombia, sede Medellín).

**Página:** <https://mariasaurius.github.io/taller2-computacion-cuantica/>

- **La caja:** configure la clave, pulse botones y vea girar la aguja. Con «Ocultar la clave» y
  «Cubrir la ventanilla» se juega como decodificador: consultar, deducir la clave y abrir.
- **El circuito (punto 1.2):** la fórmula $f(s,x,b)=b\oplus(s_1\wedge x_1)\oplus\cdots\oplus(s_n\wedge x_n)$
  como compuertas `and` y `xor`, con los bits de la caja y una animación de la cadena de `xor`.
- **¿Son equivalentes? (punto 1.1):** compara dos secuencias con todas las claves posibles.

`caja.py` tiene las funciones `secuencia_a_vector` y `f(s, x, b)` del punto 1.2, y `clasico.py` la estrategia clásica `descubrir_clasico(n, consultar)` del punto 1.3:

```bash
python caja.py
python clasico.py
```
