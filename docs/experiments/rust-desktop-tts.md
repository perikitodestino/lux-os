# Voz de escritorio en Rust

**Alcance.** Prototipo de escritorio en Rust que envía texto a la Pi por SSH.

**Estado.** Envío por SSH comprobado. Quedó pendiente confirmar el envío desde la interfaz.

## Registro

El [prototipo Rust](../../experiments/desktop/voice/) envía texto desde una interfaz Windows por SSH al script [lux-dice](../../experiments/desktop/voice/lux-dice), que se lanza bajo demanda en la Pi. Se compiló la versión release y se abrió la ventana. La orden SSH equivalente sí reprodujo voz. El último clic de envío desde la GUI quedó sin verificación completa. La herramienta posterior de [mensajes de voz](../../tools/voice-messenger/README.md) envía audio grabado y tiene su propia guía.
