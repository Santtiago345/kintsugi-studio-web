# Changelog

Todos los cambios relevantes del proyecto se registran en este archivo.
El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/).

## [No publicado]

### Añadido

- Estructura inicial de carpetas de documentación: `product/`, `discovery/`, `operations/`,
  `architecture/` y `design/`.
- Documento maestro de estado y rumbo (`docs/product/ESTADO-PROYECTO.md`).
- Duraciones estándar por servicio en la columna `Duración` del catálogo
  (`docs/operations/DATOS-EXCEL.md`), recibidas del cliente el 10/11/2026.
- `LICENSE`, `CONTRIBUTING.md` y `.editorconfig`.
- Esqueleto técnico: backend Django/DRF (health endpoint, `pytest`, `ruff`), frontend
  Next.js/Tailwind (home, `vitest`), `docker-compose.yml` y `.env.example`.
- Ramas de larga duración `develop` y `test`, flujo `feat/* → develop → test → main` y
  documentación en `docs/architecture/GIT-FLOW-CICD.md`.
- Workflows de CI/CD: `ci-develop.yml`, `ci-test.yml`, `ci-prod.yml` y `reusable-checks.yml`.
- App `catalog` en el backend: modelos `Service`, `ServiceCategory`, `Professional`,
  `ProfessionalService`, `Schedule` y `ScheduleException`; API REST `/api/v1/services/`,
  `/api/v1/categories/` y `/api/v1/professionals/`; comando `seed_catalog` con los 72 servicios.
- Página `/servicios` en el frontend que consume el catálogo por categoría, precio y duración.
- App `booking` en el backend: modelos `Appointment` y `AppointmentItem`, motor de
  disponibilidad y prevención de solapamientos con bloqueo de fila.
- Endpoints `/api/v1/availability/` (huecos libres) y `/api/v1/appointments/` (crear y
  consultar citas).
- Acción `GET /api/v1/services/{id}/professionals/` para listar profesionales por servicio.
- Página `/reservar` con flujo de reserva multi-paso (servicio → profesional → fecha/hora →
  datos → confirmación `pending`).
- App `clients`: modelo `Client`, normalización de teléfono/correo y detección de duplicados.
- Endpoints `/api/v1/clients/` con historial (`/appointments/`) y duplicados (`/duplicates/`).
- Vinculación de `Appointment` a `Client` (FK opcional) y gestión de estado (`PATCH`), con
  listado filtrable por fecha, profesional y estado para la agenda.
- App `inventory`: modelos `Product` y `StockMovement` con entradas, salidas y ajustes que
  actualizan el stock; endpoints `/api/v1/products/` y `/api/v1/movements/`.
- Endpoint `/api/v1/dashboard/daily/` con el resumen diario (citas, estado, no-show y
  ocupación).
- Comando `seed_demo` para cargar datos de demostración (catálogo, clientes, citas e
  inventario).
- Vercel Analytics en el frontend (`@vercel/analytics` + `<Analytics />` + `vercel.json`).
- Backend del CI con servicio PostgreSQL para ejecutar la prueba de concurrencia.
- App `accounts`: autenticación JWT con SimpleJWT (`/api/v1/auth/token/`, `/refresh/`,
  `/me/`, `/logout/`) y roles por grupos de Django (`Operario`, `Administrador`,
  `Profesional`, `Cliente`).
- Permisos por rol: catálogo y reserva pública; citas, clientes, inventario y tablero
  autenticados y filtrados por rol.
- Vínculos `Professional.user` y `Client.user` para que profesionales y clientes accedan a sus
  propios datos.
- Comandos `setup_roles` y `create_user_with_role`.
- Documentación OpenAPI con drf-spectacular: `/api/v1/schema/`, Swagger UI en `/api/v1/docs/`
  y ReDoc en `/api/v1/redoc/`.
- Auditoría de cambios con django-simple-history (`HistoricalRecords`) en `Client`,
  `Appointment`, `Product`, `Service` y `Professional`.
- Autenticación de dos factores (TOTP) con django-otp: el admin usa `OTPAdminSite`.
- Blueprint `render.yaml` y guía [`docs/architecture/DEPLOYMENT.md`](docs/architecture/DEPLOYMENT.md)
  para desplegar backend (Render), base de datos (Neon) y frontend (Vercel).
- WhiteNoise para servir los estáticos del admin en producción y `collectstatic` durante el
  build de Docker.
- Comando `bootstrap --if-empty`: crea roles, carga el catálogo solo si está vacío y crea el
  superusuario desde `DJANGO_SUPERUSER_*`.
- Detección automática de `ALLOWED_HOSTS` en Render/Railway y derivación de
  `CSRF_TRUSTED_ORIGINS`.
- Smoke test de `/api/v1/health/` en los workflows de `test` y `production` mediante los
  secretos `TEST_API_URL` y `PRODUCTION_API_URL`.
- Menú móvil accesible en el encabezado con navegación, ingreso y CTA de reserva.
- Ruta BFF `/api/book` que reenvía la reserva pública a Django y adjunta la sesión cuando
  existe, para asociar la cita al perfil de cliente.
- Resolución automática de la ficha de CRM en reservas públicas por teléfono o correo
  normalizado, reutilizando la ficha del usuario autenticado si tiene una.
- Filtro de servicios no reservables en `/reservar` y etiquetas «Adicional» / «Promoción» en
  `/servicios`.
- Fase 2.1 — cierre de caja y gastos: modelos `Expense` y `CashClosing` con auditoría,
  categorías de gasto y snapshot de totales al cerrar.
- Endpoints `/api/v1/expenses/`, `/api/v1/cash/closings/` y resumen diario ampliado con
  gastos, efectivo esperado y neto.
