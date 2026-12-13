# Gramatica G = (V, T, S, P)
# Cada simbolo es un caracter y & representa la cadena vacia
import heapq

MAX_LARGO = 30        # largo maximo de las frases generadas
MAX_FORMAS = 300000   # tope de formas revisadas


def separar(texto):
    # "S, A, a" -> ['S', 'A', 'a']
    return list(dict.fromkeys(c for c in texto if c not in ", "))


def leer_produccion(texto):
    # "S->aSb|&" -> [('S','aSb'), ('S','')]
    if "->" not in texto:
        raise ValueError("Falta -> en la produccion")
    izq, der = texto.replace(" ", "").split("->", 1)
    return [(izq, d.replace("&", "")) for d in der.split("|")]


def validar(V, T, S, P):
    errores = []
    if any(c in "&|" for c in V):
        errores.append("& y | no se pueden usar como simbolos")
    if not set(T) <= set(V):
        errores.append("Todos los terminales deben estar en V")
    if S not in V or S in T:
        errores.append("S debe ser un no terminal de V")
    if not P:
        errores.append("No hay producciones")
    for izq, der in P:
        if not set(izq + der) <= set(V):
            errores.append(f"{izq}->{der or '&'} usa simbolos fuera de V")
        elif all(c in T for c in izq):
            errores.append(f"{izq}->{der or '&'} necesita un no terminal a la izquierda")
    return errores


def es_libre_contexto(T, P):
    return all(len(izq) == 1 and izq not in T for izq, _ in P)


def es_no_contractil(S, P):
    # ninguna regla acorta la cadena (se permite S->& si S no esta a la derecha)
    s_a_la_derecha = any(S in der for _, der in P)
    return all(len(der) >= len(izq) or (izq == S and der == "" and not s_a_la_derecha)
               for izq, der in P)


def pertenece_libre(frase, T, S, P):
    # deriva[A] = tramos (i, j) de la frase que se obtienen desde A
    n = len(frase)
    deriva = {izq: set() for izq, _ in P}
    cambio = True
    while cambio:
        cambio = False
        for A, der in P:
            for i in range(n + 1):
                pos = {i}
                for c in der:
                    if c in T:
                        pos = {p + 1 for p in pos if p < n and frase[p] == c}
                    else:
                        pos = {j for p in pos for (a, j) in deriva.get(c, ()) if a == p}
                nuevos = {(i, j) for j in pos} - deriva[A]
                if nuevos:
                    deriva[A] |= nuevos
                    cambio = True
    return (0, n) in deriva.get(S, ())


def derivar(forma, P, solo_izquierda, T):
    # formas que salen aplicando una regla
    if solo_izquierda:
        for i, c in enumerate(forma):
            if c not in T:
                for izq, der in P:
                    if izq == c:
                        yield forma[:i] + der + forma[i + 1:]
                return
    else:
        for izq, der in P:
            i = forma.find(izq)
            while i != -1:
                yield forma[:i] + der + forma[i + len(izq):]
                i = forma.find(izq, i + 1)


def pertenece(frase, V, T, S, P):
    # Devuelve True, False o None (no se pudo decidir)
    if not set(frase) <= set(T):
        return False
    if es_libre_contexto(T, P):
        return pertenece_libre(frase, T, S, P)

    exacto = es_no_contractil(S, P)
    limite = max(len(frase), 1) if exacto else len(frase) * 2 + 10
    vistas = {S}
    cola = [S]
    while cola:
        forma = cola.pop()
        if forma == frase:
            return True
        for nueva in derivar(forma, P, False, T):
            if len(nueva) <= limite and nueva not in vistas:
                vistas.add(nueva)
                cola.append(nueva)
        if len(vistas) > MAX_FORMAS:
            return None
    return False if exacto else None


def minimos(T, P):
    # menor cantidad de terminales que produce cada no terminal
    m = {}
    cambio = True
    while cambio:
        cambio = False
        for A, der in P:
            if all(c in T or c in m for c in der):
                largo = sum(1 if c in T else m[c] for c in der)
                if largo < m.get(A, 10**9):
                    m[A] = largo
                    cambio = True
    return m


