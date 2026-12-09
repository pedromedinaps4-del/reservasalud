# ADR-0002: Comprobar la arquitectura con contratos ejecutables (import-linter)

- **Estado:** aceptada
- **Fecha:** 2026-12-09
- **Decisores:** autor del servicio, revisor asignado y Tech Lead

## Contexto

La ADR-0001 decidió pasar citas-api a puertos y adaptadores: el dominio y los casos de uso no deben depender de FastAPI, SQLAlchemy, psycopg ni smtplib, y las dependencias deben apuntar siempre hacia dentro. Esa regla, escrita solo en un documento, se degrada con el tiempo: basta un `import` cómodo en el dominio para volver a necesitar Docker en las pruebas unitarias (RC-3) y nadie lo notaría hasta mucho después. El plan de ACS fija como requisito RC-2 «0 contratos de arquitectura rotos en `main`», y para eso hace falta algo que lo mida automáticamente.

Además, las dependencias pueden ser transitivas: en la prueba de fuego (E11a), dos imports prohibidos en `dominio/modelos.py` rompieron también el contrato de `aplicacion/`, que no se había tocado. Una revisión que mire solo el diff no ve esa cadena.

## Opciones consideradas

1. **import-linter con tres contratos** (capas y dos `forbidden`), ejecutado en `make arquitectura`, en el pre-commit (G0) y en el pipeline (G1).
2. **Revisión manual en cada PR.** No cuesta nada configurarla, pero depende de que el revisor se fije, no ve dependencias transitivas y no deja evidencia automática.
3. **Una prueba propia con el módulo `ast`** que recorra los imports de cada archivo. Sin dependencias nuevas, pero hay que programar y mantener el análisis del grafo (imports relativos, transitivos, condicionales) que import-linter ya resuelve.
4. **No comprobarlo** y confiar en la ADR-0001.

## Decisión

Elegimos la opción 1. import-linter construye el grafo completo de imports, detecta las dependencias transitivas y muestra la cadena que lleva al módulo prohibido, tarda segundos y se puede poner como gate. Lo hemos visto fallar a propósito (E11a, dos contratos rotos) antes de confiar en su verde (E11b, 3 kept, 0 broken).

## Consecuencias

- **Positivas:** RC-2 pasa a ser medible; una dependencia prohibida no llega ni a la revisión (G0 y G1); los contratos documentan la arquitectura de forma ejecutable.
- **Negativas (lo que aceptamos pagar):** una dependencia de desarrollo más que mantener; los contratos hay que actualizarlos si se añade una capa o un paquete; y el riesgo de que alguien añada excepciones con `ignore_imports` para que pase el gate sin justificarlo. Para mitigarlo, cualquier `ignore_imports` necesita una ADR o, como mínimo, un comentario con el motivo y la aprobación del revisor en el PR.
- **Cómo sabremos si nos equivocamos (indicador y umbral):** si en un trimestre hay más de 2 entradas de `ignore_imports`, o si los contratos se saltan en más de un PR (por ejemplo, desactivando el gate), revisaremos los contratos o la arquitectura en una nueva ADR.
