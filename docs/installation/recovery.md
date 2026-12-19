# Recuperar Lux tras un formateo

**Alcance.** Instalación de la Pi 5, datos externos a Git y recuperación del personaje.
**Estado.** La reinstalación desde una tarjeta en blanco aún requiere un ensayo completo.

## Antes de formatear

Crea en Windows una [copia completa verificada del personaje](../../character/README.md) y comprueba su fecha y huella. Mantén otra copia independiente de configuración, secretos, ajustes, datos guardados, inventario de paquetes del sistema y recursos privados. Las copias locales en la microSD no bastan. Git recupera fuentes y documentación. La flash de la Pico es independiente.

## Raspberry Pi OS de 64 bits

1. Prepara el [sistema base](pi5.md), la identidad SSH y [Node y pnpm](web-environment.md). El destino actual es `destino@lux.local`. Comprueba host, claves y rutas antes de usar otro equipo.
2. Desde el PC, con las fuentes revisadas, usa `python deploy/pi5/send.py bootstrap`. Solo para una raíz sin versión activa ni recursos previos. Instala las [dependencias fijadas](../../deploy/pi5/install-dependencies.sh), modelos y pista de prueba. Verifica huellas. Un fallo de instalación parcial exige revisar el entorno incompleto antes de reintentar.
3. Con las unidades detenidas restaura desde copias privadas verificadas las carpetas `config` y `character` de la [distribución](../architecture/pi5-layout.md). Protege la raíz con modo 700 y los secretos con 600. En una instalación sin estado anterior, parte de [config.example.toml](../../luxos/pi5/config.example.toml) en `~/Lux/config/config.toml`, deja voz y tracción deshabilitadas y configura solo módulos presentes.
4. Usa `python deploy/pi5/send.py prepare` en Windows. En la Pi, para el primer registro de enlaces, ejecuta `python3 -B ~/Lux/luxos/releases/ID/tools/maintenance/deploy.py first ID`. Sustituye ambas apariciones de ID por el nombre preparado. Ante archivos o unidades anteriores, detente y revisa el destino.
5. Con las preferencias del usuario verificadas, habilita solo los servicios seleccionados mediante `systemctl --user enable --now` y sus nombres. El núcleo necesita algún módulo configurado. Registra la Pico 2 W únicamente cuando esté [identificada](pico.md), emparejada y con su puerto verificado. El servicio de conversación respeta la selección persistente.
6. Ejecuta [verificación](services.md), revisa la [configuración](../architecture/configuration.md) y contrasta el estado con el respaldo. Las pruebas físicas y de conversación requieren coordinación. Las futuras entregas siguen [despliegue](deployment.md).

## Recursos

Whisper.cpp 1.9.6 se compila desde [la revisión fijada](https://github.com/ggml-org/whisper.cpp/tree/96ec4d9823e9d0211944172da35f9f29134af990). Conserva ggml-base multilingüe. [Piper](https://pypi.org/project/piper-tts/1.9.0/) mantiene las voces previas. Los modelos de visión, voces y [pista de prueba](../../luxos/web/README.md#speaker-test) se verifican con [SHA-256](../../deploy/pi5/model-hashes.txt). Los requisitos Python con hashes corresponden a Linux ARM64 y Python 3.13. La disponibilidad futura de paquetes del sistema y descargas externas no está garantizada.

## Reconocimiento clásico · 19 de diciembre de 2026

El respaldo completo del personaje incluye los pesos en `models/whisper/stt-v1` y las bibliotecas ARM64 en `runtime/whisper/stt-v1`. Conservar la copia externa. Para reinstalar en Pi OS Python 3.13, extraer solo el contenido de esos pesos en `tmp/deployment/stt-import/models/` (subdirectorios q8, hitz8, fast y surus) y ejecutar `python deploy/pi5/send.py stt-assets` desde Windows antes del despliegue. El instalador verifica los diez archivos según stt.sha256 y construye las bibliotecas según stt.lock si faltan. Retirar la importación tras verificar. El paquete HiTZ Q8 es una conversión propia. Conservar su binario exacto. El modelo original sigue en ggml-base.bin.
