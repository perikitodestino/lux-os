# Documentación de Lux

**Alcance.** Índice por necesidad, con rutas relativas al directorio docs.
**Estado.** Entrada selectiva. Elige un tema y descarta el resto.

Para el relevo entre agentes, el [mapa completo del repositorio](../llms.txt) describe cada documento y los puntos de entrada del software.

| Pregunta | Destino |
| --- | --- |
| ¿Qué es Lux y hacia dónde va? | [Visión](project/vision.md) · [Etapas](project/roadmap.md) |
| ¿Cómo quedó y qué falta? | [Estado comprobado](project/current-state.md) · [Pendientes](project/backlog.md) · [Decisiones](project/decisions/README.md) |
| ¿Qué se revisó en la documentación? | [Auditoría documental · 20 dic 2026](project/documentation-audit-2026-12-20.md) |
| ¿Qué decisiones y lecciones conviene conservar entre sesiones? | [Memoria técnica para el relevo](project/operational-memory.md) · [Actualizar por fecha](project/operational-memory.md#actualizar-la-memoria-por-fecha) |
| ¿Qué se corrigió en la memoria de Lux? | [Auditoría de memoria técnica](project/memory-audit-2026-12-20.md) |
| ¿Dónde se instala en la Pi? | [Distribución](architecture/pi5-layout.md) · [Ajustes](architecture/configuration.md) · [Conservación](architecture/storage-policy.md) · [Despliegue](installation/deployment.md) |
| ¿Dónde corre cada función? | [Arquitectura](luxos/architecture.md) · [Panel](../luxos/web/README.md) · [Telemetría](luxos/protocols/drive.md) |
| ¿Cómo diseñar o ampliar el panel? | [Guía de diseño](design/README.md) · [Rutas](design/information-architecture.md) · [Sistema visual](design/design-system.md) · [Impeccable](design/impeccable.md) · [Interacción](design/interaction.md) · [Revisión](design/quality-checklist.md) |
| ¿Cómo habla, recuerda y se comporta? | [Carpeta del personaje y copias privadas](../character/README.md) · [Uso de voz](luxos/conversation-usage.md) · [Auditoría de conversación · 19 dic 2026](luxos/conversation-audit-2026-12-19.md) · [Activación por voz](luxos/voice-activation.md) · [Plan de latencia](luxos/conversation-latency.md) · [Identidad y lore](personality/identity.md) · [Notas de voz desde Windows](../tools/voice-messenger/README.md) |
| ¿Qué material tenemos o se ha pedido? | [Inventario](hardware/inventory.md) · [Compras](hardware/purchases.md) |
| ¿Cómo se monta? | [GPIO](hardware/gpio.md) · [Chasis](hardware/chassis.md) · [Recursos](../hardware/README.md) |
| ¿Qué ideas hay para la alimentación y el control térmico a largo plazo? | [Baterías, UPS y recarga](hardware/power.md) · [Sondas y diagnóstico térmico](hardware/thermal-monitoring.md) |
| ¿Cómo se conduce y qué falta medir? | [Tracción actual y registro por placa](hardware/drivetrain.md) · [Plan de cuatro canales y calibración con dos Cytron](hardware/four-channel-drive.md) |
| ¿Qué alternativas a los TT se estudiaron para futuras versiones de Lux? | [Pololu 25D y 37D · referencias de calidad y coste](hardware/motor-options.md) |
| ¿Qué se probó? | [Experimentos por alias, componente o GPIO](experiments/README.md) · [Banco RP2040](../experiments/pico-wh/README.md) |
| ¿Cómo reconstruir o actualizar? | [Recuperación](installation/recovery.md) · [Pi 5](installation/pi5.md) · [Pico](installation/pico.md) · [Entorno web](installation/web-environment.md) · [Servicios y retorno](installation/services.md) |
| ¿Cómo contribuir? | [Organización y documentación](development/organization.md) · [Git](development/git-workflow.md) · [Validaciones](development/testing.md) · [Diagnóstico](development/troubleshooting.md) |
| ¿Qué se conserva por historia? | [Archivo](../archive/README.md) · [Cotejo de la migración](../archive/documents/migration-2026-12-12.md) |
