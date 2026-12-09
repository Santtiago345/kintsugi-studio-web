# Despliegue en producción — Kintsugi Studio Web

> **Estado: preparado para desplegar.** Fecha: 2 de diciembre de 2026.
> Esta guía describe el despliegue real del MVP: **Vercel** (frontend), **Render** (backend) y
> **Neon** (PostgreSQL). Complementa [`GIT-FLOW-CICD.md`](GIT-FLOW-CICD.md) y
> [`AUTH-ROLES.md`](AUTH-ROLES.md).

## 1. Arquitectura de despliegue

```text
GitHub (main / test)
   │
   ├── Vercel  ──►  Next.js (sitio público + reserva)   https://<proyecto>.vercel.app
   │
   └── Render  ──►  Django + DRF + admin + OpenAPI      https://<servicio>.onrender.com
                         │
                         └── Neon PostgreSQL           postgresql://...neon.tech/...
```

| Componente | Servicio | Plan inicial | Qué contiene |
|---|---|---|---|
| Frontend | Vercel | Hobby (gratis) | Next.js, Vercel Analytics. |
| Backend | Render | Starter (7 USD/mes) | Docker `backend/Dockerfile`, Gunicorn, WhiteNoise, admin, Swagger. |
| Base de datos | Neon | Free | PostgreSQL 16/17 con `sslmode=require`. |
| CI/CD | GitHub Actions | Gratis | Checks + smoke test de salud. |

> **Plan elegido: Starter (7 USD/mes).** Mantiene el servicio siempre activo, da Shell y
> one-off jobs, y evita la suspensión del plan Free. El plan Free sigue disponible como
> alternativa de costo cero, pero se suspende tras ~15 minutos sin tráfico y la primera
> petición tarda entre 30 y 60 segundos.

### Dónde vive cada dato

| Dato | Dónde | Por qué |
|---|---|---|
| Servicios, clientes, citas, inventario, auditoría | Neon PostgreSQL | 1 GB gratis; el MVP usa pocos MB. |
| CSS/JS del admin y de Swagger | Imagen Docker + WhiteNoise | Se genera con `collectstatic` en el build; no necesita disco. |
| Sesiones y tokens | Neon (tablas de Django) | Sin Redis ni almacenamiento extra. |
| Fotos, fórmulas escaneadas, autorizaciones | Cloudflare R2 (pendiente) | El disco de Render es efímero; R2 da 10 GB gratis. |
| Logs | Render | Retención del panel; no se guardan en disco. |

> El plan Starter **no incluye disco persistente**: cualquier archivo escrito en el contenedor
> se pierde en el siguiente deploy. Los archivos subidos deben ir a R2/S3, no a `MEDIA_ROOT`.

---

## 2. Requisitos previos

