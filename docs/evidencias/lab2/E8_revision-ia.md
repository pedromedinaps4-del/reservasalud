Herramienta: GitHub Copilot Chat (VS Code) · Fecha: 2026-12-09 · En un chat (no en el PR), con el contenido de `src/citas_api/servicio_citas.py` de `main` pegado tras la instrucción de la guía. La respuesta llegó en dos partes y se copia sin retocar.

Hallazgos

1. SQL injection en historial
   * Líneas: `180-183`
   * Principio/regla: CWE-89, validación y parametrización segura.
   * Gravedad: Alta
   * El teléfono se interpola directamente en el SQL.
   * Cambio: usar `text(... WHERE telefono = :telefono ...)` y pasar `{"telefono": tel}`.
2. Asignación permite citas solapadas
   * Líneas: `100-108`
   * Principio: invariantes de dominio y prevención de dobles reservas.
   * Gravedad: Alta
   * Solo compara `inicio ==`, aunque una consulta puede durar 30-45 minutos. Por ejemplo, 10:00 y 10:15 pueden solaparse.
   * Cambio: consultar si existe una cita activa cuyo intervalo se solape:
`citas.inicio < :fin AND citas.fin > :inicio`.
   * Añadir prueba con cada duración y solapamientos parciales.
3. Carrera concurrente al reservar
   * Líneas: `93-119`
   * Principio: consistencia transaccional.
   * Gravedad: Alta
   * Dos peticiones simultáneas pueden seleccionar al mismo profesional antes de que exista ninguna cita.
   * Cambio: imponer una restricción o usar bloqueo transaccional más una verificación atomizada. En PostgreSQL conviene `TSTZRANGE`/constraint exclusion o una tabla de disponibilidad con clave única por profesional e intervalo.
4. DUPLICACIÓN y dos fuentes de verdad para duraciones
   * Líneas: `15`, `88-91`
   * Principio: DRY y OCP.
   * Gravedad: Media
   * `DURACIONES` y el cálculo manual pueden divergir al añadir una especialidad.
   * Cambio: `fin = inicio + timedelta(minutes=DURACIONES[esp])`.
5. La clase viola SRP y DIP
   * Líneas: `29-38`, `67-174`
   * Principio: SOLID — SRP y DIP.
   * Gravedad: Alta
   * Mezcla validación, dominio, SQLAlchemy, SMTP y HTTP.
   * Cambio: separar casos de uso y puertos de repositorio/notificador/reloj; inyectar implementaciones concretas por constructor.
6. Dependencia del reloj real impide pruebas deterministas
   * Líneas: `80`, `153-155`
   * Principio: DIP y diseño testeable.
   * Gravedad: Media
   * `datetime.now()` se llama directamente y dificulta cubrir fronteras temporales.
   * Cambio: inyectar un puerto `Reloj` o un parámetro `ahora` y usarlo en todas las comprobaciones.

1. La reserva puede confirmarse sin enviar la notificación
   * Líneas: `93-133`
   * Principio: consistencia y manejo de efectos secundarios.
   * Gravedad: Media
   * Si SMTP falla después del commit, la API devuelve error y el cliente puede reintentar.
   * Cambio: usar cola de mensajes/outbox o una estrategia explícita de reintento y respuesta consistente. Registrar el fallo sin presentarlo como fracaso ambiguo de la reserva.
2. Cancelación no es atomizada frente a cambios concurrentes
   * Líneas: `143-161`
   * Principio: consistencia transaccional.
   * Gravedad: Media
   * Dos solicitudes pueden validar la misma cita y ambas ejecutar la cancelación.
   * Cambio: un `UPDATE ... WHERE id=:id AND estado='activa'` y comprobar el resultado afectado; o usar bloqueo pesimista.
3. La lógica mezcla excepciones de dominio con HTTP
   * Líneas: `12`, `69-158`
   * Principio: separación de capas y SRP.
   * Gravedad: Media
   * El dominio no puede reutilizarse desde CLI, tareas o eventos sin conocer FastAPI.
   * Cambio: crear excepciones propias como `EspecialidadDesconocida`, `CitaNoEncontrada` y traducirlas en un manejador HTTP.
4. Credenciales por defecto en el código
   * Líneas: `31-34`
   * Principio: seguridad — gestión de secretos.
   * Gravedad: Alta
   * Aunque sea un entorno local, el repositorio contiene credenciales.
   * Cambio: eliminar el valor por defecto y exigir `DATABASE_URL`; validar su ausencia al arrancar la aplicación.
5. Constructor modifica infraestructura al importarse
   * Líneas: `38`, `40-65`
   * Principio: inicialización explícita y migraciones.
   * Gravedad: Media
   * DDL y datos se ejecutan durante la construcción, además de importarse el servicio desde el módulo principal.
   * Cambio: migraciones de Alembic más inicialización explícita en el arranque.
6. Fechas con zonas horarias pueden romper la aplicación
   * Líneas: `77`, `80`
   * Principio: manejo correcto de tipos temporales.
   * Gravedad: Media
   * `fromisoformat` puede producir una fecha consciente que no se puede comparar con `datetime.now()` ingenuo.
   * Cambio: definir una política timezone UTC o hora local y rechazar explícitamente offsets que no correspondan al horario esperado.
7. N+1 en el historial

Líneas: 186-190
Principio: eficiencia y diseño de consultas.
Gravedad: Baja
Una consulta adicional por profesional por cada cita.
Cambio: usar JOIN profesionales p ON p.id = c.profesional_id en una sola consulta.
Código duplicado para enviar SMS

Líneas: 121-133, 163-174
Principio: DRY y SRP.
Gravedad: Media
Construcción y cierre SMTP están repetidos.
Cambio: extraer un NotificadorSMS o puerto de notificación con enviar(...).

Pruebas y estilo

* La prueba de caracterización ejecutada pasó: 1 prueba superada.
* Ruff detecta en `línea 79` que la excepción debe encadenarse: `raise HTTPException(...) from err` o `from None`.
* Faltan pruebas unitarias para solapamientos, límites de 24 horas, concurrencia, zonas horarias, SMS fallido, cancelaciones duplicadas y teléfonos que contengan caracteres de SQL.
