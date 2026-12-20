# Desplegar LuxOS en la Pi 5

**Alcance.** Preparación desde Windows, activación por versión, controles de integridad, retorno y excepciones.
**Estado.** Procedimiento de la distribución aprobada el 18 de diciembre de 2026.

Lee la [distribución](../architecture/pi5-layout.md). Solo se despliega desde `D:\Lux`, previa autorización para la tarea. No edites la aplicación, dependencias, enlaces ni servicios instalados por SSH. Para una Pi nueva sigue [reinstalación](recovery.md). El firmware de la Pico 2 W va por un procedimiento independiente.

## Antes

1. Revisa cambios locales e identidad del equipo. Comprueba [estado de las unidades](services.md), preferencias y ocupación. Una placa conectada requiere seguir las reglas de identificación. Coordina el mantenimiento sin tracción. El despliegue ordinario comprueba el reposo de los componentes afectados. Si debe reiniciar el lector y detecta el robot conectado, se detiene. Se puede preparar una versión sin activarla.
2. Mantén juntos código, pruebas, reglas, guías y espejo del personaje. Ejecuta `python character/tools/sync_sources.py` si hay cambios de voz. Usa el [flujo Git](../development/git-workflow.md). El paquete de producción requiere fuentes revisadas y registradas. El modo check permite cambios sin confirmar.
3. El modo deploy respalda el estado privado automáticamente en el PC. Para una activación manual usa antes `python character/tools/snapshot_pi.py --state-only`. Haz copia completa si cambian los recursos. Ante un cambio de esquema, datos o dependencias, planifica su recuperación aparte. Una entrega ordinaria utiliza los entornos instalados y falla si las dependencias no coinciden.

## Desde Windows

[send.py](../../deploy/pi5/send.py) comprueba documentación, espejo y rutas. Envía por SSH solo las fuentes seleccionadas del repositorio. Usa un espacio privado temporal, verifica SHA-256, prueba en Linux y limpia el espacio al salir. Los tres comandos son alternativas. Los cambios en layout.toml requieren actualizar en el mismo commit la documentación de arquitectura que corresponda.

```powershell
python deploy/pi5/send.py check
python deploy/pi5/send.py prepare
python deploy/pi5/send.py deploy
```

- **check** hace un ensayo completo de construcción sin publicar.
- **prepare** deja la versión comprobada en `~/Lux/luxos/releases/<id>` y muestra su identificador sin activarla.
- **deploy** guarda además una copia externa del estado del personaje antes de preparar y activar en una instalación ya migrada. La exclusión mutua evita dos activaciones simultáneas.

[stage.sh](../../deploy/pi5/stage.sh) es interno. Instala el lockfile congelado, ejecuta las pruebas de Pi y web, compila y copia solo los archivos de ejecución. Cada manifiesto guarda el commit, entradas, huellas SHA-256 y destinos de enlaces internos de pnpm. La verificación comprueba integridad accidental, no autentica a alguien con acceso de escritura al equipo.

## Activación y retorno en la Pi

Desde una sesión SSH, para activar una versión preparada previamente o elegir otra recuperable, sustituye ID por el nombre completo. Ejecuta solo la acción necesaria.

```sh
cd ~/Lux/tools/maintenance
python3 -B deploy.py activate ID
python3 -B deploy.py rollback ID
```

Se verifican ambas versiones, configuración y recursos. Se respalda el estado, se detienen los procesos afectados y se sustituye el enlace `current` por renombrado atómico dentro del mismo sistema de archivos. Se recargan las unidades y se recuperan los procesos que estaban activos y siguen permitidos. Un servicio sin cambios puede seguir usando su directorio original mientras está vivo. La rotación protege esos directorios.

El control posterior comprueba servicio, preferencias, integridad SQLite, sockets, panel y API de lectura. Una avería detectada durante el cambio intenta restaurar el enlace anterior y verificar los servicios. El cambio de enlace es atómico. La operación completa comprende más pasos y no es una transacción de base de datos. Tras un corte de corriente revisa la versión enlazada, los estados y la auditoría antes de reintentar. No restaures recuerdos como efecto secundario de un retorno de código.

## Cierre

Sigue [verificación](services.md). Guarda en el PC una nueva copia del personaje cuando cambien voz o fuentes. Revisa el informe de conservación. Si queda un temporal por un corte, identifica al propietario y confirma que no está en uso antes de retirarlo. Registra evidencias y límites en la ficha pertinente.

La transición inicial dejó como referencia histórica [migrate_legacy.py](../../archive/tools/pi5/migrate_legacy.py) exclusivamente durante la transición inicial. Requiere copia verificada en Windows, cotejo de las bases y perfil, y revisión del inventario exacto antes de archivar. No se incluye en el software activo. Las rutas históricas se conservan dentro del respaldo privado de migración.

## Transición del 18 de diciembre de 2026

Primera versión 20261218-094955-fcd173c2e515. Se verificaron los respaldos antes de detener los cuatro procesos en reposo. Se copiaron las dos bases mediante SQLite con escritores detenidos, comprobando la coincidencia con Windows. Se convirtieron los ajustes manteniendo el puerto emparejado, el resto del TOML y el valor efectivo de cada preferencia. Antes de apartar las rutas anteriores se verificaron servicios, directorios de ejecución y ausencia de referencias antiguas en las bibliotecas cargadas.

La entrega ordinaria 20261218-095535-f55fbd467bb2 activó la segunda versión. Se cotejaron 149 entradas con el PC y se comprobó el manifiesto desplegado. Pasaron 9 pruebas de despliegue, 32 de Python y 11 de web. Astro indicó cero errores y avisos. Las 15 páginas respondieron por HTTP local y desde el PC. Ambas versiones constan como verificadas. La recuperación automática tras un fallo se ensayó con dobles de prueba. No se provocó una avería real ni un reinicio de la placa.

### Dónde quedó el material anterior

- Pi, ~/Lux/backups/migration/20261218-094955-fcd173c2e515/. Archivo privado de transición de unos 4 GiB con 42 rutas revisadas y las unidades y comandos originales. Conserva rutas relativas al directorio personal, incluidos directorios ocultos. Para verlos usa ls -la. La variante de transfer.py guardada en .config/lux-os y las antiguas copias de firmware están aquí, fuera de la aplicación activa. No se escribió en ninguna Pico.
- PC, backups/pi5/20261218T093616Z-migration dentro de la raíz del proyecto. Paquete privado de software, configuración y material histórico con verification.json. Las bases activas están en las copias específicas del personaje. La copia anterior completa verificada está en character/private/snapshots/20261218T093535.928807Z. La posterior queda en [estado](../project/current-state.md). Las dos conservan el mismo contenido lógico de las bases, clave, perfil y preferencias de conversación. Las copias del PC están excluidas de Git.
- Excepción solicitada por José Antonio. Los dos archivos antiguos player.mp3 y player.mp3.json siguen en ~/.local/share/lux-media/ para retirada manual por el propietario. Están excluidos del respaldo y del reproductor. La auditoría solo admite esos dos nombres en esa ubicación histórica.
- El archivo de transición se conserva para rescate de material histórico. La primera versión verificada en releases es el retorno ordinario. Nunca restaures en bloque la distribución antigua sobre la nueva ni sus bases sobre datos recientes.
