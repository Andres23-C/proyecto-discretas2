# Diseño del proyecto

Matemáticas Discretas II - Universidad del Valle
Profesor: Julián Andrés Rodas Laverde

## 1. Gramática

G = (V, T, S, P)

- V: vocabulario (terminales y no terminales)
- T: terminales, subconjunto de V
- S: símbolo inicial, pertenece a V - T
- P: reglas α → β, donde α tiene al menos un no terminal

Cada símbolo es un carácter y `&` es la cadena vacía.

### Ejemplo usado (a^n b^n c^n, n ≥ 1)

- V = {S, B, C, a, b, c}
- T = {a, b, c}
- Símbolo inicial: S
- P = { S → aSBC | aBC, CB → BC, aB → ab, bB → bb, bC → bc, cC → cc }

Es una gramática sensible al contexto (tipo 1). Derivación de `aabbcc`:

S ⇒ aSBC ⇒ aaBCBC ⇒ aaBBCC ⇒ aabBCC ⇒ aabbCC ⇒ aabbcC ⇒ aabbcc

### Ingreso y modificación
El menú permite ingresar V, T, S y P, y agregar o borrar reglas. Antes de usar la gramática se valida.

### Pertenencia
- **Libre de contexto (tipos 2 y 3):** se calcula, para cada no terminal, qué tramos de la frase puede generar, y se repite hasta que no haya cambios. La frase pertenece si S genera la frase completa.
- **Sensible al contexto (tipo 1):** búsqueda sobre las formas sentenciales. Como las reglas no acortan la cadena, se descartan las más largas que la frase.
- **Sin restricciones (tipo 0):** el problema es indecidible en general. Se busca con límites y, si no se encuentra, el programa responde que no pudo determinarlo.

En los tipos 1 y 0 también hay un tope de formas revisadas; si se supera, se informa que no se pudo determinar.

### Generación de frases
Se exploran las derivaciones empezando por las formas más cortas, hasta tener 10 frases distintas. Si la gramática genera menos, se indica que se llegó al límite. Las frases tienen máximo 30 símbolos.

## 2. Máquina de estados finita

Es una máquina de Mealy M = (Q, Σ, Γ, δ, λ, q0):

- **Q** = {q0, q1, ..., q35}. El estado qk significa un crédito de $100·k.
- **Σ** = {x, 100, 200, 500, 1000, 2000, 5000, 10000, y}
- **Γ** = {(0, d) : d ∈ D} ∪ {(1, 0)}, donde el primer valor indica si sale tinto y d es la devuelta.
- **D** = {0, 100, ..., 5000} ∪ {6500, 6600, ..., 9900} ∪ {10000}
- **q0**: estado inicial (sin dinero)

### Función de transición δ y de salida λ
Para un estado qk y una moneda o billete v:

| Caso | Siguiente estado | Salida |
|---|---|---|
| x | qk | (0, 0) |
| v, k < 35 y 100k+v < 3500 | q(k+v/100) | (0, 0) |
| v, k < 35 y 100k+v ≥ 3500 | q35 | (0, 100k+v−3500) |
| v, k = 35 | q35 | (0, v) |
| y, k < 35 | qk | (0, 0) |
| y, k = 35 | q0 | (1, 0) |

La devuelta se entrega apenas se completa el precio, por eso no se necesitan estados por encima de $3500.

### Valores de devuelta
- Al completar el pago: de $0 a $4900 y de $6500 a $9900.
- Si se ingresa dinero estando en q35, se regresa completo (100 a 10000).
- De $5100 a $6400 no es posible.

### Diagrama (resumen)

```mermaid
stateDiagram-v2
    [*] --> q0
    q0 --> q1 : 100
    q0 --> q10 : 1000
    q0 --> q35 : 5000 / 1500
    q10 --> q30 : 2000
    q30 --> q35 : 500 / 0
    q35 --> q35 : v / v
    q35 --> q0 : y / tinto
```

### Tabla completa
Cada celda es siguiente estado / devuelta. T = entrega tinto.

