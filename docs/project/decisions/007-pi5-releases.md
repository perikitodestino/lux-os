# 007 · Instalación de la Pi por versiones

**Alcance.** Organización de Lux en Linux, límites de escritura y protección del personaje.
**Estado.** Aprobado el 18 de diciembre de 2026. Amplía la [organización del repositorio](005-project-layout.md).

La instalación creció mediante copias sucesivas junto a sus propios ensayos, modelos y respaldos. Incluso las copias del firmware se guardaban junto a las conversaciones. Un directorio por herramienta sin política común hacía difícil distinguir qué se podía sustituir, conservar o restaurar.

En adelante el PC guarda las fuentes. La Pi recibe entregas verificables. Para decidir dónde va algo nuevo, identifica quién lo escribe, quién lo lee, cuánto debe durar y qué ocurriría al revertir una versión. El programa instalado, los datos de Lux, los de usuario, recursos reconstruibles y los experimentos tienen ciclos de vida distintos. El perfil y la memoria sobreviven al retorno del código. La recuperación ante fallo de microSD exige copias en otro dispositivo.

El [mapa de la Pi](../../architecture/pi5-layout.md) fija las responsabilidades. [AGENTS.md](../../../AGENTS.md) exige consultarlo por tarea. El [procedimiento](../../installation/deployment.md) comprueba destinos, integridad, documentación, modelos, servicios y panel. Ninguna regla de este proyecto convierte el acceso SSH del propietario en un entorno restringido.

El coste es mantener espacio para versiones previas, fuentes de recuperación y copias externas. La [política de conservación](../../architecture/storage-policy.md) protege una alternativa verificada y separa los respaldos ordinarios del archivo de transición. Una futura migración de SQLite o cambio de intérprete necesita su propio procedimiento.
