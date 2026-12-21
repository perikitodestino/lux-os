# Servicios y verificación de la Pi

**Alcance.** Systemd de usuario, diagnóstico sin sonido, movimiento ni llamadas a la API de conversación.
**Estado.** Unidades dependientes de la versión elegida por [despliegue](deployment.md).

| Unidad | Responsabilidad |
| --- | --- |
| lux-os | Coordina módulos Python salvo conversación. Actualmente mantiene los sensores. |
| lux-web | Aplicación Astro compilada, puerto 4321. |
| lux-voice | Conversación condicionada por la preferencia del usuario. |
| lux-drive | Lector Pico 2 W por USB emparejado o Wi-Fi. Sin placa puede estar activo y mostrar enlace desconectado. |

Desde la Pi usa el gestor del usuario de Lux, sin sudo.

```sh
readlink ~/Lux/luxos/current
systemctl --user show lux-{os,voice,web,drive} -p ActiveState -p UnitFileState -p Result -p NRestarts
cd ~/Lux/tools/maintenance
python3 -B audit.py
python3 -B verify.py
python3 -B backup.py report
```

Contrasta los servicios activos con los esperados antes del cambio. La verificación consulta por HTTP las rutas de páginas Astro registradas en el manifiesto. Una comprobación independiente desconoce qué estaba encendido anteriormente. La activación automatizada sí compara el estado anterior y posterior. Para diagnosticar un servicio usa el journal del usuario sin compartir texto personal. Las consultas de control no activan el micrófono, cámara, motores ni altavoces. No se prueba una conversación facturable.

## Respaldos y comprobación exterior

En `~/Lux/tools/maintenance`, `python3 -B backup.py character` protege las bases y el perfil en la Pi. `python3 -B backup.py config` guarda el árbol de ajustes con un inventario SHA-256 e imprime el identificador de su directorio. Ambos siguen en la misma tarjeta. El informe de cuotas propone candidatos sin retirarlos.

Para recuperar el conjunto hacen falta la [copia completa y la de estado del personaje](../../character/README.md#actualizar-la-copia-privada) y [una copia externa de configuración](recovery.md#guardar-un-corte-antes-de-una-migración). El emparejamiento, Govee y el umbral de palmadas viajan en esta última. Ejecutar el [ensayo sin conexión](recovery.md#ensayo-sin-conexión) antes de migrar. Para fallos concretos consultar [diagnóstico](../development/troubleshooting.md).
