# Bitácora del Lab 2 · ReservaSalud

Una entrada por sesión: qué hice, qué medí, qué me bloqueó y cómo lo resolví.
Las cifras que pide la guía se copian aquí; el anexo de evidencias las referencia.

## Sesión 1 (Partes 0 a C)

### Paso 0: el equipo

Trabajo en un MacBook Air (M5) con macOS, desde la terminal de VS Code, no en Ubuntu/WSL2. El `python3` del sistema es la 3.9.6, así que uso `python3.12` para el entorno virtual.

```text
$ python3 --version            (dentro del .venv)
Python 3.12.16
$ docker --version
Docker version 29.9.3, build 5457199
$ docker compose version
Docker Compose version v5.7.0
$ make --version | head -1
GNU Make 3.81
$ docker ps -a --filter name=oralab-26ai
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```

El contenedor `oralab-26ai` no aparece porque en este Mac no tengo el entorno de Administración de Bases de Datos; no hace falta para este lab.

**¿Qué versión de Docker Compose tengo y por qué se pide la 2.x o posterior?** Tengo la v5.7.0. Se pide la 2.x o posterior porque desde la v2 Compose es un plugin de Docker (`docker compose`, con espacio) y no el antiguo `docker-compose` en Python, que ya no se mantiene. Los comandos de la guía y del Makefile usan `docker compose`, y el `compose.yaml` usa opciones como `healthcheck` con `depends_on: condition: service_healthy`, que la v1 no entiende bien.

### Paso A.7: la política de IA

**¿Qué diferencia hay en la nota entre copiar una función de una IA y declararlo bien, y dejar que un agente haga los commits? ¿Por qué se distingue así?** Copiar una función y declararla (con prompt, código, para qué y qué hace) no quita nada: está permitido. Que un agente haga los commits quita el 35 % de la nota o 3 puntos, lo que sea mayor. La diferencia es que en el primer caso yo ejecuto el código, lo entiendo y firmo el commit, y queda trazado de dónde viene; en el segundo, quien decide y sube los cambios es la IA, y el historial ya no demuestra que el trabajo sea mío. La política castiga ocultar o delegar la autoría, no usar la IA como ayuda.

### Paso B.2: reservar una cita (E3)

Los puertos de mi `compose.yaml` son 18000 (API), 18025 (Mailpit) y 15432 (PostgreSQL), no 8000/8025 como en la guía. La reserva de cardiología del 15/12/2026 a las 11:00 se crea con la Dra. Lucía Ferrer y termina a las 11:45, aparece en el historial del paciente 600111444 y el SMS llega a Mailpit. Evidencia: E3.

### Paso B.3: las reglas del negocio

Rechazos que he probado contra la API:

```text
especialidad "astrologia"          -> 422 Especialidad desconocida
sábado 19/12/2026 10:00            -> 422 La consulta no abre en fin de semana
martes 15/12/2026 07:30            -> 422 Fuera del horario de consulta
martes 15/12/2026 10:10            -> 422 Las citas empiezan cada 15 minutos
teléfono "600 11"                  -> 422 Teléfono no válido
```

Reglas de `reservar` (en el orden en que se comprueban):

1. La especialidad tiene que ser cardiologia, dermatologia o medicina_general → 422 «Especialidad desconocida».
2. Paciente y teléfono son obligatorios → 422 «Faltan datos del paciente».
3. El teléfono, sin espacios ni «+», tiene que ser solo dígitos y tener al menos 9 → 422 «Teléfono no válido».
4. La fecha tiene que estar en formato ISO → 422 «Fecha no válida».
5. No se puede reservar en el pasado → 422 «No se puede reservar en el pasado».
6. Solo de lunes a viernes → 422 «La consulta no abre en fin de semana».
7. Los minutos tienen que ser múltiplo de 15 y los segundos 0 → 422 «Las citas empiezan cada 15 minutos».
8. El inicio tiene que estar entre las 08:00 y las 19:30, ambas incluidas → 422 «Fuera del horario de consulta».
9. Cardiología dura 45 minutos; dermatología y medicina general, 30.
10. Se asigna el primer profesional de la especialidad (por id) que no tenga ya una cita activa que empiece a esa misma hora; si no hay ninguno → 409 «No hay profesionales libres». Ojo: solo compara la hora de inicio, no si las citas se solapan (una cita a las 10:15 no choca con una de cardiología de 10:00 a 10:45). Lo apunto para la Parte E.

