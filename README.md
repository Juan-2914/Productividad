# Mi Panel

## Usar en el teléfono sin conexión

1. Publica el proyecto en GitHub Pages usando el flujo de trabajo de `.github/workflows/pages.yml`.
2. Abre la dirección HTTPS de GitHub Pages con el teléfono conectado a internet y espera a que cargue.
3. En Android/Chrome, abre el menú y selecciona **Instalar aplicación** o **Añadir a pantalla de inicio**. En iPhone/Safari, usa **Compartir → Añadir a pantalla de inicio**.
4. Abre la app una vez antes de quedarte sin conexión. El sitio descarga la interfaz y los datos iniciales para uso offline.

La interfaz visual y las operaciones locales offline corren en el navegador; GitHub Pages no ejecuta Python. Los cambios hechos sin internet se guardan en el almacenamiento local de ese teléfono. Los datos no se comparten automáticamente entre teléfonos cuando se publica únicamente en GitHub Pages.

## Publicar en GitHub Pages

Sube el proyecto a un repositorio GitHub. En **Settings → Pages**, selecciona **GitHub Actions** como fuente. Luego, revisa los archivos que se publicarán y ejecuta manualmente **Actions → Publish Mi Panel to GitHub Pages → Run workflow**. El flujo prepara y publica solamente los archivos estáticos necesarios; no incluye el backend ni la base SQLite del equipo.

**Privacidad:** el archivo `Frontend/JS/seed.json` contiene el horario y otros datos personales preconfigurados. GitHub Pages publica esos datos para cualquiera que pueda abrir el sitio. No ejecutes el flujo de publicación hasta decidir que quieres hacerlos públicos o sustituirlos por datos neutros.

## Ejecutar el backend Python local

Desde la carpeta del proyecto, crea un entorno, instala los requisitos y arranca Flask:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m Backend.python.app
```

Abre `http://127.0.0.1:8000`. La base SQLite queda en `Backend/database/mi_panel.sqlite3`. GitHub Pages no ejecuta Python; para sincronizar entre dispositivos se necesita desplegar el backend y su base de datos en un servidor aparte.
