He leído la política de uso de IA de la asignatura.

# Declaración de uso de IA · Lab 2 · E037

> Nota: por indicación del profesor (Dr. Richard, 9/12/2026), los campos «Qué hace» de las entradas 6 a 10 los redacta Claude a partir de lo que entendí de cada paso, y los he revisado.

## Entrada 1

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** Ahora tenemos que hacer la siguiente practica el zip necesario ya esta descargado (adjuntando el PDF de la guía del Lab 2)
- **Código recibido (el fragmento, o la ruta del archivo donde está):** Órdenes de comprobación: `python3 --version`, `git --version`, `gh --version`, `gh auth status`, `docker --version`, `docker compose version`, `make --version`, `docker run --rm hello-world`
- **Dónde lo usé (parte, archivo o pregunta):** Parte 0 (comprobar el equipo)
- **Propósito (para qué lo necesitaba):** Comprobar que el equipo tiene lo necesario para el laboratorio en macOS
- **Qué hace (con mis palabras; línea a línea si es corto):** Comprueba que Docker arranca contenedores de verdad con el hello-world y que la CLI de GitHub tiene la sesión iniciada en mi cuenta.
- **Evidencia de ejecución:** Evidencia E1 (docs/evidencias/lab2/E1_*.txt)

## Entrada 2

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** primero abreme el vs code con el codigo y eso
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `cd ~ && cp ~/Downloads/reservasalud-lab2.zip . && unzip -q reservasalud-lab2.zip && cd reservasalud && git log --oneline | head -5 && git tag && code .`
- **Dónde lo usé (parte, archivo o pregunta):** Parte A, Paso A.1 (descomprimir el repositorio)
- **Propósito (para qué lo necesitaba):** Descomprimir el repositorio con su historial y abrirlo en VS Code
- **Qué hace (con mis palabras; línea a línea si es corto):** Descomprime el zip, que ya venía con el historial de Git y la etiqueta `lab2-inicio`, y abre la carpeta en VS Code.
- **Evidencia de ejecución:** Etiqueta `lab2-inicio` visible en GitHub (Tags)

## Entrada 3

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** [Captura de pantalla de la terminal con la salida de las órdenes de la Parte 0, sin texto]
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `gh repo create reservasalud --public --source=. --remote=origin --push`, `git push origin --tags` y el bloque del Paso A.3 (Issue, rama `chore/plantilla-pr`, `git mv` de la plantilla, commit, push y `gh pr create`); se usa `python3.12` porque `python3` del Mac es la 3.9
- **Dónde lo usé (parte, archivo o pregunta):** Parte A, Pasos A.2 y A.3 (publicar el repositorio y primer PR)
- **Propósito (para qué lo necesitaba):** Crear el repositorio público y activar la plantilla de PR
- **Qué hace (con mis palabras; línea a línea si es corto):** Crea el repositorio en GitHub subiendo el código local y aplica el flujo de trabajo con issue, rama, commit y pull request.
- **Evidencia de ejecución:** PR #2 fusionado

## Entrada 4

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** recuerda que seguimos yendo con victor, cuando toque hay que mandarle solicitud y que hay que seguir el formato de la anterior practic (con dos capturas de la salida de A.2 y A.3)
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `gh pr merge 2 --squash --delete-branch`, `git switch main && git pull` y `gh api -X PUT repos/pedromedinaps4-del/reservasalud/collaborators/hutsebautvictor-star -f permission=push`. Además, Claude creó desde el navegador el ruleset «main protegida» (Active, rama por defecto, Restrict deletions, Block force pushes y Require a pull request con 0 aprobaciones); yo introduje el código de verificación de GitHub
- **Dónde lo usé (parte, archivo o pregunta):** Parte A, Pasos A.4 y A.5 (revisor y protección de main)
- **Propósito (para qué lo necesitaba):** Fusionar el primer PR, invitar al revisor y proteger main
- **Qué hace (con mis palabras; línea a línea si es corto):** Activa la protección en `main` para obligar a usar pull requests en vez de subir cambios directos, e invita a Víctor como colaborador al repositorio.
- **Evidencia de ejecución:** Evidencias E2 y E2b

