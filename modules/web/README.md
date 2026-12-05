# Lux OS web dashboard

Panel local de Lux en Astro con React y TypeScript. La portada tiene seis tarjetas y Cámara abre su propia página. La captura de la cámara y las órdenes al robot se incorporarán desde sus módulos.

Desde esta carpeta:

```sh
pnpm install --frozen-lockfile
pnpm check
pnpm dev
```

Para desplegar en la Pi, ejecuta `pnpm build` desde esta carpeta y activa la unidad de usuario desde la raíz de Lux OS:

```sh
install -D -m 644 deploy/lux-web.service ~/.config/systemd/user/lux-web.service
systemctl --user daemon-reload
systemctl --user enable --now lux-web.service
```

El panel escucha en la LAN en el puerto 4321. El servidor de Node y la conversación de Lux tienen unidades de usuario independientes.
