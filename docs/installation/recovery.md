# Recuperar Lux en otra microSD

**Alcance.** Recuperar en la Pi 5 las fuentes, configuración, memoria, perfil y voces de Lux. Incluye una comprobación sin conexión desde el PC.
**Estado.** Copias del 20/12/2026 ensayadas en Windows. El 21/12 se probó también el paso de restauración en Linux con datos ficticios. El arranque físico en tarjeta nueva queda pendiente de que José Antonio la compre y decida probarlo. Conservar intacta la tarjeta actual.

## Elegir la operación

- Para saber si las copias encajan, llegar solo hasta [ensayo sin conexión](#ensayo-sin-conexión). La Pi puede estar apagada.
- Para cambiar de versión de software, seguir [despliegue y retorno](deployment.md). Una reversión del programa conserva memoria y ajustes.
- Para recuperar en otra tarjeta, confirmar el destino con el propietario y seguir en orden los apartados siguientes. Si faltan copias o hay datos en el destino, parar antes de escribir. Una prueba de migración se hace con la tarjeta original fuera de la Pi.

## Qué necesita cada parte

| Fuente | Aporta | Qué se comprueba aparte |
| --- | --- | --- |
| Clon de Git con LFS | Fuentes, historial, procedimientos, inventarios y las [copias que se hayan publicado](../../character/README.md#respaldo-en-el-repositorio-privado). | Versión efectivamente instalada, fecha del último turno guardado y archivos privados que solo existan en Windows. |
| Personaje, `scope=state` | Bases `dialogo*.sqlite3` autocontenidas, perfil si existía, TOML, preferencias de conversación, clave de voz si estaba presente y fuentes de voz desplegadas. | `snapshot.json` indica ausencias. Usar el corte elegido para datos, aunque la copia completa sea anterior. |
| Personaje, `scope=full` | Incluye también modelos y entornos de voz. De aquí salen los pesos de STT adicional, los pesos de TTS y sus bibliotecas ARM64. | Compatibilidad con los inventarios del código elegido. Reconstruir los entornos base. Visión y pista de audio se obtienen en `bootstrap`. |
| `backup.py config` en la Pi, **copiado a otro soporte** | Árbol `config/` y `backup.json` con huellas. Incluye emparejamiento de la Pico, Govee y palmadas, además de los ajustes comunes con la copia del personaje. | Coincidencia de los ajustes comunes antes de elegir una fuente. `control.lock` es efímero. Ni la copia guardada en la misma microSD ni el archivo de migración del 18 sustituyen esta copia externa. |
| Otros datos, sistema y placas | Conservar aparte `data/` si contiene material, `runtime/system-packages.tsv`, inventario de unidades habilitadas y activas, ajustes del sistema, acceso SSH y red. | El firmware, `wifi_config.py` y `.transfer-key` pertenecen a la [Pico](pico.md). Recuperar la Pi no requiere reescribir la Pico. |

## Guardar un corte antes de una migración

Si la Pi original funciona, acordar un intervalo sin turnos, cambios de preferencias ni despliegues. Registrar `readlink ~/Lux/luxos/current` y las [unidades](services.md). Desde Windows crear la [copia completa y la de estado](../../character/README.md#actualizar-la-copia-privada). Hacer la de estado al final. No usar fechas de ejemplo como selección automática. Si la tarjeta falló, partir de las últimas copias verificadas disponibles e indicar su antigüedad.

Para sacar la configuración de una instalación operativa, ejecutar en la Pi `python3 -B ~/Lux/tools/maintenance/backup.py config`. El identificador devuelto corresponde a una copia que el programa ya cotejó con el origen. En PowerShell desde la raíz de Lux, sustituir el identificador, comprobar el equipo y copiar a un destino nuevo.

```powershell
$id = 'ID_DEVUELTO'
if ($id -notmatch '^\d{8}T\d{6}\.\d{6}Z$') { throw 'Revisa el identificador' }
$key = "$HOME/.ssh/pi5_ed25519"
$cfg = "backups/pi5/$id-config"
if (Test-Path -LiteralPath $cfg) { throw 'Ya existe esa copia' }
New-Item -ItemType Directory -Force -Path backups/pi5 | Out-Null
scp -r -o BatchMode=yes -i $key "destino@lux.local:Lux/backups/config/$id" $cfg
if ($LASTEXITCODE) { throw 'Copia incompleta' }
```

Conservar ese directorio con su `backup.json` en otro soporte privado que sobreviva a un fallo del disco de Windows. Si se pierde la tarjeta y se dispone únicamente del clon, se podrá recuperar el personaje publicado. Para el resto habrá que localizar la copia independiente o volver a emparejar y configurar los módulos. La copia de configuración de Windows está excluida del seguimiento automático. La publicación del personaje en el repositorio privado tiene [su propia política](../../character/README.md#respaldo-en-el-repositorio-privado).

## Ensayo sin conexión

Desde la raíz del proyecto con Python 3.11 o posterior. En un clon, recuperar antes el [objeto Git LFS](../../character/README.md#respaldo-en-el-repositorio-privado). Ejemplo concreto del lote del 20/12. Sustituir las tres rutas por las del corte elegido.

```powershell
$full = 'character/private/snapshots/20261220T142452.394269Z'
$state = 'character/private/snapshots/20261220T174821.776591Z'
$cfg = 'backups/pi5/20261220T174652.576609Z-config'
python -B tools/check_recovery.py --full $full --state $state --config $cfg
if ($LASTEXITCODE) { throw 'Resolver el fallo antes de continuar' }
```

Si solo se dispone de las copias publicadas, sustituir `--config $cfg` por `--character-only` para comprobar al personaje. Queda por recuperar la configuración de los otros módulos. Para una recuperación integral son necesarias ambas partes. Una discrepancia entre cortes exige cotejar fechas y preferencias con el propietario. No combinar automáticamente los valores.

[El comprobador](../../tools/check_recovery.py) trabaja en temporales privados del PC. Valida tamaño, huellas, perfil, esquema e integridad SQLite de ambas copias, pesos, inventario de la configuración y preferencias comunes. Reconstruye el catálogo con el instalador real y solo los metadatos de los paquetes TTS. Lee las preferencias con el verificador de la Pi en un directorio personal desechable. Con el lote del 20/12 se comprobaron dos bases por copia, 65 recursos de modelo en total, seis archivos STT adicionales, 68 distribuciones TTS y 13 entradas de configuración. Se prepararon las dos bases de estado, el perfil y 12 ajustes. Se excluyó el bloqueo efímero. Se recuperó la selección HiTZ Q8 y Pocket Lola del corte de estado. Falta ejecutar las bibliotecas ARM64, la instalación de dependencias y los servicios en la tarjeta de destino.

Como contraste se ejecutaron los tres comandos de extracción de esta guía en otro árbol temporal de Windows. Coincidieron 6/6 huellas STT y 35/35 TTS. El instalador TTS reconstruyó el catálogo con los árboles completos `libs` y `extra`. Se abrieron las dos SQLite con acceso de lectura y se cotejaron los ajustes restaurados sin el bloqueo efímero. El ensayo se retiró al terminar.

## Preparar el destino nuevo

1. Revisar la [distribución](../architecture/pi5-layout.md), las [condiciones de despliegue](deployment.md) y el espacio disponible. Preparar [Pi OS de 64 bits, Debian 13, Python 3.13, SSH y permisos](pi5.md). `send.py` usa `destino@lux.local`. Con dos equipos en la LAN comprobar la identidad del destino y que solo el nuevo responde por ese nombre antes de enviar nada. Comprobar la huella SSH en la consola del destino.
2. En la Pi nueva, comprobar que no haya instalación anterior, enlaces de Lux ni unidades de usuario preexistentes. Crear el área privada con `umask 077` e `install -d -m 700 ~/Lux ~/Lux/tmp ~/Lux/tmp/deployment`. Instalar y verificar [Node y pnpm](web-environment.md).
3. En Windows, con la revisión elegida limpia para despliegue, ejecutar `python -B deploy/pi5/send.py bootstrap`. [El instalador](../../deploy/pi5/install-dependencies.sh) prepara Python, Whisper Base, Piper, visión, pista de prueba y Vosk/Silero. Coteja [huellas comunes](../../deploy/pi5/model-hashes.txt). Si falla, identificar la parte incompleta antes de reintentar. No aplicar `--from-legacy`.
4. Mantener las cuatro unidades detenidas. Preparar una única transferencia a un directorio vacío y privado. Los comandos siguientes presuponen que se ha comprobado el equipo, que `$full`, `$state` y `$cfg` son los mismos del ensayo superado y que se trabaja desde la raíz de Windows. Se cotejan todos los archivos enviados antes de usar la herramienta y los modelos.

```powershell
$key = "$HOME/.ssh/pi5_ed25519"
$pi = 'destino@lux.local'
$work = 'Lux/tmp/deployment/restore'
ssh -T -o BatchMode=yes -i $key $pi "mkdir -m 700 $work"
if ($LASTEXITCODE) { throw 'El destino debe ser nuevo y privado' }
$transfer = [ordered]@{
    'full.tar.gz' = "$full/character.tar.gz"
    'state.tar.gz' = "$state/character.tar.gz"
    'state.json' = "$state/verification.json"
    'stage_recovery.py' = 'tools/stage_recovery.py'
    'config' = $cfg
}
foreach ($name in $transfer.Keys) {
    $source = $transfer[$name]
    scp -r -o BatchMode=yes -i $key $source "${pi}:$work/$name"
    if ($LASTEXITCODE) { throw "Copia incompleta de $name" }
    $item = $name
    if ($name -eq 'config') {
        $item = 'config/backup.json'
        $source = "$cfg/backup.json"
    }
    $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $source -ErrorAction Stop).Hash
    $remote = ssh -T -o BatchMode=yes -i $key $pi "sha256sum $work/$item"
    if ($LASTEXITCODE -or ($remote -split ' ')[0] -ne $hash) { throw "Diferencia en $item" }
}
```

El manifiesto de configuración permite verificar cada ajuste en el paso de datos. El comando de transferencia coteja las huellas de los dos paquetes, el manifiesto del estado, el asistente de recuperación y `config/backup.json`. No volver a usar un destino parcialmente copiado.

## Importar voz antes de preparar la versión

La construcción valida los seis pesos STT aunque la selección activa sea Base. El primer registro necesita el catálogo que resuelve Pocket Lola y los avisos elegidos. El orden es `bootstrap → stt-assets → tts-assets → restaurar datos → prepare → first`.

Con el destino nuevo ya verificado, ejecutar en Bash de la Pi. Las carpetas de importación deben estar ausentes. Se extraen solo los subárboles indicados de la copia completa verificada.

```sh
set -eu
umask 077
cd "$HOME/Lux/tmp/deployment"
test ! -e "$HOME/Lux/luxos/current" && test ! -L "$HOME/Lux/luxos/current" || exit 1
mkdir stt-import tts-v1
mkdir stt-import/models tts-v1/weights
tar -xzf restore/full.tar.gz -C stt-import/models --strip-components=4 Lux/models/whisper/stt-v1
tar -xzf restore/full.tar.gz -C tts-v1/weights --strip-components=3 Lux/models/tts-v1
tar -xzf restore/full.tar.gz -C tts-v1 --strip-components=3 Lux/runtime/tts-v1/libs Lux/runtime/tts-v1/extra
```

Desde Windows volver a la raíz del proyecto. Ejecutar por orden y detenerse ante cualquier error.

```powershell
python -B deploy/pi5/send.py stt-assets
if ($LASTEXITCODE) { throw 'Revisar STT y sus seis huellas' }
python -B deploy/pi5/send.py tts-assets
if ($LASTEXITCODE) { throw 'Revisar TTS, paquetes y catálogo' }
```

- [STT](../../deploy/pi5/stt_assets.py) lee `stt-import/models/{q8,hitz8,fast}` y [stt.sha256](../../deploy/pi5/stt.sha256). HiTZ Q8 es una conversión propia. Conservar su binario exacto. Reconstruye dependencias desde [stt.lock](../../deploy/pi5/stt.lock) y comprueba la importación de faster-whisper.
- [TTS](../../deploy/pi5/tts_assets.py) espera `tts-v1/{libs,extra,weights}` directamente bajo `tmp/deployment`. Comprueba [tts.lock](../../deploy/pi5/tts.lock) y [tts.sha256](../../deploy/pi5/tts.sha256), genera `models/tts-v1/catalog.json` y promueve las bibliotecas a `runtime/tts-v1`. No copiar los entornos virtuales antiguos encima de los nuevos.

## Restaurar datos y activar

La herramienta [stage_recovery.py](../../tools/stage_recovery.py) solo prepara y coteja datos. Exige estar dentro del espacio de restauración de una instalación sin activar. Verifica la huella de `state.tar.gz`, el inventario completo de `config` y la igualdad de los ajustes comunes. Solo admite las bases declaradas, el perfil cuando existe y los ajustes verificados. Excluye `backup.json` y `conversation/control.lock`. Una base inesperada, un WAL, un enlace o un dato previo en los destinos obliga a parar.

**En la Pi nueva, después de importar ambos paquetes de voz**, ejecutar el bloque completo en Bash. La primera llamada crea `ready` en el temporal. Solo `cp` copia archivos al árbol de la Pi, con preservación de permisos y sin reemplazar archivos. La segunda llamada reconstruye otra vez desde las copias para comparar los archivos instalados. Comprueba SHA-256, ausencia de extras, permisos e integridad SQLite. No iniciar servicios si falla alguna comprobación.

```sh
(
  set -eu
  umask 077
  cd "$HOME/Lux/tmp/deployment/restore"
  python3 -IB stage_recovery.py prepare
  cp -an ready/character ready/config "$HOME/Lux/"
  python3 -IB stage_recovery.py compare
)
```

El 21/12/2026 se ejecutó esa secuencia en la Pi con un directorio personal desechable y datos inventados. Las diez pruebas de preparación y comparación pasaron. Se comprobó que la versión activa y los procesos de Lux se mantuvieron y que el temporal se eliminó. No se usó la memoria activa del personaje.

### Primera activación

1. Revisar [ajustes](../architecture/configuration.md), claves necesarias y preferencias restauradas. Desde Windows ejecutar `python -B deploy/pi5/send.py prepare`. Anotar el ID exacto impreso en `Prepared:`. En la Pi ejecutar `python3 -B ~/Lux/luxos/releases/ID/tools/maintenance/deploy.py first ID` sustituyendo ambos ID. [first](../../deploy/pi5/deploy.py) comprueba la instalación, configura enlaces y deja las unidades sin activar.
2. Antes de habilitar nada, contrastar las preferencias con el corte restaurado. Las unidades se habilitan individualmente mediante `systemctl --user enable --now NOMBRE.service` según la selección previa. El núcleo requiere un módulo habilitado. Activar la voz solo si corresponde y con aviso previo. [Identificar la Pico 2 W](pico.md) antes de habilitar el lector o abrir el puerto. Coordinar con el propietario cualquier prueba física.
3. Seguir [servicios y verificación](services.md). Comparar versión, unidades, API de voz, catálogo, perfil y bases con el corte. Verificar que la lectura del personaje conserva los recuerdos sin lanzar una conversación de pago. Tras comprobar el resultado, retirar solo el material propio de `restore`, `stt-import` y `tts-v1` dentro de `tmp/deployment`. Conservar los respaldos externos y la tarjeta original.

Si la instalación nueva falla, registrar el paso y su error sin secretos. Conservar cualquier dato nuevo antes de volver atrás. Apagar la Pi de forma ordenada antes de volver a montar la tarjeta original. No sobrescribir una base más reciente para recuperar el software.

Para una Pi totalmente nueva sin personaje previo, partir del [TOML de ejemplo](../../luxos/pi5/config.example.toml) y mantener voz y tracción deshabilitadas hasta configurar cada módulo. Los inventarios STT siguen siendo obligatorios para esta versión. Los paquetes del sistema y las descargas externas pueden cambiar con el tiempo.
