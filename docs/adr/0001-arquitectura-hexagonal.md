# ADR-0001: Refactorizar citas-api a puertos y adaptadores (arquitectura hexagonal)

- **Estado:** aceptada
- **Fecha:** 2026-12-09
- **Decisores:** autor del servicio, revisor asignado y Tech Lead

## Contexto

`ServicioCitas` (en `src/citas_api/servicio_citas.py`) mezcla en una sola clase las reglas de negocio, el acceso a PostgreSQL (`create_engine`), el envío de SMS (`smtplib.SMTP`) y la hora del sistema (`datetime.now()`). El diagnóstico de la Parte C lo confirma con datos:

- `reservar` tiene V(G) = 13, por encima del umbral de 10 del plan (RC-4); `cancelar` tiene 5.
- `servicio_citas.py` es el hotspot del repositorio: 10 cambios × V(G) 24 = 240, frente a 15 de `main.py`.
- El 80 % de sus cambios los hizo una sola persona (bus factor ≈ 1).
- Hay tres dependencias externas creadas dentro de la clase (las tres «flechas rojas» del mapa de la Parte B). Por eso no hay pruebas unitarias: para probar cualquier regla hace falta Docker, y las reglas del pasado y de las 24 horas dependen del momento en que se ejecute la prueba. De las 5 pruebas mínimas de `cancelar`, hoy solo 3 se pueden escribir de forma fiable.
- La calificación de mantenibilidad de SonarQube es A (ratio 0,2 %), así que la métrica de deuda no recoge este problema.

Necesitamos poder cambiar las reglas de negocio con seguridad, probarlas sin infraestructura (RC-3) y comprobar automáticamente que la arquitectura no se degrada (RC-2).

## Opciones consideradas

1. **Puertos y adaptadores (hexagonal).** Un dominio y unos casos de uso en Python puro que dependen de interfaces (puertos: repositorio de citas, notificador y reloj); los adaptadores de PostgreSQL, SMTP y reloj del sistema implementan esos puertos; una raíz de composición los conecta. Los contratos se comprueban con import-linter.
2. **Capas clásicas sin inversión de dependencias** (API → servicio → acceso a datos). Ordena el código, pero el servicio seguiría importando y creando el acceso a datos, el SMTP y el reloj: las pruebas de las reglas seguirían necesitando Docker y controlar la hora.
3. **No refactorizar y probar solo de extremo a extremo.** Escribir pruebas HTTP contra el sistema completo. Es lo más rápido hoy, pero las pruebas serían lentas, dependerían de Docker y del reloj, y no reducirían ni la complejidad ni el bus factor.
4. **Reescribir el servicio desde cero.** Permitiría un diseño limpio, pero sin una red de pruebas perderíamos reglas que hoy solo están en el código (por ejemplo, que el solapamiento solo compara la hora de inicio).

## Decisión

Elegimos la opción 1, puertos y adaptadores, aplicada de forma incremental: primero fijamos el comportamiento con pruebas de caracterización (Parte E) y después movemos el código paso a paso, con la caracterización en verde en cada paso (Parte G). Es la única opción que permite probar las reglas sin Docker y con un reloj controlado, y cuya estructura se puede verificar en el pipeline (Parte H).

## Consecuencias

- **Positivas:** las reglas de negocio se prueban con dobles, rápido y de forma determinista; cambiar PostgreSQL o el canal de SMS solo afecta a un adaptador; la complejidad de `reservar` se reparte; import-linter impide que el dominio vuelva a depender de la infraestructura.
- **Negativas (lo que aceptamos pagar):** más archivos e indirección (interfaces, adaptadores y raíz de composición) para un servicio pequeño; una curva de aprendizaje para quien no conozca el patrón; tiempo de refactorización (unas 2 horas) sin funcionalidad nueva; y mantener los contratos de import-linter.
- **Cómo sabremos si nos equivocamos (indicador y umbral):** si tras la Parte G la suite unitaria tarda más de 5 s o necesita Docker (RC-3 no se cumple), si alguna función sigue con V(G) > 10, o si en las próximas iteraciones más del 30 % de los PR necesitan tocar a la vez dominio y adaptadores para un cambio de regla de negocio, revisaremos esta decisión en una nueva ADR.
