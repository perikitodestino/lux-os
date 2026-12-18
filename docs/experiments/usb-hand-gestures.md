# Detección de peinetas con la cámara USB

**Alcance.** Contar peinetas en el directo USB del panel de Lux. El recuento pertenece a la pestaña del navegador.

**Estado.** Desplegado el 10 de diciembre de 2026. El navegador mostró una peineta detectada con la Brio real, conservó el total al recargar la misma pestaña y lo reinició con el botón. Una prueba con imágenes de referencia comprobó dos incrementos, uno por cada aparición del gesto, y descartó el pulgar arriba, el índice levantado, la V y el puño.

En **Cámara → USB → Gestos**, activa **Detectar peinetas**. El [detector](../../luxos/pi5/modules/vision/hand_gestures.py) usa las articulaciones de la mano que estima MediaPipe. Busca el dedo medio extendido con el índice, el anular y el meñique plegados. El pulgar se puede colocar libremente. Tres fotogramas consecutivos confirman el gesto y cuatro sin el gesto permiten contar el siguiente.

El panel conserva el total al recargar la misma pestaña. **Poner a cero** reinicia el contador. Mantener el gesto durante el reinicio conserva la detección en curso.

El usuario informó que la doble peineta no se detectó en su prueba. MediaPipe busca hasta dos manos, pero el código combina ambas detecciones en un único estado. Aunque ambas manos pasen el filtro, el estado activo solo suma un gesto. La causa del cero observado queda por comprobar con los resultados de cada mano.

## Preparar el entorno en la Pi

El [instalador de dependencias](../../deploy/pi5/install-dependencies.sh) prepara el entorno en ~/Lux/runtime/vision/mediapipe y verifica ~/Lux/models/vision/hand_landmarker.task. [Recuperación](../installation/recovery.md).

La prueba usa fotos de referencia en memoria. [Puño con dedo medio levantado](https://commons.wikimedia.org/wiki/File:Gesture_raised_fist_with_middle_finger_lifted.jpg) · [Segundo ejemplo de peineta](https://commons.wikimedia.org/wiki/File:Male,_giving_a_raised_finger_gesture.png) · [Modelo de mano de MediaPipe](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker)
