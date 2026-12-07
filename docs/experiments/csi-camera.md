# Cámara CSI

**Alcance.** Vista de cámara CSI en la Pi 5 con directo MJPEG y captura de fotos.

**Estado.** Captura integrada. Pendientes las pruebas de montaje pan/tilt y seguimiento.

## Registro

Se comprobó una captura en la Pi y más tarde el usuario recibió y vio una foto tomada desde el panel. El resultado se integró en la [vista de cámara](../../modules/web/README.md), con directo MJPEG y captura a demanda. Pendientes las pruebas con montaje pan/tilt y seguimiento.

El 7 de diciembre, con el cable CSI quitado, `rpicam-hello --list-cameras` seguía enumerando el OV5647, pero el directo devolvía 503. Se cambió la detección para compartir la captura del directo, esperar un fotograma y deshabilitar la tarjeta si falta la señal. Se verificó el estado **Sin señal** en la portada de la Pi. Las pruebas con comandos simulados distinguieron sensor sin enumerar, sensor enumerado sin fotogramas y cámara que entrega una imagen.