| Estado | x | 100 | 200 | 500 | 1000 | 2000 | 5000 | 10000 | y |
|---|---|---|---|---|---|---|---|---|---|
| q0 | q0/0 | q1/0 | q2/0 | q5/0 | q10/0 | q20/0 | q35/1500 | q35/6500 | q0/0 |
| q1 | q1/0 | q2/0 | q3/0 | q6/0 | q11/0 | q21/0 | q35/1600 | q35/6600 | q1/0 |
| q2 | q2/0 | q3/0 | q4/0 | q7/0 | q12/0 | q22/0 | q35/1700 | q35/6700 | q2/0 |
| q3 | q3/0 | q4/0 | q5/0 | q8/0 | q13/0 | q23/0 | q35/1800 | q35/6800 | q3/0 |
| q4 | q4/0 | q5/0 | q6/0 | q9/0 | q14/0 | q24/0 | q35/1900 | q35/6900 | q4/0 |
| q5 | q5/0 | q6/0 | q7/0 | q10/0 | q15/0 | q25/0 | q35/2000 | q35/7000 | q5/0 |
| q6 | q6/0 | q7/0 | q8/0 | q11/0 | q16/0 | q26/0 | q35/2100 | q35/7100 | q6/0 |
| q7 | q7/0 | q8/0 | q9/0 | q12/0 | q17/0 | q27/0 | q35/2200 | q35/7200 | q7/0 |
| q8 | q8/0 | q9/0 | q10/0 | q13/0 | q18/0 | q28/0 | q35/2300 | q35/7300 | q8/0 |
| q9 | q9/0 | q10/0 | q11/0 | q14/0 | q19/0 | q29/0 | q35/2400 | q35/7400 | q9/0 |
| q10 | q10/0 | q11/0 | q12/0 | q15/0 | q20/0 | q30/0 | q35/2500 | q35/7500 | q10/0 |
| q11 | q11/0 | q12/0 | q13/0 | q16/0 | q21/0 | q31/0 | q35/2600 | q35/7600 | q11/0 |
| q12 | q12/0 | q13/0 | q14/0 | q17/0 | q22/0 | q32/0 | q35/2700 | q35/7700 | q12/0 |
| q13 | q13/0 | q14/0 | q15/0 | q18/0 | q23/0 | q33/0 | q35/2800 | q35/7800 | q13/0 |
| q14 | q14/0 | q15/0 | q16/0 | q19/0 | q24/0 | q34/0 | q35/2900 | q35/7900 | q14/0 |
| q15 | q15/0 | q16/0 | q17/0 | q20/0 | q25/0 | q35/0 | q35/3000 | q35/8000 | q15/0 |
| q16 | q16/0 | q17/0 | q18/0 | q21/0 | q26/0 | q35/100 | q35/3100 | q35/8100 | q16/0 |
| q17 | q17/0 | q18/0 | q19/0 | q22/0 | q27/0 | q35/200 | q35/3200 | q35/8200 | q17/0 |
| q18 | q18/0 | q19/0 | q20/0 | q23/0 | q28/0 | q35/300 | q35/3300 | q35/8300 | q18/0 |
| q19 | q19/0 | q20/0 | q21/0 | q24/0 | q29/0 | q35/400 | q35/3400 | q35/8400 | q19/0 |
| q20 | q20/0 | q21/0 | q22/0 | q25/0 | q30/0 | q35/500 | q35/3500 | q35/8500 | q20/0 |
| q21 | q21/0 | q22/0 | q23/0 | q26/0 | q31/0 | q35/600 | q35/3600 | q35/8600 | q21/0 |
| q22 | q22/0 | q23/0 | q24/0 | q27/0 | q32/0 | q35/700 | q35/3700 | q35/8700 | q22/0 |
| q23 | q23/0 | q24/0 | q25/0 | q28/0 | q33/0 | q35/800 | q35/3800 | q35/8800 | q23/0 |
| q24 | q24/0 | q25/0 | q26/0 | q29/0 | q34/0 | q35/900 | q35/3900 | q35/8900 | q24/0 |
| q25 | q25/0 | q26/0 | q27/0 | q30/0 | q35/0 | q35/1000 | q35/4000 | q35/9000 | q25/0 |
| q26 | q26/0 | q27/0 | q28/0 | q31/0 | q35/100 | q35/1100 | q35/4100 | q35/9100 | q26/0 |
| q27 | q27/0 | q28/0 | q29/0 | q32/0 | q35/200 | q35/1200 | q35/4200 | q35/9200 | q27/0 |
| q28 | q28/0 | q29/0 | q30/0 | q33/0 | q35/300 | q35/1300 | q35/4300 | q35/9300 | q28/0 |
| q29 | q29/0 | q30/0 | q31/0 | q34/0 | q35/400 | q35/1400 | q35/4400 | q35/9400 | q29/0 |
| q30 | q30/0 | q31/0 | q32/0 | q35/0 | q35/500 | q35/1500 | q35/4500 | q35/9500 | q30/0 |
| q31 | q31/0 | q32/0 | q33/0 | q35/100 | q35/600 | q35/1600 | q35/4600 | q35/9600 | q31/0 |
| q32 | q32/0 | q33/0 | q34/0 | q35/200 | q35/700 | q35/1700 | q35/4700 | q35/9700 | q32/0 |
| q33 | q33/0 | q34/0 | q35/0 | q35/300 | q35/800 | q35/1800 | q35/4800 | q35/9800 | q33/0 |
| q34 | q34/0 | q35/0 | q35/100 | q35/400 | q35/900 | q35/1900 | q35/4900 | q35/9900 | q34/0 |
| q35 | q35/0 | q35/100 | q35/200 | q35/500 | q35/1000 | q35/2000 | q35/5000 | q35/10000 | q0/T |
