# Plan de ACS · ReservaSalud · citas-api · v0.1

<!--
Estructura de las diapositivas 3.8.3 (contenido mínimo de cada sección) y 3.8.4
(extracto del plan v3.2 de ReservaSalud) del Tema 3.
Este documento explica el QUÉ y el PORQUÉ. El CÓMO ejecutable vive en el repositorio:
.github/workflows/, .pre-commit-config.yaml, pyproject.toml, sonar-project.properties...
Cada cambio de este plan se hace por Pull Request, como el código.
-->

| Versión | Fecha | Autor | Cambios |
|---|---|---|---|
| 0.0 | — | — | Plantilla vacía |
| 0.1 | 2026-12-09 | E037 | Primera versión: alcance, línea base de la Parte C, requisitos RC-1 a RC-6, normativa, roles, DoD, inicio de la estrategia de pruebas, gates G0 a G6, seguridad, métricas, riesgos y revisión |
| 0.1 · cierre Lab 2 | 2026-12-11 | E037 | G0 a G3 pasan a implantados con su evidencia; columna v1.0.0 de §12 con las mediciones de la Release; riesgo aceptado de la contraseña de desarrollo en §8 |
| 0.1 · cierre Lab 2 | 2026-12-11 | E037 | G0 a G3 pasan a implantados con su evidencia; columna v1.0.0 de §12 con las mediciones de la Release; riesgo aceptado de la contraseña de desarrollo en §8 |

## 1. Propósito, alcance y contexto  ·  Lab 2

**Producto.** `citas-api` (versión 0.9.0) es la API HTTP de ReservaSalud para reservar, cancelar y consultar citas médicas de tres especialidades (cardiología, dermatología y medicina general). Guarda las citas en PostgreSQL y avisa al paciente por SMS (en desarrollo, a través de Mailpit). La usan los pacientes, desde la web y la app, y el personal de recepción.

**Alcance de este plan.** Solo `citas-api` y su repositorio. Quedan fuera la web, la app móvil y la IA de sugerencia de huecos, salvo en lo normativo (§2).

**Línea base (Parte C, 9/12/2026, commit cadc6a0).**

| Medida | Valor |
|---|---|
| Líneas de código (SonarQube) | 622 |
| Deuda técnica / ratio | 36 min / 0,2 % (mantenibilidad A) |
| Vulnerabilidades / calificación de seguridad | 9 / E (1 BLOCKER de inyección SQL en `historial`, contraseñas en el código) |
| Duplicaciones | 0,0 % |
| V(G) máxima | 13 (`reservar`); `cancelar` 5 |
| Hotspot | `servicio_citas.py`: 10 cambios × V(G) 24 = 240 (frente a 15 de `main.py`) |
| Bus factor del hotspot | 80 % de los cambios de una sola persona |
| Commits con Conventional Commits | 4 de 15 |
| Pruebas automáticas | 1 de ejemplo, sin cobertura medida |

**Características críticas (ISO/IEC 25010:2023).** Seguridad, fiabilidad e interacción, como en el plan de ReservaSalud, más la mantenibilidad, que es lo que el diagnóstico muestra que falla.

**Requisitos de calidad medibles (GQM).**

| ID | Característica · subcaracterística | Requisito medible | Cómo se mide (evidencia) |
|---|---|---|---|
| RC-1 | Seguridad · Confidencialidad | 0 vulnerabilidades altas o críticas abiertas más allá del plazo de §8 | Semgrep y Trivy en G1, SonarQube Cloud en G2 |
| RC-2 | Mantenibilidad · Modularidad | 0 contratos de arquitectura rotos en `main` | import-linter en G0 y G1 |
| RC-3 | Mantenibilidad · Capacidad para ser probado | Las pruebas unitarias de los casos de uso se ejecutan sin Docker ni red, en menos de 5 s, y dan el mismo resultado en 3 ejecuciones seguidas | `pytest tests/unitarias` en G1 y medición de la Parte G (`scripts/medir_suites.sh`) |
| RC-4 | Mantenibilidad · Analizabilidad | Ninguna función nueva o modificada con V(G) > 10 | Ruff con C901 y `max-complexity = 10` en G0 y G1 |
| RC-5 | Mantenibilidad · Capacidad para ser probado | Cobertura del código nuevo ≥ 80 % | Quality gate «Sonar way» de SonarQube Cloud en G2 |
| RC-6 | Fiabilidad · Disponibilidad (se mide en el Lab 5) | Borrador de SLO de «Reservar cita»: el 99,5 % de las reservas válidas responde con éxito en menos de 1 s en una ventana de 28 días | Todavía no medible: no hay observabilidad ni producción. Se medirá en el Lab 5 |

