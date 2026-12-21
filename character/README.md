# Lux · personaje y memoria

**Alcance.** Identidad, lore aprobado, conversación, memoria privada, perfil, código y recuperación de la voz.
**Estado.** La Pi 5 mantiene la memoria activa. Windows conserva copias verificadas en la carpeta privada del personaje desde el 13 de diciembre de 2026. El formato de copia admite verificar respaldos anteriores y la distribución de versiones de la Pi.

Esta es la carpeta del personaje de Lux en `D:\Lux\character`. Si falla la microSD, aquí quedan su identidad, su código de conversación y el estado que tenía en el último respaldo verificado.

| Contenido | Ubicación |
| --- | --- |
| Identidad, comportamiento y lore | [identity.md](identity.md), con los prompts de ambos modos en el espejo de fuentes. |
| Código versionado | [source/](source), con las rutas del repositorio para localizar la misma pieza en LuxOS. Incluye la memoria clásica, GPT-Live, audio, controles web, dependencias, unidad de voz y pruebas específicas. |
| Estado privado de la Pi 5 | `private/snapshots/<fecha-UTC>/character.tar.gz`, con su `verification.json`. Hay un [respaldo en el repositorio privado](#respaldo-en-el-repositorio-privado). Las copias nuevas siguen ignoradas por defecto. |
| Herramientas | [snapshot_pi.py](tools/snapshot_pi.py) para la copia de la Pi. [sync_sources.py](tools/sync_sources.py) para actualizar y comprobar el espejo. |

## Qué conserva cada respaldo

**«Completa» se refiere al personaje y a los recursos de voz.** Para conservar también Govee, palmadas y el enlace del robot hace falta [sacar de la Pi una copia de configuración](../docs/installation/recovery.md#guardar-un-corte-antes-de-una-migración). El [mapa de cobertura](../docs/installation/recovery.md#qué-necesita-cada-parte) distingue los dos respaldos del personaje, el resto de ajustes, el sistema y la Pico.

La copia actual de estado contiene ambas bases SQLite, el perfil, preferencias de conversación, clave de acceso, TOML, unidad de voz y código Python. El manifiesto de la versión identifica las fuentes Windows y la aplicación compilada. El código web de conversación está en el espejo versionado del PC. La copia completa añade instalaciones y modelos de voz, incluidos los recursos de reconocimiento, invocación y síntesis presentes en el respaldo. Para saber cuáles incluye una copia concreta, consulta su manifiesto. Las rutas son relativas al directorio personal de la Pi. La verificación comprueba la huella SHA-256, la presencia de ficheros obligatorios y cada base SQLite. El formato anterior continúa siendo verificable.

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

## Respaldo en el repositorio privado

El propietario autoriza que los pushes completos solicitados a `perikitodestino/lux-os`, su repositorio privado, incluyan el personaje, recuerdos, configuración y credenciales sin cifrado adicional. Los cinco respaldos del 20 de diciembre fueron el primer envío con esta política. Crear una copia local sigue siendo independiente de publicarla. Usa Git LFS para los archivos grandes.

Para recuperar el estado de ese día desde un clon, usa la copia completa `20261220T142452.394269Z` para los recursos de voz y la de estado `20261220T174821.776591Z` para las bases, el perfil y los ajustes posteriores al despliegue de `ba9a203`. Las cuatro copias de estado y todos los manifiestos están en Git ordinario. La completa requiere Git LFS. Desde la raíz del clon, con Git LFS instalado, ejecuta lo siguiente antes de restaurar.

~~~powershell
git lfs pull --include="character/private/snapshots/20261220T142452.394269Z/character.tar.gz"
python -B character/tools/snapshot_pi.py --verify character/private/snapshots/20261220T142452.394269Z/character.tar.gz
python -B character/tools/snapshot_pi.py --verify character/private/snapshots/20261220T174821.776591Z/character.tar.gz
~~~

## Recuperar el personaje

1. Identifica el corte con el historial deseado y la completa compatible. Ejecuta el [ensayo sin conexión](../docs/installation/recovery.md#ensayo-sin-conexión). En un clon sin copia independiente de configuración se puede verificar solo el personaje mediante `--character-only`.
2. Para una tarjeta de destino autorizada, sigue la [secuencia única de recuperación](../docs/installation/recovery.md#preparar-el-destino-nuevo). Prepara STT y TTS antes de validar la versión. Mantén detenidas las unidades hasta comprobar los datos y las preferencias.
3. Usa únicamente bases autocontenidas y el perfil del corte elegido. Si ya hay datos, detente, respáldalos y coteja antes de elegir una versión. Para copias antiguas consulta el manifiesto y [la migración](../archive/tools/pi5/migrate_legacy.py) como referencia del mapeo. Comprueba el perfil, la identidad y el modo antes de reactivar la voz según las preferencias del propietario.

## Mantener el código en las dos ubicaciones

Edita la fuente operativa donde corresponda en LuxOS, el despliegue o las pruebas. **En el mismo cambio** actualiza `character/source/` con la herramienta de espejo. La fuente del personaje conserva las rutas originales debajo de ese directorio. Si añades un componente web de conversación, incorpora su ruta relativa a `luxos/web` en `WEB_SOURCES` de [snapshot_pi.py](tools/snapshot_pi.py). Esa lista delimita el espejo del PC. La copia de la Pi incluye el manifiesto de código de la versión. Para una fuente fuera del panel usa `SCOPES` en [sync_sources.py](tools/sync_sources.py). El espejo conserva las piezas de voz. El marco común y la aplicación completa se reconstruyen desde [el panel de LuxOS](../luxos/web/README.md). Si retiras un fichero, revisa y retira también su copia antigua.

~~~powershell
python character/tools/sync_sources.py
python character/tools/sync_sources.py --check
~~~

Versiona juntas ambas copias. Para desplegar usa la [guía de servicios](../docs/installation/services.md). Tras un cambio desplegado de código, perfil o voz, toma otra copia para conservar exactamente lo que quedó funcionando en la Pi.

## Recuperación de voz desde el 19 de diciembre de 2026

Las copias nuevas registran presencia del perfil y huellas de los pesos. Para verificar una completa conserva los inventarios de la revisión correspondiente. Se comprueban también tablas de conversación y ficheros imprescindibles. La capacidad de restauración física se confirma aparte. Los respaldos anteriores carecen de parte de estos metadatos.

En el primer uso la base añade de forma compatible las tablas de entrega de respuestas y procedencia de recuerdos. Los turnos anteriores se conservan. La entrega fallida no se incluye como respuesta escuchada. Volver a una versión anterior no requiere eliminar tablas ni restaurar una base antigua. La recuperación de audio fallido vive solo en RAM, con caducidad de cinco minutos. No forma parte de las copias.

La copia completa incluye models/tts-v1 y runtime/tts-v1 cuando están instalados. Para migrar de soporte conservar esa copia además del estado del personaje. Los motores de comparación podrán retirarse tras la elección del usuario. No borrar el perfil ni el historial al limpiar modelos.

## Rotación en Windows

Conservar las tres copias de estado verificadas más recientes y una copia completa verificada. La copia de estado protege el perfil, las conversaciones y la configuración. La completa conserva además los motores necesarios para reconstruir el entorno. Reemplazar la completa después de cambios en modelos o dependencias cuando la nueva supere la verificación. Antes de retirar una copia, comprobar SHA-256 e integridad SQLite de las que quedan y conservar aparte los respaldos singulares de migración. Aplicar esta revisión de forma manual, sin purga automática de datos del personaje.
