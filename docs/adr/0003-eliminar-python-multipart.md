# ADR-0003: Eliminar python-multipart, sin uso y con 4 CVE altas

- **Estado:** aceptada
- **Fecha:** 2026-12-10
- **Decisores:** autor del servicio, revisor asignado y Tech Lead

## Contexto

Al poner en marcha el gate G1, el job «G1 · SCA (Trivy)» bloqueó el PR de los gates: `python-multipart==0.0.17` tiene cuatro vulnerabilidades altas con corrección disponible, la más antigua de 2024 (CVE-2024-53981). Dependabot ha detectado las mismas.

Antes de decidir comprobamos si se usa:

- `grep -rn "multipart\|Form(\|UploadFile" src/` no encuentra nada: ningún endpoint recibe formularios ni archivos.
- `git log -- requirements.in` muestra que entró con el commit «wip justificantes», para subir justificantes médicos, una funcionalidad que se aplazó y nunca se terminó.
- `pip show python-multipart` no indica ningún otro paquete que dependa de ella.

## Opciones consideradas

1. **Actualizarla** a una versión corregida (lo que propone Dependabot). Quita las CVE de hoy, pero mantiene una dependencia que no se usa y que seguirá apareciendo en futuros avisos.
2. **Eliminarla** de `requirements.in` y regenerar el lockfile con `pip-compile`.
3. **Aceptar el riesgo** y documentarlo (por ejemplo, con un VEX que diga que el código no es vulnerable porque no la usa). Deja el gate en rojo o con una excepción permanente, y el argumento deja de valer el día que alguien la use.

## Decisión

Elegimos la opción 2: eliminarla. Una dependencia que no se usa solo aporta superficie de ataque y trabajo de mantenimiento. Si la funcionalidad de justificantes vuelve, se añadirá de nuevo en su versión corregida, en su propio PR y con su revisión.

## Consecuencias

- **Positivas:** desaparecen las cuatro CVE altas y G1 vuelve a verde; hay una dependencia menos que vigilar; las alertas de Dependabot se cierran solas al fusionar.
- **Negativas (lo que aceptamos pagar):** si alguien implementa los justificantes tendrá que volver a añadirla; el PR de Dependabot se cierra sin fusionar, con un comentario que enlaza esta ADR.
- **Cómo sabremos si nos equivocamos (indicador y umbral):** si alguna prueba o el arranque de la API falla por falta de `python-multipart` (FastAPI la exige solo al declarar `Form` o `UploadFile`), o si en los próximos tres meses hay que volver a añadirla, revisaremos esta decisión.