**Por qué estos umbrales.** El umbral de V(G) (10) es el de McCabe y el que Ruff trae por defecto; `reservar` (13) ya lo supera, así que se aplica al código nuevo o modificado. El 80 % de cobertura es el de «Sonar way» y solo afecta al código nuevo, por lo que es alcanzable aunque hoy no haya pruebas. El límite de 5 s de RC-3 sale de que la suite actual necesita PostgreSQL y Mailpit arrancados: el objetivo es que las pruebas de reglas de negocio no dependan de ellos.

## 2. Marco normativo  ·  Lab 2

- **RGPD.** Las citas revelan la especialidad médica del paciente, así que son datos de salud (categoría especial, art. 9). Consecuencias para este proyecto: las pruebas y las evidencias usan solo pacientes y teléfonos ficticios (`Paciente Prueba`, `600 111 xxx`); los registros no guardan nombre ni teléfono completos; no se pegan datos reales en prompts a herramientas de IA; una fuga como la inyección SQL de la Parte C es un incidente que habría que notificar en 72 horas.
- **CRA / NIS2.** citas-api se ofrece como SaaS, no como producto que se instala, por lo que el marco que aplica es NIS2 (la sanidad es un sector esencial) más que el CRA. Pide gestión de vulnerabilidades, seguridad en la cadena de suministro y notificación de incidentes: lo cubren los gates G1 y G2, Dependabot y los avisos de seguridad privados (§8). En la Práctica 2 se analizó este encaje con más detalle.
- **ENS.** Solo aplicaría si ReservaSalud diera servicio a la sanidad pública; hoy no.
- **AI Act.** La IA de sugerencia de huecos solo propone horarios y la decisión final es del paciente o de recepción. El plan de ReservaSalud la clasifica como de riesgo mínimo; en el Lab 3 se comprobará si la clasificación es correcta, ya que trabaja con datos de salud.

## 3. Organización y roles  ·  Lab 2

| Actividad | Autor (E037) | Revisor asignado | Profesor (Tech Lead) |
|---|---|---|---|
| Escribir código, pruebas y documentación | R | C | I |
| Revisar y aprobar un PR | I | R | A |
| Cambiar el plan de ACS o una ADR | R | C | A |
| Configurar gates y reglas de `main` | R | I | A |
| Gestionar una vulnerabilidad | R | I | A |

R = responsable, A = aprueba, C = consultado, I = informado. En la Parte I, CODEOWNERS fijará al revisor asignado como propietario del código.

## 4. Objetivos de calidad (SLI, SLO y presupuesto de error)  ·  Lab 5
<!-- Se completa en el Lab 5. -->

## 5. Estándares y Definition of Done  ·  Lab 2

Un PR está terminado cuando:

1. El título y los commits siguen Conventional Commits.
2. Enlaza su Issue (`Closes #N`) y usa la plantilla de PR completa.
3. Es pequeño y trata un único tema.
4. G0, G1 y G2 están en verde y tiene la aprobación de G3.
5. La suite de caracterización sigue en verde (no cambia el comportamiento sin querer).
6. Si cambia una decisión de arquitectura, incluye o actualiza su ADR.
7. Si se usó IA, el autor la ha declarado en `docs/lab2-ia.md` y entiende cada línea; ningún commit tiene a una IA como coautora.
8. No contiene secretos ni datos personales reales.

Estilo: Ruff con la configuración de `pyproject.toml` (líneas de 100, reglas E, F, W, I, B y UP).

## 6. Estrategia de pruebas  ·  Lab 2 (inicio) y Lab 3

