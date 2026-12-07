# Encoder HW-040 como mando de audio

**Alcance.** Probar un mando físico de volumen y silencio para la salida USB de Lux.

**Estado.** Validado por el usuario desde el panel y cerrado a petición suya. La Pico ejecuta de nuevo su programa habitual.

| HW-040 | Pico WH |
| --- | --- |
| CLK | GP10 |
| DT | GP11 |
| SW | GP12 |
| + | 3V3 OUT |
| GND | GND |

El [lector temporal](../../experiments/encoder/read_encoder.py) procesa los cambios de CLK y DT en cuadratura. La traza de dos clics a la derecha dio `11 → 01 → 00` y `00 → 10 → 11`, con sendas pausas en `00` y `11`. Se ajustó el lector a dos transiciones y un nivel de reposo por clic. El pulsador aplica 35 ms de antirrebote. El [lector de la Pi](../../experiments/encoder/run_on_pi.py) envía incrementos de cinco puntos o una orden de alternar silencio a la API de Audio. El panel consulta la salida cada 800 ms mientras está visible y respeta el ajuste que se está editando en pantalla.

Con el ajuste final, un clic a la derecha subió de 80 % a 85 % y uno a la izquierda volvió al 80 %. Dos pulsaciones del eje comprobaron los dos estados de silencio. En el navegador se comprobó la actualización del volumen y del botón con respuestas simuladas de la API. Se comprobó también que detener la unidad recupera los mensajes del programa habitual por USB y restaura el servicio de voz a la preferencia que estaba activa. El ensayo se reactivó para la prueba del usuario.

El usuario validó el mando mientras Lux le contaba una historia. Tras su confirmación se detuvo la unidad, se comprobó que desapareció el ajuste temporal de systemd y se leyeron los mensajes habituales de la Pico por USB. La voz quedó activa en modo clásico y Audio marcó 60 % con el sonido activo, tal como había quedado al terminar.

## Repetir y cerrar

Desde la instalación de LuxOS en la Pi, arranca la unidad temporal indicando el enlace USB de la Pico:

```sh
systemd-run --user --collect --unit=lux-encoder \
  "$PWD/voice-env/bin/python" -u "$PWD/experiments/encoder/run_on_pi.py" \
  /dev/serial/by-id/<enlace-de-la-pico>
```

Consulta la salida con `journalctl _SYSTEMD_USER_UNIT=lux-encoder.service`. El argumento `--trace` muestra los niveles de CLK y DT con el volumen intacto. Para cerrar usa `systemctl --user stop lux-encoder`. El ensayo ejecuta el lector del encoder en RAM, cede el USB temporalmente y conserva las preferencias de voz. Al salir reinicia el programa habitual de la Pico y devuelve el USB.
