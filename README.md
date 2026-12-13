# Motor de inferencia en español Actualizacion del 3er parcial

Extensión del proyecto original. Se conservan el parser de español, la tabla de átomos, la representación de fórmulas y el tableau semántico del segundo parcial. Se añaden encadenamiento hacia adelante, encadenamiento hacia atrás y una interfaz opcional de voz.

## Requisitos

- Python 3.10 o posterior.
- El modo de teclado no necesita paquetes externos.
- Para voz: micrófono funcional, conexión a Internet para el reconocimiento de Google y las dependencias de `requirements.txt`.

## Instalación

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Si PyAudio falla al instalarse en Windows, instala una rueda compatible con tu versión de Python y arquitectura, o usa el modo de teclado. El reconocimiento de voz utiliza el servicio en línea de Google; no funciona sin conexión.

## Ejecución

```bash
python main.py
```

Selecciona `1` para teclado o `2` para voz. Dicta/escribe una proposición por línea y termina con una línea vacía o `fin`. Después del análisis original y el tableau, se muestra el cierre por encadenamiento hacia adelante y se solicita una meta para el encadenamiento hacia atrás.

## Sintaxis y ejemplo

```text
Si es de día, entonces voy a trabajar
Si llueve, entonces no voy a trabajar
Es de día
```

La misma frase normalizada se representa con el mismo átomo. Los conectores reconocidos son `y`, `o`, `no`, `si ... entonces` y `si y solo si`.

## Extensiones del tercer parcial

- **Forward chaining:** parte de hechos literales, evalúa antecedentes (átomos, negación, conjunción y disyunción), dispara cada regla aplicable una sola vez y repite hasta alcanzar un punto fijo. Muestra el orden de disparo y los hechos nuevos.
- **Backward chaining:** recibe una meta, busca reglas cuyo consecuente coincide con ella, comprueba recursivamente sus antecedentes y muestra hechos base, reglas y submetas. Detecta ciclos para evitar recursión infinita.
- **Voz:** `SpeechRecognition` convierte audio a texto y `pyttsx3` reproduce indicaciones/resultados. Si no se inicializa el micrófono o falla el reconocimiento, se informa y se ofrece entrada manual.

## Alcance y limitaciones conocidas

- El lenguaje sigue siendo un analizador didáctico de proposiciones; no comprende libremente cualquier frase del español ni detecta sinónimos.
- La base de inferencia separa como reglas las fórmulas implicativas y como hechos los literales positivos o negativos. Las fórmulas compuestas no implicativas se conservan y evalúan en el tableau, pero no se consideran hechos iniciales del motor de encadenamiento.
- En forward chaining se derivan literales y consecuentes conjuntivos. No se elige arbitrariamente una rama de un consecuente disyuntivo.
- Backward chaining demuestra metas literales y metas conjuntivas/disyuntivas construidas con átomos; las reglas deben estar expresadas como implicaciones explícitas.
- El reconocimiento de voz usa un servicio externo en línea y requiere que el dispositivo tenga un dispositivo de entrada compatible.

## Estructura

Los archivos originales (`atomos.py`, `logica.py`, `normalizar.py`, `parser_es.py`, `tableau.py`) se mantienen como base. `motor_inferencia.py` implementa ambos encadenamientos y `voz.py` encapsula las dependencias de audio. `main.py` integra las funciones y conserva el análisis y tableau anteriores.
