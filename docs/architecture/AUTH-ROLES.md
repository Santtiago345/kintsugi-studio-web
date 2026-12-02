# Autenticación y roles — Kintsugi Studio Web

> **Estado: implementado.** Fecha: 1 de diciembre de 2026.
> JWT con SimpleJWT, roles por grupos de Django, permisos por endpoint y filtrado de datos por
> rol. Complementa [`DECISION-STACK.md`](DECISION-STACK.md) y
> [`GIT-FLOW-CICD.md`](GIT-FLOW-CICD.md).

## 1. Roles

| Rol | Grupo de Django | Alcance |
|---|---|---|
| **Operario** | `Operario` | Control total: configuración, roles, datos y acceso al admin. Un superusuario se trata como Operario. |
| **Administrador** | `Administrador` | Operación diaria: agenda, clientes, inventario, tablero; sin configuración de plataforma. |
| **Profesional** | `Profesional` | Su agenda e historial de servicios. Se vincula con `Professional.user`. |
| **Cliente** | `Cliente` | Sus citas y su ficha en modo lectura. Se vincula con `Client.user`. |

Los roles se implementan con **grupos de Django** para no reemplazar el modelo de usuario y
mantener compatibilidad con el admin y con SimpleJWT. Un usuario puede tener un solo rol
efectivo; si tiene varios grupos, se aplica el de mayor privilegio
(Operario > Administrador > Profesional > Cliente).

## 2. Autenticación

- **JWT** para la API (`djangorestframework-simplejwt`).
- **Sesión de Django** para el admin (los roles de staff tienen `is_staff=True`).
- `DEFAULT_PERMISSION_CLASSES = IsAuthenticated`; los endpoints públicos lo declaran
  explícitamente con `AllowAny`.

| Ajuste | Valor |
|---|---|
| Access token | 60 minutos. |
| Refresh token | 7 días. |
| Rotación | Activada; el refresh anterior se invalida. |
| Logout | Blacklist del refresh token. |

## 3. Endpoints

| Método | Endpoint | Acceso |
|---|---|---|
| `POST` | `/api/v1/auth/token/` | Público (usuario y contraseña). |
| `POST` | `/api/v1/auth/token/refresh/` | Público (refresh token). |
| `GET` | `/api/v1/auth/me/` | Autenticado. Devuelve rol, vínculos y datos básicos. |
| `POST` | `/api/v1/auth/logout/` | Autenticado; invalida el refresh token. |
| `GET` | `/api/v1/health/` | Público. |
| `GET` | `/api/v1/categories/`, `/services/`, `/professionals/` | Público. |
| `GET` | `/api/v1/availability/` | Público. |
| `POST` | `/api/v1/appointments/` | Público (reserva como invitada). |
| `GET/PATCH` | `/api/v1/appointments/` | Autenticado y filtrado por rol. |
| `GET` | `/api/v1/clients/` | Staff; profesional ve sus clientas; cliente ve su ficha. |
| `POST/PATCH/DELETE` | `/api/v1/clients/` | Solo staff. |
| `GET/POST` | `/api/v1/products/`, `/movements/` | Solo staff. |
| `GET` | `/api/v1/dashboard/daily/` | Solo staff. |

### Ejemplo

```bash
curl -X POST http://localhost:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "..."}'

curl http://localhost:8000/api/v1/auth/me/ \
  -H "Authorization: Bearer <access>"
```

## 4. Matriz de permisos

| Recurso | Público | Cliente | Profesional | Administrador / Operario |
|---|---|---|---|---|
| Catálogo y disponibilidad | ✓ | ✓ | ✓ | ✓ |
| Crear cita | ✓ | ✓ | ✓ | ✓ |
| Ver citas | ✗ | Propias | Propias | Todas |
| Actualizar cita | ✗ | ✗ | Propias (estado/notas) | Todas |
| Ver fichas de clientes | ✗ | Propia | Sus clientas | Todas |
| Crear/editar clientes | ✗ | ✗ | ✗ | ✓ |
| Inventario | ✗ | ✗ | ✗ | ✓ |
| Tablero diario | ✗ | ✗ | ✗ | ✓ |
| `/auth/me/`, `/auth/logout/` | ✗ | ✓ | ✓ | ✓ |

## 5. Vínculos de perfil

- `Professional.user` (OneToOne, opcional): permite que un profesional vea su agenda.
- `Client.user` (OneToOne, opcional): permite que una clienta vea sus citas y su ficha.

Ambos se asignan desde el Django Admin o desde un script. Un usuario sin perfil vinculado
simplemente no ve datos de ese tipo.

## 6. Puesta en marcha

```bash
# 1. Crear los grupos de roles (idempotente)
python manage.py setup_roles

# 2. Crear usuarios con rol (solo desarrollo/demo)
python manage.py create_user_with_role admin \
  --password "CambiaEstaClave123!" --role Operario

python manage.py create_user_with_role marce \
  --password "CambiaEstaClave123!" --role Profesional

python manage.py create_user_with_role cliente \
  --password "CambiaEstaClave123!" --role Cliente
```

Después, en el admin:

1. `Professional` → asignar el usuario `marce` al profesional correspondiente.
2. `Client` → asignar el usuario `cliente` a la ficha correspondiente.

## 7. Seguridad y pendientes

- **`SECRET_KEY`**: en producción debe ser una cadena aleatoria de al menos 32 bytes; el valor
  por defecto es solo para desarrollo.
- **2FA (django-otp)**: implementado con `OTPAdminSite` (TOTP) para el admin; los usuarios con
  dispositivo OTP deben verificar el código, los demás usan el login normal.
- **Auditoría (django-simple-history)**: implementada con `HistoricalRecords` en `Client`,
  `Appointment`, `Product`, `Service` y `Professional`.
- **API documentada (drf-spectacular)**: schema en `/api/v1/schema/`, Swagger en
  `/api/v1/docs/` y ReDoc en `/api/v1/redoc/`.
- **Permisos por objeto (django-guardian)**: no se requieren todavía; el filtrado por rol cubre
  el MVP.
- **Portal del cliente**: la API ya soporta JWT, pero el frontend aún no tiene pantalla de
  login.
