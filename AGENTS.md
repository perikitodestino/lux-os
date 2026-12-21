# Lux · instrucciones para trabajar en este repositorio

Lux es un robot autónomo en desarrollo y un compañero con personalidad. La etapa RC prueba la plataforma móvil. LuxOS es el software embarcado. Fuente de trabajo en Windows, `D:\Lux`. El personaje tiene su propia carpeta en `character/`, con las fuentes sincronizadas y los respaldos privados de la Pi. La memoria técnica vive en los Markdown versionados.

## Recuperar solo el contexto necesario

1. Identifica la petición. Una pregunta o propuesta no autoriza cambios. Si hay que trabajar en el repo, comprueba `git status -sb` y, si importa la versión, `git log -5 --oneline`. Conserva cambios ajenos.
2. Usa la ruta conocida o **solo la fila pertinente** de la tabla. Si ya puedes localizar la fuente adecuada, ve directo a ella, incluso en la primera sesión. Para preguntas generales, [el índice breve](docs/README.md) orienta por tema.
3. Si hay varias fichas candidatas, busca por nombre o tema y lee las primeras cinco líneas **solo de esos candidatos**. En PowerShell usa `Get-Content -LiteralPath 'docs/hardware/gpio.md' -Encoding UTF8 -TotalCount 5`. Abre los apartados que respondan a la tarea. Lee la ficha completa si necesitas seguir un procedimiento, entender dependencias o comprobar una decisión. Carga el código, el estado, el backlog, la memoria y los documentos enlazados según lo que requiera el encargo.
4. Comprueba en directo los hechos que puedan haber cambiado si la tarea lo requiere. Una ficha histórica no acredita el montaje de hoy.

### Cuándo consultar llms.txt

[llms.txt](llms.txt) es el mapa completo de documentos, recursos y puntos de entrada del proyecto. Su consulta depende de la tarea.

- Si acabas de llegar a Lux o te estás orientando tras una reorganización, lee la introducción y «Primeros pasos». Usa `rg -n '^## ' llms.txt` para ver qué secciones existen y abre únicamente las que te hagan falta.
- Si buscas una ficha concreta o la tarea cruza varios temas, busca primero palabras representativas. Por ejemplo, `rg -ni -m 10 'Whisper|STT' llms.txt` muestra hasta diez entradas candidatas. Abre las que necesites para decidir qué fuentes consultar.
- Reserva la lectura íntegra del mapa para tareas que requieren revisar todo el catálogo, como una auditoría documental. Para una tarea localizada evita cargar índices duplicados, cabeceras de todo el repositorio o históricos ajenos al tema. Así ahorras contexto y cuota.