1. Repositorio en GitHub con las ramas `main`, `test` y `develop`.
2. Cuenta en [Render](https://render.com) conectada a GitHub.
3. Cuenta en [Neon](https://neon.tech).
4. Cuenta en [Vercel](https://vercel.com) conectada a GitHub (ya existe el proyecto).
5. `main` con el último merge (incluye `render.yaml`, WhiteNoise y `bootstrap`).

Verifica en local antes de empezar:

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env          # DEBUG=True y SECRET_KEY local
python manage.py migrate
python manage.py bootstrap --if-empty
python manage.py runserver
```

```bash
cd frontend
npm ci
npm run dev
```

En otra terminal:

```bash
curl http://localhost:8000/api/v1/health/
# {"status":"ok","service":"kintsugi-api"}
```

---

## 3. Paso 1 — Crear la base de datos en Neon

1. Entra a <https://console.neon.tech> y crea un proyecto.
2. Nombre: `kintsugi-studio`.
3. Región: **AWS us-east-2 (Ohio)** (la misma región de Render para menor latencia).
4. Versión de PostgreSQL: la que ofrece Neon por defecto (16 o 17).
5. En **Connection string**, selecciona **Direct connection** (no la pooled) y copia la cadena:

   ```text
   postgresql://neondb_owner:TU_CLAVE@ep-xxxx.us-east-2.aws.neon.tech/neondb?sslmode=require
   ```

   - Para migraciones y una sola instancia de Render, la conexión directa es la correcta.
   - Si más adelante usas la conexión pooled, el host incluye `-pooler`; mantén
     `?sslmode=require`.
6. Guarda la cadena como `DATABASE_URL`. **No la subas al repositorio.**

> Neon free incluye 1 GB por proyecto, 100 CU-horas/mes y suspensión por inactividad a los
> 5 minutos. Es suficiente para el MVP y la demostración.

---

## 4. Paso 2 — Desplegar el backend en Render

### Opción A — Blueprint (recomendada)

El repositorio incluye [`render.yaml`](../../render.yaml).

1. Entra a <https://dashboard.render.com> → **New +** → **Blueprint**.
2. Conecta el repositorio `Santtiago345/kintsugi-studio-web`.
3. Nombre del blueprint: `kintsugi-studio`.
4. Render detecta `render.yaml` y muestra el servicio `kintsugi-api`. Pulsa **Apply**.
5. Rellena las variables que Render marca como obligatorias (`sync: false`):

   | Variable | Valor |
   |---|---|
   | `DATABASE_URL` | Cadena **directa** de Neon del paso 3. |
   | `CORS_ALLOWED_ORIGINS` | `http://localhost:3000` por ahora; se actualiza en el paso 5. |
   | `DJANGO_SUPERUSER_USERNAME` | Usuario del admin, por ejemplo `nicolle`. |
   | `DJANGO_SUPERUSER_PASSWORD` | Contraseña larga y única (guárdala en un gestor). |
   | `DJANGO_SUPERUSER_EMAIL` | Correo del administrador. |

   Render genera `SECRET_KEY` automáticamente y fija `DEBUG=False`.

6. Pulsa **Create / Deploy**. El primer build tarda 5–10 minutos.

### Opción B — Servicio manual

Si prefieres no usar el blueprint:

1. **New +** → **Web Service** → conecta el repositorio.
2. Configuración:

   | Campo | Valor |
   |---|---|
   | Name | `kintsugi-api` |
   | Region | Ohio (US East) |
   | Branch | `main` |
   | Runtime | Docker |
   | Dockerfile Path | `backend/Dockerfile` |
   | Docker Context | `backend` |
   | Instance Type | Starter |
   | Health Check Path | `/api/v1/health/` |

3. En **Environment**, agrega:

   ```text
   DEBUG=False
   SECRET_KEY=<genera una cadena aleatoria de 50+ caracteres>
   DATABASE_URL=<cadena directa de Neon>
   CORS_ALLOWED_ORIGINS=http://localhost:3000
   CORS_ALLOWED_ORIGIN_REGEXES=^https://.*[.]vercel[.]app$
   DJANGO_SUPERUSER_USERNAME=nicolle
   DJANGO_SUPERUSER_PASSWORD=<contraseña única>
   DJANGO_SUPERUSER_EMAIL=kintsugicn@gmail.com
   ```

   `ALLOWED_HOSTS` no hace falta: Render expone `RENDER_EXTERNAL_HOSTNAME` y el backend lo
   agrega automáticamente. `CSRF_TRUSTED_ORIGINS` también se deriva del host público.

4. Pulsa **Create Web Service**.

### Qué hace el contenedor al arrancar

```text
python manage.py migrate --noinput
python manage.py bootstrap --if-empty
gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
```

- `migrate` aplica el esquema.
- `bootstrap --if-empty` crea los grupos de roles, carga los **72 servicios** solo si la tabla
  está vacía y crea el superusuario si existen las variables `DJANGO_SUPERUSER_*`.
- `collectstatic` se ejecuta durante el build; WhiteNoise sirve el CSS del admin.
- En arranques posteriores el catálogo **no se sobrescribe**, para no revertir precios editados.

### Verificación del backend

Sustituye `<host>` por el dominio que Render muestra (por ejemplo
`kintsugi-api.onrender.com`):

```bash
curl https://<host>/api/v1/health/
# {"status":"ok","service":"kintsugi-api"}

curl -s https://<host>/api/v1/services/ | python -c "import sys,json; print(len(json.load(sys.stdin)))"
# 72
```

Abre en el navegador:

| URL | Resultado esperado |
|---|---|
| `https://<host>/admin/` | Login del admin con el superusuario. |
| `https://<host>/api/v1/docs/` | Swagger UI con todos los endpoints. |
| `https://<host>/api/v1/redoc/` | ReDoc. |
| `https://<host>/api/v1/schema/` | OpenAPI 3 en YAML. |

### Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| `400 Bad Request` | Host no permitido. | Verifica que `RENDER_EXTERNAL_HOSTNAME` exista; si usas dominio propio, agrégalo a `ALLOWED_HOSTS`. |
| `500` en `/admin/` sin CSS | No se ejecutó `collectstatic`. | Revisa el build; debe decir `static files copied`. |
| `connection refused` / `SSL required` | `DATABASE_URL` incorrecta. | Usa la cadena directa de Neon con `?sslmode=require`. |
| `SECRET_KEY must be set...` | `DEBUG=False` sin `SECRET_KEY`. | Define `SECRET_KEY` en Render (el blueprint la genera). |
| El servicio tarda en responder | Plan Free suspendido (si usas Free). | Es normal; espera 30–60 s. Con Starter no ocurre. |
| `DisallowedHost` con dominio propio | Falta el dominio. | Agrega el dominio a `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS`. |

---

## 5. Paso 3 — Desplegar el frontend en Vercel

1. Entra a <https://vercel.com/dashboard> y abre el proyecto del repositorio.
2. **Settings → General → Root Directory**: `frontend`.
3. **Settings → General → Framework Preset**: Next.js (lo fija `frontend/vercel.json`).
4. **Settings → Environment Variables**: crea

   ```text
   NEXT_PUBLIC_API_URL = https://<host-de-render>/api/v1
   ```

   - Sin barra final.
   - Marca **Production** y **Preview**.
   - Es una variable de build: después de cambiarla hay que **redesplegar**.

5. Ve a **Deployments** → último deployment → **Redeploy** (o haz push a `main`).
6. Abre `https://<proyecto>.vercel.app/servicios`: deben aparecer las 7 categorías y los 72
   servicios. Luego prueba `/reservar` de principio a fin.
7. **Analytics** ya está habilitado en el proyecto; confirma en **Analytics** que llegan visitas.

> Si el frontend muestra “No se pudo cargar el catálogo”, revisa que
> `NEXT_PUBLIC_API_URL` termine en `/api/v1` y que el backend esté despierto.

---

## 6. Paso 4 — Cerrar CORS entre Vercel y Render

1. Copia el dominio de producción de Vercel, por ejemplo `https://kintsugi-studio.vercel.app`.
2. En Render → servicio `kintsugi-api` → **Environment**, actualiza:

   ```text
   CORS_ALLOWED_ORIGINS=https://kintsugi-studio.vercel.app
   ```

   Si añades dominio propio, sepáralos con coma:

   ```text
   CORS_ALLOWED_ORIGINS=https://kintsugi-studio.vercel.app,https://kintsugi.studio
   ```

3. Guarda. Render redespliega automáticamente.
4. Abre la web de Vercel, entra a `/servicios` y revisa la consola del navegador: no debe haber
   errores de CORS.
5. `CORS_ALLOWED_ORIGIN_REGEXES=^https://.*[.]vercel[.]app$` ya cubre los previews de Vercel.
   Si quieres restringirlo, elimina esa variable y usa solo dominios exactos.

---

## 7. Paso 5 — Datos iniciales y usuarios

El primer arranque ya deja:

- Grupos `Operario`, `Administrador`, `Profesional`, `Cliente`.
- Catálogo con 72 servicios, profesionales, horarios y mapeos.
- Superusuario con rol `Operario` (si definiste `DJANGO_SUPERUSER_*`).

Para comprobarlo o crear más usuarios tienes tres vías, según el plan de Render:

- **Render Starter o superior:** abre **Render → Shell** y ejecuta los comandos.
- **Render Free:** no ofrece Shell ni one-off jobs. Ejecuta los comandos **desde tu máquina**
  apuntando a Neon (ver abajo) o crea los usuarios desde **Django Admin → Users** y asígnales
  el grupo del rol.
- **Sin acceso local:** usa el admin para crear el usuario y asignarle el grupo.

Desde tu máquina, con la cadena directa de Neon:

```bash
cd backend
export DEBUG=False
export SECRET_KEY="cadena-temporal-solo-para-este-comando"
export DATABASE_URL="postgresql://...neon.tech/neondb?sslmode=require"
python manage.py create_user_with_role recepcion \
  --password "ClaveSegura123!" --role Administrador --email recepcion@kintsugi.co
python manage.py create_user_with_role profesional1 \
  --password "ClaveSegura123!" --role Profesional
```

> No ejecutes `migrate` ni `bootstrap` desde local contra la base de producción salvo que sepas
> lo que haces: el contenedor ya los aplica en cada arranque.

Para cargar datos de demostración (solo en `test`, nunca en producción real):

```bash
python manage.py seed_demo
```

> `seed_demo` agrega clientes, citas y productos de ejemplo. No borra datos existentes, pero
> no debe usarse en la base real del cliente.

### Activar 2FA para un administrador (opcional)

1. Entra al admin como superusuario.
2. Ve a **OTP → TOTP devices → Add**.
3. Selecciona el usuario, marca `confirmed` y guarda; el admin muestra el QR.
4. Escanéalo con Google Authenticator o Authy.
5. En el siguiente login, el admin pedirá el código TOTP.

Los usuarios sin dispositivo OTP siguen entrando con usuario y contraseña.

---

## 8. Paso 6 — Entorno de test (recomendado)

El flujo del proyecto exige `develop → test → main`. Para que `test` sea real:

1. En Neon, crea una **branch** `test` del proyecto (Database → Branches → New branch). Copia
   su cadena directa.
2. En Render, crea un segundo web service `kintsugi-api-test` desde la rama `test`, con el
   mismo Dockerfile y estas variables:
   - `DEBUG=False`
   - `SECRET_KEY` propia
   - `DATABASE_URL` de la branch `test` de Neon
   - `CORS_ALLOWED_ORIGINS` con el dominio de preview/test de Vercel
   - `DJANGO_SUPERUSER_*` de prueba
3. En Vercel, el proyecto ya genera un preview por rama. Si quieres un dominio fijo de test,
   crea un segundo proyecto Vercel con **Production Branch = `test`** y su propio
   `NEXT_PUBLIC_API_URL`.
4. En GitHub → **Settings → Environments**:
   - Entorno `test`: secreto `TEST_API_URL` = `https://<host-test>`.
   - Entorno `production`: secreto `PRODUCTION_API_URL` = `https://<host-produccion>`.
5. Los workflows `ci-test.yml` y `ci-prod.yml` harán un smoke test de
   `/api/v1/health/` después de los checks. Si el secreto no existe, el paso se omite y el job
   sigue en verde.

> Nunca guardes tokens de Render, Vercel o Neon en el repositorio. Van en GitHub Environments
> o en el panel de cada servicio.

---

## 9. Paso 7 — Checklist de aceptación

| # | Comprobación | Comando / URL | Esperado |
|---|---|---|---|
| 1 | Salud del backend | `GET /api/v1/health/` | `{"status":"ok"}` |
| 2 | Catálogo | `GET /api/v1/services/` | 72 servicios |
| 3 | OpenAPI | `/api/v1/docs/` | Swagger carga |
| 4 | Admin | `/admin/` | Login y CSS correctos |
| 5 | Frontend catálogo | `/servicios` | 7 categorías, 72 servicios |
| 6 | Reserva | `/reservar` | Cita creada en estado `pending` |
| 7 | CORS | Consola del navegador | Sin errores de CORS |
| 8 | HTTPS | Ambas URLs | Candado válido |
| 9 | Analytics | Panel de Vercel | Visitas registradas |
| 10 | Roles | Login con cada rol | Cada uno ve solo lo permitido |
| 11 | Auditoría | Admin → historial de un cliente | Registro de cambios |
| 12 | 2FA | Login de usuario con dispositivo | Pide código TOTP |

---

## 10. Operación y rollback

### Ver logs

- Render → servicio → **Logs**. Busca `Catálogo base cargado`, `Superusuario ... creado` y
  `Booting worker`.
- Vercel → proyecto → **Deployments** → deployment → **Build Logs** / **Runtime Logs**.

### Redesplegar

- Render: **Manual Deploy → Deploy latest commit**.
- Vercel: **Deployments → Redeploy**.

### Rollback

- Render: **Deploys** → elige el deploy anterior → **Rollback**.
- Vercel: **Deployments** → deployment anterior → **Promote to Production**.
- Base de datos: las migraciones del MVP son aditivas; no reviertas el esquema sin un backup.
  Neon permite restaurar a un punto en el tiempo (PITR) en el plan de pago.

### Backups

- Neon free: 6 horas de *instant restore* y 1 snapshot manual. Para producción real, programa
  un `pg_dump` semanal y guárdalo en Cloudflare R2.
- Hoy no hay archivos multimedia en producción. Cuando se agreguen fotos de clientes o
  documentos, usa Cloudflare R2 (10 GB gratis, sin costo de salida) con `django-storages`;
  no uses el disco de Render para archivos subidos.

### Endurecimiento posterior

1. Cambia la contraseña del superusuario después del primer login.
2. Activa `SECURE_SSL_REDIRECT=True` en Render cuando el dominio esté estable.
3. Activa HSTS (`SECURE_HSTS_SECONDS=31536000`) solo con dominio propio y HTTPS verificado.
4. Restringe `CORS_ALLOWED_ORIGINS` a los dominios exactos.
5. Configura Sentry (opcional) para errores del backend y del frontend.

---

## 11. Costos de referencia

| Servicio | Plan | Costo | Límite práctico |
|---|---|---|---|
| Vercel | Hobby | 0 USD | Suficiente para el sitio y previews. |
| Render | Starter | 7 USD/mes | 0,5 CPU, 512 MB, siempre activo, Shell. |
| Render | Free | 0 USD | Suspensión por inactividad; solo para pruebas. |
| Neon | Free | 0 USD | 1 GB, 100 CU-h/mes, autosuspensión a los 5 min. |
| Neon | Launch | ~19 USD/mes | Más almacenamiento y PITR. |
| Cloudflare R2 | Free | 0 USD | 10 GB para fotos, sin costo de salida. |
| Dominio | — | ~10–15 USD/año | Opcional. |

> El workspace Hobby de Render incluye **5 GB de banda y 500 minutos de build al mes**; el
> excedente cuesta 0,15 USD/GB y 5 USD por cada 1.000 minutos. Para este MVP el consumo es
> bajo, pero si las fotos se sirven desde Render la banda se agota rápido: por eso van a R2.

---

## 12. Alternativa: Railway

Si prefieres Railway en lugar de Render:

1. **New Project → Deploy from GitHub repo**.
2. Selecciona el repositorio y la rama `main`.
3. **Settings → Build**: Dockerfile `backend/Dockerfile`, root `backend`.
4. **Settings → Networking → Generate Domain**; el puerto es `8000` (el `$PORT` inyectado se
   respeta).
5. Agrega las mismas variables de entorno del paso 4.
6. Railway define `RAILWAY_PUBLIC_DOMAIN`; `ALLOWED_HOSTS` lo detecta automáticamente.

El resto de la guía (Neon, Vercel, CORS, bootstrap) es idéntico.

---

## 13. Variables de entorno de referencia

### Backend (Render/Railway)

| Variable | Obligatoria | Ejemplo | Notas |
|---|---|---|---|
| `DEBUG` | Sí | `False` | En producción siempre `False`. |
| `SECRET_KEY` | Sí | `cadena-aleatoria-50+` | Render la genera con el blueprint. |
| `DATABASE_URL` | Sí | `postgresql://...neon.tech/neondb?sslmode=require` | Conexión directa de Neon. |
| `ALLOWED_HOSTS` | No | `kintsugi.studio` | Render/Railway añaden su host; usa esta para dominio propio. |
| `CORS_ALLOWED_ORIGINS` | Sí | `https://kintsugi.vercel.app` | Dominios exactos del frontend. |
| `CORS_ALLOWED_ORIGIN_REGEXES` | No | `^https://.*[.]vercel[.]app$` | Previews de Vercel. |
| `CSRF_TRUSTED_ORIGINS` | No | `https://kintsugi.studio` | Se deriva de `ALLOWED_HOSTS`. |
| `DJANGO_SUPERUSER_USERNAME` | Primera vez | `nicolle` | Crea el superusuario. |
| `DJANGO_SUPERUSER_PASSWORD` | Primera vez | `...` | No se reescribe en arranques posteriores. |
| `DJANGO_SUPERUSER_EMAIL` | No | `kintsugicn@gmail.com` | — |
| `SECURE_SSL_REDIRECT` | No | `True` | Actívalo con HTTPS estable. |
| `SECURE_HSTS_SECONDS` | No | `31536000` | Solo con dominio propio. |

### Frontend (Vercel)

| Variable | Obligatoria | Ejemplo |
|---|---|---|
| `NEXT_PUBLIC_API_URL` | Sí | `https://kintsugi-api.onrender.com/api/v1` |

---

## 14. Orden resumido

```text
1. Neon: crear proyecto y copiar DATABASE_URL directa.
2. Render: aplicar render.yaml o crear el web service Docker.
3. Render: definir DATABASE_URL, CORS y DJANGO_SUPERUSER_*.
4. Verificar /api/v1/health/, /api/v1/services/ (72), /admin/ y /api/v1/docs/.
5. Vercel: Root Directory = frontend; NEXT_PUBLIC_API_URL = https://<render>/api/v1.
6. Vercel: redeploy y probar /servicios y /reservar.
7. Render: actualizar CORS_ALLOWED_ORIGINS con el dominio de Vercel.
8. GitHub: secretos TEST_API_URL y PRODUCTION_API_URL (opcional).
9. Probar roles, auditoría y 2FA.
```
