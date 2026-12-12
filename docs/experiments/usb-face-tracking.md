# Seguimiento facial con la cámara USB

**Alcance.** Localizar y seguir una cara en el directo de la Logitech MX Brio con la Pi 5. El panel dibuja el recuadro y el detector publica el desvío horizontal y vertical respecto al centro.

**Estado.** Desplegado el 10 de diciembre de 2026. Se verificaron la detección en directo y el recuadro en el panel. El cambio de posición, la continuidad al aparecer una segunda cara, la pérdida y la recuperación se comprobaron con una secuencia de referencia.

En **Cámara → USB**, activa **Seguimiento facial**. Al detectar una cara, el panel muestra su recuadro. Si sale del plano, el recuadro desaparece y el estado cambia a **Buscando cara**. El seguimiento empieza por la cara más grande y conserva la selección por el solapamiento entre detecciones consecutivas.

La Brio entrega vídeo a 1280 × 720. El [detector](../../luxos/pi5/modules/vision/face_tracking.py) analiza copias de 480 × 270. El [servidor del panel](../../luxos/web/src/server/vision-stream.ts) toma hasta diez fotogramas por segundo de la captura compartida y publica coordenadas normalizadas y desvío en `/api/camera/tracking`. El detector arranca al activar el interruptor y se libera al desactivarlo o cerrar la vista.

## Preparar el entorno en la Pi

```sh
vision="$HOME/.local/share/lux-vision"
python3 -m venv "$vision/venv"
"$vision/venv/bin/python" -m pip install --only-binary=:all: \
  opencv-python-headless==5.1.0.95 numpy==2.5.5
mkdir -p "$vision/models"
cd "$vision/models"
model=face_detection_yunet_2023mar.onnx
revision=48b10fa505aeb51fbd127fc60a5c660040e823b7
curl -fL "https://media.githubusercontent.com/media/opencv/opencv_zoo/$revision/models/face_detection_yunet/$model" -o "$model.tmp" &&
printf '8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4  %s\n' "$model.tmp" | sha256sum -c - &&
mv "$model.tmp" "$model"
```

La prueba con la cámara fija permite ajustar la detección cuando la cara cambia de tamaño, posición o iluminación. Los campos `offsetX` y `offsetY` quedan disponibles para una futura fase de orientación de la cámara.


La primera versión del seguimiento fue 96b28a5. Desde 19e0107 comparte el stream de visión con gestos. Con la Brio se confirmó recuadro y retirada al desactivar, sin perder el vídeo. La readquisición con el usuario moviéndose ante la Brio sigue pendiente.
