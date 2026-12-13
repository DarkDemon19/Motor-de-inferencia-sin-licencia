# Evidencia de pruebas

Pruebas automatizadas ejecutadas con Python 3.13 en el entorno de trabajo:

- Compilación sintáctica de todos los módulos (`python -m py_compile *.py`): correcta.
- Encadenamiento hacia adelante con dos reglas encadenadas: deriva el hecho final y termina al alcanzar el punto fijo.
- Encadenamiento hacia atrás con meta demostrable: resultado verdadero y traza de la regla usada.
- Encadenamiento hacia atrás con meta no demostrable: resultado falso.
- Detección de ciclos en backward chaining: termina y reporta el ciclo.
- Derivación de un literal negativo: conserva el valor falso del átomo.
- Ejecución integrada por consola con el ejemplo del README: conserva análisis, tableau y añade ambas inferencias.

Para repetir las pruebas desde esta carpeta:

```bash
python -m unittest discover -s tests -v
```

La interfaz física de micrófono/altavoces no se pudo validar en este entorno porque depende del hardware, controladores, paquetes de audio y servicio de reconocimiento externo del equipo donde se instale. La ruta de manejo de errores y el código de integración están incluidos, pero no se declara probada una captura real de audio.