def generar(V, T, S, P, cantidad=10):
    # Devuelve (frases, completo). completo=True si ya no existen mas
    libre = es_libre_contexto(T, P)
    m = minimos(T, P) if libre else {}
    frases = []
    vistas = {S}
    cola = [(len(S), S)]      # primero las formas mas cortas
    recortado = False
    while cola and len(frases) < cantidad:
        if len(vistas) > MAX_FORMAS:
            return frases, False
        _, forma = heapq.heappop(cola)
        if all(c in T for c in forma):
            frases.append(forma)
        for nueva in derivar(forma, P, libre, T):
            if nueva in vistas:
                continue
            if libre:
                if any(c not in T and c not in m for c in nueva):
                    continue          # ese camino nunca termina
                minimo = sum(1 if c in T else m[c] for c in nueva)
                largo_ok = minimo <= MAX_LARGO and len(nueva) <= 2 * MAX_LARGO
            else:
                largo_ok = len(nueva) <= MAX_LARGO
            if not largo_ok:
                recortado = True
                continue
            vistas.add(nueva)
            heapq.heappush(cola, (len(nueva), nueva))
    completo = not cola and not recortado
    return sorted(frases, key=lambda f: (len(f), f)), completo


# ---------- menu ----------

EJEMPLO = ("SBCabc", "abc", "S",
           ["S->aSBC|aBC", "CB->BC", "aB->ab", "bB->bb", "bC->bc", "cC->cc"])


def cargar_ejemplo():
    v, t, s, reglas = EJEMPLO
    P = [p for r in reglas for p in leer_produccion(r)]
    return separar(v), separar(t), s, P


def pedir_producciones():
    print("Producciones (ej: S->aSb|&). Linea vacia para terminar")
    P = []
    while True:
        linea = input("  > ").strip()
        if not linea:
            return P
        try:
            P += leer_produccion(linea)
        except ValueError as e:
            print(e)


def mostrar(V, T, S, P):
    print("V =", V)
    print("T =", T)
    print("S =", S)
    print("P =")
    for i, (izq, der) in enumerate(P, 1):
        print(f"  {i}. {izq} -> {der or '&'}")


def menu_gramatica():
    V, T, S, P = [], [], "", []
    while True:
        print("\n--- GRAMATICA ---")
        print("1. Vocabulario V     2. Terminales T     3. Simbolo inicial S")
        print("4. Escribir P        5. Agregar regla    6. Borrar regla")
        print("7. Ver gramatica     8. Validar frase    9. Generar 10 frases")
        print("10. Cargar ejemplo   0. Volver")
        op = input("Opcion: ").strip()
        if op == "0":
            return
        elif op == "1":
            V = separar(input("V: "))
        elif op == "2":
            T = separar(input("T: "))
        elif op == "3":
            S = input("S: ").strip()
        elif op == "4":
            P = pedir_producciones()
        elif op == "5":
            try:
                P += leer_produccion(input("Regla: "))
            except ValueError as e:
                print(e)
        elif op == "6":
            mostrar(V, T, S, P)
            n = input("Numero de la regla: ")
            if n.isdigit() and 1 <= int(n) <= len(P):
                P.pop(int(n) - 1)
        elif op == "7":
            mostrar(V, T, S, P)
        elif op == "10":
            V, T, S, P = cargar_ejemplo()
            mostrar(V, T, S, P)
        elif op in ("8", "9"):
            errores = validar(V, T, S, P)
            if errores:
                print("\n".join(errores))
            elif op == "8":
                frase = input("Frase (& = vacia): ").strip().replace("&", "")
                r = pertenece(frase, V, T, S, P)
                if r is None:
                    print("No se pudo determinar con los limites de busqueda")
                else:
                    print("SI pertenece" if r else "NO pertenece")
            else:
                frases, completo = generar(V, T, S, P)
                for i, f in enumerate(frases, 1):
                    print(f"{i}. {f or '&'}")
                if len(frases) < 10:
                    if completo:
                        print("Se llego al limite: la gramatica no genera mas frases")
                    else:
                        print("Se llego al limite de busqueda")
        else:
            print("Opcion no valida")
