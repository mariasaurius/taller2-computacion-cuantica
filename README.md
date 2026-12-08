# La caja fuerte

Página interactiva y código del **Taller 2** de *Introducción a la Computación Cuántica*
(Universidad Nacional de Colombia, sede Medellín).

**Página:** <https://mariasaurius.github.io/taller2-computacion-cuantica/>

- **La caja:** configure la clave, pulse botones y vea girar la aguja. Con «Ocultar la clave» y
  «Cubrir la ventanilla» se juega como decodificador: consultar, deducir la clave y abrir.
- **El circuito (punto 1.2):** la fórmula $f(s,x,b)=b\oplus(s_1\wedge x_1)\oplus\cdots\oplus(s_n\wedge x_n)$
  como compuertas `and` y `xor`, con los bits de la caja y una animación de la cadena de `xor`.
- **¿Son equivalentes? (punto 1.1):** compara dos secuencias con todas las claves posibles.

## Código, por punto

| Archivo | Punto | Contenido |
|---|---|---|
| [`punto_1_2.py`](punto_1_2.py) | 1.2 | `secuencia_a_vector` y `f(s, x, b)` |
| [`punto_1_3.py`](punto_1_3.py) | 1.3 | estrategia clásica `descubrir_clasico(n, consultar)` y `crear_caja(S, n)` |
| [`punto_2_1.py`](punto_2_1.py) | 2.1 | codificador en Qiskit `construir_caja(n, S)` |

```bash
pip install qiskit          # solo para punto_2_1.py
python punto_1_2.py
python punto_1_3.py
python punto_2_1.py
```