Reglas de `cancelar`:

11. La cita tiene que existir → 404 «La cita no existe».
12. No puede estar ya cancelada → 409 «La cita ya estaba cancelada».
13. No puede haber pasado → 409 «La cita ya ha pasado».
14. Hay que cancelar con al menos 24 horas de antelación → 409 «Solo se puede cancelar con 24 horas de antelación».

### Paso B.4: mapa de componentes

```mermaid
flowchart LR
    C[navegador o curl] -->|HTTP| M[main.py]
    M --> S[ServicioCitas]
    S -->|create_engine| P[(PostgreSQL)]
    S -->|smtplib.SMTP| X[Mailpit SMTP]
    S -->|datetime.now| R[reloj del sistema]
    linkStyle 2,3,4 stroke:red,stroke-width:3px
```

**¿Cuántas flechas rojas me han salido y qué significa para probar `reservar` sin Docker?** Tres: PostgreSQL, el servidor SMTP y el reloj del sistema. `ServicioCitas` crea esas dependencias él mismo dentro de la clase, así que no puedo cambiarlas por dobles. Para probar `reservar` necesito la base de datos y Mailpit levantados con Docker, y el resultado depende del día y la hora en que se ejecute la prueba (por ejemplo, la regla del pasado o la de las 24 horas). Las pruebas son lentas y no deterministas.


### Paso C.1: línea base en SonarQube Cloud (E4)

Proyecto `pedromedinaps4-del_reservasalud`, análisis automático sobre `main` (commit cadc6a0).

| Medida | Valor | Qué me dice |
|---|---|---|
| Lines of Code | 622 | Es un proyecto pequeño; cuenta también los scripts `.sh`, el Dockerfile y los YAML, no solo `src/`. |
| Maintainability rating e issues | A · 27 issues abiertos (18 code smells y 9 vulnerabilidades) | La nota de mantenibilidad es la mejor posible, pero hay bastantes issues. Los 18 code smells son todos «usa `[[` en vez de `[`» en los scripts del curso, no en la aplicación. |
| Technical Debt | 36 min | Arreglar los code smells costaría poco más de media hora. |
| Technical Debt Ratio | 0,2 % | Muy por debajo del 5 % que marca el límite de la A. |
| Security issues y Security Hotspots | 9 vulnerabilidades (Security rating E) · 0 hotspots | La seguridad es lo peor: hay un BLOCKER de inyección SQL en `historial` y contraseñas de PostgreSQL escritas en el código y en `compose.yaml`. |
| Duplications | 0,0 % | No hay código duplicado. |

### Paso C.2: Ruff y la complejidad ciclomática

`ruff check src` solo encuentra un problema: B904 en `reservar` (un `raise` dentro de un `except` sin `from err`). Con el umbral de C901 a 1:

```text
crear_tablas  V(G) = 3
reservar      V(G) = 13
cancelar      V(G) = 5
historial     V(G) = 2
```

**Cálculo de V(G) para `cancelar`:** tiene 4 `if` (la cita no existe, ya cancelada, ya pasada y menos de 24 horas) y ningún `for`, `while` ni `except`. El `with` y los `raise` no cuentan. P = 4, así que V(G) = P + 1 = 4 + 1 = 5, igual que Ruff. Necesita al menos 5 pruebas. Hoy, sin controlar el reloj, solo puedo escribir de forma fiable 3: la cita que no existe (404), la ya cancelada (409) y la cancelación correcta de una cita lejana. La de «ya ha pasado» no se puede crear por la API, porque `reservar` no deja reservar en el pasado, y la de las 24 horas depende de la hora a la que se ejecute la prueba, porque las dos comparan con `datetime.now()`.

**Valor de Ruff para `reservar`:** 13.

**Umbral que propongo para el código nuevo:** V(G) ≤ 10, el valor por defecto de Ruff y el clásico de McCabe. Por encima de 10 una función necesita demasiadas pruebas para cubrir sus caminos y cuesta entenderla. `reservar`, con 13, ya lo supera: es la candidata a partirse en la refactorización.

