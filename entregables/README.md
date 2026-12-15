# Entregables de la sustentación final — Kintsugi Studio

Carpeta con los archivos de la **sustentación final** (presentación técnica + complemento +
guion), lista para descargar o presentar.

**Equipo:** Santiago Neuta · David Mateo Ballesteros
**Materia:** Ingeniería de Software II · 2026-II

## Archivos

| Archivo | Qué es |
|---|---|
| [`presentacion-tecnica-es.pdf`](presentacion-tecnica-es.pdf) | **Presentación técnica** en español, **25 diapositivas** (16:9). Es el deck principal. |
| [`presentacion-historias-usuario.pdf`](presentacion-historias-usuario.pdf) | **Presentación extra enfocada en historias de usuario**, **16 diapositivas** (16:9): equipo, resumen del backlog, HU por rol, pendientes, pruebas y enlaces. Complementa la técnica. |
| [`GUION-HISTORIAS-USUARIO.pdf`](GUION-HISTORIAS-USUARIO.pdf) | **Guion de la presentación de historias de usuario** (6 páginas): reparto en dos partes (Santiago Neuta, diapositivas 1–8; David Mateo Ballesteros, diapositivas 9–16), tiempos, handoff y texto sugerido por diapositiva. |
| [`COMPLEMENTO-SUSTENTACION.pdf`](COMPLEMENTO-SUSTENTACION.pdf) | **Complemento** con integrantes (fotos/nombres), historias de usuario (28 planeadas · 22 implementadas · 6 pendientes), pruebas realizadas (162) y enlaces. |
| [`GUION-SUSTENTACION.pdf`](GUION-SUSTENTACION.pdf) | **Guion completo** por diapositiva con reparto Santiago/David, tiempos y banco de preguntas. |
| [`HISTORIAS-USUARIO.md`](HISTORIAS-USUARIO.md) | Backlog completo de las 28 historias de usuario con estado y criterios de aceptación. |
| [`REPORTE-PRUEBAS.pdf`](REPORTE-PRUEBAS.pdf) | Reporte de pruebas en español (detalle por módulo). |
| [`presentacion-tecnica.pdf`](presentacion-tecnica.pdf) | Deck en inglés (12 diapositivas), respaldo de la versión original. |

## Datos rápidos de la sustentación

- **Integrantes:** Santiago Neuta y David Mateo Ballesteros — ambos se encargan de todo el desarrollo (backend y frontend).
- **Historias de usuario:** 28 planeadas, 22 implementadas, 6 pendientes.
- **Pruebas:** 162 automatizadas (134 backend con pytest, 28 frontend con Vitest).
- **Repositorio:** <https://github.com/Santtiago345/kintsugi-studio-web>
- **Aplicación (producción):** <https://kintsugi-studio-web-frontend-beta.vercel.app>

## Nota sobre las fotos

La diapositiva de **Equipo** de `presentacion-historias-usuario.pdf` ya incluye las fotografías
reales de ambos integrantes en recorte circular. El complemento y la presentación técnica conservan
monogramas con iniciales (círculo dorado), que pueden reemplazarse por las mismas fotos si se
regeneran.

## Regenerar (opcional)

La fuente editable de la presentación vive en
`_local/curso/entregables/sustentacion-tecnica/`. El PDF se regenera con:

```bash
backend/.venv/Scripts/python.exe _local/curso/entregables/sustentacion-tecnica/build-slides-es.py
node _local/curso/entregables/sustentacion-tecnica/render-pdf.mjs slides-es.html presentacion-tecnica-es.pdf
```
