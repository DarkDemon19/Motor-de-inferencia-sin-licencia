"""Encadenamiento hacia adelante y hacia atras para el motor original.

El motor trabaja sobre Formula, la misma estructura usada por parser_es.py y
logica.py. La base de conocimiento admite hechos literales y reglas implicativas.
Los antecedentes admiten atomos, negacion, conjuncion y disyuncion.
"""
from dataclasses import dataclass
from logica import Formula, Negar, Binaria


def es_literal(formula):
    return formula.op == "atom" or (
        formula.op == "not" and formula.izquierda.op == "atom"
    )


def clave_literal(formula):
    if formula.op == "atom":
        return formula.atom, True
    if formula.op == "not" and formula.izquierda.op == "atom":
        return formula.izquierda.atom, False
    return None


def texto_literal(formula, nombres=None):
    clave = clave_literal(formula)
    if clave is None:
        return str(formula)
    atom, positivo = clave
    nombre = (nombres or {}).get(atom, atom)
    return nombre if positivo else f"no {nombre}"


def extraer_base(formulas):
    """Separa hechos y reglas; un bicondicional genera dos implicaciones."""
    hechos, reglas, avisos = [], [], []
    for numero, formula in enumerate(formulas, 1):
        if formula.op == "imp":
            reglas.append((f"R{numero}", formula.izquierda, formula.derecha))
        elif formula.op == "iff":
            reglas.append((f"R{numero}a", formula.izquierda, formula.derecha))
            reglas.append((f"R{numero}b", formula.derecha, formula.izquierda))
        elif es_literal(formula):
            hechos.append(formula)
        else:
            avisos.append(
                f"La fórmula R{numero} ({formula}) no es un hecho literal ni una regla implicativa; "
                "se conserva para el tableau, pero no se usa como hecho inicial."
            )
    return hechos, reglas, avisos


def _valor(formula, valores):
    """Evalúa con tres valores: True, False o None (todavía desconocido)."""
    op = formula.op
    if op == "atom":
        return valores.get(formula.atom)
    if op == "not":
        v = _valor(formula.izquierda, valores)
        return None if v is None else not v
    a, b = _valor(formula.izquierda, valores), _valor(formula.derecha, valores)
    if op == "and":
        if a is False or b is False: return False
        if a is True and b is True: return True
        return None
    if op == "or":
        if a is True or b is True: return True
        if a is False and b is False: return False
        return None
    if op == "imp":
        if a is False or b is True: return True
        if a is True and b is False: return False
        return None
    if op == "iff":
        if a is None or b is None: return None
        return a == b
    return None


def _conflicto_consecuente(consecuente, valores):
    if es_literal(consecuente):
        atom, esperado = clave_literal(consecuente)
        actual = valores.get(atom)
        return actual is not None and actual != esperado
    if consecuente.op == "and":
        return (_conflicto_consecuente(consecuente.izquierda, valores) or
                _conflicto_consecuente(consecuente.derecha, valores))
    return False


def _derivar(consecuente, valores):
    """Obtiene literales derivables de un consecuente; devuelve [] si no aplica."""
    if es_literal(consecuente):
        clave = clave_literal(consecuente)
        atom, valor = clave
        actual = valores.get(atom)
        if actual is not None and actual != valor:
            return []
        if actual == valor:
            return []
        return [(atom, valor, consecuente)]
    if consecuente.op == "and":
        izq = _derivar(consecuente.izquierda, valores)
        temporal = dict(valores)
        for atom, valor, _ in izq:
            temporal[atom] = valor
        der = _derivar(consecuente.derecha, temporal)
        return izq + der
    return []


def encadenamiento_adelante(formulas, nombres=None):
    hechos, reglas, avisos = extraer_base(formulas)
    valores = {}
    contradicciones = []
    for hecho in hechos:
        atom, valor = clave_literal(hecho)
        if atom in valores and valores[atom] != valor:
            contradicciones.append(atom)
        valores[atom] = valor
    historial = []
    contradicciones_derivadas = []
    disparadas = set()
    cambio = True
    while cambio:
        cambio = False
        for nombre, antecedente, consecuente in reglas:
            if nombre in disparadas or _valor(antecedente, valores) is not True:
                continue
            derivaciones = _derivar(consecuente, valores)
            disparadas.add(nombre)
            if _conflicto_consecuente(consecuente, valores):
                contradicciones_derivadas.append(f"{nombre} intenta derivar {consecuente}, en conflicto con los hechos conocidos")
            if not derivaciones:
                historial.append({"regla": nombre, "antecedente": str(antecedente),
                                  "consecuente": str(consecuente), "nuevos": [],
                                  "detalle": "El antecedente se cumple, pero no hay literales nuevos que agregar."})
                continue
            nuevos = []
            for atom, valor, formula in derivaciones:
                if atom not in valores:
                    valores[atom] = valor
                    nuevos.append(texto_literal(formula, nombres))
                    cambio = True
            historial.append({"regla": nombre, "antecedente": str(antecedente),
                              "consecuente": str(consecuente), "nuevos": nuevos,
                              "detalle": "Se dispara" if nuevos else "No agrega hechos nuevos"})
    return {"valores": valores, "historial": historial, "avisos": avisos,
            "contradicciones": sorted(set(contradicciones)),
            "contradicciones_derivadas": contradicciones_derivadas, "hechos": hechos}


def encadenamiento_atras(formulas, meta):
    hechos, reglas, avisos = extraer_base(formulas)
    conocidos = {clave_literal(h) for h in hechos}
    traza = []

    def demostrar(objetivo, pila):
        if es_literal(objetivo):
            clave = clave_literal(objetivo)
            if clave in conocidos:
                traza.append(f"Hecho conocido: {objetivo}")
                return True
            if clave in pila:
                traza.append(f"Ciclo detectado al comprobar {objetivo}; se detiene esa rama.")
                return False
            candidatos = [(n, a, c) for n, a, c in reglas if c == objetivo]
            for nombre, antecedente, consecuente in candidatos:
                traza.append(f"{nombre}: para demostrar {objetivo}, comprobar {antecedente}.")
                if demostrar(antecedente, pila | {clave}):
                    traza.append(f"{nombre} permite demostrar {objetivo}.")
                    return True
            traza.append(f"No se encontró una demostración para {objetivo}.")
            return False
        if objetivo.op == "and":
            traza.append(f"Submetas de {objetivo}: demostrar ambas partes.")
            return demostrar(objetivo.izquierda, pila) and demostrar(objetivo.derecha, pila)
        if objetivo.op == "or":
            traza.append(f"Submetas de {objetivo}: basta demostrar una parte.")
            return demostrar(objetivo.izquierda, pila) or demostrar(objetivo.derecha, pila)
        traza.append(f"La meta compuesta {objetivo} no es compatible con la búsqueda hacia atrás implementada.")
        return False

    resultado = demostrar(meta, set())
    return {"demostrada": resultado, "traza": traza, "avisos": avisos}