### Paso C.3: hotspots y bus factor (E5)

Datos sacados del historial hasta `lab2-inicio` (15 commits):

| Archivo | Cambios (commits) | Suma de V(G) de sus funciones | Cambios × V(G) |
|---|---|---|---|
| `src/citas_api/servicio_citas.py` | 10 | 1 + 3 + 13 + 5 + 2 = 24 | 240 |
| `src/citas_api/main.py` | 3 | 5 funciones con V(G) = 1 → 5 | 15 |

**¿Qué archivo es el hotspot y por cuánto?** `servicio_citas.py`, con 240 frente a 15: dieciséis veces más que `main.py`. Es el que más cambia y el más complejo.

**¿Qué porcentaje de sus cambios hizo una sola persona y qué riesgo supone?** Marta Ruiz hizo 8 de los 10 commits, el 80 %. Óscar Lema hizo los otros 2. El bus factor es prácticamente 1: si Marta se va, nadie más conoce bien el archivo que concentra todas las reglas de negocio, y cualquier cambio será lento y arriesgado.

**¿Cuántos de los 15 mensajes siguen Conventional Commits?** 4: `chore: punto de partida del Lab 2`, `feat(dominio): módulo agenda para la refactorización`, `docs: README` y `fix: cardiología dura 45 minutos`. Los otros 11 no tienen tipo (por ejemplo «hotfix horario hasta 19:30» o «wip justificantes»).

### Paso C.4: ratio de deuda técnica

1. **Pregunta:** ¿qué parte del coste de escribir citas-api habría que invertir para quitar su deuda, y qué calificación le toca?
2. **Datos:** L = 622 líneas; D = 36 min; c = 30 min/línea.
3. **Fórmula:** Ratio = D / (c × L).
4. **Sustitución:** Ratio = 36 min / (30 min/línea × 622 líneas) = 36 / 18 660 = 0,0019 = 0,19 %.
5. **Comprobación:** redondeado da 0,2 %, igual que el `sqale_debt_ratio` de la E4. Está entre 0 % y 100 %, como debe.
6. **Interpretación:** 0,19 % es menor que 5 %, así que la calificación de mantenibilidad es **A**. No refleja el miedo del equipo a tocar el código. El ratio solo suma code smells, y los que hay están en los scripts. No ve que `reservar` tenga V(G) 13, que `ServicioCitas` dependa de la base de datos, del SMTP y del reloj, ni que el 80 % de los cambios del hotspot sean de una persona. Por eso el plan no puede fiarse de una sola métrica.

### Paso C.5: inyección SQL en el historial

`historial` mete el teléfono que llega en la URL directamente en la consulta con un f-string (`WHERE telefono = '{tel}'`), sin parámetros. Con mi API local:

```text
/pacientes/600111333/citas           -> 1 cita (solo la del paciente)
/pacientes/x' OR '1'='1/citas        -> 2 citas (las de todos los pacientes)
```

La segunda petición devuelve las citas de otros pacientes. He abierto un borrador privado de aviso de seguridad en GitHub, GHSA-mxqm-8g99-8pw7 («Inyección SQL en el historial de pacientes», paquete citas-api, versión 0.9.0, severidad crítica, CWE-89). Solo lo ven los administradores del repositorio.

**¿Qué severidad le he asignado y por qué?** Crítica. Cualquiera, sin autenticarse y con una sola petición, puede leer las citas de todos los pacientes: datos de salud, categoría especial del RGPD. Además, como la consulta se construye con texto, un atacante podría intentar algo más que leer.

**¿De cuánto tiempo dispongo para corregirla?** Según el plan de ReservaSalud, una vulnerabilidad crítica se corrige en 48 horas.

**¿La detectó SonarQube en C.1 y cómo la clasificó?** Sí: es la regla `pythonsecurity:S3649`, «SQL Injection via HTTP request in ServicioCitas.historial()», tipo vulnerabilidad y severidad BLOCKER, y por ella la seguridad tiene una E. Pero aparece mezclada entre las 9 vulnerabilidades, junto a avisos menores, y la nota general de mantenibilidad sigue siendo A: si solo miras la portada no salta a la vista. No la corrijo todavía; en la Parte E escribiré primero la prueba en rojo.

