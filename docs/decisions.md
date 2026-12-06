# Decisiones de Lux OS

| Tema | Decisión y motivo |
| --- | --- |
| Producto | Lux es un compañero con personalidad propia, montado por etapas. Una mesa de pruebas permite aprender y añadir voz, cámara, sensores y movimiento a medida que se integran. |
| Origen del código | `D:\Pico\LuxOS` y su repositorio Git son el punto común de Windows, la Pi y la Pico. Las pruebas reutilizables se guardan en `experiments/` o `tests/` según su función. |
| Arquitectura | La Pi 5 ejecuta la lógica de alto nivel, la conversación, el audio, el panel y la cámara. La Pico tiene un papel de control de GPIO y, cuando se implementen, de motores y sensores. Su enlace actual es USB. |
| Conversación | Pulsación mantenida y LED verde concedido solo al grabar. Enviar una sola petición al soltar. Bloquear pulsaciones mientras hablan el modelo y Piper. La conversación tiene su propio servicio y se enciende o apaga desde Configuración según la preferencia persistente del usuario. Los ensayos conservan esa elección. Se ensayó la activación por «Lux» y, tras fallar, el usuario pidió restaurar la versión con botón. |
| Voz y memoria | Whisper local, modelo de texto vía API y Piper en la Pi. Se eligió la voz Sharvard en español como la que gustó al usuario. Mantener diálogo con memoria y modo pez. Registrar hechos que el usuario pide recordar y probar la respuesta efectiva. |
| Panel | Astro, React y TypeScript/TSX. Portada de seis módulos, disponibilidad según estado del dispositivo y una sección de cámara funcional con vídeo y foto. El ajuste de volumen pertenece a Audio. |
| Diseño físico | Dos pisos y material ligero. Exploración de una lámina fina de madera o contrachapado y prototipo posible en cartón firme. Ruedas TT normales y fijaciones metálicas en el pedido de tracción. |
| Compras | Priorizar un conjunto coherente, el coste total y la logística. El usuario eligió el driver Cytron MDD3A, que compró en Neven7. Las alternativas anteriores quedan en [Alternativas de tracción](drivetrain-options.md). |
| Continuidad | Documentos versionados para código, estado, compras y recuperación. El [índice de experimentos](experiments.md) permite localizar una ficha de banco por tema o componente sin cargar todo el historial. Engram conserva el contexto de trabajo por tema para los chats de Codex. |

El reparto de pines de tracción, la alimentación final, las medidas de corte y el montaje de la cámara se resuelven cuando se presenten las piezas reales. Para su estado actual, abre [Hardware y compras](hardware.md).
