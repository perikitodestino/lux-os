# Diagnóstico por síntoma

**Alcance.** Incidencias conocidas del panel, USB, cámara y voz.
**Estado.** Resultados previos. Comprobar la instalación concreta antes de aplicar cambios.

| Síntoma | Evidencia y comprobación |
| --- | --- |
| lux-os.service inactivo | Con Result=success y sin otros módulos activos el supervisor sale. Consultar por separado lux-voice, lux-drive y lux-web. |
| Lux no oye o no habla | Comprobar preferencia, modo, estado idle, `arecord -l`, `wpctl status` y `/api/status`. Un jack desconocido significa que no hay información del conector. En la Unitek se distingue enumeración y disponibilidad de la salida. |
| Clásico falla después del modelo | En 9297be9 se filtró live_volume antes de Piper. El diagnóstico confirmó Whisper, generación y fallo de argumentos. Se verificó el arreglo con audio sintético y respuesta fija. |
| Relato truncado y reanudado horas después | [Incidencia abierta](../project/backlog.md#incidencia-de-historia-interrumpida-y-retomada). No culpar a Piper sin aislar texto, historial, síntesis y reproducción. |
| El deslizador deja de responder | En 426c1bb se reprodujo el bloqueo del PATCH diferido 250 ms. Mantener el último valor local, esperar al fin del arrastre y probar respuestas tardías, teclado y silencio. Se validó en navegador con respuestas simuladas. |
| Cámara enumerada pero sin vídeo | El OV5647 siguió enumerado con 503. En 68c9223 se exigió un JPEG compartido, con caché de 15 s en reposo. [Prueba CSI](../experiments/csi-camera.md). |
| Hay Pico pero el panel no recibe movimiento | La portada solo observa USB. Cotejar by-id y firmware, propietario lux-drive, timestamp y [caducidad de la API](../luxos/protocols/drive.md). No abrir otro lector para «ver qué pasa». |
| El mando vuelve y no acelera | Comprobar `await-neutral`. El bloqueo es deliberado. [Prueba GameSir](../experiments/gamesir-ble-input.md). |

Para registros usa `journalctl --user -u NOMBRE -n 40 --no-pager` y filtra datos privados antes de documentar. Para simular comportamiento del panel separa API simulada, API desplegada y hardware real.
