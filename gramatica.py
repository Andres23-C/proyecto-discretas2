import heapq

MAX_LARGO, MAX_FORMAS = 30, 300000
EJEMPLO = ("SBCabc", "abc", "S", ["S->aSBC|aBC", "CB->BC", "aB->ab", "bB->bb", "bC->bc", "cC->cc"])

# --- 1. Entrada y validacion ---
def separar(texto):
    return list(dict.fromkeys(c for c in texto if c not in ", "))

def leer_produccion(texto):
    if "->" not in texto:
        raise ValueError("Falta -> en la produccion")
    izq, der = texto.replace(" ", "").split("->", 1)
    return [(izq, d.replace("&", "")) for d in der.split("|")]

def validar(V, T, S, P):
    err = []
    if any(c in "&|" for c in V): err.append("& y | no se pueden usar como simbolos")
    if not set(T) <= set(V): err.append("Todos los terminales deben estar en V")
    if S not in V or S in T: err.append("S debe ser un no terminal de V")
    if not P: err.append("No hay producciones")
    for izq, der in P:
        if not set(izq + der) <= set(V): err.append(f"{izq}->{der or '&'} usa simbolos fuera de V")
        elif all(c in T for c in izq): err.append(f"{izq}->{der or '&'} necesita un no terminal a la izquierda")
    return err

# --- 2. Derivacion y pertenencia ---
def es_libre(T, P):
    return all(len(izq) == 1 and izq not in T for izq, _ in P)

def derivar(forma, P, solo_izq, T):
    if solo_izq:
        for i, c in enumerate(forma):
            if c not in T:
                for izq, der in P:
                    if izq == c: yield forma[:i] + der + forma[i + 1:]
                return
    else:
        for izq, der in P:
            j = forma.find(izq)
            while j != -1:
                yield forma[:j] + der + forma[j + len(izq):]
                j = forma.find(izq, j + 1)

def pertenece_libre(frase, T, S, P):
    n = len(frase)
    deriva = {izq: set() for izq, _ in P}
    cambio = True
    while cambio:
        cambio = False
        for A, der in P:
            for i in range(n + 1):
                pos = {i}
                for c in der:
                    pos = {p + 1 for p in pos if p < n and frase[p] == c} if c in T else {j for p in pos for a, j in deriva.get(c, ()) if a == p}
                nuevos = {(i, j) for j in pos} - deriva[A]
                if nuevos:
                    deriva[A] |= nuevos
                    cambio = True
    return (0, n) in deriva.get(S, ())

def pertenece(frase, V, T, S, P):
    if not set(frase) <= set(T): return False
    if es_libre(T, P): return pertenece_libre(frase, T, S, P)
    s_der = any(S in der for _, der in P)
    exacto = all(len(d) >= len(i) or (i == S and d == "" and not s_der) for i, d in P)
    lim = max(len(frase), 1) if exacto else len(frase) * 2 + 10
    vistas, cola = {S}, [S]
    while cola:
        f = cola.pop()
        if f == frase: return True
        for nueva in derivar(f, P, False, T):
            if len(nueva) <= lim and nueva not in vistas:
                vistas.add(nueva); cola.append(nueva)
        if len(vistas) > MAX_FORMAS: return None
    return False if exacto else None

# --- 3. Generacion de frases ---
def minimos(T, P):
    m, cambio = {}, True
    while cambio:
        cambio = False
        for A, der in P:
            if all(c in T or c in m for c in der):
                largo = sum(1 if c in T else m[c] for c in der)
                if largo < m.get(A, 10**9): m[A], cambio = largo, True
    return m

def generar(V, T, S, P, cantidad=10):
    libre = es_libre(T, P)
    m = minimos(T, P) if libre else {}
    frases, vistas, cola, rec = [], {S}, [(len(S), S)], False
    while cola and len(frases) < cantidad:
        if len(vistas) > MAX_FORMAS: return frases, False
        _, f = heapq.heappop(cola)
        if all(c in T for c in f): frases.append(f)
        for nueva in derivar(f, P, libre, T):
            if nueva in vistas: continue
            if libre:
                if any(c not in T and c not in m for c in nueva): continue
                ok = sum(1 if c in T else m[c] for c in nueva) <= MAX_LARGO and len(nueva) <= 2 * MAX_LARGO
            else:
                ok = len(nueva) <= MAX_LARGO
            if not ok: rec = True; continue
            vistas.add(nueva); heapq.heappush(cola, (len(nueva), nueva))
    return sorted(frases, key=lambda x: (len(x), x)), (not cola and not rec)

# --- 4. Menu y ejemplo ---
def cargar_ejemplo():
    v, t, s, reglas = EJEMPLO
    return separar(v), separar(t), s, [p for r in reglas for p in leer_produccion(r)]

def mostrar(V, T, S, P):
    print(f"V = {V}\nT = {T}\nS = {S}\nP =")
    for i, (izq, der) in enumerate(P, 1): print(f"  {i}. {izq} -> {der or '&'}")

def menu_gramatica():
    V, T, S, P = [], [], "", []
    while True:
        print("\n--- GRAMATICA ---\n1. V  2. T  3. S  4. Escribir P  5. Agregar  6. Borrar\n7. Ver  8. Validar frase  9. Generar 10  10. Ejemplo  0. Volver")
        op = input("Opcion: ").strip()
        if op == "0": return
        elif op == "1": V = separar(input("V: "))
        elif op == "2": T = separar(input("T: "))
        elif op == "3": S = input("S: ").strip()
        elif op == "4":
            P = []
            print("Producciones (ej: S->aSb|&). Vacio para terminar:")
            while True:
                l = input("  > ").strip()
                if not l: break
                try: P += leer_produccion(l)
                except ValueError as e: print(e)
        elif op == "5":
            try: P += leer_produccion(input("Regla: "))
            except ValueError as e: print(e)
        elif op == "6":
            mostrar(V, T, S, P)
            n = input("Numero de la regla: ")
            if n.isdigit() and 1 <= int(n) <= len(P): P.pop(int(n) - 1)
        elif op == "7": mostrar(V, T, S, P)
        elif op == "10": V, T, S, P = cargar_ejemplo(); mostrar(V, T, S, P)
        elif op in ("8", "9"):
            err = validar(V, T, S, P)
            if err: print("\n".join(err))
            elif op == "8":
                r = pertenece(input("Frase (& = vacia): ").strip().replace("&", ""), V, T, S, P)
                print("No se pudo determinar" if r is None else ("SI pertenece" if r else "NO pertenece"))
            else:
                frases, comp = generar(V, T, S, P)
                for i, f in enumerate(frases, 1): print(f"{i}. {f or '&'}")
                if len(frases) < 10: print("No genera mas frases" if comp else "Se llego al limite")
        else: print("Opcion no valida")