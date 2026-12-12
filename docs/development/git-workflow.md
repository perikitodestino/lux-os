# Trabajo con Git

**Alcance.** Fuente de Windows, historial y publicación del repositorio privado de Lux.
**Estado.** Procedimiento vigente.

Trabaja en `D:\Lux`. Comprueba `git status -sb`, rama, remoto y trabajo ajeno. Para comparar con GitHub usa `git fetch origin` y `git rev-list --left-right --count HEAD...origin/main`. Si divergen, investiga antes de publicar. Mantén juntos código, pruebas y documentación del cambio.

Revisa `git diff` y `git diff --check`. Añade solo rutas revisadas con `git add -- <rutas>`. Comprueba `git diff --cached --stat` y `git diff --cached --check` y revisa el contenido que vaya a salir. Mensaje de commit concreto en inglés. Nunca incluyas copias privadas, claves, capturas de voz ni exportaciones de contexto.

Cuando el alcance incluya publicación usa `git push origin main` desde main y coteja `git rev-parse HEAD` con `git ls-remote origin refs/heads/main`. No fuerces el remoto. Una publicación no instala el robot. Registra por separado qué fuentes coinciden con la Pi y qué firmware se comprobó en la Pico.
