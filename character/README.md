# Lux · personaje y memoria

**Alcance.** Identidad, lore aprobado, conversación, memoria privada, perfil, código y recuperación de la voz.
**Estado.** La Pi 5 mantiene la memoria activa. Windows conserva copias verificadas en la carpeta privada del personaje desde el 13 de diciembre de 2026. La última copia de estado verificada tras el cambio del panel es del 16 de diciembre de 2026.

Esta es la carpeta del personaje de Lux en `D:\Lux\character`. Si falla la microSD, aquí quedan su identidad, su código de conversación y el estado que tenía en el último respaldo verificado.

| Contenido | Ubicación |
| --- | --- |
| Identidad, comportamiento y lore | [identity.md](identity.md), con los prompts de ambos modos en el espejo de fuentes. |
| Código versionado | [source/](source), con las rutas del repositorio para localizar la misma pieza en LuxOS. Incluye la memoria clásica, GPT-Live, audio, controles web, dependencias, unidad de voz y pruebas específicas. |
| Estado privado de la Pi 5 | `private/snapshots/<fecha-UTC>/character.tar.gz`, con su `verification.json`. La carpeta privada se excluye por completo de Git. |
| Herramientas | [snapshot_pi.py](tools/snapshot_pi.py) para la copia de la Pi. [sync_sources.py](tools/sync_sources.py) para actualizar y comprobar el espejo. |

## Qué conserva cada respaldo

La copia completa contiene las dos bases SQLite del modo clásico, el historial y los recuerdos reales, el perfil privado, la clave de acceso y la selección de modelo si existe, las preferencias de voz, los ajustes compartidos de LuxOS, los datos de la instalación anterior de conversación, los servicios y el código instalado en la Pi. También conserva los archivos de Whisper y Piper empleados por Lux, sus modelos de reconocimiento y síntesis y los entornos instalados. Las rutas del equipo se guardan relativas a la carpeta personal del usuario en la Pi. `verification.json` registra las rutas que estaban presentes, las bases verificadas y la huella SHA-256 del archivo.

GPT-Live mantiene su contexto durante la sesión. La configuración, el perfil, el prompt y el código de ese modo quedan respaldados. Los turnos anteriores que GPT-Live mantuvo en memoria de sesión carecen de un historial local del que sacar copia. Véase [uso de conversación](../docs/luxos/conversation-usage.md).

## Actualizar la copia privada

Ejecuta estos comandos desde `D:\Lux` con la Pi encendida. El primero refresca las bases, el perfil, las preferencias y el código desplegado. El segundo añade las instalaciones y modelos de voz. Usa la copia completa inicial como referencia de los recursos de voz y actualízala cuando cambien.

~~~powershell
python character/tools/snapshot_pi.py --state-only
python character/tools/snapshot_pi.py
~~~

La herramienta abre una conexión SSH con la clave existente de la Pi. Usa la API de respaldo de SQLite y verifica cada base en la Pi y otra vez en Windows. El servicio puede seguir activo. Los respaldos se guardan con fecha y una ejecución fallida preserva los anteriores. La fecha es el punto hasta el que se han guardado las conversaciones. Ejecuta una copia al acabar una sesión que quieras conservar y antes de intervenir en la microSD. Guarda además una copia en otro soporte privado si quieres cubrir un fallo del disco de Windows. El archivo contiene datos personales y credenciales.

Para comprobar una copia existente en Windows, puedes verificarla sin conexión a la Pi.

~~~powershell
$copy = Get-ChildItem 'character/private/snapshots' -Directory |
    Where-Object { $_.Name -match '^\d{8}T' } |
    Sort-Object Name -Descending | Select-Object -First 1
python character/tools/snapshot_pi.py --verify (Join-Path $copy.FullName 'character.tar.gz')
~~~

## Recuperar el personaje

1. Identifica el respaldo más reciente con el historial deseado y compruébalo con `--verify`. Guarda la copia que tenga el estado más reciente del personaje y la copia completa con los recursos de voz compatibles.
2. Sigue [la reinstalación de la Pi](../docs/installation/recovery.md) y deja la voz detenida mientras recuperas el estado. Instala el código y los entornos para la versión de Raspberry Pi OS de destino. Las copias de los entornos originales también quedan disponibles para inspección.
3. Lleva el archivo privado a la Pi nueva y extráelo en una carpeta temporal privada. Recupera `dialogo.sqlite3` y, si interesa, `dialogo-pruebas.sqlite3` en `~/.local/share/lux-conversacion/`. Son copias SQLite autocontenidas. Si ya hay datos en el destino, respáldalos y conserva juntos la base y sus posibles archivos auxiliares antes de sustituirlos.
4. Recupera `~/.config/lux-conversacion/` con clave y perfil de acceso exclusivo para su usuario. Consulta `conversation-enabled`, `conversation-mode`, los ajustes de audio y las unidades archivadas. En una Pi ya configurada, integra los ajustes de conversación en el TOML compartido y conserva los ajustes de sus otros módulos.
5. Comprueba los hashes y la integridad de la base restaurada, así como la identidad cargada para el modo elegido. Activa la voz conforme a la preferencia del usuario. La comprobación de la copia en Windows ya abre SQLite y verifica su integridad. La recuperación de una Pi recién formateada sigue pendiente de un ensayo completo.

## Mantener el código en las dos ubicaciones

Edita la fuente operativa donde corresponda en LuxOS, el despliegue o las pruebas. **En el mismo cambio** actualiza `character/source/` con la herramienta de espejo. La fuente del personaje conserva las rutas originales debajo de ese directorio. Si añades un componente web de conversación, incorpora su ruta relativa a `luxos/web` en `WEB_SOURCES` de [snapshot_pi.py](tools/snapshot_pi.py). Esa lista se comparte entre el respaldo y el espejo. Para una fuente fuera del panel usa `SCOPES` en [sync_sources.py](tools/sync_sources.py). El espejo conserva las piezas de voz. El marco común y la aplicación completa se reconstruyen desde [el panel de LuxOS](../luxos/web/README.md). Si retiras un fichero, revisa y retira también su copia antigua.

~~~powershell
python character/tools/sync_sources.py
python character/tools/sync_sources.py --check
~~~

Versiona juntas ambas copias. Para desplegar usa la [guía de servicios](../docs/installation/services.md). Tras un cambio desplegado de código, perfil o voz, toma otra copia para conservar exactamente lo que quedó funcionando en la Pi.
