# Sensores de la Pi

**Alcance.** Doble palmada para controlar una Govee H6008 desde el HW-484.
**Estado.** Integrado el 12 de diciembre de 2026 como módulo de LuxOS en la Pi 5.

## Preparación

1. Activa `enabled = true` en la sección `[modules.sensors]` del [ejemplo](../../config.example.toml) que se copie a `~/Lux/config/config.toml`. El servicio de usuario `lux-os` arranca el módulo con el lanzador habitual.
2. Guarda en la Pi `~/Lux/config/secrets/govee.json` con permisos 0600. El objeto JSON contiene `key` y `device`. Obtén el identificador de la H6008 de la [lista de dispositivos](https://developer.govee.com/reference/get-you-devices) y comprueba que ofrece `powerSwitch`. Conserva este archivo privado al reinstalar.
3. Tras instalar el módulo y preparar la configuración, inicia o reinicia `lux-os`. Sigue la [ficha del banco](../../../../docs/experiments/sound-sensor.md) para arrancar el lector de la Pico 2 W. El panel abre en `/sound/`.

## Uso y datos

El [servicio](service.py) lee el último bloque publicado en `$XDG_RUNTIME_DIR/lux-sound/sound.json`. Descarta repeticiones e interrumpe el gesto si se pierde la señal. El [detector](claps.py) reconoce pares de golpes breves. En modo de prueba solo cuenta. El modo activo envía una orden por pareja con tres segundos de bloqueo desde su detección y espera la confirmación antes de aceptar otra. El [cliente](govee.py) consulta [estado](https://developer.govee.com/reference/get-devices-status), comprueba que la luz está en línea, pide el [estado opuesto](https://developer.govee.com/reference/control-you-devices) y vuelve a consultar. Ante una confirmación lenta repite la lectura.

El panel usa `$XDG_RUNTIME_DIR/lux-claps.sock` para leer el estado y actualizar umbral, interruptor y contadores. El archivo `~/Lux/config/sensors/claps.json` conserva la preferencia y el umbral. El primer arranque comienza en prueba. Los contadores son de sesión. El lector temporal de la Pico se pierde al desconectar el USB. El módulo espera nuevas muestras mientras el lector está inactivo.