## Sesión 2 (Partes D a F)

### Parte D: plan de ACS v0.1 y ADR-0001

El plan (`docs/quality/PLAN-ACS.md`) y la ADR-0001 (`docs/adr/0001-arquitectura-hexagonal.md`) van en su propio PR, con revisión del compañero asignado.

### Paso E.2: caracterizar la reserva

`tests/caracterizacion/test_reservar.py`: 12 casos. Al fijar la última fila de la tabla he visto que, si hay una cita de cardiología a las 10:00 (dura hasta las 10:45), la de las 10:15 **también** se asigna a la Dra. Lucía Ferrer, porque la comprobación de «ocupado» solo compara la hora de inicio exacta. En una clínica real esperaría que fuera al Dr. Andrés Molina. Lo dejo fijado tal cual con un comentario y abro un Issue; no lo corrijo en este lab.

### Paso E.3: horario, partición de equivalencia y valores límite

La condición en `reservar` es `inicio.time() < time(8, 0) or inicio.time() > time(19, 30)`: usa `<` y `>`, así que 08:00 y 19:30 son válidos.

| Clase de equivalencia de la hora de inicio | ¿Válida o no válida? | Representante elegido |
|---|---|---|
| Antes de la apertura | No válida (422 «Fuera del horario de consulta») | 07:45 |
| Dentro del horario, en múltiplos de 15 minutos | Válida (201) | 12:00 |
| Después del último inicio permitido | No válida (422 «Fuera del horario de consulta») | 19:45 |
| Minuto que no es múltiplo de 15 | No válida (422 «Las citas empiezan cada 15 minutos») | 10:10 |
| Sábado o domingo | No válida (422 «La consulta no abre en fin de semana») | Sábado a las 10:00 |

| Límite | Valor justo debajo | Valor en el límite | Valor justo encima |
|---|---|---|---|
| Apertura (08:00), con paso de 15 min | 07:45 → 422 | 08:00 → 201 | 08:15 → 201 |
| Último inicio (19:30), con paso de 15 min | 19:15 → 201 | 19:30 → 201 | 19:45 → 422 |

En `tests/caracterizacion/test_horario.py` las dos tablas son una prueba parametrizada con `ids` legibles, más la del sábado. La pregunta incómoda: una cita de cardiología a las 19:30 termina a las 20:15, fuera del horario, y la API **la acepta**, porque la regla solo mira la hora de inicio, no la de fin. También queda fijado.

### Paso E.4: cancelación e historial

`tests/caracterizacion/test_cancelar_historial.py`: 7 pruebas (cancelar con antelación con su SMS, cancelar dos veces, cita inexistente, el hueco se libera, historial ordenado y con estado, paciente sin citas y especialidades).

**La regla de las 24 horas no la he podido probar.** Para que la cita empiece en menos de 24 horas tendría que ser mañana, pero mañana puede ser sábado o pueden ser ya más de las 19:30. La prueba pasaría o fallaría según el día y la hora en que se ejecute: sería no determinista, porque `cancelar` compara con `datetime.now()` y no puedo controlar ese reloj desde la prueba. Lo mismo pasa con «la cita ya ha pasado»: no puedo crear una cita en el pasado por la API. Se podrá probar en la Parte G, cuando el reloj sea un puerto.

Resultado: `pytest -m caracterizacion -v` → **30 pruebas en verde** (contando cada caso parametrizado), en unos segundos y con PostgreSQL y Mailpit arrancados.


### Paso E.5: corregir la inyección SQL con la prueba primero (E7a, E7b y E6)

1. Escribí `tests/caracterizacion/test_seguridad.py`: reserva una cita para +34600111222 y pide el historial con el «teléfono» `x' OR '1'='1`. Lo que debería pasar es que no devuelva nada.
2. **E7a (rojo):** la prueba falla, con código de salida 1: la API devuelve la cita del otro paciente (Dr. Pablo Santos, dermatología).
3. Corregí `historial`: la consulta ahora es un texto fijo con un parámetro con nombre (`WHERE telefono = :t`) y el teléfono viaja aparte (`{"t": tel}`), igual que las demás consultas del archivo. Así la base de datos trata el valor siempre como dato y nunca como parte del SQL.
4. **E7b (verde):** la misma prueba pasa.
5. **E6:** la suite de caracterización completa sigue en verde (31 pruebas). He cambiado un comportamiento a propósito, y solo ese.

