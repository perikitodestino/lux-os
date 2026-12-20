# Lux · instrucciones para trabajar en este repositorio

Lux es un robot autónomo en desarrollo y un compañero con personalidad. La etapa RC prueba la plataforma móvil. LuxOS es el software embarcado. Fuente de trabajo en Windows, `D:\Lux`. El personaje tiene su propia carpeta en `character/`, con las fuentes sincronizadas y los respaldos privados de la Pi. La memoria técnica vive en los Markdown versionados.

## Recuperar solo el contexto necesario

1. Identifica la petición. Una pregunta o propuesta no autoriza cambios. Si hay que trabajar en el repo, comprueba `git status -sb` y, si importa la versión, `git log -5 --oneline`. Conserva cambios ajenos.
2. Elige **solo la fila pertinente**. Si conoces la ruta, ve directo al fichero. Cuando falte contexto busca nombres con `rg --files docs` o términos en el índice adecuado. No cargues todos los documentos, estados, pendientes ni cabeceras al abrir un chat.
3. En caso de duda, lee las primeras cinco líneas **solo de los candidatos**. En PowerShell usa `Get-Content -LiteralPath 'docs/hardware/gpio.md' -Encoding UTF8 -TotalCount 5`. Si encaja, lee esa ficha completa y el código implicado. Sigue únicamente enlaces necesarios. Para preguntas generales usa [el índice](docs/README.md).
4. Comprueba en directo los hechos que puedan haber cambiado si la tarea lo requiere. Una ficha histórica no acredita el montaje de hoy.

| Tema | Entrada desde la raíz |
| --- | --- |
| Retomar, comprobar o decidir | `docs/project/` → `current-state.md`, `backlog.md` o `decisions/README.md` según la pregunta |
| Software, USB, GameSir y ruedas | `docs/luxos/architecture.md` o `docs/luxos/protocols/drive.md` |
| Motores TT, Cytron, paso de simulación a PWM o calibración de ruedas | Empieza por `docs/hardware/drivetrain.md`. Consulta el punto de reanudación y el apartado de la fase que corresponda. |
| Voz, memoria del personaje, tono o recuperación | Empieza por `character/README.md`. Abre la guía de voz o el documento de identidad que corresponda. |
| Interfaz web, diseño, rutas y accesibilidad | `docs/design/README.md` → elige la guía pertinente. Mantén el sistema oscuro de LuxOS, la portada híbrida y la separación entre robot, banco y juegos. |
| Panel, cámara, audio, herramientas PC | `luxos/web/README.md`, ficha del detector o `tools/voice-messenger/README.md` |
| Material, pedidos, GPIO, chasis, energía | `docs/hardware/` → `inventory.md`, `purchases.md`, `gpio.md`, `chassis.md` o `power.md` |
| Banco y pruebas previas | `rg -ni 'modelo|alias|GPxx' docs/experiments/README.md` y la ficha elegida |
| Despliegue, reinstalación, averías | `docs/installation/recovery.md` o `docs/development/troubleshooting.md` |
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

Nombres de archivos y código en inglés, documentación en español. Aplica la [guía de organización](docs/development/organization.md). Actualiza solo la fuente del dato y su índice si cambia la navegación. Indica fecha, entorno, evidencia, límites y siguiente paso si existe. Reutiliza fichas. Sin credenciales, perfiles, mensajes privados, bases, audios ni volcados en Git.

Al cambiar código de conversación, prompts, dependencias o rutas incluidas en [el espejo del personaje](character/README.md), actualiza en el mismo cambio la fuente de LuxOS y su copia en `character/source/`. Ejecuta `python character/tools/sync_sources.py` y luego `python character/tools/sync_sources.py --check`. Se exceptúan de la exclusión de datos privados las [cinco copias del 20 de diciembre](character/README.md#respaldo-en-el-repositorio-privado) autorizadas para el remoto privado. Las copias nuevas en `character/private/` siguen excluidas por defecto. Antes de formatear o reemplazar la microSD de la Pi, saca y verifica una copia de la memoria en Windows.

Ejecuta las pruebas pertinentes, revisa `git diff` y `git diff --check`, añade rutas explícitas y revisa el índice antes del commit en inglés. No reescribas historial. Publica o despliega dentro del alcance autorizado. Distingue versión local, remoto, instalación Pi, firmware leído y validación física.
