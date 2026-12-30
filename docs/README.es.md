# Minecraft Couchcraft para Batocera

[Français](../README.md) · [English](README.en.md) · [Deutsch](README.de.md) · **Español** · [Italiano](README.it.md)

Juega con mando a **Minecraft Java 26.3** en **Batocera x86-64**, a solas o en **pantalla dividida para 2, 3 o 4 jugadores** en un mismo PC. El lanzador prepara Minecraft, Fabric y Couchcraft. Funciona sin necesidad de instalar PartyDeck.

[Última versión estable](https://github.com/Thomson67/minecraft-couchcraft-batocera/releases/latest) · [Guía completa en francés](../GUIDE.md) · [Solución de problemas en francés](../GUIDE.md#mises-à-jour-et-dépannage)

## Instalar o actualizar

Cierra Minecraft, CLauncher y el lanzador. Asegúrate de que Batocera tenga acceso a Internet y ejecuta este comando por SSH.

```bash
curl -fsSL https://raw.githubusercontent.com/Thomson67/minecraft-couchcraft-batocera/main/install.sh | bash
```

Actualiza la lista de juegos en EmulationStation y abre **Ports → Minecraft**. Si usas `test/catalogue`, pasarás al canal estable al ejecutar el comando. Se conservan tus mundos, cuentas guardadas, skins y ajustes.

El menú inicial está en francés. Elige **PARAMÈTRES → Langue → Español** para cambiar el idioma del lanzador, la ayuda y Minecraft. Después puedes cambiarlo en **AJUSTES → Idioma**.

## Jugar en pantalla dividida

1. Elige **JUGAR** con **A / ✕**. La primera vez, el lanzador selecciona **Minecraft clásico** con un perfil local. Si se abre CLauncher, deja **26.3** y **Fabric** y pulsa **Start / Options**.
2. Con el primer mando, entra en **Un jugador** y crea un mundo o carga una partida guardada.
3. Una vez dentro del mundo, los demás jugadores pulsan **Start / Options** por turnos y eligen su perfil. La pantalla se divide automáticamente.

Para salir, guarda el mundo y elige **Salir del juego** en Minecraft.

<p align="center"><img src="../interface/accueil.jpg" width="600" alt="Menú principal en francés del lanzador Minecraft Couchcraft en Batocera"></p>

## Elegir una partida

| Si quieres jugar… | Qué hacer |
| --- | --- |
| Una campaña entre cuatro | **MODO DE JUEGO → Campañas para 4**. Pulsa **←** o **F3** en la ficha para consultar el número de jugadores y los requisitos. |
| Con tus mods favoritos | **MODO DE JUEGO → Supervivencia a la carta**. Marca las actividades que quieras. Cada combinación tiene sus propios mundos. |
| En la misma red | **AJUSTES → Red**. Activa **Abrir en LAN automáticamente** en el PC anfitrión y elige **Jugar como invitado en LAN** en el otro PC. |
| Con amigos por Internet | **ONLINE → Online VoxLink**. Crea una sala privada, abre tu mundo en **Un jugador** y comparte el código que aparece en el chat. Configura la voz en **AJUSTES → Chat de voz**. |
| En un servidor Java | **ONLINE → Online Microsoft**. Inicia sesión mediante el código QR con una cuenta que tenga acceso a Minecraft Java. Un solo jugador por PC. |

Para jugar en LAN o con VoxLink, elige el mismo modo y los mismos mods en cada PC. Permite el uso de perfiles locales solo a jugadores de confianza, ya que sus nombres no se verifican.

## Personalizar la partida

- **AJUSTES → Skins** abre el vestuario. Pulsa **Y / △** o **F7** para elegir un personaje 3D por jugador y **Start / Options** para guardar. Se incluyen 34 modelos y puedes añadir otros 22 con **Wine Fox & Friends**. Los modelos 3D se quedan en este PC.
- **AJUSTES → Inicio y gráficos** reúne las opciones de texturas, shaders y FPS. Elige **Animaciones del jugador → Fluidas** para animar los pasos y los golpes de pico en los modelos compatibles.

Los mundos y archivos del juego se guardan en `/userdata/saves/minecraft/`. Pulsa **F3** para abrir **AYUDA** y consultar la guía sin conexión.

Más información en francés · [Controles del mando](../GUIDE.md#commandes-à-la-manette) · [Cuentas Microsoft](../COMPTES.md) · [The Twilight Forest](../GUIDE.md#the-twilight-forest) · [Créditos de los modelos 3D](../modeles-3d/ysm/CREDITS.md)