## Sesión 3 (Partes G y H)

### Parte G: refactorización a puertos y adaptadores

Cinco commits, uno por paso (G.2 a G.6), con `pytest -m caracterizacion -q` en verde (31 passed) después de G.5 y después de borrar `servicio_citas.py` (evidencia E9).

**¿Qué tres «flechas rojas» del mapa de la Parte B se han convertido en puertos? ¿Por qué el reloj es un puerto y no una llamada a `datetime.now()`?** Las tres: PostgreSQL es ahora el puerto `RepositorioCitas` (adaptador `RepositorioCitasSQL`), el servidor SMTP es el puerto `Notificador` (adaptador `NotificadorSMTP`) y el reloj del sistema es el puerto `Reloj` (adaptador `RelojSistema`). El reloj es un puerto porque la hora actual también es una dependencia externa: si el caso de uso llama a `datetime.now()`, el resultado de las reglas «no se reserva en el pasado» y «se cancela con 24 horas de antelación» depende del momento en que se ejecute la prueba. Con el puerto, en las pruebas le paso un `RelojFijo` y «ahora» es siempre el mismo instante, así que puedo probar exactamente 24 h, 24 h y 1 min o 23 h 59 min de antelación a cualquier hora del día.

### Paso G.8: tiempo y determinismo de la suite (E10a y E10b)

Medición con `scripts/medir_suites.sh` (cinco ejecuciones de cada suite):

```text
car 31 pruebas · media 1.422 s · 45.9 ms/prueba
uni 14 pruebas · media 0.016 s · 1.1 ms/prueba
```

1. **Pregunta:** cuando citas-api tenga 400 pruebas, ¿cuánto tardará la suite si todas fueran como las de caracterización y cuánto si el 90 % fueran unitarias?
2. **Datos:** tc = 45,9 ms; tu = 1,1 ms; N = 400; f = 0,9.
3. **Fórmula:** Ttodas = N × tc. Tpirámide = f × N × tu + (1 − f) × N × tc.
4. **Sustitución:**
   - Ttodas = 400 × 45,9 ms = 18 360 ms = 18,36 s.
   - Tpirámide = 0,9 × 400 × 1,1 ms + 0,1 × 400 × 45,9 ms = 396 ms + 1 836 ms = 2 232 ms ≈ 2,23 s.
   - Cociente = 18,36 / 2,23 ≈ 8,2.
5. **Comprobación de sentido:** el cociente (8,2) está entre 1 y tc / tu = 45,9 / 1,1 ≈ 41,7, como debe.
6. **Interpretación y decisión:** con la pirámide la suite es unas 8 veces más rápida. Mi suite unitaria **cumple RC-3** del plan: las 14 pruebas tardan 0,016 s de media (muy por debajo de 5 s), pasan con Docker parado (E10b: `docker ps` no lista ningún contenedor) y dan el mismo resultado en las cinco ejecuciones (14 passed las cinco veces). Y **la prueba de las 24 horas ya es determinista**: usa un `RelojFijo` y pasa igual a cualquier hora y cualquier día, cosa que en la Parte E era imposible.


### Parte H: la arquitectura como prueba (E11a y E11b)

Tres contratos de import-linter en `pyproject.toml`: capas (`api > adaptadores > aplicacion > dominio`), el dominio no importa frameworks ni infraestructura, y los casos de uso no importan tecnología. Con el código refactorizado: `Contracts: 3 kept, 0 broken`.

**Prueba de fuego (E11a):** añadí `import smtplib` y `from sqlalchemy import text` al principio de `dominio/modelos.py`. `lint-imports` terminó con código 1 y **dos** contratos BROKEN: el del dominio y el de los casos de uso. Después deshice el cambio con `git restore` y volvió a salir 3 kept, 0 broken (E11b).

