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

## Sesión 3 (Partes G y H)

## Sesión 4 (Partes I y J)
