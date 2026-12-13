# python pruebas.py
from gramatica import *
from maquina import transicion, FINAL


def G(v, t, *reglas):
    return separar(v), separar(t), "S", [p for r in reglas for p in leer_produccion(r)]


# sensible al contexto: a^n b^n c^n
g = cargar_ejemplo()
assert pertenece("aabbcc", *g) and not pertenece("aabbc", *g)
assert generar(*g)[0] == ["a" * n + "b" * n + "c" * n for n in range(1, 11)]

# libre de contexto con cadena vacia
g = G("Sab", "ab", "S->aSb|&")
assert pertenece("", *g) and pertenece("aaabbb", *g) and not pertenece("abab", *g)
assert len(generar(*g)[0]) == 10

# recursion por la izquierda y reglas unitarias
g = G("SAa", "a", "S->Sa|A", "A->S|a")
assert pertenece("aaaa", *g) and not pertenece("", *g)

# lenguaje finito: debe avisar el limite
assert generar(*G("Sab", "ab", "S->a|b|ab")) == (["a", "b", "ab"], True)


# maquina
def correr(*entradas):
    q, salidas = 0, []
    for e in entradas:
        q, tinto, dev = transicion(q, e)
        salidas.append((tinto, dev))
    return q, salidas


assert correr("2000", "1000", "500", "y") == (0, [(0, 0), (0, 0), (0, 0), (1, 0)])
assert correr("10000") == (FINAL, [(0, 6500)])
assert correr("1000", "y")[0] == 10
assert correr("5000", "10000")[1][-1] == (0, 10000)
print("Todo bien")