**¿Por qué se rompe también el contrato de los casos de uso si no he tocado `aplicacion/`? ¿Qué dice eso de las dependencias transitivas?** Porque `aplicacion/citas.py` importa `citas_api.dominio.modelos`, y `modelos` ahora importa `smtplib` y `sqlalchemy`. La cadena `aplicacion.citas → dominio.modelos → smtplib` hace que los casos de uso dependan de esos módulos aunque no los importen directamente, y el contrato `forbidden` prohíbe tanto las dependencias directas como las indirectas. Una dependencia transitiva se hereda: basta un import en la capa de abajo para contaminar todas las que dependen de ella, y en una revisión que solo mira el diff de `modelos.py` no se vería que también afecta a `aplicacion/`. Por eso conviene comprobarlo con una herramienta que recorra todo el grafo.

## Sesión 4 (Partes I y J)

### Paso I.1: G0 con pre-commit

`pre-commit install` y `pre-commit run --all-files`: los diez hooks en Passed a la primera. Cada `rev` está fijado por SHA con la versión en un comentario `# frozen:`, porque una etiqueta se puede mover y un SHA no.

| Hook | Qué comprueba y por qué está en G0 |
|---|---|
| trailing-whitespace, end-of-file-fixer | Espacios sobrantes y salto de línea final; los corrigen solos y evitan diffs con ruido (excluyen `docs/evidencias/`, que no se retocan) |
| check-yaml, check-toml | Que `compose.yaml`, el workflow y `pyproject.toml` se pueden leer: un YAML roto rompe todo el pipeline |
| check-merge-conflict | Que no quedan marcas `<<<<<<<` de un conflicto mal resuelto (me habría servido al juntar las ramas de esta práctica) |
| check-added-large-files | Que nadie sube por error un archivo de más de 500 KB |
| ruff-check --fix, ruff-format | Estilo y errores comunes, corrigiendo lo que pueden |
| gitleaks | Secretos (tokens, contraseñas, claves privadas) antes de que entren en el historial, donde ya habría que rotarlos |
| import-linter (local) | Los tres contratos de arquitectura de la Parte H |

### Pasos I.2 e I.3: G1 y G2 en el pipeline (E13a)

Desactivé el análisis automático de SonarQube Cloud, guardé el token `reservasalud-ci` como secreto `SONAR_TOKEN` (con `gh secret set`, sin que se vea) y añadí `sonar-project.properties`, el workflow `calidad.yml` y la regla propia de Semgrep `sql-construida-con-cadenas`, que marca cualquier `text()` cuyo argumento no sea un literal fijo: la lección del Paso E.5 convertida en un control.

En el primer PR de los gates, tres jobs en verde (pruebas, Semgrep y SonarQube) y uno en rojo, «G1 · SCA (Trivy)», con `Total: 4 (HIGH: 4, CRITICAL: 0)` en `python-multipart 0.0.17`: CVE-2024-53981, CVE-2026-24486, CVE-2026-42561 y CVE-2026-53539 (E13a).

### Paso I.4: la CVE que bloquea G1 (ADR-0003)

`grep -rn "multipart\|Form(\|UploadFile" src/` no encuentra nada; entró en el commit «wip justificantes», una funcionalidad aplazada; y ningún paquete depende de ella. La eliminé de `requirements.in`, regeneré el lockfile con `pip-compile`, la desinstalé del entorno y las pruebas siguen en verde. La decisión está en `docs/adr/0003-eliminar-python-multipart.md`. El PR que abra Dependabot para subirla de versión se cierra sin fusionar, enlazando la ADR.

**¿Qué ventaja tiene Trivy en el pipeline frente a Dependabot, y Dependabot frente a Trivy?** Trivy en el pipeline actúa en el momento del cambio y **bloquea**: si un PR mete o mantiene una dependencia con una CVE alta, no se puede fusionar, así que lo vulnerable no entra en `main`. Pero solo mira cuando se ejecuta el pipeline: si mañana se publica una CVE nueva de una dependencia que hoy está limpia y nadie abre un PR, Trivy no se entera. Dependabot, en cambio, vigila el repositorio de forma **continua** contra la base de datos de avisos: cuando se publica la CVE nueva, abre una alerta y un PR con la versión corregida aunque nadie toque el código. Lo que no hace es bloquear nada por sí solo. Por eso se complementan: Trivy impide que entre lo conocido; Dependabot avisa de lo que se descubre después.

### Paso I.5: G3, CODEOWNERS y la regla definitiva de main

