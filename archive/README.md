# Archivo histórico de Lux

**Alcance.** Prototipos originales, ensayos de la WH y diseños sustituidos.
**Estado.** Solo consulta. Excluido del despliegue. Los comandos internos conservan supuestos históricos.

- [Conversación inicial](prototypes/conversation/) conserva las fuentes independientes que precedieron al lanzador modular. No instales su servicio ni su firmware.
- [Experimentos](experiments/) conserva los lectores de encoder, IMU, PIR y paso a paso. Algunos importan rutas antiguas y paraban servicios de la WH. Para reutilizar la idea parte de la [ficha](../docs/experiments/README.md) y adapta el ensayo al [banco](../experiments/pico-wh/README.md).
- [Documentos](documents/) conserva inventario inicial, alternativas de tracción, plan original y trazabilidad de migración. El [estado vigente](../docs/project/current-state.md) resuelve discrepancias.

- [Pico Clima](experiments/pico-climate/) y [ensayos de tracción en RAM](experiments/rp2040-drive/) conservan los programas preliminares. La prueba actual de sectores sigue en [el simulador](../experiments/desktop/stick-sectors/).
- [Interfaz Rust de voz](prototypes/desktop-rust-tts/) conserva la GUI. La Pi sigue instalando [lux-dice](../tools/audio/lux-dice) por separado.
- [Migrador de la instalación antigua](tools/pi5/migrate_legacy.py) conserva el mapa de recuperación. Sus imports dependen del entorno de mantenimiento. La [prueba de conversión](tools/pi5/test_migrate_legacy.py) queda junto al migrador.
- [Agenda del 18 de diciembre](documents/agenda-2026-12-18.md) conserva la copia de trabajo íntegra. Los resultados entregados figuran en el estado actual y sus guías.
