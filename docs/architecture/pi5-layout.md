# Distribución de la Raspberry Pi 5

**Alcance.** Raíz de instalación, límites entre componentes, servicios, herramientas y experimentos.
**Estado.** Diseño aprobado el 18 de diciembre de 2026. La [política](../../deploy/pi5/layout.toml) delimita los destinos.

El PC conserva las fuentes y el historial. En la Pi, `~/Lux` pertenece al usuario de los servicios. Las rutas se calculan desde esa raíz. Cada directorio tiene un propietario lógico.

| Ruta | Responsabilidad |
| --- | --- |
| `luxos/releases/<id>/` | Python en pi5, web compilada con dependencias de ejecución, unidades systemd, herramientas y manifiesto de integridad. Versiones cerradas tras la preparación. |
| `luxos/current` | Único enlace de activación. Los enlaces estables de herramientas y unidades siguen esta referencia. |
| `character/{memory,profile}` | Estado irremplazable del personaje, independiente de las versiones. |
| `config/` | [Ajustes](configuration.md) y secretos privados. |
| `runtime/` | Entornos Python, Whisper y bibliotecas. Los cambios de entorno se preparan aparte de las actualizaciones ordinarias. |
| `models/`, `assets/` | El directorio models/wake-v1 contiene Vosk ARM64, español y Silero, instalados con python deploy/pi5/send.py wake-assets antes de desplegar. Pesos de voz y visión, pista de prueba y otros recursos identificados por huella. |
| `tools/` | Accesos estables a herramientas de mantenimiento, audio y comunicación con la WH. |
| `data/`, `backups/`, `cache/`, `tmp/` | [Política de almacenamiento](storage-policy.md). |
| `experiments/<plataforma>/<tema>/` | Sesiones aisladas con fuente en el PC. Nunca importarlas desde la aplicación ni ejecutar pruebas sobre su directorio. |

El [README de la raíz](../../deploy/pi5/README.md) apunta a la guía de la versión activa. Los cambios en el mapa de ubicaciones requieren modificar esta documentación en el mismo commit. La auditoría comprueba esa condición y la integridad del árbol desplegado.

Las unidades de usuario van enlazadas desde `~/.config/systemd/user`. Se permiten accesos de compatibilidad a comandos en `~/.local/bin`, sockets y estado efímero en XDG_RUNTIME_DIR, el journal y las instalaciones compartidas del sistema, Node y pnpm. La selección de un puerto de hardware se guarda en configuración. Las herramientas de despliegue no son una barrera de permisos frente a un usuario con acceso de escritura por SSH.

Para añadir un destino, justifica su propietario y ciclo de vida, actualiza el mapa y las pruebas de rechazo, revisa restauración y documentación. [Procedimiento](../installation/deployment.md).