Pirámide objetivo: muchas pruebas **unitarias** de los casos de uso con dobles de prueba (rápidas y deterministas, sin Docker), menos pruebas de **integración** de los adaptadores contra PostgreSQL y SMTP, y unas pocas pruebas de **caracterización** de extremo a extremo por HTTP que fijan el comportamiento heredado. Hoy la pirámide está invertida: solo existe una prueba de caracterización. Los casos se eligen con partición de equivalencia y valores límite (Parte E). La mutación, los datos de prueba y los entornos se completan en el Lab 3.

## 7. Quality Gates  ·  Lab 2 (G0–G3), Lab 3 (G5), Lab 4 (G4), Lab 5 (G6)

| Gate | Criterio | Umbral | Acción | Responsable | Evidencia | Estado |
|---|---|---|---|---|---|---|
| G0 · pre-commit | Estilo, secretos y arquitectura antes de cada commit | 0 errores de Ruff (incluido V(G) ≤ 10), 0 secretos de Gitleaks, 0 contratos rotos de import-linter | Hard (el commit no se crea) | Autor | `.pre-commit-config.yaml`; E12a (Gitleaks bloquea un token) y E12b (import-linter bloquea un import) | **Implantado** (Lab 2) |
| G1 · pipeline del PR | Build, pruebas, SAST y SCA en cada PR | Build correcto; 100 % de pruebas en verde; 0 hallazgos de Semgrep de severidad ERROR; 0 CVE altas o críticas con arreglo en Trivy | Hard (check obligatorio para fusionar) | Autor | Checks «G1 · Build, estilo, arquitectura y pruebas», «G1 · SAST (Semgrep)» y «G1 · SCA (Trivy)»; E13a, E13b y E14a | **Implantado** (Lab 2) |
| G2 · código nuevo | Calidad del código nuevo («Clean as You Code») | Quality gate «Sonar way»: 0 issues nuevos, hotspots nuevos revisados, cobertura nueva ≥ 80 %, duplicación nueva ≤ 3 % | Hard (check obligatorio) | Autor | Check «G2 · SonarQube Cloud (Sonar way)» con `sonar.qualitygate.wait=true`; E13b | **Implantado** (Lab 2) |
| G3 · revisión | Aprobación de un propietario del código | ≥ 1 aprobación de CODEOWNERS, conversaciones resueltas | Hard (ruleset de `main`) | Revisor asignado | `.github/CODEOWNERS` y ruleset «main protegida» (1 aprobación de code owner, último push aprobado, conversaciones resueltas, 4 checks obligatorios); E14b y E14c | **Implantado** (Lab 2) |
| G4 · despliegue | Imagen firmada y verificada antes de desplegar | Por definir en el Lab 4 | Hard | Autor | Por definir | Planificado |
| G5 · pruebas avanzadas | Eficacia de las pruebas | Por definir en el Lab 3 (puntuación de mutación) | Soft al principio | Autor | Por definir | Planificado |
| G6 · producción | Salud tras el despliegue | Por definir en el Lab 5 (SLO y presupuesto de error) | Hard (rollback) | Autor | Por definir | Planificado |

## 8. Seguridad y cadena de suministro  ·  Lab 2 y Lab 4

**Plazos de corrección** (plan de ReservaSalud): crítica, 48 horas; alta, 7 días; media y baja, en la siguiente iteración planificada.

**Controles al terminar el Lab 2:**

- SAST: Semgrep (G1, con una regla propia) y SonarQube Cloud (G2).
- SCA: Trivy en G1, Dependabot con alertas y actualizaciones de seguridad agrupadas.
- Secretos: Gitleaks en G0; las contraseñas de `compose.yaml` y `servicio_citas.py` se tratan como deuda conocida de entorno de desarrollo.
- Vulnerabilidades: se registran en avisos de seguridad privados de GitHub, nunca en Issues públicos. Primer caso: GHSA-mxqm-8g99-8pw7 (inyección SQL, crítica), que se corrige con una prueba de regresión en la Parte E.
- `main` protegida: sin force-push ni borrado, y todo entra por PR.