- Panel `/admin/gastos` para registrar y revisar gastos por fecha y categoría, y sección de
  cierre diario en `/admin/caja` con efectivo contado y diferencia.
- Fase 2.2 — comisiones y liquidación semanal: tasa de comisión y auxilio de transporte
  configurables por profesional (`Professional.commission_rate` y `transport_daily_rate`).
- Modelos `CommissionAdjustment` (anticipos, bonos y deducciones) y `Settlement` (liquidación
  semanal con valores congelados), y atribución opcional de gastos a un profesional.
- Endpoints `/api/v1/commissions/adjustments/`, `/api/v1/commissions/settlements/` y
  `/api/v1/commissions/settlements/preview/`, con acción para marcar una liquidación pagada.
- Panel `/admin/comisiones` con vista previa por profesional, registro de anticipos/ajustes,
  liquidación de la semana y control de pagos.
- Ajuste de demostración en `seed_test_data` para probar comisiones en el entorno de test.
- Fase 2.3 — proveedores y cuentas por pagar: modelos `Supplier`, `Payable` y
  `SupplierPayment` con auditoría, saldo, vencimiento y estados.
- Endpoints `/api/v1/suppliers/`, `/api/v1/payables/`, `/api/v1/payables/summary/` y
  `/api/v1/supplier-payments/` con permisos de staff y filtros por estado/vencimiento.
- Los pagos a proveedores se descuentan del efectivo esperado y del neto en el resumen de
  caja, con advertencia cuando el cierre ya quedó congelado.
- Panel `/admin/proveedores` para crear proveedores, cuentas por pagar y registrar pagos
  totales o parciales.
- Fase 2.4 — CRM y campañas: cumpleaños en la ficha de cliente y app `crm` con
  segmentación (nuevos, frecuentes, inactivos, cumpleaños y alto valor).
- Referidos con descuento de $5.000, bono de $20.000 al tercero y flujo de conversión y
  recompensa.
- Tarjetas de regalo virtuales con código, saldo, vencimiento y redenciones parciales.
- Encuestas de satisfacción con enlace público por token y calificación de 1 a 5.
- Campañas planificadas por segmento y canal (borrador; el envío se conecta en la Fase 2.5).
- Panel `/admin/crm`, página pública `/encuesta/[token]` y datos demo en el seed de test.
- Presentación extra `entregables/presentacion-historias-usuario.pdf` (16 diapositivas) enfocada
  en historias de usuario, con fotografías de los integrantes y trabajo conjunto en backend y
  frontend, para la sustentación final.
- Guion `entregables/GUION-HISTORIAS-USUARIO.pdf` para la presentación de historias de usuario,
  dividido en dos partes: Santiago Neuta (diapositivas 1–8) y David Mateo Ballesteros (9–16).
- Reserva pública multi-servicio: búsqueda, filtros por categoría, servicios más pedidos,
  resumen persistente, políticas y confirmación por WhatsApp.
- El endpoint `/api/v1/services/` expone `popularity` (reservas no canceladas) para ordenar
  los servicios más usados sin un campo adicional en la base.
- Portal de la clienta: cancelación y reprogramación limitadas a 12 h antes y una sola
  reprogramación; la API expone `can_cancel`, `can_reschedule` y `reschedule_count`, y el
  personal conserva la operación sin consumir la cuota de la clienta.

### Cambiado

- El contenedor del backend escucha en `$PORT`, ejecuta migraciones y `bootstrap` al arrancar,
  y compila los estáticos en la imagen.
- El CI define `DEBUG=True` y un `SECRET_KEY` de prueba para que los checks no dependan de un
  `.env` local.
- El backend falla al arrancar con `DEBUG=False` si `SECRET_KEY` sigue en el valor de desarrollo.
- El catálogo de servicios ahora registra la duración por servicio; los rangos se modelan como
  mínimo y máximo y la agenda reserva el límite superior.
- Se documentaron como pendientes las duraciones de adicionales de uñas y de maquillaje
  social/quinceañera/novia.
- `docs/README.md` se renombró a `docs/INDEX.md` para dejar un único `README.md` en la raíz.
- `docs/DISENO-UI.md` se movió a `docs/design/DISENO-UI.md`.
- `frontend/prototype/README.md` se renombró a `frontend/prototype/GUIA.md` para mantener un
  único `README.md` en el repositorio.
- El alcance del MVP se alineó con las respuestas del cliente: pagos en línea al roadmap y
  cierre de caja a la Fase 2.
- El backend pasa a Render Starter (0,5 CPU / 512 MB) con 2 workers de Gunicorn para evitar
  OOM; la guía documenta el mapa de almacenamiento (Neon para datos, R2 para archivos y disco
  de Render efímero).
- La hora de las citas se muestra siempre en la zona horaria de Bogotá, sin depender de la
  zona del navegador.
- La reserva pública exige al menos un teléfono o correo para poder enlazar la cita con el
  historial de la clienta.

## [2026-11-10]

### Añadido

- Prototipo de interfaz navegable con ocho pantallas en `frontend/prototype/`.
- Sistema de diseño y especificación de pantallas en `docs/design/DISENO-UI.md`.
- Capturas de referencia en `docs/assets/ui/`.

## [2026-11-09]

### Añadido

- Análisis de los Excel del negocio: catálogo de 72 servicios, agenda, descansos, comisiones y
  liquidación.
- Plantillas y políticas de WhatsApp.

## [2026-11-08]

### Cambiado

- README actualizado con el alcance confirmado del cliente y el stack decidido.

## [2026-11-06]

### Añadido

- Inicialización del repositorio.
- Cuestionario de descubrimiento y alcance por etapas.
