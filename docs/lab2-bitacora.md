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


## Sesión 2 (Partes D a F)

## Sesión 3 (Partes G y H)

## Sesión 4 (Partes I y J)