`.github/CODEOWNERS` pone como propietarios de todo el repositorio a mi usuario y al de mi revisor, Víctor (hutsebautvictor-star), que ya es colaborador. En el ruleset «main protegida» activé: 1 aprobación obligatoria, descartar aprobaciones antiguas cuando llegan commits nuevos, revisión obligatoria de un code owner, aprobación del último push, conversaciones resueltas antes de fusionar y los cuatro checks obligatorios con la rama al día («G1 · Build, estilo, arquitectura y pruebas», «G1 · SAST (Semgrep)», «G1 · SCA (Trivy)» y «G2 · SonarQube Cloud (Sonar way)»).

### Paso I.6: cada gate visto fallar (E12 y E14)

| Gate | Prueba de fuego | Resultado | Evidencia |
|---|---|---|---|
| G0 | Archivo con un token falso `ghp_…` generado al momento | Gitleaks: regla `github-pat`, `leaks found: 1`; el commit no se crea (código 1) | E12a |
| G0 | `from sqlalchemy import text` en `dominio/modelos.py` | import-linter rompe dos contratos (dominio y, de forma transitiva, casos de uso); el commit no se crea (código 1) | E12b |
| G1 | `historial` con la consulta en un f-string, en el PR #28 | «G1 · SAST (Semgrep)» en rojo con mi regla `sql-construida-con-cadenas`; también falla la prueba de inyección | E14a |
| G3 | PR inocuo #29 (una línea en la bitácora), con los cuatro checks en verde | `gh pr merge` rechazado: «the base branch policy prohibits the merge»; `reviewDecision: REVIEW_REQUIRED` | E14b y E14c |

Los PR #28 y #29 se cerraron sin fusionar y sus ramas se borraron. En el E12b añadí `# noqa: F401` al import para que el hook de Ruff no lo borrara solo antes de que lo viera import-linter.

**¿Y G2?** Si en un PR añado una función nueva en `dominio/modelos.py` sin ninguna prueba que la ejecute, falla la condición de **cobertura del código nuevo ≥ 80 %** de «Sonar way». El umbral se aplica solo al código nuevo para no exigir arreglar todo el pasado de golpe, pero sí impedir que lo nuevo entre sin probar.

### Paso J.1: cierre del plan v0.1

En `docs/quality/PLAN-ACS.md`, G0 a G3 pasan de «en implantación» a **implantados**, cada uno con su evidencia, y la columna v1.0.0 de §12 queda rellena con lo que mide ahora el repositorio. En §8 añadí cuándo empieza a contar el plazo de corrección (la pregunta de Víctor en el PR del plan) y un riesgo aceptado. `pyproject.toml` pasa a la versión 1.0.0.

| Métrica | v0.9 (Parte C) | v1.0.0 |
|---|---|---|
| Vulnerabilidades (SonarQube) | 9 (seguridad E) | 1 (contraseña por defecto de desarrollo en `api/app.py`, riesgo aceptado) |
| Ratio de deuda técnica | 0,2 % (A) | 0,0 % (A) |
| V(G) máxima | 13 (`reservar`) | 8 (`validar_solicitud`) |
| Cobertura | sin medir | 99,3 % |
| Pruebas | 1 | 45 (31 de caracterización y 14 unitarias) |
| Contratos de arquitectura | no existían | 3 cumplidos |

Lo que más ha cambiado no lo recoge la nota de mantenibilidad, que ya era A: la complejidad máxima bajó de 13 a 8, las reglas se prueban sin Docker en milisegundos y la arquitectura se comprueba sola en cada commit. La vulnerabilidad que queda es la contraseña del Postgres de desarrollo como valor por defecto; no es una credencial real, pero SonarQube la marca como BLOCKER y la dejo como riesgo aceptado con responsable y plazo (Lab 4).

### Paso J.2: Release v1.0.0

Con el PR #33 fusionado, etiqueté `main` (`dba235b`) como **v1.0.0** con `gh release create` y notas generadas a partir de los PR. `paquete_evidencias.sh` empaquetó las 23 evidencias en `evidencias-lab2-E037.tar.gz` junto con su suma SHA-256, y ambos archivos van adjuntos a la Release. La E15 guarda la salida de `gh release view` con la etiqueta, la URL y los dos adjuntos.