**Cuándo empieza a contar el plazo.** El plazo de corrección empieza cuando el hallazgo se **confirma** en el triaje, no cuando lo detecta la herramienta. En ese momento se abre un aviso de seguridad privado de GitHub (Security → Advisories): su fecha de creación es el inicio del plazo, y la fecha de fusión del PR que lo corrige (con la versión corregida en el aviso) es el cierre. Para hallazgos de dependencias sin aviso propio sirven la fecha de la alerta de Dependabot o la ejecución del pipeline enlazada en `INDICE.md`. Ejemplo: GHSA-mxqm-8g99-8pw7 (inyección SQL, crítica) se abrió el 9/12/2026 y se corrigió el mismo día con el PR #17, dentro de las 48 horas.

**Riesgo aceptado al cierre del Lab 2.** SonarQube mantiene abierta una vulnerabilidad BLOCKER (`secrets:S6698`): la URL por defecto de PostgreSQL en `src/citas_api/api/app.py` lleva la contraseña del contenedor de desarrollo de `compose.yaml`. No es una credencial de producción, pero se corregirá en el Lab 4 exigiendo `DATABASE_URL` en el entorno y gestionando el secreto fuera del código. Responsable: autor; aprueba: Tech Lead.

## 9. Despliegue y gestión de cambios  ·  Lab 4

## 10. Observabilidad e incidentes  ·  Lab 5

## 11. Fiabilidad y resiliencia  ·  Lab 5

## 12. Métricas e informes  ·  Lab 2 (línea base) y Lab 5

| Métrica | Fuente | Línea base v0.9 (Parte C) | v1.0.0 (Parte J) |
|---|---|---|---|
| Vulnerabilidades (SonarQube) | SonarQube Cloud | 9 (seguridad E) | 1 (seguridad E): contraseña por defecto de desarrollo en `api/app.py`, riesgo aceptado en §8; la inyección SQL está corregida |
| Ratio de deuda técnica | SonarQube Cloud | 0,2 % (A) | 0,0 % (A), 0 code smells |
| Duplicaciones | SonarQube Cloud | 0,0 % | 0,0 % |
| V(G) máxima | Ruff C901 | 13 (`reservar`) | 8 (`validar_solicitud`); ninguna función supera 10 |
| Cobertura | pytest-cov / SonarQube | Sin medir | 99,3 % |
| Pruebas automáticas | pytest | 1 | 45 (31 de caracterización y 14 unitarias) |
| Tiempo de la suite unitaria | `scripts/medir_suites.sh` | No existe | 0,016 s de media (1,1 ms por prueba, sin Docker; E10a y E10b) |
| Contratos de arquitectura | import-linter | No existen | 3 cumplidos, 0 rotos (E11b) |
| Commits con Conventional Commits | `git log` | 4 de 15 | 4 de 15 heredados; todos los commits nuevos del Lab 2 |

## 13. Riesgos  ·  Lab 2

| Riesgo | Probabilidad | Impacto | Mitigación |
|---|---|---|---|
| Fuga de datos de salud por la inyección SQL del historial | Alta (explotable sin autenticación) | Muy alto (RGPD, reputación) | Aviso privado, prueba de regresión y consulta parametrizada en la Parte E; Semgrep y SonarQube en G1 y G2 |
| Bus factor 1 en `servicio_citas.py` (80 % de los cambios de una persona) | Alta | Alto (nadie más sabe cambiar las reglas de negocio) | Pruebas de caracterización que documenten el comportamiento, revisión obligatoria (G3) y ADR para las decisiones |
| Romper reglas de negocio al refactorizar a puertos y adaptadores | Media | Alto (reservas erróneas) | Red de caracterización en verde antes y después de cada paso (Parte E), pasos pequeños por PR |
| Pruebas que dependen del reloj y fallan según el día | Alta | Medio (falsos rojos, desconfianza en el pipeline) | Puerto de reloj inyectable y fechas fijas en las pruebas (Parte G) |
| Dependencia con CVE conocida (`python-multipart` 0.0.17) | Alta | Medio | Trivy bloquea en G1 y se actualiza en la Parte I |

## 14. Mejora continua y revisión  ·  Lab 2

El plan se revisa al final de cada laboratorio (y antes si una métrica de §12 empeora o aparece una vulnerabilidad crítica). Los cambios entran por PR con el título `docs(calidad): ...`; los propone el autor, los revisa el revisor asignado y los aprueba el profesor como Tech Lead. El historial queda en la tabla de versiones de este documento y en el historial de Git de `docs/quality/PLAN-ACS.md`.
