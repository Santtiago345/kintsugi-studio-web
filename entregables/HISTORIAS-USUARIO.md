# Historias de usuario — Kintsugi Studio

> Backlog de historias de usuario para la sustentación final.
> **Planeadas: 28 · Implementadas: 22 · Pendientes: 6.**
> Estado al cierre del proyecto (diciembre de 2026).

Cada historia se escribe como **"Como [rol], quiero [acción] para [beneficio]"** y se
valida con un criterio de aceptación verificable. Las historias marcadas como
**implementadas** tienen el flujo funcionando en la aplicación desplegada; las
**pendientes** quedan en el roadmap de las fases siguientes.

## Resumen por rol

| Rol | Implementadas | Pendientes |
|---|---|---|
| Visitante | 4 | 0 |
| Clienta | 4 | 0 |
| Profesional | 1 | 0 |
| Administradora / Operaria | 13 | 6 |
| **Total** | **22** | **6** |

---

## 1. Visitante

| ID | Historia de usuario | Estado |
|---|---|---|
| HU-01 | Como visitante, quiero explorar el sitio y conocer la marca, la filosofía, la galería y el contacto para decidir si reservo. | ✅ Implementada |
| HU-02 | Como visitante, quiero consultar el catálogo de servicios con precio, duración y categoría para elegir con información. | ✅ Implementada |
| HU-03 | Como visitante, quiero reservar una cita con disponibilidad real y sin crear cuenta para agendar en línea. | ✅ Implementada |
| HU-04 | Como visitante, quiero combinar varios servicios en una misma cita para agendar todo de una vez. | ✅ Implementada |

## 2. Clienta

| ID | Historia de usuario | Estado |
|---|---|---|
| HU-05 | Como clienta, quiero iniciar sesión y mantener una sesión protegida para ver solo mi información. | ✅ Implementada |
| HU-06 | Como clienta, quiero consultar mis próximas citas y mi historial para organizar mi agenda. | ✅ Implementada |
| HU-07 | Como clienta, quiero reprogramar mi cita (hasta 12 h antes y una sola vez) para ajustar mi horario. | ✅ Implementada |
| HU-08 | Como clienta, quiero cancelar mi cita (hasta 12 h antes) para liberar el cupo. | ✅ Implementada |

## 3. Profesional

| ID | Historia de usuario | Estado |
|---|---|---|
| HU-09 | Como profesional, quiero consultar mi agenda y el historial de mis servicios para prepararme cada día. | ✅ Implementada |

## 4. Administradora / Operaria

| ID | Historia de usuario | Estado |
|---|---|---|
| HU-10 | Como administradora, quiero gestionar la agenda (crear, mover, confirmar, cancelar y marcar no-show) para operar el día. | ✅ Implementada |
| HU-11 | Como administradora, quiero gestionar la ficha y el historial de la clienta para dar un servicio consistente. | ✅ Implementada |
| HU-12 | Como administradora, quiero detectar clientas duplicadas por teléfono, correo o documento para no repetir fichas. | ✅ Implementada |
| HU-13 | Como administradora, quiero gestionar el inventario con entradas, salidas y ajustes para controlar el stock. | ✅ Implementada |
| HU-14 | Como administradora, quiero ver el tablero diario (citas, ocupación y no-show) para decidir con datos. | ✅ Implementada |
| HU-15 | Como administradora, quiero registrar pagos y hacer el cierre de caja diario con gastos para cuadrar el efectivo. | ✅ Implementada |
| HU-16 | Como administradora, quiero liquidar las comisiones semanales de las profesionales para pagarles correctamente. | ✅ Implementada |
| HU-17 | Como administradora, quiero gestionar proveedores y cuentas por pagar para no perder vencimientos. | ✅ Implementada |
| HU-18 | Como administradora, quiero segmentar clientas (nuevas, frecuentes, inactivas, cumpleaños, alto valor) para dirigir campañas. | ✅ Implementada |
| HU-19 | Como administradora, quiero gestionar referidos y sus recompensas para incentivar el voz a voz. | ✅ Implementada |
| HU-20 | Como administradora, quiero vender y redimir tarjetas de regalo virtuales para ampliar las ventas. | ✅ Implementada |
| HU-21 | Como administradora, quiero enviar encuestas de satisfacción con enlace público para medir el servicio. | ✅ Implementada |
| HU-22 | Como operaria, quiero auditar los cambios sensibles y usar 2FA para proteger la operación. | ✅ Implementada |

## 5. Pendientes (roadmap)

| ID | Historia de usuario | Estado |
|---|---|---|
| HU-23 | Como clienta, quiero recibir recordatorios automáticos por WhatsApp o correo para no olvidar mi cita. | ⏳ Pendiente (bloqueado por credenciales de Meta) |
| HU-24 | Como administradora, quiero reportes avanzados (ticket promedio, retención, LTV) y exportar a CSV/Excel. | ⏳ Pendiente |
| HU-25 | Como clienta, quiero pagar en línea y recibir confirmación automática para asegurar mi reserva. | ⏳ Pendiente (Fase 3) |
| HU-26 | Como administradora, quiero sincronizar la agenda con Google Calendar para unificar calendarios. | ⏳ Pendiente |
| HU-27 | Como administradora, quiero guardar fotos, fórmulas y documentos de la clienta en almacenamiento externo. | ⏳ Pendiente (parcial: historial en texto) |
| HU-28 | Como administradora, quiero emitir facturación electrónica para cumplir con la DIAN. | ⏳ Pendiente (Fase 3) |

---

## Criterios de aceptación clave

- Una cita no se puede vender dos veces (bloqueo y transacción).
- Una clienta no puede reprogramar dos veces la misma cita ni dentro de las 12 h previas.
- La cita se crea en estado `pending` y el salón la confirma.
- Los datos de una clienta solo los edita el salón; la clienta los consulta en lectura.
- La información financiera solo la ven administradora y operaria.
