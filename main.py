from parser_es import parsear_regla, ErrorAnalisis
from atomos import TablaAtomos
from tableau import construir_arbol, mostrar_arbol
from normalizar import dividir_reglas
from motor_inferencia import encadenamiento_adelante, encadenamiento_atras


def _entrada(mensaje, asistente=None):
    if asistente:
        asistente.hablar(mensaje)
        while True:
            try:
                texto = asistente.escuchar(mensaje)
                if texto:
                    return texto
            except Exception as exc:
                print(f"[Voz] {exc}")
                asistente.hablar(str(exc) + ". Intenta de nuevo o escribe SALIR para cancelar.")
                # Si el micrófono no está disponible, permite continuar por teclado.
                fallback = input("Escribe el texto manualmente (o SALIR): ").strip()
                if fallback:
                    return fallback
    return input(mensaje).strip()


def _mostrar_inferencias(formulas, tabla, asistente=None):
    nombres = dict(tabla.items())
    print("\n5) ENCADENAMIENTO HACIA ADELANTE")
    resultado = encadenamiento_adelante(formulas, nombres)
    if resultado["avisos"]:
        for aviso in resultado["avisos"]:
            print("  Aviso:", aviso)
    if resultado["contradicciones"]:
        print("  Advertencia: hay hechos iniciales contradictorios:", ", ".join(resultado["contradicciones"]))
    for conflicto in resultado.get("contradicciones_derivadas", []):
        print("  Advertencia:", conflicto)
    if not resultado["historial"]:
        print("  No se disparó ninguna regla.")
    for paso in resultado["historial"]:
        linea_regla = f"{paso['regla']} se dispara porque {paso['antecedente']} es verdadero."
        print("  " + linea_regla)
        if asistente:
            asistente.hablar(linea_regla)
        if paso["nuevos"]:
            linea_nuevos = "Nuevos hechos: " + ", ".join(paso["nuevos"])
            print("    " + linea_nuevos)
            if asistente:
                asistente.hablar(linea_nuevos)
        else:
            print("    " + paso["detalle"])
    valores = resultado["valores"]
    if valores:
        print("  Hechos conocidos al finalizar:")
        for atom, valor in sorted(valores.items()):
            print(f"    {atom} ({nombres.get(atom, atom)}) = {'V' if valor else 'F'}")

    print("\n6) ENCADENAMIENTO HACIA ATRÁS")
    meta_texto = _entrada("Escribe la META que deseas demostrar (o Enter para omitir): ", asistente)
    if not meta_texto:
        print("  Búsqueda hacia atrás omitida.")
        return
    try:
        meta = parsear_regla(meta_texto, tabla)
    except ErrorAnalisis as exc:
        print(f"  No se pudo interpretar la meta: {exc}")
        return
    busqueda = encadenamiento_atras(formulas, meta)
    for linea in busqueda["traza"]:
        print("  " + linea)
    estado = "SÍ SE DEMUESTRA" if busqueda["demostrada"] else "NO SE PUDO DEMOSTRAR"
    print(f"  Resultado de la meta '{meta_texto}': {estado}.")
    if asistente:
        asistente.hablar("Cadena de comprobación. " + " ".join(busqueda["traza"]))
        asistente.hablar(f"Resultado de la meta: {estado.lower()}.")


def main():
    print("=" * 66)
    print(" ANALIZADOR DE REGLAS EN ESPAÑOL Y ÁRBOLES SEMÁNTICOS")
    print("             EXTENSIÓN DEL TERCER PARCIAL")
    print("=" * 66)
    print("Entrada: 1) teclado  2) voz (SpeechRecognition + pyttsx3)")
    modo = input("Selecciona el modo [1]: ").strip() or "1"
    asistente = None
    if modo == "2":
        try:
            from voz import AsistenteVoz
            asistente = AsistenteVoz()
            print("Interfaz de voz activada. Puedes dictar reglas, hechos y metas.")
        except Exception as exc:
            print(f"No se pudo activar la voz: {exc}")
            print("Se continuará mediante teclado.")

    print("\nEscribe una regla o hecho por línea. Línea vacía para terminar.")
    print("Ejemplo: Si es de día, entonces voy a trabajar")
    print("Puedes usar: y, o, no, si... entonces, si y solo si.")
    lineas = []
    while True:
        try:
            linea = _entrada(f"R{len(lineas)+1}> ", asistente)
        except (EOFError, KeyboardInterrupt):
            break
        if not linea or linea.lower() == "fin":
            break
        if linea.lower() == "salir":
            break
        lineas.append(linea)

    reglas = dividir_reglas(lineas)
    if not reglas:
        print("No se introdujeron reglas.")
        return

    tabla = TablaAtomos()
    formulas = []
    print("\n1) ANÁLISIS Y FORMALIZACIÓN")
    for i, regla in enumerate(reglas, 1):
        try:
            formula = parsear_regla(regla, tabla)
            formulas.append(formula)
            print(f"R{i}: {regla}")
            print(f"    Fórmula: {formula}")
        except ErrorAnalisis as exc:
            print(f"\nNo pude interpretar R{i}: {regla}")
            print(f"Detalle: {exc}")
            print("Reformula con conectores explícitos (y, o, no, si... entonces, si y solo si).")
            return

    print("\n2) TABLA DE ÁTOMOS")
    for letra, significado in tabla.items():
        print(f"  {letra} = {significado}")

    print("\n3) ÁRBOL SEMÁNTICO")
    arbol = construir_arbol(formulas)
    print(mostrar_arbol(arbol))

    abiertas = [r for r in arbol if r.abierta]
    cerradas = [r for r in arbol if r.cerrada]
    print("\n4) RESULTADO DEL TABLEAU")
    print(f"Ramas abiertas: {len(abiertas)}")
    print(f"Ramas cerradas: {len(cerradas)}")
    if abiertas:
        print("La base de conocimiento es SATISFACIBLE.")
        for i, rama in enumerate(abiertas, 1):
            valores = rama.asignacion()
            print(f"  Modelo {i}: " + ", ".join(f"{k} = {'V' if v else 'F'}" for k, v in valores.items()))
    else:
        print("La base de conocimiento es INSATISFACIBLE: todas las ramas se cerraron.")

    _mostrar_inferencias(formulas, tabla, asistente)


if __name__ == "__main__":
    main()
