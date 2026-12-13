# Maquina de Mealy del tinto
# estado q = credito / 100 (q0 ... q35)
PRECIO = 3500
DINERO = [100, 200, 500, 1000, 2000, 5000, 10000]
ENTRADAS = ["x"] + [str(d) for d in DINERO] + ["y"]
FINAL = PRECIO // 100


def transicion(q, entrada):
    # Devuelve (nuevo estado, tinto, devuelta)
    if entrada == "x":
        return q, 0, 0
    if entrada == "y":
        if q == FINAL:
            return 0, 1, 0
        return q, 0, 0
    valor = int(entrada)
    if q == FINAL:
        return q, 0, valor                 # ya esta pago, se regresa
    total = q * 100 + valor
    if total >= PRECIO:
        return FINAL, 0, total - PRECIO    # completa y devuelve el sobrante
    return total // 100, 0, 0


def desglose(devuelta):
    partes = []
    for d in [10000, 5000, 2000, 1000, 500, 200, 100]:
        n, devuelta = divmod(devuelta, d)
        if n:
            partes.append(f"{n} de ${d}")
    return ", ".join(partes)


def menu_maquina():
    q = 0
    print("\n--- TINTO $3500 ---")
    print("Entradas:", ", ".join(ENTRADAS), "(s = salir)")
    while True:
        print(f"\nEstado q{q} - credito ${q * 100}")
        e = input("Entrada: ").strip().lower()
        if e == "s":
            if q:
                print(f"Se regresa su dinero: {desglose(q * 100)}")
            return
        if e not in ENTRADAS:
            print("Entrada no valida")
            continue
        anterior = q
        q, tinto, devuelta = transicion(q, e)
        if tinto:
            print("*** Entregando tinto ***")
        elif devuelta:
            print(f"Devuelta ${devuelta}: {desglose(devuelta)}")
        if e == "y" and not tinto:
            print(f"Faltan ${PRECIO - q * 100}")
        if q == FINAL and anterior != FINAL:
            print("Pago completo, presione y")
