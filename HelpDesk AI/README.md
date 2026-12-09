# HelpDesk AI

Aplicación Flask que diagnostica 16 incidencias ficticias de servidor web, base de datos, autenticación y red. La interfaz se enfoca en el formulario y el resultado del diagnóstico; el notebook conserva el desarrollo académico. Ambos consumen el mismo modelo ejecutable de `knowledge.py`.

## Instalación y ejecución

Se requiere Python 3.10 o posterior. Desde la carpeta del proyecto:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Visita <http://127.0.0.1:5000>. Para ejecutar las pruebas automatizadas:

```powershell
python -m unittest discover -s tests -v
```

## Uso y API

En la página puedes escoger una incidencia o escribir un síntoma del catálogo y ver el componente, la causa y la solución recomendada. Los resultados detallados del modelo siguen disponibles mediante las rutas API y el notebook.

- `GET /api/catalog`: incidencias y síntomas disponibles.
- `POST /api/diagnose`: recibe `{"incident_id":"inc-02"}` o `{"symptom":"Error HTTP 502"}`.
- `GET /api/semantic`, `GET /api/inheritance`, `GET /api/and-or`.
- `GET /api/search/dfs/<id_sintoma>` y `GET /api/search/bfs/<id_sintoma>`.
- `GET /graphs/semantic.png` y `GET /graphs/and-or.png`.

El diagnóstico de texto requiere que el síntoma coincida con una descripción conocida; para datos fuera del catálogo la API informa que no pudo reconocerlo y no inventa una causa.

## Modelo y métodos

### Red semántica

`knowledge.py` crea un `MultiDiGraph` de NetworkX con nodos de síntomas, componentes, causas, soluciones, clases y recursos. Las relaciones se guardan como aristas etiquetadas: `sintoma_de`, `depende_de`, `se_resuelve_con`, `es_un` y `afecta_a`. `semantic_triples()` expone las tripletas que se dibujan en la aplicación y en el notebook.

### Herencia

`hereda(nombre)` resuelve propiedades del padre y de la clase consultada. `Contenedor` reemplaza los cinco minutos heredados por diez segundos y `Base_de_datos` los reemplaza por ocho minutos. El notebook ejecuta cinco consultas: `Servidor`, `Servidor_web`, `Contenedor`, `Base_de_datos` y `Servicio_autenticacion`.

### Generación de hipótesis

El generador ingenuo evalúa los cuatro componentes del catálogo por cada incidencia. El informado obtiene los componentes vecinos de los nodos de síntoma en la proyección no dirigida del grafo y prueba únicamente esos candidatos. Las hipótesis se aceptan al coincidir con el componente del registro de incidencia. El conteo de candidatos es calculado en cada ejecución.

### AND/OR

`Resolver incidencia` requiere `Diagnosticar`, `Aplicar solución` y `Verificar funcionamiento` (AND). `Diagnosticar` se descompone en identificar síntomas e identificar el componente afectado (AND). `Aplicar solución` ofrece reiniciar el servicio, revertir el despliegue o escalar a segundo nivel (OR). La API y el notebook exponen esta estructura.

### DFS y BFS

DFS usa una pila y BFS una cola en la proyección no dirigida del grafo semántico; ambos registran nodo visitado y frontera después de cada iteración y reconstruyen el camino hacia la causa indicada por la incidencia. BFS garantiza el menor número de aristas hasta esa causa; las búsquedas independientes aceptan como objetivo las causas asociadas directamente al síntoma. También informa los componentes a uno y dos saltos. El orden de vecindad es determinista para que las trazas sean reproducibles, y se presentan las etiquetas legibles además de los identificadores internos.

## Resultados, análisis y conclusiones

El conjunto contiene 16 casos de prueba, cuatro componentes principales y relaciones entre cada síntoma, su componente afectado, una causa y una solución. En modo ingenuo se evalúan cuatro componentes por consulta; el modo informado reduce el espacio a los componentes conectados a los síntomas de ese caso. Para un síntoma asociado exclusivamente a un componente, evalúa un candidato; si los síntomas conectan con varios componentes, evalúa ese conjunto en vez de asumir que siempre habrá una sola opción. BFS encuentra una causa con menor o igual número de saltos que DFS; DFS puede visitar ramas previas según el orden de exploración. Son recomendaciones didácticas con datos sintéticos, no sustituyen monitorización, verificación humana ni un sistema de producción.

El notebook `HelpDesk_AI.ipynb` contiene el desarrollo paso a paso, construye las gráficas, ejecuta las cinco consultas de herencia, compara generadores y muestra las trazas a partir del mismo módulo que usa Flask.

## Referencias (APA 7)

- Flask. (s. f.). *Flask documentation*. https://flask.palletsprojects.com/
- Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90–95. https://doi.org/10.1109/MCSE.2007.55
- NetworkX. (s. f.). *NetworkX documentation*. https://networkx.org/documentation/stable/
- Russell, S. J., & Norvig, P. (2021). *Artificial intelligence: A modern approach* (4th ed.). Pearson.
