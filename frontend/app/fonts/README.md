# Fuentes autoalojadas

Estas fuentes se sirven desde el propio frontend con `next/font/local` para que
el build no dependa de descargar Google Fonts. Esto evita fallos intermitentes
de CI y de Vercel y mejora la privacidad.

| Familia | Archivo | Eje | Uso |
|---|---|---|---|
| Montserrat | `montserrat-var.woff2` | `wght` 100–900 | Interfaz y textos |
| Cormorant Garamond | `cormorant-garamond-var.woff2` | `wght` 300–700 | Títulos editoriales |
| Cormorant Garamond Italic | `cormorant-garamond-italic-var.woff2` | `wght` 300–700 | Énfasis editorial |
| Great Vibes | `great-vibes-400.woff2` | 400 | Acento caligráfico |

Origen: Google Fonts (`fonts.googleapis.com` / `fonts.gstatic.com`), subset
latino. Licencia SIL Open Font License 1.1; los textos completos están en los
archivos `OFL-*.txt` de esta carpeta.
