# Conservación en la Raspberry Pi

**Alcance.** Datos personales, copias, cuotas y limpieza.
**Estado.** Política inicial del 18 de diciembre de 2026. Valores en [layout.toml](../../deploy/pi5/layout.toml).

El límite de cantidad, días o bytes que se alcance primero determina candidatos de retirada, del más antiguo al más reciente. Calcula sobre copias completas verificadas. Protege la versión activa, la última alternativa recuperable y la última copia de cada grupo. Si exceden la cuota, avisa. Una carpeta desconocida nunca se poda. Revisa el informe antes de retirar una copia. Las migraciones históricas quedan fuera de la rotación ordinaria.

| Grupo | Referencia inicial |
| --- | --- |
| Software | Activa y dos anteriores, 30 días y 2 GB. Las versiones son su propia copia de retorno. |
| Configuración | Cinco, 30 días, 100 MB. Privadas. |
| Firmware | Tres por placa, 90 días, 50 MB. |
| Personaje | Siete locales como referencia, sin purga automática. Copias privadas independientes en Windows. |

Nunca se purgan automáticamente conversaciones, perfil, fotografías guardadas por el usuario ni archivos privados externos. Las copias SQLite usan la API de respaldo, comprobación de integridad y verificación en el destino. Un cambio de esquema exige procedimiento y recuperación propios.

El reproductor usa `tmp/player` durante la sesión. Al terminar, detener, abandonar o vencer la sesión se libera su archivo. El audio transitorio usa `tmp/speech`. Cada despliegue limpia su propio espacio de preparación en `tmp/deployment`. Los ajustes se escriben mediante archivo temporal y renombrado en su directorio. Caché regenerable en `cache`. Evita guardar audio o imágenes en registros.

Las capturas automáticas y la telemetría histórica futuras tendrán políticas independientes en `data`, con cuotas de edad y tamaño y, para telemetría, agregación. Definirlas antes de activar la recogida. No se presupone permiso para borrar datos existentes.
