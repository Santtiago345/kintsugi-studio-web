# Datos de prueba (solo entorno `test`)

Producción se deja **sin datos de prueba**: solo catálogo real, roles y el superusuario
configurado en Render. Los datos demo existen únicamente en la rama Neon `test`.

## Credenciales de prueba

| Usuario | Rol | Contraseña |
|---|---|---|
| `admin_demo` | Operario (superusuario) | `Demo12345!` |
| `pro_demo` | Profesional | `Demo12345!` |
| `clienta_demo` | Cliente | `Demo12345!` |

La contraseña se puede cambiar con la variable `TEST_DEMO_PASSWORD` al ejecutar el
comando. Son credenciales públicas de test; nunca deben reutilizarse en producción.

## Cómo se cargan

El workflow [`.github/workflows/seed-test.yml`](../../.github/workflows/seed-test.yml)
se ejecuta en cada push a `test`:

1. Resuelve la rama Neon `test` y la base `kintsugi_test` con `NEON_API_KEY`.
2. Rechaza la rama `production`, la base `neondb` y cualquier URI que apunte a producción.
3. Aplica migraciones y ejecuta `python manage.py seed_test_data`.

El comando exige `KINTSUGI_ENV=test` y rechaza bases llamadas `neondb`,
`production` o `prod`. Es idempotente: se puede ejecutar en cada despliegue.

## Qué crea

- 3 usuarios demo con sus roles y perfiles vinculados.
- 4 clientas demo (`@example.com`).
- 4 productos con stock normal y stock bajo.
- 6 citas demo (hoy, mañana y ayer) con estados distintos e ítems de servicio.
- El catálogo real de 72 servicios y los profesionales.

## Ejecución manual

Con una `DATABASE_URL` de la rama `test`:

```bash
cd backend
KINTSUGI_ENV=test python manage.py seed_test_data
```

También se puede lanzar el workflow manualmente (`workflow_dispatch`) indicando
`seed-test` en el campo de confirmación.

## Verificación de producción

Antes de habilitar producción se comprobó, en solo lectura, que no existieran
usuarios, clientas, productos ni citas demo. El resultado fue `0` en las cuatro
categorías. Repetir esa verificación antes de cada release que toque datos.
