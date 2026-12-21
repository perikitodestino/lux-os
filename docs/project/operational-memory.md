# Memoria técnica para el relevo de Lux

**Alcance.** Decisiones y motivos recuperados del chat con el propietario, las notas históricas de Codex y las fuentes de Lux en Windows y la Pi.
**Estado.** Corte inicial del 20/12/2026, hora de Madrid. Actualización del 21/12 sobre compras y recuperación. Guía revisada el 21/12/2026. El [estado](current-state.md) conserva observaciones fechadas y el [backlog](backlog.md) separa las tareas pendientes.

## Cómo usar este documento

Para ejecutar una tarea, seguir [AGENTS.md](../../AGENTS.md) y acudir a la ficha del tema. Esta memoria explica por qué se tomaron decisiones que podrían parecer arbitrarias. El [mapa](../../llms.txt) permite buscar una ficha por componente o por síntoma.

Las referencias a `D:\Pico\LuxOS` y Engram de las sesiones del 5 y 7 de diciembre de 2026 son históricas. La continuidad técnica vive en Markdown en `D:\Lux`. El registro antiguo de tracción llamaba «sin publicar» a `7aade46`. Al cotejar el 20/12 ya era antecesor de `origin/main`. Las [reglas de publicación del personaje](../../character/README.md#respaldo-en-el-repositorio-privado) incorporan la autorización posterior del propietario. Las notas externas ayudan a localizar un episodio y las fuentes actuales deciden qué hacer.

## Actualizar la memoria por fecha

Petición de ejemplo: «Actualízame todo lo que hicimos el 20 de diciembre de 2026 en Lux». Para un relevo posterior se puede pedir «desde el último corte hasta ahora».

1. Delimitar días y zona. Usar `Europe/Madrid` salvo indicación contraria. Incluir la primera medianoche y excluir la siguiente al último día. Si el día sigue abierto, anotar hora de corte. Al retomar, incluir el solapamiento necesario para detectar cambios sin commit del corte anterior.
2. En la raíz de Windows, comprobar `git status -sb`, `git diff --stat`, `git diff --cached --stat` y `git ls-files --others --exclude-standard`. Leer los cambios pertinentes. Una fecha de modificación sola no demuestra autoría ni cuándo ocurrió una prueba.
3. Separar revisión local (`git rev-parse HEAD`), revisión publicada (`git ls-remote origin refs/heads/main`) y última edición registrada de la ficha (`git log -1 --format="%h %cI" -- docs/project/operational-memory.md`). Si se investiga una divergencia aplicar el [flujo Git](../development/git-workflow.md). Para el día del ejemplo, este filtro PowerShell usa fecha de commit y límites de calendario en Madrid.

```powershell
$dia = [datetime]::new(2026, 12, 20)
$zona = [TimeZoneInfo]::FindSystemTimeZoneById('Romance Standard Time')
$inicio = ([datetimeoffset][TimeZoneInfo]::ConvertTimeToUtc($dia, $zona)).ToUnixTimeSeconds()
$fin = ([datetimeoffset][TimeZoneInfo]::ConvertTimeToUtc($dia.AddDays(1), $zona)).ToUnixTimeSeconds()
git log HEAD --format='%ct %h %cI %s' | Where-Object {
    $t = [long]($_.Split(' ')[0])
    $t -ge $inicio -and $t -lt $fin
}
```

4. Para varios días cambiar `$dia.AddDays(1)` por la medianoche posterior al último día. Revisar `git show --stat <hash>` y, si hace falta, el cambio concreto. Contrastar con el chat disponible, mensajes del propietario, mediciones y decisiones. Anotar los huecos si falta conversación o historial. Una sugerencia no equivale a una compra y una prueba de software no confirma movimiento físico.
5. Para cambios desplegados, comprobar por [SSH](../installation/pi5.md#primer-acceso-desde-windows) `readlink -f ~/Lux/luxos/current`, unidades y preferencias pertinentes en lectura. Para firmware usar el último cotejo por chip y transporte. Consultar [identificación](../installation/pico.md) antes de cualquier intervención. Si el equipo está apagado o falta autorización para una prueba física, dejar el último dato con fecha.
6. Actualizar cada hecho en su ficha y enlazarlo. Usar [estado](current-state.md) para el punto de reanudación, [decisiones](decisions/README.md) para compromisos, [pedidos](../hardware/purchases.md) para entregas y [experimentos](../experiments/README.md) para mediciones. Aquí solo se conservan razones, fallos de interpretación y referencias. Respetar preferencias y secretos. No copiar conversaciones privadas al relevo.
7. Actualizar fecha de hechos y fecha de edición por separado. Revisar el índice afectado, ejecutar `python -B tools/check_docs.py` y `git diff --check`. Comunicar qué cambió y qué queda sin evidencia. Aplicar publicación, despliegue o copia de datos solo dentro del alcance autorizado.

**Ensayo del 20/12.** El filtro encontró 13 commits en el historial disponible, de `429deff` a `9111032`. En el corte inicial, Windows y GitHub coincidían en `9111032`. El mapa y la memoria seguían como archivos locales sin registrar. La Pi ejecutaba `20261220-174547-ba9a203bc34d`. El propietario confirmó tres envíos pendientes y aclaró el cableado del amplificador. Se registraron en compras y audio. Para conocer la revisión de hoy repetir el cotejo.

## El proyecto y el criterio del propietario

- Lux es un robot autónomo a largo plazo y un personaje. LuxOS es el software embarcado, incluida la web. El mando prepara la etapa de navegación y percepción. Véase la [visión](vision.md).
- Los TT genéricos permitieron empezar. El asistente confundió su recomendación inicial con una exigencia permanente y descartó otras opciones. Volver a los [criterios de compra](../hardware/purchases.md#criterios-de-selección) cuando cambien objetivo o presupuesto. La experiencia con envíos y recogidas costosas explica la preferencia por Amazon España.
- Una pregunta puede ser solo una pregunta. El propietario decide cuándo termina una prueba. Acordar señal y duración, esperar a que esté listo, dejarle observar el resultado y avisar antes de producir sonido.

## Windows, Pi 5 y versiones

La dispersión en `~/.local/share` dificultaba reconstruir la instalación. `fcd173c` y `f55fbd4` separaron versiones, configuración, datos y respaldos. Seguir la [distribución](../architecture/pi5-layout.md) y el [despliegue](../installation/deployment.md). `ba9a203` reinició únicamente la web.

El 02/12 se generó la clave dedicada para Imager y se comprobó el acceso a `lux.local` al probar el ventilador. No consta la secuencia exacta de pantallas de configuración. La resolución por nombre y la autenticación son pasos distintos. Un rechazo de clave pública se explicó por el uso de una identidad dedicada. La [ficha de Pi](../installation/pi5.md#primer-acceso-desde-windows) permite reproducir el acceso.

El propietario valorará otra microSD si el presupuesto lo permite. Solo si lo decide se ensayará una instalación en la nueva, manteniendo la original intacta. La [recuperación](../installation/recovery.md) distingue comprobar un respaldo, reconstruir catálogos y arrancar en otro soporte.

## El personaje, sus datos y el repositorio privado

- La Pi conserva el estado activo. Windows guarda copias y fuentes sincronizadas. `9111032` publicó cinco respaldos del personaje en el repositorio privado, uno completo con Git LFS. Los ajustes generales de la Pi tienen [cobertura independiente](../installation/recovery.md#qué-necesita-cada-parte). Una actualización de aplicación nunca sustituye recuerdos o preferencias.
- El tono cálido se rompe si Lux se presenta siempre «con equis», enumera su hardware o promete trabajo como un agente de desarrollo. Piper verbalizaba los emojis. La pauta se aplica al texto destinado a voz. El propietario decidirá qué lore y gustos añadir a la [identidad](../../character/identity.md).
- Conservar continuidad entre hilos. Corrección y olvido requieren tema exacto o aclaración. Solo se autorizó recuperar el último turno fallido en RAM hasta cinco minutos, el siguiente turno o el apagado. Quedan fuera ambiente, cancelaciones y modo pez. Ver [manual de conversación](../luxos/conversation-usage.md).

## Conversación, micro y reproducción

- El [pulsador GP14](../experiments/push-to-talk-button.md) dio paso al panel y a la invocación por nombre. El usuario valoró la rapidez de GPT-Live pero prefirió la continuidad del modo clásico. Live sigue disponible como Legacy. Respetar el modo y encendido elegidos al terminar pruebas.
- Un «Dime» en mitad de la petición podía borrar parte de lo dicho. `30278af` cambió la espera. Separar las [tres pausas](../luxos/voice-activation.md#tres-esperas-que-conviene-distinguir). Para un relato cortado seguir captura, transcripción, contexto, texto, síntesis y reproducción del mismo turno. Ver [auditoría de voz](../luxos/conversation-audit-2026-12-19.md) y [pruebas](../luxos/conversation-latency.md#pruebas-de-conversación--20-de-diciembre). Una prueba sintética no reproduce el acento ni las pausas espontáneas del usuario.
- El selector permite elegir en casa y retirar después los motores descartados con sus dependencias exclusivas. Surus salió en `d1348d0` y NeuTTS en `4d52340`. En Phonon se ajustó el volumen por motor. Se prefiere que explorar submenús no guarde la elección y que se vea la familia activa.
- El usuario pidió comprobar [ganancia, saturación y AGC](../experiments/usb-audio-piper.md#captura-ganancia-y-agc). Instalar filtros cambiaría la prueba. Una vez el ampli estaba apagado mientras la tarjeta seguía visible. Consultar el [montaje](../experiments/usb-audio-piper.md#montaje-y-comprobación) antes de atribuir un silencio a Lux. La [pista de prueba](../../luxos/web/README.md#speaker-test), el reproductor temporal y el [mensajero](../../tools/voice-messenger/README.md) tienen usos distintos.

## Plataforma móvil, Pico y decisiones de conducción

- El [reparto del 19/12](decisions/001-controller-roles.md) invirtió los papeles. La Pico 2 W gobierna el robot y la WH queda para banco. El ensayo OTG con POCO F7 se hizo con la WH. La [guía de transferencia](../installation/pico.md) distingue USB de datos, alimentación y Wi-Fi.
- El montaje inferior liberó espacio en el tablero. Las dificultades para marcar soportes y la fijación provisional explican las decisiones de [chasis](../hardware/chassis.md). El 21/12 el usuario confirmó la recepción del [segundo Cytron](decisions/002-dual-cytron.md). Un driver basta para los TT actuales. El otro queda en reserva.
- El avance inicial estaba invertido. El corte artificial de 1,5 s se retiró a petición del usuario. La holgura y el deslizamiento ocasional de la goma no explicaban por sí solos el atasco en diagonales. La preferencia por cuatro maniobras con intensidad variable llevó al control por sectores. En [tracción](../hardware/drivetrain.md) se distinguen simulación, PWM, rodaje y pruebas pendientes.

## Banco, percepción y panel

- El [PIR](../experiments/pir-hc-sr501.md) enseñó a comprobar masa común y tensión en carga. Una entrada libre puede responder al acercar la mano. Ver [GP14, mediciones y restauración](../experiments/push-to-talk-button.md#gp14-sin-pulsador). El [servo](../experiments/servo-camera-mount.md) ya se probó con alimentación externa. Ordenar un pulso no mide el recorrido.
- El divisor del ultrasonido era de 10 kΩ por resistencia. En Chispa se habían cruzado SIG y GND y en sonido A0 y D0. Consultar el [índice de experimentos](../experiments/README.md) para recuperar cableado, sensores de temperatura, LCD y pruebas de palmadas. El umbral del ADC y la perilla del módulo permiten ajustes diferentes.
- La [detección de cara](../experiments/usb-face-tracking.md) calcula un desvío de imagen. El seguimiento físico exige otra fase. El [panel](../design/README.md) sustituyó la cuadrícula fija para poder crecer. Gantry inspiró la estética. La pausa visual afecta únicamente a la vista. Cerrar flujos y suscripciones al navegar entre secciones.
