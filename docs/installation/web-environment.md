# Entorno web de Lux

**Alcance.** Node, npm y pnpm en la Pi 5.
**Estado.** Entorno ARM64 existente. Compilación comprobada.

La Pi 5 usa Node.js **24.23.0 LTS** para Linux ARM64, npm **11.21.3** (incluido con Node.js) y pnpm **12.26.0**. El instalador comprueba el SHA-256 del archivo oficial de Node.js e instala las herramientas en `~/.local` para el usuario de Lux.

En una Pi nueva, ejecuta [el instalador](../../deploy/web/install-web-tools.sh) desde una copia temporal controlada en `~/Lux/tmp/deployment` antes de preparar la aplicación. Retira esa copia al terminar. No requiere el árbol completo de trabajo.

```sh
node --version
npm --version
pnpm --version
```

En una sesión SSH normal, la Pi incluye `~/.local/bin` en la ruta de búsqueda. Si lanzas un comando SSH sin sesión de login o creas un servicio, añade explícitamente `$HOME/.local/bin` a su `PATH`.

La comprobación inicial de Astro y React en la Pi quedó en la [ficha del entorno web](../experiments/astro-web-environment.md).

El panel de Lux ya está en [luxos/web](../../luxos/web/README.md). Sus dependencias se versionan en `package.json` y `pnpm-lock.yaml`. La unidad `lux-web.service` arranca el panel compilado. La conversación usa `lux-voice.service` y se controla desde Configuración.

Referencias. [Node.js](https://nodejs.org/dist/v24.23.0/) · [pnpm](https://pnpm.io/installation) · [Integración de React](https://docs.astro.build/en/guides/integrations-guide/react/) · [Adaptador de Node.js](https://docs.astro.build/en/guides/integrations-guide/node/)