| Tema | Entrada desde la raíz |
| --- | --- |
| Retomar, comprobar o decidir | `docs/project/` → `current-state.md`, `backlog.md` o `decisions/README.md` según la pregunta |
| Actualizar el relevo de un día o intervalo | [Actualizar la memoria por fecha](docs/project/operational-memory.md#actualizar-la-memoria-por-fecha). Distingue la decisión del usuario, los cambios locales, la publicación y lo instalado. |
| Software, USB, GameSir y ruedas | `docs/luxos/architecture.md` o `docs/luxos/protocols/drive.md` |
| Motores TT, Cytron, paso de simulación a PWM o calibración de ruedas | Empieza por `docs/hardware/drivetrain.md`. Para un segundo driver abre [cuatro canales](docs/hardware/four-channel-drive.md). |
| Voz, memoria del personaje, tono o recuperación | Empieza por `character/README.md`. Abre la guía de voz o el documento de identidad que corresponda. |
| Interfaz web, diseño, rutas y accesibilidad | `docs/design/README.md` → elige la guía pertinente. Mantén el sistema oscuro de LuxOS, la portada híbrida y la separación entre robot, banco y juegos. |
| Panel, cámara, audio, herramientas PC | `luxos/web/README.md`, ficha del detector o `tools/voice-messenger/README.md` |
| Material, pedidos, GPIO, chasis, energía | `docs/hardware/` → `inventory.md`, `purchases.md`, `gpio.md`, `chassis.md` o `power.md` |
| Banco y pruebas previas | `rg -ni 'modelo|alias|GPxx' docs/experiments/README.md` y la ficha elegida |
| Despliegue, reinstalación, averías | [Recuperación](docs/installation/recovery.md), [primer acceso SSH](docs/installation/pi5.md#primer-acceso-desde-windows) o [diagnóstico](docs/development/troubleshooting.md). Para audio físico consulta [montaje y comprobación](docs/experiments/usb-audio-piper.md#montaje-y-comprobación). |
| Ubicación de material nuevo, pruebas, Git | `docs/development/` → `organization.md`, `testing.md` o `git-workflow.md` |

## Antes de cambiar la Pi 5 (también en pruebas)

- Lee [distribución](docs/architecture/pi5-layout.md) y, para instalar o cambiar servicios, [despliegue](docs/installation/deployment.md). Desarrolla en `D:\Lux`. SSH sirve para inspección y para ejecutar el procedimiento. Prohibido parchear la versión activa, copiar encima o saltarse las verificaciones. La Pi no es un segundo árbol de desarrollo.
- Usa [layout.toml](deploy/pi5/layout.toml) y los resolutores comunes. Prohibido dispersar rutas absolutas, crear ubicaciones externas o guardar archivos en otro módulo. Toda excepción requiere motivo documentado, política y prueba antes de usarla. Separa banco, pruebas y software operativo. Limpia solo temporales propios al terminar. Audita los restos desconocidos sin borrarlos.
- Separa [ajustes](docs/architecture/configuration.md), secretos, personaje y [datos](docs/architecture/storage-policy.md). Una actualización o reversión de software jamás sustituye ni elimina memoria, perfil o preferencias. Una migración de datos requiere copia externa verificada y procedimiento propio.
- Verifica antes y después, incluidos servicios, integridad, preferencias y ausencia de rutas antiguas. Si cambia la arquitectura actualiza política, pruebas y documentación en el mismo cambio. Si una comprobación falla, corrige el origen antes de continuar.

## Límites operativos

- **Antes de tocar una Pico en PC o Pi 5**, identifica placa y puerto por evidencia inequívoca. Lux y su firmware → **Pico 2 W, RP2350**. Experimentos → **Pico WH, RP2040**. Cambio del 19/12/2026. El banco actual se organiza en experiments/pico-wh. Las referencias históricas conservan la placa original. La WH puede conservar el arranque de tracción antiguo. Aislar el driver antes de reutilizarla. Placa incorrecta: detén la tarea y avisa. Duda de chip, identificación o puerto: para y pregunta. Esto rige antes de parar servicios, abrir REPL, cargar RAM o escribir. COM, ttyACM, el orden USB o la tarjeta web por sí solos no identifican el chip.
- El lector `lux-drive` posee el USB del robot. En banco usa RAM por defecto y respeta el programa residente. No interrumpas el robot para usar el banco. Conserva configuración privada y archivos ajenos al despliegue. Antes de ensayos físicos coordina el inicio, espera la señal del usuario y detente cuando lo pida. Confirmar una maniobra no cierra un ensayo.
- El usuario elige modo y encendido de voz. Restaura únicamente servicios previamente activos cuando su preferencia siga permitiéndolo. Avisa antes de emitir sonido. No emplees créditos de API para comprobaciones rutinarias.
- Antes de buscar o recomendar cualquier componente, lee los [criterios de selección](docs/hardware/purchases.md#criterios-de-selección). No trates Lux como un juguete ni conviertas una solución inicial en requisito permanente. Si hay dudas sobre la etapa, la calidad buscada o el presupuesto, pregunta al usuario antes de filtrar opciones.
- Para compras busca solo en Amazon España salvo excepción explícita para ese pedido. Separa ideas, decisiones, compras, entregas y validación física.

## Al cambiar algo

Nombres de archivos y código en inglés, documentación en español. Aplica la [guía de organización](docs/development/organization.md). Actualiza la fuente del dato. Si añades, mueves o retiras una ficha o recurso, ajusta su índice y la fila correspondiente de `llms.txt`. Verifica los cambios documentales con `python -B tools/check_docs.py`. Indica fecha, entorno, evidencia, límites y siguiente paso si existe. Reutiliza fichas. Para una publicación completa del ámbito privado, sigue la [política del personaje](character/README.md#respaldo-en-el-repositorio-privado).

Al cambiar código de conversación, prompts, dependencias o rutas incluidas en [el espejo del personaje](character/README.md), actualiza en el mismo cambio la fuente de LuxOS y su copia en `character/source/`. Ejecuta `python character/tools/sync_sources.py` y luego `python character/tools/sync_sources.py --check`. Las copias nuevas en `character/private/` quedan ignoradas hasta incluirlas en un push completo solicitado. Antes de formatear o reemplazar la microSD de la Pi, saca y verifica una copia de la memoria en Windows.

Ejecuta las pruebas pertinentes, revisa `git diff` y `git diff --check`, añade rutas explícitas y revisa el índice antes del commit en inglés. No reescribas historial. Publica o despliega dentro del alcance autorizado. Distingue versión local, remoto, instalación Pi, firmware leído y validación física.