## Entrada 5

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** hecho (con la salida de la fusión del PR #2 y de la invitación)
- **Código recibido (el fragmento, o la ruta del archivo donde está):** El bloque del Paso A.6 (Issue, rama `ci/dependabot`, `git mv plantillas/dependabot.yml .github/dependabot.yml`, commit y push) y `gh pr create --body-file` con una descripción en inglés según la plantilla de PR, preparada por Claude. Además, Claude activó desde el navegador Dependency graph, Dependabot alerts, Dependabot security updates y Grouped security updates; después fusioné con `gh pr merge 4 --squash --delete-branch`
- **Dónde lo usé (parte, archivo o pregunta):** Parte A, Paso A.6 (Dependabot)
- **Propósito (para qué lo necesitaba):** Activar Dependabot por Pull Request
- **Qué hace (con mis palabras; línea a línea si es corto):** Configura Dependabot para que detecte fallos de seguridad en las dependencias y abra pull requests automáticamente para actualizarlas.
- **Evidencia de ejecución:** PR #4 fusionado

## Entrada 6

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** E037 es mi numero
- **Código recibido (el fragmento, o la ruta del archivo donde está):** El bloque del Paso A.7 (crear `docs/evidencias/estudiante.env` y `docs/lab2-ia.md`, comprobar que no hay archivos de agente) y las órdenes de las evidencias E1, E2 y E2b (en E1, `python3.12` en lugar de `python3`)
- **Dónde lo usé (parte, archivo o pregunta):** Parte A, Paso A.7 (declaración de IA y evidencias)
- **Propósito (para qué lo necesitaba):** Preparar la declaración de IA y guardar las primeras evidencias
- **Qué hace (con mis palabras; línea a línea si es corto):** Guarda mi código E037 en `estudiante.env` y usa `evidencia.sh` para ejecutar cada orden y guardar su salida, con la hora y el código de salida, en `docs/evidencias/lab2/`, apuntándola en `INDICE.md`. La E2 termina con código 1 porque GitHub rechaza el push directo a `main`, lo que demuestra que la protección funciona.
- **Evidencia de ejecución:** Evidencias E1, E2 y E2b

## Entrada 7

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** bueno vamos a seguir con la practica
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `python3.12 -m venv .venv`, `.venv/bin/pip install -r requirements.txt -r requirements-dev.txt`, `.venv/bin/pip install --no-deps -e .`, `source .venv/bin/activate`, `make arrancar` y `docker compose ps` (equivale a `make entorno`, pero con Python 3.12)
- **Dónde lo usé (parte, archivo o pregunta):** Parte B, Paso B.1 (entorno y servicios)
- **Propósito (para qué lo necesitaba):** Crear el entorno virtual con Python 3.12 y arrancar PostgreSQL, Mailpit y la API
- **Qué hace (con mis palabras; línea a línea si es corto):** Crea el entorno virtual con Python 3.12 (el `python3` del Mac es la 3.9), instala las dependencias y levanta con Docker Compose PostgreSQL, Mailpit y la API.
- **Evidencia de ejecución:** Salida de `docker compose ps` con los tres servicios en marcha

## Entrada 8

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** [Captura de pantalla de la terminal con la salida de `make arrancar` y `docker compose ps`, y el archivo de texto con la salida de la instalación]
- **Código recibido (el fragmento, o la ruta del archivo donde está):** Dos órdenes `curl` (POST /citas y GET /pacientes/600111333/citas) con los puertos 18000 y 18025 del `compose.yaml` (la guía dice 8000 y 8025)
- **Dónde lo usé (parte, archivo o pregunta):** Parte B, Paso B.2 (reservar una cita)
- **Propósito (para qué lo necesitaba):** Reservar una cita de prueba y ver el SMS en Mailpit
- **Qué hace (con mis palabras; línea a línea si es corto):** El POST reserva una cita de prueba y el GET lista las citas de ese paciente. Uso los puertos 18000 y 18025 porque son los que vienen en el `compose.yaml`.
- **Evidencia de ejecución:** Evidencia E3

## Entrada 9

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** [Capturas de pantalla de la terminal con la reserva, de /docs y de Mailpit, sin texto]
- **Código recibido (el fragmento, o la ruta del archivo donde está):** Cinco órdenes `curl` a POST /citas, cada una incumpliendo una regla distinta (especialidad desconocida, sábado, hora antes de abrir, minuto que no es múltiplo de 15 y teléfono corto)
- **Dónde lo usé (parte, archivo o pregunta):** Parte B, Paso B.3 (reglas de negocio)
- **Propósito (para qué lo necesitaba):** Comprobar que la API rechaza solicitudes por motivos distintos
- **Qué hace (con mis palabras; línea a línea si es corto):** Cada `curl` manda una reserva que incumple una regla distinta, y la API la rechaza con un 422 y el motivo.
- **Evidencia de ejecución:** Salida de las cinco órdenes en la bitácora de la sesión 1

## Entrada 10

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** donde esta el menu / que codigo hace falta? / mis prompt son literlamente capturas de pantalla, como podemos meter eso en la declaracion de ia?
- **Código recibido (el fragmento, o la ruta del archivo donde está):** no aplica
- **Dónde lo usé (parte, archivo o pregunta):** Partes 0 y A (abrir la terminal de VS Code, qué es el código de clase y cómo declarar los prompts que son capturas)
- **Propósito (para qué lo necesitaba):** dudas, usando la IA como tutor
- **Qué hace (con mis palabras; línea a línea si es corto):** No hubo código: solo dudas sobre dónde estaba la terminal de VS Code, qué era el código E037 y cómo declarar los prompts que eran capturas.
- **Evidencia de ejecución:** no aplica


<!--
Si usáis IA: borrad la línea «No he usado IA.» y copiad el bloque de abajo una vez por cada uso,
numerando las entradas (## Entrada 1, ## Entrada 2…). La entrada de ejemplo sin tocar no cuenta.
Los siete campos son obligatorios; si fue solo como tutor o para la ortografía, escribid
«no aplica» en «Código recibido» y en «Evidencia de ejecución».

## Entrada N

- **Herramienta:**
- **Prompt (literal, copiado tal cual):**
- **Código recibido (el fragmento, o la ruta del archivo donde está):**
- **Dónde lo usé (parte, archivo o pregunta):**
- **Propósito (para qué lo necesitaba):**
- **Qué hace (con mis palabras; línea a línea si es corto):**
- **Evidencia de ejecución:**
-->

## Entrada 11

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** venga seguimos / [Capturas de la terminal con el merge del PR #6, la evidencia E3 y los rechazos, sin texto]
- **Código recibido (el fragmento, o la ruta del archivo donde está):** la orden de la evidencia E3 con los puertos 18000 y 18025, un bucle con cinco `curl` de rechazo (la primera versión usaba «pediatria», que no existe, y la corregí a «dermatologia») y la entrada de la sesión 1 en `docs/lab2-bitacora.md`
- **Dónde lo usé (parte, archivo o pregunta):** Paso 0, Paso A.7, Partes B.2, B.3 y B.4 (`docs/lab2-bitacora.md`)
- **Propósito (para qué lo necesitaba):** guardar la E3, comprobar las reglas de negocio y redactar la entrada de la sesión 1, por indicación del profesor
- **Qué hace (con mis palabras; línea a línea si es corto):** La E3 reserva una cita de cardiología, consulta el historial del paciente y saca el SMS de Mailpit. El bucle manda cinco reservas que incumplen una regla cada una y muestra el motivo y el código HTTP. La bitácora recoge mis versiones, las reglas de `reservar` y `cancelar` y el mapa con las tres flechas rojas (base de datos, SMTP y reloj).
- **Evidencia de ejecución:** Evidencia E3 y salida de los rechazos en la bitácora de la sesión 1

## Entrada 12

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** [Captura de la terminal con el PR #8 creado, sin texto] / [Archivo de texto con la salida de las evidencias E4 y E5]
- **Código recibido (el fragmento, o la ruta del archivo donde está):** las órdenes de las evidencias E4 y E5 con la clave `pedromedinaps4-del_reservasalud`, las órdenes de C.2, C.3 y C.5 con el puerto 18000, y la sección de la Parte C en `docs/lab2-bitacora.md`. Claude también rellenó en el navegador el borrador privado de aviso de seguridad GHSA-mxqm-8g99-8pw7.
- **Dónde lo usé (parte, archivo o pregunta):** Parte C, Pasos C.1 a C.5 (`docs/lab2-bitacora.md`)
- **Propósito (para qué lo necesitaba):** guardar la línea base de SonarQube, medir complejidad, hotspots y deuda, y documentar la inyección SQL, por indicación del profesor
- **Qué hace (con mis palabras; línea a línea si es corto):** La E4 pide a la API pública de SonarQube Cloud las siete medidas de la línea base. La E5 cuenta cuántas veces se ha cambiado cada archivo, quién cambia el servicio y la complejidad de cada función con Ruff. Las dos peticiones de C.5 comparan el historial de un paciente con el que devuelve la consulta inyectada, que trae las citas de todos.
- **Evidencia de ejecución:** Evidencias E4 y E5, y el borrador de aviso de seguridad

## Entrada 13

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** ISSUE=$(gh issue create --title "Diagnóstico de la Parte C..." ...) [pegué los comandos del PR de la Parte C para seguir]
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `docs/quality/PLAN-ACS.md` (versión 0.1) y `docs/adr/0001-arquitectura-hexagonal.md`
- **Dónde lo usé (parte, archivo o pregunta):** Parte D, Pasos D.1 a D.3
- **Propósito (para qué lo necesitaba):** redactar el plan de ACS v0.1 con los requisitos RC-n a partir de mi línea base y la ADR de la arquitectura hexagonal, por indicación del profesor
- **Qué hace (con mis palabras; línea a línea si es corto):** El plan fija qué es citas-api, la línea base de la Parte C, seis requisitos medibles (seguridad, arquitectura, pruebas sin Docker, V(G) ≤ 10, cobertura nueva ≥ 80 % y un SLO para el Lab 5), la normativa, los roles, cuándo está terminado un PR, los gates G0 a G6 con sus cinco elementos, los plazos de seguridad, las métricas y los riesgos. La ADR explica por qué pasamos a puertos y adaptadores con los datos de la Parte C, qué otras opciones había y con qué indicador sabremos si nos equivocamos.
- **Evidencia de ejecución:** PR del plan de ACS v0.1

## Entrada 14

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** vamos a seguir con todo lo que no dependa de fusionar PRs
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `tests/caracterizacion/test_reservar.py`, `tests/caracterizacion/test_horario.py`, `tests/caracterizacion/test_cancelar_historial.py` y la parte E de la sesión 2 en `docs/lab2-bitacora.md`
- **Dónde lo usé (parte, archivo o pregunta):** Parte E, Pasos E.2 a E.4
- **Propósito (para qué lo necesitaba):** fijar con pruebas lo que hace hoy citas-api antes de refactorizar, por indicación del profesor
- **Qué hace (con mis palabras; línea a línea si es corto):** Cada prueba sigue preparar, actuar y comprobar: hace una o varias reservas o cancelaciones con el `TestClient` y comprueba la respuesta completa y el SMS en Mailpit. Las entradas no válidas y las horas del horario van en pruebas parametrizadas, una por caso. Dos pruebas fijan comportamientos raros sin corregirlos: el solapamiento de cardiología a las 10:00 y 10:15, y la cita de las 19:30 que termina a las 20:15.
- **Evidencia de ejecución:** `pytest -m caracterizacion -v` con 30 pruebas en verde (evidencia E6 tras la corrección del Paso E.5)

## Entrada 15

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** [Capturas de la terminal con el PR #15 creado y la evidencia E7a en rojo, sin texto]
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `tests/caracterizacion/test_seguridad.py` (el de la guía) y el cambio en `historial` de `src/citas_api/servicio_citas.py`: `" WHERE telefono = :t ORDER BY inicio"` con `{"t": tel}` en lugar del f-string
- **Dónde lo usé (parte, archivo o pregunta):** Parte E, Paso E.5
- **Propósito (para qué lo necesitaba):** corregir la inyección SQL del historial con una prueba de regresión escrita antes
- **Qué hace (con mis palabras; línea a línea si es corto):** La prueba reserva una cita de un paciente y pide el historial con un teléfono que intenta inyectar `OR '1'='1'`; espera una lista vacía. La corrección deja la consulta fija con el marcador `:t` y pasa el teléfono como parámetro, así que PostgreSQL lo compara como texto y la condición inyectada ya no se ejecuta.
- **Evidencia de ejecución:** E7a (rojo, código 1), E7b (verde) y E6 (suite completa en verde)

## Entrada 16

- **Herramienta:** GitHub Copilot Chat (VS Code), en modo chat, sin cambios en el repositorio
- **Prompt (literal, copiado tal cual):** Actúa como revisor senior de código Python. Revisa este archivo como si fuera un Pull Request. Para cada problema indica: línea, principio o regla que incumple, gravedad (alta, media, baja) y una propuesta concreta de cambio. Incluye diseño (SOLID), seguridad, pruebas y estilo. [seguido del contenido de `src/citas_api/servicio_citas.py`]
- **Código recibido (el fragmento, o la ruta del archivo donde está):** ninguno aplicado; la revisión completa está en `docs/evidencias/lab2/E8_revision-ia.md`
- **Dónde lo usé (parte, archivo o pregunta):** Parte F, Pasos F.2 y F.3 (`docs/revision-estructural.md`)
- **Propósito (para qué lo necesitaba):** la revisión con IA que pide la guía, para auditarla
- **Qué hace (con mis palabras; línea a línea si es corto):** Copilot lista problemas del servicio con línea, principio, gravedad y propuesta. No apliqué ningún cambio: clasifiqué cada comentario como correcto, discutible o alucinación con una prueba (mis pruebas de caracterización, la salida de Ruff, una ejecución de Python o la documentación de PostgreSQL).
- **Evidencia de ejecución:** E8

## Entrada 17

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** [Pegué la revisión de Copilot en el chat, en dos partes]
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `docs/revision-estructural.md` (mi tabla SOLID y la tabla de auditoría) y `docs/evidencias/lab2/E8_revision-ia.md` (la revisión de Copilot copiada tal cual)
- **Dónde lo usé (parte, archivo o pregunta):** Parte F, Pasos F.1 y F.3
- **Propósito (para qué lo necesitaba):** redactar la revisión estructural y la auditoría de la revisión de la IA, por indicación del profesor
- **Qué hace (con mis palabras; línea a línea si es corto):** La primera tabla recoge ocho problemas de diseño del servicio como comentarios de PR con etiqueta, severidad y propuesta. La segunda clasifica los quince comentarios de Copilot con su prueba: la mayoría son correctos, varios discutibles por la solución o la gravedad, y uno mezcla un problema real con una propuesta equivocada («constraint exclusion» y `TSTZRANGE`).
- **Evidencia de ejecución:** E8 y `docs/revision-estructural.md`

## Entrada 18

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** [Captura de la terminal con el PR de la Parte F creado, sin texto]
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `src/citas_api/dominio/errores.py`, `modelos.py` y `puertos.py` (los de la guía), `src/citas_api/aplicacion/citas.py` (`ReservarCita` de la guía; `CancelarCita` y `ConsultarHistorial` completados), `src/citas_api/adaptadores/` (repositorio SQL completado, notificador SMTP y reloj del sistema), `src/citas_api/api/app.py` y `src/citas_api/main.py` (los de la guía, con los puertos por defecto del heredado) y el bloque de órdenes que hace un commit por paso
- **Dónde lo usé (parte, archivo o pregunta):** Parte G, Pasos G.2 a G.6
- **Propósito (para qué lo necesitaba):** refactorizar citas-api a puertos y adaptadores sin cambiar su comportamiento
- **Qué hace (con mis palabras; línea a línea si es corto):** El dominio tiene las reglas como funciones puras que reciben la hora como parámetro y lanzan errores propios, sin HTTP. Los puertos son tres Protocol (repositorio, notificador y reloj). Los casos de uso reciben esos puertos por el constructor y solo hablan con el exterior a través de ellos. Los adaptadores implementan los puertos con SQLAlchemy, smtplib y `datetime.now()`. `app.py` es la raíz de composición: elige los adaptadores reales y traduce los errores de dominio a 404, 409 o 422. Cada paso se commiteó solo si las pruebas de caracterización seguían en verde.
- **Evidencia de ejecución:** E9 (commits por paso y 31 pruebas de caracterización en verde sin `servicio_citas.py`)

## Entrada 19

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** [Capturas de la terminal con los commits de la refactorización y las evidencias E9, E10a y E10b, sin texto]
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `tests/unit/dobles.py` (el de la guía), `tests/unit/test_casos_de_uso.py` (las dos de la guía y el resto completadas), `tests/unit/test_api.py`, y la sesión 3 (Parte G) de `docs/lab2-bitacora.md` con el cálculo de la pirámide
- **Dónde lo usé (parte, archivo o pregunta):** Parte G, Pasos G.7 y G.8
- **Propósito (para qué lo necesitaba):** probar las reglas sin Docker con dobles y medir la diferencia de tiempo, por indicación del profesor
- **Qué hace (con mis palabras; línea a línea si es corto):** El repositorio en memoria es un fake, el notificador espía guarda los SMS que se habrían enviado y el reloj fijo es un stub que siempre devuelve la misma hora. Con ellos pruebo los casos de uso: sin profesionales libres no se envía SMS, cancelar una cita inexistente o pasada falla, y la regla de las 24 horas con sus valores límite (24 h 1 min y 24 h exactas se permiten, 23 h 59 min no). `test_api.py` monta la app con `crear_app` y los dobles y comprueba que los errores se traducen a 404 y 422.
- **Evidencia de ejecución:** E10a (medición) y E10b (14 pruebas unitarias en verde con Docker parado)

## Entrada 20

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** [Capturas de la terminal con el PR #23 creado y `lint-imports` con 3 kept, sin texto]
- **Código recibido (el fragmento, o la ruta del archivo donde está):** la configuración `[tool.importlinter]` de `pyproject.toml` (la de la guía), los dos imports temporales de la prueba de fuego, `docs/adr/0002-arquitectura-como-prueba.md` y la Parte H de `docs/lab2-bitacora.md`
- **Dónde lo usé (parte, archivo o pregunta):** Parte H, Pasos H.1 a H.3
- **Propósito (para qué lo necesitaba):** convertir la arquitectura de la ADR-0001 en una prueba automática y documentar la decisión, por indicación del profesor
- **Qué hace (con mis palabras; línea a línea si es corto):** import-linter construye el grafo de imports de `citas_api` (incluidos los paquetes externos) y comprueba tres contratos: que cada capa solo importe las de debajo, que el dominio no importe frameworks ni infraestructura y que los casos de uso no importen tecnología. Los dos imports de la prueba de fuego sirven para ver que el control falla de verdad, también por una dependencia transitiva.
- **Evidencia de ejecución:** E11a (dos contratos rotos, código 1) y E11b (3 kept, 0 broken)

## Entrada 21

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** vamos a seguir / me dice paste your secret, eso que es? / [Capturas de la terminal con pre-commit, el PR #27 y los checks, sin texto]
- **Código recibido (el fragmento, o la ruta del archivo donde está):** `.pre-commit-config.yaml`, `.github/workflows/calidad.yml` y `.github/CODEOWNERS` (copiados de `plantillas/` con mis usuarios), `sonar-project.properties` con mis claves, `.semgrep/reservasalud.yml` (la regla de la guía), la eliminación de `python-multipart` de `requirements.in`, `docs/adr/0003-eliminar-python-multipart.md` y la Parte I de `docs/lab2-bitacora.md`. Claude desactivó en el navegador el análisis automático de SonarQube Cloud; el token lo generé y guardé yo.
- **Dónde lo usé (parte, archivo o pregunta):** Parte I, Pasos I.1 a I.5
- **Propósito (para qué lo necesitaba):** poner en marcha los gates G0 a G3 y resolver la CVE que bloquea G1, por indicación del profesor
- **Qué hace (con mis palabras; línea a línea si es corto):** pre-commit ejecuta antes de cada commit los hooks de formato, YAML/TOML, conflictos, archivos grandes, Ruff, Gitleaks e import-linter. El workflow lanza en cada PR las pruebas con cobertura, Semgrep con mi regla contra el SQL construido con cadenas, Trivy sobre el lockfile y SonarQube, que espera el veredicto del quality gate. CODEOWNERS hace que cualquier cambio necesite la aprobación de un propietario. Quité `python-multipart` porque no la usa nadie y tenía cuatro CVE altas.
- **Evidencia de ejecución:** E13a (Trivy en rojo) y E13b (cuatro checks en verde)

## Entrada 23

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** acepta todos los prs y comprueba que victor haya aceptado los nuestros y lo que le falta por hacer / bueno vamos a terminar lo que nos quede
- **Código recibido (el fragmento, o la ruta del archivo donde está):** los scripts `j1.py` y `j1b.py` (fuera del repositorio) que actualizan `docs/quality/PLAN-ACS.md`, `pyproject.toml`, `docs/evidencias/lab2/INDICE.md`, la bitácora y esta declaración; las órdenes de la Release v1.0.0 y del paquete de evidencias. Claude también publicó en GitHub, a petición mía, las revisiones de los PR #9 y #17 de Víctor (F.4) y mi respuesta a su `question:` en el PR #12.
- **Dónde lo usé (parte, archivo o pregunta):** Parte F.4 y Parte J
- **Propósito (para qué lo necesitaba):** revisar el trabajo de mi compañero, cerrar el plan v0.1 con las métricas de la Release y publicar la versión 1.0.0, por indicación del profesor
- **Qué hace (con mis palabras; línea a línea si es corto):** Los scripts cambian el estado de G0 a G3 a implantados con su evidencia, rellenan la columna v1.0.0 con las medidas actuales (SonarQube, Ruff, pytest e import-linter), explican cuándo empieza el plazo de corrección, documentan el riesgo aceptado de la contraseña de desarrollo, suben la versión a 1.0.0 y completan los enlaces de `INDICE.md`. La Release etiqueta `main` como v1.0.0 y lleva adjunto el paquete de evidencias con su suma SHA-256.
- **Evidencia de ejecución:** PR del cierre del plan y E15

## Entrada 23

- **Herramienta:** Claude (claude.ai)
- **Prompt (literal, copiado tal cual):** acepta todos los prs y comprueba que victor haya aceptado los nuestros y lo que le falta por hacer / bueno vamos a terminar lo que nos quede
- **Código recibido (el fragmento, o la ruta del archivo donde está):** los scripts `j1.py` y `j1b.py` (fuera del repositorio) que actualizan `docs/quality/PLAN-ACS.md`, `pyproject.toml`, `docs/evidencias/lab2/INDICE.md`, la bitácora y esta declaración; las órdenes de la Release v1.0.0 y del paquete de evidencias. Claude también publicó en GitHub, a petición mía, las revisiones de los PR #9 y #17 de Víctor (F.4) y mi respuesta a su `question:` en el PR #12.
- **Dónde lo usé (parte, archivo o pregunta):** Parte F.4 y Parte J
- **Propósito (para qué lo necesitaba):** revisar el trabajo de mi compañero, cerrar el plan v0.1 con las métricas de la Release y publicar la versión 1.0.0, por indicación del profesor
- **Qué hace (con mis palabras; línea a línea si es corto):** Los scripts cambian el estado de G0 a G3 a implantados con su evidencia, rellenan la columna v1.0.0 con las medidas actuales (SonarQube, Ruff, pytest e import-linter), explican cuándo empieza el plazo de corrección, documentan el riesgo aceptado de la contraseña de desarrollo, suben la versión a 1.0.0 y completan los enlaces de `INDICE.md`. La Release etiqueta `main` como v1.0.0 y lleva adjunto el paquete de evidencias con su suma SHA-256.
- **Evidencia de ejecución:** PR del cierre del plan y E15
