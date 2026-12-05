# Entorno web de Lux

La Pi 5 usa Node.js **24.23.0 LTS** para Linux ARM64, npm **11.21.3** (incluido con Node.js) y pnpm **12.26.0**. El instalador comprueba el SHA-256 del archivo oficial de Node.js e instala las herramientas en `~/.local` para el usuario de Lux.

```sh
cd ~/.local/share/lux-os
bash deploy/install-web-tools.sh
node --version
npm --version
pnpm --version
```

En una sesión SSH normal, la Pi incluye `~/.local/bin` en la ruta de búsqueda. Si lanzas un comando SSH sin sesión de login o creas un servicio, añade explícitamente `$HOME/.local/bin` a su `PATH`.

Se comprobó en la Pi un proyecto temporal con Astro **7.4.14**, React **19.3.1**, `@astrojs/react` **7.1.9** y el adaptador `@astrojs/node` **11.1.15**. Compiló con salida de servidor y respondió en localhost con una página que renderizaba un componente React y una ruta JSON. La prueba se cerró y no requiere un servicio permanente.

El panel de Lux ya está en [modules/web](../modules/web/README.md). Sus dependencias se versionan en `package.json` y `pnpm-lock.yaml`. La unidad `lux-web.service` arranca el panel compilado y `lux-os.service` arranca la conversación.

Referencias. [Node.js](https://nodejs.org/dist/v24.23.0/) · [pnpm](https://pnpm.io/installation) · [Integración de React](https://docs.astro.build/en/guides/integrations-guide/react/) · [Adaptador de Node.js](https://docs.astro.build/en/guides/integrations-guide/node/)
