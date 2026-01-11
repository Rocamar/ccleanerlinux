# Linux Mint Cleaner (ccleanerlinux)

Una herramienta simple y efectiva para limpiar Linux Mint, inspirada en CCleaner.

## Características

- **Limpieza de APT**: Elimina paquetes obsoletos y caché.
- **Limpieza de Navegadores**: Borra caché de Firefox, Chrome, Chromium y Brave (¡sin borrar historial ni marcadores!).
- **Miniaturas y Temporales**: Limpia cachés de imágenes y archivos /tmp antiguos.
- **Interfaz Gráfica**: GUI moderna y fácil de usar escrita en Python.
- **Reporte de Espacio**: Muestra cuánto espacio se ha recuperado.

## Instalación

1.  Clona este repositorio o descarga los archivos.
2.  Asegúrate de que los scripts tengan permisos de ejecución:
    ```bash
    chmod +x linuxmint-cleaner.sh cleaner_gui.py
    ```
3.  (Opcional) Instala el acceso directo:
    ```bash
    cp linuxmint-cleaner.desktop ~/.local/share/applications/ccleanerlinux.desktop
    update-desktop-database ~/.local/share/applications
    ```

## Uso

Ejecuta `cleaner_gui.py` o busca "ccleanerlinux" en tu menú de aplicaciones (Accesorios).
