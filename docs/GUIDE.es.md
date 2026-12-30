# Guía completa de Minecraft Couchcraft para Batocera

[Volver al proyecto](README.es.md) · [Français](../GUIDE.md) · [English](GUIDE.en.md) · [Deutsch](GUIDE.de.md) · **Español** · [Italiano](GUIDE.it.md)

| ¿Qué quieres hacer? | Acceso directo |
| --- | --- |
| Empezar | [Instalación](#instalar-o-actualizar-la-versión-estable) · [Primera partida](#primera-partida) · [Controles](#controles-del-mando) · [Idioma](#cambiar-de-idioma) |
| Jugar en grupo | [Pantalla dividida](#pantalla-dividida-y-lan) · [LAN](#red-local) · [VoxLink](#juego-online-con-voxlink) · [Servidores Java](#online-microsoft) · [Chat de voz](#chat-de-voz) |
| Elegir una aventura | [Supervivencia a la carta](#supervivencia-a-la-carta) · [Campañas para cuatro](#elegir-una-aventura-para-cuatro-jugadores) · [The Twilight Forest](#the-twilight-forest) |
| Personalizar el juego | [Skins](#elegir-skins) · [Personajes 3D](#personajes-3d) · [Gráficos](#gráficos-comunes-a-todos-los-modos) · [Texturas](#texturas-detalladas) |
| Resolver un problema | [Inicio de sesión con Microsoft](#perfil-local-o-cuenta-microsoft) · [Bloqueo al guardar](#bloqueo-al-guardar-el-mundo) · [Archivos del juego](#mundos-mods-y-packs) · [Registros](#actualizaciones-y-solución-de-problemas) |

Lanzador independiente para **Batocera x86-64**, Minecraft Java 26.3, Fabric y Couchcraft. Juega con mando en pantalla dividida, en LAN, en salas de VoxLink o en servidores Java con una cuenta Microsoft. [Novedades de la v0.6.0 (FR)](../releases/v0.6.0.md) · [Guía del lanzador](#catálogo-y-pantalla-dividida) Las capturas muestran la interfaz en francés.

**Novedades de la v0.6.0** · Abre **Ajustes → Skins** y pulsa **Y / triángulo** o **F7** para [elegir un personaje 3D](#personajes-3d) por jugador. El vestuario incluye 34 modelos de serie y puedes añadir otros 22 con Wine Fox & Friends. Para animar los golpes de pico, elige **Ajustes → Inicio y gráficos → Animaciones del jugador → Fluidas**.

Descubre [The Twilight Forest con traducción al francés](#the-twilight-forest) en **MODO DE JUEGO**. También puedes iniciar una campaña directamente con el perfil que elijas, en solitario, en [LAN](#red-local) o con [VoxLink](#juego-online-con-voxlink). El lanzador reutiliza los archivos compatibles y prepara los componentes que faltan de Minecraft y Fabric.

## Instalar o actualizar la versión estable

Cierra Minecraft, CLauncher y el menú del port. En la terminal SSH de cada equipo con Batocera, ejecuta el siguiente comando.

```bash
curl -fsSL https://raw.githubusercontent.com/Thomson67/minecraft-couchcraft-batocera/main/install.sh | bash
```

**Si usas `test/catalogue`**, ejecuta el comando una vez para pasar al canal estable. Las actualizaciones automáticas conservan el canal actual. **Si ya utilizas una versión estable con las actualizaciones activadas**, también puedes esperar a la próxima comprobación automática. Se conservan tus mundos, perfiles, cuentas guardadas, skins y ajustes. Si has personalizado el script de base o la entrada de Ports, la instalación se detiene para conservar tus cambios.

Necesitas Internet para la instalación y la descarga de los archivos que falten. El catálogo reutiliza el motor del port v0.2.0 o lo instala si no está disponible. Actualiza la lista de juegos en EmulationStation, abre **Ports → Minecraft** y elige **JUGAR**. Si se abre CLauncher, deja **26.3** y **Fabric** y pulsa **Start / Options** o haz clic en **Play**.

También puedes copiar [install.sh](https://github.com/Thomson67/minecraft-couchcraft-batocera/blob/main/install.sh) en `/userdata` desde el recurso compartido de Batocera y ejecutar `bash /userdata/install.sh` por SSH. Si prefieres instalar desde un único archivo Python, utiliza el paquete autónomo `install-minecraft-couchcraft.py` de la [versión publicada](https://github.com/Thomson67/minecraft-couchcraft-batocera/releases/latest). El archivo del mismo nombre que está en la raíz del código fuente solo contiene el motor de base.

### Actualizaciones del lanzador

Si activas **Ajustes → Actualizaciones automáticas**, al abrir el menú el port comprueba una vez al día cuál es la última versión de su canal. Cada PC conserva su canal. Antes de sustituir el lanzador, el port verifica los archivos con el manifiesto de Git. Si no puede acceder a GitHub, la versión instalada sigue disponible. Tras un error, espera al menos 15 minutos para volver a intentarlo. Las modificaciones personales del lanzador suspenden la actualización automática. Los mundos, cuentas, skins y ajustes se guardan fuera de la carpeta que se sustituye.

Para comprobarlo ahora, incluso si las actualizaciones automáticas están desactivadas, cierra el juego y el lanzador y ejecuta este comando por SSH.

```bash
python3 /userdata/system/minecraft-couchcraft/bibliotheque/catalogue_port.py mettre-a-jour
```

### Instalar la rama de pruebas

Este canal opcional sigue los cambios de `test/catalogue`. Para probar las próximas novedades, cierra el juego y el lanzador y ejecuta este comando.

```bash
curl -fsSL https://raw.githubusercontent.com/Thomson67/minecraft-couchcraft-batocera/test/catalogue/install-catalogue.sh | bash
```

## Catálogo y pantalla dividida

El menú está disponible en cinco idiomas. Todos los modos comparten el vestuario y los ajustes gráficos. Cada uno conserva sus propios mundos. El port utiliza Minecraft Java **26.3**, Fabric Loader **0.19.5 o superior**, Couchcraft **0.2.x** y Temurin **25**. Funciona de forma independiente de PartyDeck.

Al iniciar el juego, el port reutiliza los archivos compatibles de **Minecraft clásico** o de otro modo. Si falta alguno, descarga los archivos de Minecraft Java 26.3 y de Fabric desde Mojang y Fabric y los verifica. Necesitas Internet para este paso. Las descargas no transmiten tus credenciales y excluyen la música y los discos, que se gestionan localmente. Cada ficha conserva sus mundos, mods y ajustes.

### Menú principal

![Pantalla de inicio del lanzador en formato 16:9 antes de la primera descarga](../interface/accueil.jpg)

Abre **Ports → Minecraft**. En la pantalla inicial ya está seleccionado **JUGAR**. La primera vez, el lanzador propone **Minecraft clásico**. Después recuerda el último modo iniciado en este PC, incluidas las actividades elegidas en **Supervivencia a la carta**. Si ese modo ya no está disponible, vuelve a **Minecraft clásico**.

Puedes recorrer las fichas y seleccionar una sin cambiar el modo guardado. El lanzador lo actualiza al iniciar el juego. Cuando vuelves al lanzador, no se abre ningún mundo ni sala de forma automática.

| Menú | Uso |
| --- | --- |
| **JUGAR** | Inicia el modo activo con **A / cruz**, **Intro** o **Start**. |
| **MODO DE JUEGO** | Encontrarás Minecraft clásico, Supervivencia a la carta, las campañas y otras aventuras. Cada modo conserva sus mundos. |
| **ONLINE** | Abre los [servidores Java con Microsoft](#online-microsoft) o las [salas de VoxLink](#juego-online-con-voxlink) del modo activo. Con **X / cuadrado / F5** puedes cambiar de cuenta. |
| **AJUSTES** | Abre [**Cuentas**](#perfil-local-o-cuenta-microsoft), elige el **Idioma**, configura el arranque y el renderizado en **Inicio y gráficos**, asigna un aspecto a cada nombre de usuario en **Skins**, configura el [**Chat de voz**](#chat-de-voz) y abre [**Red**](#red-local) para jugar en LAN. |
| **AYUDA** | Consulta las guías de instalación, los controles, los consejos para jugar en grupo y las fichas de las aventuras. |

Para cambiar de modo, abre **MODO DE JUEGO** y recorre las fichas con **Arriba / Abajo**. Los iconos del mando indican los botones disponibles. Si una ficha indica **Sin instalar**, confirma con **A / cruz** o **Intro** y espera a que termine la instalación. Una vez lista, confirma para volver al inicio y elige **JUGAR**. También puedes iniciar directamente una ficha lista con **Start / Options**.

**B / círculo** o **Esc** vuelve a la pantalla anterior. Si estás en la lista de modos, mantienes el modo activo. En la pantalla inicial, sales del lanzador.

| Modo de juego | Ayuda |
| --- | --- |
| ![Ficha de Minecraft clásico con los controles del mando](../interface/modes.jpg) | ![Guía del menú principal](../interface/aide.jpg) |

### Ambiente y controles de la pantalla de inicio

![Ajustes y controles de PlayStation](../interface/ambiance.jpg)

Con **Ajustes → Fondo animado**, en la cabaña se hace de día y de noche. Las luces se reflejan en el lago, sale humo de la chimenea y cambian las estaciones. La animación se mantiene en los ajustes de la pantalla de inicio. Se pausa en los demás menús y se detiene antes de iniciar el juego. Elige **No** para dejar el paisaje fijo.

El lanzador incluye las capas del paisaje en formato PNG. Si el ajuste indica **No disponible**, cierra el lanzador y vuelve a instalar el catálogo para restaurar esos archivos. Se conservará tu selección.

**Ajustes → Música del menú** utiliza mpv al 45 % del volumen. Reproduce las pistas del menú ya instaladas con Minecraft 26.3 y da prioridad a tus archivos personales `.ogg` de `/userdata/saves/minecraft/catalogue/musique/`. El reproductor no descarga música. Si no hay pistas o falta mpv, el lanzador permanece en silencio. La reproducción se detiene antes de iniciar el juego.

Las dos opciones vienen activadas. Confirma o utiliza **Izquierda / Derecha** para cambiar una opción. El lanzador guarda tu elección en este PC.

Los botones que aparecen corresponden al último mando utilizado en los menús del catálogo, incluidos los teclados en pantalla. Si se reconoce un DualSense o DualShock, aparecen los símbolos de PlayStation. Los mandos que se identifican como XInput muestran botones de Xbox, aunque el mando físico sea distinto. Los controles de CLauncher y del juego son independientes.

### Cambiar de idioma

![Selección del idioma en Ajustes](../interface/langue.jpg)

Si es la primera vez, busca «PARAMÈTRES → Langue → Español». Después, abre **AJUSTES → Idioma** y pulsa **A / cruz** o **Intro** para mostrar las opciones. Elige francés (predeterminado), inglés, alemán, español o italiano con **Arriba / Abajo** y confirma de nuevo para guardar. **B / círculo** o **Esc** cancela la selección.

El menú y la ayuda cambian de idioma de inmediato. Al iniciar el juego, el catálogo aplica el idioma elegido a Minecraft, aunque lo hayas cambiado en el juego. Los diálogos, objetivos de los mapas y mods dependen de las traducciones de sus autores. La pantalla de selección de versión de CLauncher 1.0.3 se mantiene en inglés porque solo admite inglés y ruso.

### Primera partida

1. Elige **JUGAR**. Si se abre CLauncher, deja **26.3** y **Fabric**. Elige un nombre de usuario y pulsa **Start**. Puedes desmarcar *Performance Mods* para evitar descargas innecesarias.
2. En **Un jugador**, abre el mundo incluido con la aventura o crea un mundo de supervivencia. Una vez que J1 esté en el mundo, J2, J3 y J4 pulsan **Start** por turnos y eligen un perfil. Con cuatro jugadores, Couchcraft divide la pantalla en cuatro vistas.
3. Para volver a EmulationStation, guarda y sal del mundo. En el menú principal de Minecraft elige **Salir del juego**. CLauncher se cierra automáticamente tras una salida normal. También puedes usar **Hotkey + Start**.

### Bloqueo al guardar el mundo

Deja el juego abierto y evita pulsar repetidamente **Hotkey + Start**. La supervisión es automática en los mundos abiertos en este PC, en solitario, en pantalla dividida o como anfitrión de LAN o VoxLink. Funciona tanto con el inicio directo como con CLauncher. Si te unes al mundo de otro PC, la supervisión no se aplica a ese mundo.

1. El lanzador identifica el mundo a partir del archivo `session.lock` que ha abierto el servidor integrado de la sesión. Nunca elige una partida por su fecha. Una pausa o la vuelta al menú no bastan para activar el cierre.
2. Si el proceso de salida parece bloqueado durante 60 segundos, guarda un diagnóstico local. Mientras el servidor o los archivos del mundo sigan abiertos, se limita al diagnóstico. Si no hay una solicitud de cierre en curso, espera a que dos trazas de Java coincidan en que el renderizado se ha bloqueado durante la desconexión.
3. Comprueba que no haya actividad durante 15 segundos, bloquea el mundo ya liberado para evitar cambios y copia sus archivos salvo `session.lock`. Comprueba la copia byte a byte, la descompresión de `level.dat` y varios indicadores de estructura. Deja al menos 1 GiB libre. Si detecta un error al guardar, una escritura, la falta de algún archivo o dudas sobre la máquina virtual de Java (JVM), cancela la intervención.
4. El lanzador primero pide a Java que se cierre y le da 30 segundos. Si una solicitud anterior sigue bloqueada, evita repetirla. Solo fuerza el cierre de esa JVM tras confirmar el bloqueo y volver a comprobar la inactividad, el mundo y la copia. El proceso puede durar más de dos minutos. La copia protege lo que se ha escrito en disco. Puedes perder el progreso que solo estuviera en memoria.

Las copias se guardan en `/userdata/saves/minecraft/catalogue/sauvegardes/secours-…/saves/<monde>/`. Se mantienen separadas de las partidas y nunca se restauran ni se borran automáticamente. La próxima vez que inicies el juego, comprueba el mundo original antes de restaurar nada.

La próxima vez que abras el lanzador, entra en **AYUDA → Solución de problemas**. Si se ha registrado una incidencia, verás su fecha, la intervención del lanzador y la ruta de la copia, si la hay. Para consultar el informe filtrado por SSH, utiliza el siguiente comando. El informe se conserva entre sesiones y puede estar vacío si no se ha detectado ningún problema.

```bash
tail -40 /userdata/system/minecraft-couchcraft/diagnostic-sortie.log
```

Si la pantalla sigue bloqueada y el lanzador no interviene, también puedes solicitar una traza durante el bloqueo antes de pulsar **Hotkey + Start**. Este comando no cierra el juego. Comparte únicamente la salida filtrada y conserva el registro original `game.log` en tu PC.

```bash
python3 /userdata/system/minecraft-couchcraft/bibliotheque/diagnostic_sortie.py --trace
```

### Perfil local o cuenta Microsoft

Abre **AJUSTES → Cuentas**. El **Perfil local** está activo por defecto. Utiliza tu nombre de CLauncher cuando eliges **JUGAR** o alojas una partida. Para unirte a una partida, puedes elegir un nombre de invitado común para LAN y Online.

**Puedes iniciar sesión directamente mediante un código QR.** El lanzador incluye el identificador público de la aplicación y comprueba el acceso a Minecraft Java Edition y el perfil Java de la cuenta. El archivo opcional `microsoft-client-id.txt` tiene prioridad si existe. Consulta [COMPTES.md (FR)](../COMPTES.md) para más información.

1. **Elige tu modo.** En **MODO DE JUEGO**, instala la ficha que quieras si es necesario y selecciónala. Puedes iniciar sesión con Microsoft antes de tu primera partida.
2. **Abre Ajustes → Cuentas → Cuenta Microsoft.** En tu ordenador personal, elige **Recordar sesión → En este PC** y confirma si quieres que aparezca tu cuenta en el próximo arranque. En un PC compartido, deja **Esta vez**. Confirma **Entrar con código QR**.
3. **Escanea el código QR** con el móvil o abre la dirección indicada en un navegador. El QR solo contiene la dirección de Microsoft. En la página de Microsoft, introduce el código que aparece junto al QR, comprueba la cuenta y la aplicación y confirma. Utiliza exclusivamente un código que acabes de solicitar en ese PC. Mantenlo en secreto.
4. **Vuelve a la TV.** Cuando el lanzador recibe tu autorización, las comprobaciones de Xbox, Minecraft, acceso a Java y perfil sustituyen al QR. El resumen muestra tu nombre de Java, el estado de la conexión y cuánto tiempo se guardará tu sesión. Confirma **Continuar** para volver a los ajustes y elige **JUGAR**, **Jugar como invitado en LAN** u **ONLINE**. Tu nombre de Java sustituye al del invitado mientras la cuenta Microsoft esté activa. Cada PC de una misma partida debe utilizar una identidad distinta.

**Recuperar tu progreso.** Minecraft identifica a cada jugador por un identificador único (UUID). Si pasas del perfil local a la cuenta Microsoft, puede aparecer otro inventario en el mismo mundo, incluso con el mismo nombre de usuario. Para recuperar el anterior, utiliza el mismo perfil y las mismas condiciones de conexión que en tu primera visita.

**Recuperar tu cuenta.** Si tu nombre de Java ya aparece, puedes cambiar la duración directamente en **Ajustes → Cuentas → Recordar sesión** sin volver a escanear el QR. La duración elegida se muestra junto a **Recordar sesión**.

| Opción | Al cerrar el lanzador | Al reiniciar Batocera |
| --- | --- | --- |
| Esta vez (predeterminada) | Requiere iniciar sesión | Requiere iniciar sesión |
| Hasta reiniciar | Se conserva la cuenta | Requiere iniciar sesión |
| En este PC (con confirmación) | Se conserva la cuenta | Se conserva la cuenta |

Con **En este PC**, el lanzador muestra **Cuenta guardada** tras reiniciar. Comprueba y renueva la sesión al iniciar el juego. Si Microsoft te pide que vuelvas a iniciar sesión, utiliza **Cerrar sesión y olvidar** y vuelve a entrar con el QR. Cualquiera que inicie Minecraft en este PC puede utilizar una cuenta guardada. Comprueba la duración indicada en el resumen. Si Microsoft no permite renovar la sesión, el lanzador indica **Esta vez**. Consulta [las condiciones de almacenamiento (FR)](../COMPTES.md#données-de-connexion).

**Salir o cambiar de cuenta.** Al volver a **Perfil local**, se conserva la cuenta Microsoft durante el plazo elegido. Selecciona de nuevo **Cuenta Microsoft** para utilizarla. Para eliminarla de este PC, elige **Cerrar sesión y olvidar** y confirma. Tus mundos se conservan. A continuación, puedes iniciar sesión con otra cuenta.

### Red local

![Pantalla Red con un ejemplo de dirección local y puerto fijo](../interface/reseau.jpg)

En la misma red, selecciona la misma ficha con las mismas versiones y mods en cada PC. Comprueba el modo que aparece en la pantalla inicial y abre **Ajustes → Red**. El lanzador prepara los archivos que faltan al iniciar la partida en cada PC.

1. **En el PC anfitrión**, activa **Abrir en LAN automáticamente**. Anota la dirección que aparece bajo **IP local de este PC**. Si aparecen varias, elige la de la red que compartes con el invitado.
2. En **Puerto LAN**, pulsa **Izquierda / Derecha** para elegir **Auto** o **Fijo**. En modo fijo, deja el puerto sugerido, `25565`, o pulsa **A** para introducir otro número entre `1024` y `65535`. Guarda con **Start / F8**.
3. Elige **JUGAR** y abre tu mundo en **Un jugador**. En modo **Auto**, consulta en el chat el puerto asignado a esta partida.
4. **En el PC invitado**, abre **Ajustes → Red**. Si utilizas un perfil local, elige un **Nombre del invitado** distinto al de los demás jugadores. Con Microsoft, el juego utiliza tu nombre de Java. Selecciona **Jugar como invitado en LAN** para abrir el modo activo. En Minecraft, elige **Multijugador** y después el mundo del anfitrión.
5. Si el mundo no aparece, elige **Conexión directa** e introduce la dirección IP del anfitrión seguida del puerto, por ejemplo, `192.168.1.20:25565`. Sustituye ambos valores por los del PC anfitrión.

El lanzador adopta inicialmente el estado del mod LAN instalado. Desactiva **Abrir en LAN automáticamente** y guarda con **Start / F8** para que tus mundos dejen de compartirse automáticamente en la red. Esta opción se aplica a todos los modos sin cambiar el nombre de ningún archivo. Puedes seguir uniéndote a partidas. Para alojar una sala de VoxLink, vuelve a activar la opción.

Si el puerto fijo está ocupado, el juego avisa de que no ha podido compartir el mundo. Vuelve a **Auto** o elige otro número antes de volver a iniciar el juego. **X / F5** actualiza las direcciones que aparecen tras un cambio de conexión.

### Online Microsoft

1. **Elige tu modo.** Para la primera prueba, selecciona **Minecraft clásico**. En un servidor remoto, el mundo y las reglas de juego los determina el servidor. Comprueba que admita el cliente Java 26.3 y los mods de tu perfil.
2. **Abre ONLINE → Online Microsoft** y confirma **Entrar con código QR** si aún no has iniciado sesión. Si ya tienes una cuenta guardada, selecciónala. El perfil activo aparece en la parte superior de la pantalla. Puedes volver al perfil local en cualquier momento con **X / cuadrado / F5 → Perfil local**.
3. **Comprueba tu nombre de Java** en el resumen después de iniciar sesión mediante el QR y confirma **Continuar**. De vuelta en **Online Microsoft**, elige **Ver servidores**. El lanzador abre Minecraft con el perfil verificado. Acepta los avisos del juego si deseas continuar. Si el juego se queda en la pantalla de título, elige **Jugar online** con Omega o **Multijugador** en el modo clásico. Se abre la lista sin conectarte automáticamente a ningún servidor.
4. **Elige un servidor o añade su dirección.** [Omega](https://github.com/Darknior/CouchcraftOmegaIris/blob/lab-v0.4.4/docs/network/README.md) ofrece filtros por idioma o país, favoritos e historial. Los administradores de los servidores pueden ver tu dirección IP cuando se realizan consultas. En caso de duda, deja los paquetes de recursos configurados para que se te pregunte antes de descargarlos.

**Un jugador por PC en los servidores de Internet.** Solo entra el jugador que ha iniciado sesión. Los mandos adicionales no crean nuevas sesiones de Microsoft. Se aplican los permisos de multijugador de la cuenta. No te inscribes en ninguna sala de VoxLink. No se ha probado el acceso a Realms.

Si falla el inicio de sesión, la fase y el motivo permanecen en pantalla. Si no se confirma el acceso a Java, comprueba que la misma cuenta abra Minecraft Java Edition desde el lanzador oficial. Elige **Reintentar** o **Volver**. Para pedir ayuda, indica [la fase y el mensaje (FR)](../COMPTES.md#si-la-connexion-sarrête-après-laccord-microsoft) sin compartir el QR, códigos de inicio de sesión ni tokens.

Si caduca la sesión de Microsoft, el lanzador nunca cambia automáticamente a un nombre local. Para cambiar de cuenta, abre **Cuentas → Cerrar sesión y olvidar**. El [módulo de navegación (FR)](../bridge/servers/README.md) solo se carga para este tipo de inicio.

### Juego online con VoxLink

![Menú de salas de VoxLink en Minecraft clásico](../interface/online.jpg)

**ONLINE → Online VoxLink** utiliza [VoxLink Fabric 1.2.4](https://modrinth.com/mod/voxlink/version/1yxkyz6M) para Minecraft Java 26.3. **JUGAR** y las partidas LAN habituales funcionan de forma independiente. Para empezar, prueba una sala privada con un mundo de prueba. No necesitas configurar la redirección de puertos en el rúter.

**Actualizar desde la versión CLI** · Cierra Minecraft y CLauncher y actualiza el port en cada PC. Vuelve a crear la sala desde **ONLINE → Online VoxLink** y utiliza el nuevo código. Se conservan tus mundos, nombre de invitado, ajustes y favoritos. Los códigos anteriores pueden haber caducado. El ejecutable antiguo puede seguir en la caché, pero el lanzador ya no lo utiliza.

1. **En cada PC**, instala la misma versión del catálogo. En **MODO DE JUEGO**, elige la misma ficha con **A** o **Intro**. En **Supervivencia a la carta**, marca las mismas actividades.
2. **Comprueba el perfil activo** en **Ajustes → Cuentas** y elige **ONLINE → Online VoxLink**. Incluso en una campaña nueva, el lanzador prepara los archivos e inicia directamente Minecraft con ese perfil. En el PC anfitrión, mantén activada la opción [Abrir en LAN automáticamente](#red-local) en **Ajustes → Red**.
3. **En el PC anfitrión**, abre **Crear una sala**, dale un nombre de hasta 11 caracteres y ajusta **Máximo de PC**, incluido el anfitrión. Es preferible elegir **Privada** con contraseña en una red local de confianza. Para exigir una sesión verificada a los invitados, deja **Perfiles locales de VoxLink** en **No**. Para admitir también a amigos de confianza con un perfil local, elige **Sí**. Si la sala es pública o aceptas perfiles locales, la opción predeterminada es **Cancelar**. Lee el aviso, baja hasta **Publicar y jugar** o **Permitir y jugar** y confirma. En **Un jugador**, abre el mundo que quieras compartir o la partida guardada de la campaña. Pasa a tus amigos el **código de seis caracteres** que aparece en el chat y la contraseña, si la hay.
4. **En el PC invitado**, abre **Unirse con código** o elige una sala en **Salas públicas** o **Favoritos e historial**. Introduce la contraseña si hace falta, comprueba el **Nombre del invitado** o tu nombre de Minecraft Java y confirma **Unirse**. En cuanto Minecraft llega a la pantalla de título, el mod abre su pantalla de conexión e intenta entrar en la sala. Si Minecraft te pide configurar algo durante el primer inicio, completa el proceso para llegar a la pantalla de título. La partida se guarda en el PC anfitrión.
5. **Para dejar de compartir la partida**, el anfitrión guarda el mundo y sale de él. Si abres otro mundo en la misma sesión, no se crea una nueva sala. Para compartirlo, sal de Minecraft y vuelve a entrar en **ONLINE → Online VoxLink**.

Si vuelves al formulario y ves **No se pudo iniciar Minecraft**, lee el motivo arriba a la derecha. Si falló la descarga o el guardado, comprueba la conexión y el espacio disponible y vuelve a intentarlo con **Start / Options**. Los campos conservan los datos introducidos.

La elección de la cuenta y las reglas de acceso a tu sala son independientes. **Perfiles locales de VoxLink** vuelve a **No** al crear cualquier sala, privada o pública. Si eliges **Sí**, la opción solo se aplica al mundo compartido durante esa sesión, incluidas las conexiones LAN directas. La contraseña solo protege el acceso por VoxLink. Minecraft no comprueba a quién pertenece un nombre local. Otro jugador podría utilizar tu nombre y acceder a tu inventario. Evita esta opción con desconocidos.

![Elección del nombre de invitado para entrar en una sala](../interface/invite.jpg)

Con **Perfil local**, el lanzador propone tu nombre local personalizado o uno como `Invite_A4B2C7` si sigues usando `Joueur1`. Elige un nombre de 1 a 16 caracteres entre `A–Z`, `a–z`, `0–9` y `_`. Este PC recuerda un único nombre de invitado para todos los modos, tanto en **Online** como en **Jugar como invitado en LAN**. Después puedes asignarle un aspecto en **Ajustes → Skins**. CLauncher, **JUGAR** y las partidas que alojes conservan tu nombre local.

En un campo de texto, **A / cruz** abre el teclado del menú Online. Usa la cruceta para elegir una tecla, **A / cruz** para escribir, **X / cuadrado** para borrar un carácter, **Start / Options** para confirmar el texto y **B / círculo** para cancelar.

| Si quieres… | Pasos que debes seguir |
| --- | --- |
| Encontrar una partida | Elige el mismo modo que el anfitrión antes de abrir **Online → Online VoxLink → Salas públicas**. La lista muestra las salas compatibles con este perfil en Minecraft 26.3 Fabric. Si está vacía, el lanzador repite la búsqueda hasta seis veces a intervalos de diez segundos. **X / F5** vuelve a buscar. |
| Localizar una sala que no aparece | En el PC anfitrión, comprueba que hayas elegido **Pública** sin contraseña y confirmado con **Publicar y jugar**. Abre el mundo en **Un jugador**. En cuanto aparezca el código en el chat, el invitado puede usar **Online → Online VoxLink → Unirse con código**, aunque la lista esté vacía. |
| Volver a una sala | En **Favoritos e historial**, pulsa **X / cuadrado** para añadir o quitar un favorito. Los códigos se guardan en este PC sin las contraseñas. Pueden caducar, incluso en los favoritos. Si ocurre, pide un código nuevo al anfitrión. |
| Resolver el error «Nombre en uso» | Con Microsoft, comprueba que cada PC use un perfil de Java distinto. Con un perfil local, cambia el **Nombre del invitado** en **Online** o **Ajustes → Red**. Elige un nombre diferente al del anfitrión y al de todos los demás jugadores, incluidos los que comparten pantalla. Para recuperar tu inventario en un mundo que ya has visitado, usa exactamente el nombre anterior y respeta las mayúsculas. |
| Resolver el error «Sesión no válida» | Si la sala exige una sesión verificada, utiliza [**Cuenta Microsoft**](#perfil-local-o-cuenta-microsoft). Si ya la utilizas, cierra la sesión y vuelve a entrar. Para admitir amigos de confianza con perfiles locales, el anfitrión puede volver a crear la sala con **Perfiles locales de VoxLink → Sí** y comunicar el nuevo código. |
| Hacer visible una partida en VoxLink | Deja en blanco el campo **Contraseña**, cambia **Visibilidad** a **Pública** y confirma con **Publicar y jugar**. Si introduces una contraseña, la sala pasa a ser privada automáticamente. Antes de iniciar la partida, el lanzador guarda una copia de los mundos del perfil en `/userdata/saves/minecraft/catalogue/sauvegardes/`. Deja suficiente espacio libre. Los mundos que crees después no estarán en esa copia. |
| Resolver una incompatibilidad de perfil | Comprueba la ficha y las versiones en cada PC, actualiza el perfil si es necesario con **X / F5** y vuelve a intentarlo en **Online VoxLink**. VoxLink no instala mods del anfitrión. Revisa por separado los mods personales y los archivos importados. |

**Máximo de PC cuenta los equipos.** Couchcraft permite dividir la pantalla en el PC anfitrión. Cada PC invitado aporta un solo jugador. Los límites de los mapas cuentan a todas las personas, incluidas las que comparten pantalla. Anaglyph requiere dos jugadores en total. Les lettres de minuit y La boussole des brumes exigen exactamente cuatro participantes. Queda por comprobar en Batocera la combinación de pantalla dividida y juego por Internet.

**Acceso y privacidad.** Las salas privadas no aparecen en el directorio. Añade una contraseña exclusiva para la partida. Un desconocido puede modificar un mundo público. El código que se muestra en el chat puede aparecer en los registros locales de Minecraft. Ocúltalo antes de compartirlos.

Al iniciar Online VoxLink por primera vez, el port descarga el JAR oficial de VoxLink y añade Fabric API si falta en el perfil activo. Verifica el tamaño, la huella SHA-512 y los metadatos de las descargas. Los JAR se guardan en caché, fuera de las carpetas `mods` personales. Si ya has instalado VoxLink a mano, retira tu copia antes de iniciar Online. Las salas públicas se consultan en el directorio HTTPS de VoxLink. El [puente de Fabric (FR)](../bridge/README.md) transmite la solicitud al mod en Minecraft. La contraseña que introduzcas en el lanzador no aparecerá en los argumentos de Java ni en el historial.

VoxLink es un servicio de terceros. La calidad de la conexión depende de las redes y de la disponibilidad del servicio. El servicio y los participantes pueden ver tu dirección IP. El lanzador desactiva el UPnP automático, la retransmisión para otros jugadores, el envío automático de registros, la búsqueda de actualizaciones de VoxLink, la publicación de la lista de mods y su comprobación al conectarse. Es posible que se utilice un servidor de retransmisión TURN. Online mantiene las reglas de acceso a Minecraft.

### Chat de voz

![Ajustes predeterminados del chat de voz](../interface/vocal.jpg)

El chat de voz está **desactivado por defecto**. Para hablar entre dos PC, actualiza el lanzador en ambos. En pantalla dividida, los jugadores del mismo PC comparten **un micrófono y una voz**. Para jugar en el sofá, el modo **Grupo** permite seguir hablando aunque los personajes se alejen.

1. En el anfitrión y en cada PC que participe en la conversación, abre **Ajustes → Chat de voz** y selecciona **Activado**. Los ajustes se aplicarán a todos los modos en la próxima partida.
2. Elige el **Micrófono** con Izquierda y Derecha. **X / F5** actualiza la lista. En **Probar micrófono**, confirma con **A / Intro** y habla durante cinco segundos. El indicador mide el nivel en este PC sin guardar ni transmitir el sonido. Si se ha desconectado el micrófono elegido, conéctalo de nuevo o selecciona otra entrada antes de jugar.
3. En el anfitrión, selecciona **Conversación → Proximidad** para oír a los personajes cercanos o **Grupo** para reunir a los participantes en un grupo temporal sin importar la distancia.
4. Guarda con **Start / F8** en cada PC. Al activarlo por primera vez, el lanzador descarga [Simple Voice Chat 2.6.28 para Fabric 26.3](https://modrinth.com/plugin/simple-voice-chat/version/6mgv79ZZ) y comprueba su huella SHA-512. El mod se guarda en caché para las próximas partidas.
5. Para hablar en una sala, entra en **Online → Online VoxLink** y elige el mismo modo de juego en ambos PC. Las salas con voz llevan la indicación **Chat de voz** en la lista. Un invitado que deje la voz desactivada también puede entrar en el mundo. Si compartís red, utiliza la LAN habitual.

| Ajuste | Uso durante la partida |
| --- | --- |
| **Pulsar para hablar** | Por defecto, mantén pulsados **Hotkey + L3** (clic en el stick izquierdo) mientras hablas. Suéltalos para dejar de transmitir. |
| **Por voz** | El sonido de la habitación puede transmitirse en cuanto supere el umbral. Pulsa el atajo para silenciar o reactivar el micrófono durante la partida. Si mantienes este modo, la detección vuelve a activarse en cada inicio. |
| **Atajo del mando** | Elige Hotkey con L3, R3, L2 o R2. Si desactivas el atajo, asigna una tecla en los controles de Minecraft para hablar en modo manual. |
| **Sensibilidad** | Empieza con el 60 % en modo automático. Sube el valor si se corta el principio de las frases o bájalo si el ruido de la habitación activa el micrófono. |
| **Volumen de voz** | Ajusta el volumen de los demás jugadores, independientemente de la sensibilidad de tu micrófono. |

Los ajustes se guardan en `/userdata/saves/minecraft/catalogue/vocal.json`. El lanzador conserva el mod y su configuración en `/userdata/system/minecraft-couchcraft/vocal/`. Solo carga el mod y el [puente de voz (FR)](../bridge/voice/README.md) cuando activas el chat de voz. Si ya has instalado Simple Voice Chat a mano en la carpeta `mods` clásica, evita duplicados retirando tu copia o dejando desactivada la voz del lanzador.

**Con VoxLink**, activa la voz en ambos PC para hablar. El transporte UDP del mod usa el puerto **24454**. Si ya está en uso, cierra la partida que lo ocupa o desactiva la voz. No necesitas configurar redirecciones de puertos adicionales en el rúter. El servidor LAN del anfitrión sigue accesible en su red. Una conexión saturada o un servidor de retransmisión lejano pueden causar retrasos en la voz.

### Omitir la pantalla de versiones de CLauncher

Este ajuste se aplica a **JUGAR** con **perfil local**. Si hay una cuenta Microsoft activa, si juegas como invitado en LAN o si utilizas alguno de los dos servicios Online, el inicio siempre es directo.

Desde la pantalla principal, abre **AJUSTES → Inicio y gráficos** o pulsa **L3**, **R3** o **F6**. En la primera línea, pulsa **Derecha** para elegir **Inicio directo → Sí**. Confirma con **A / cruz** o **Intro** y elige **JUGAR** en la pantalla principal.

El catálogo sigue disponible para elegir tu perfil, tus skins y tus gráficos. El inicio directo está desactivado por defecto y el ajuste se aplica a todas las fichas. Para cambiar el nombre local o la memoria en CLauncher, vuelve a **No**. Puedes cambiar el **Nombre del invitado** directamente en **Online**.

Si has conservado esa pantalla, el port prepara Minecraft y Fabric antes de abrir CLauncher. Comprueba tu nombre de usuario, deja **26.3** y **Fabric** y pulsa **Start** o **Play**. El cierre automático espera a que el juego termine normalmente para que Minecraft tenga tiempo de guardar el mundo.

### Controles del catálogo

| En el catálogo | Mando Xbox / PlayStation | Teclado |
| --- | --- | --- |
| Recorrer el menú o las fichas | Arriba o abajo | ↑ o ↓ |
| Confirmar una opción, instalar o elegir un modo | A / cruz | Intro |
| Lanzar el modo activo desde JUGAR | A / cruz o Start / Options | Intro |
| Iniciar una ficha lista sin volver a la pantalla de inicio | Start / Options | — |
| Cambiar el filtro de jugadores | Hotkey + Select, o Hotkey + RB / R1 si Select es Hotkey | F4 o Tab |
| Abrir la guía desde la pantalla de inicio | AYUDA | F3 |
| Abrir la guía de la ficha en pantalla | Izquierda | ← o F3 |
| Desplazarse por la descripción | Derecha | → o Av Pág |
| Cambiar de sección en la guía | Arriba o abajo | ↑ o ↓ |
| Seguir leyendo o retroceder en la guía | Derecha o izquierda | → o ← |
| Elegir skins desde el inicio o Ajustes | LB / L1 | F1 |
| Abrir la cuadrícula sobre un nombre o elegir la skin mostrada | A / cruz | Intro |
| Cambiar de página en la cuadrícula de skins | LB y RB / L1 y R1 | F1 y F2 |
| Ir al siguiente paquete en la cuadrícula | X / cuadrado | F5 |
| Ir al siguiente paquete en la lista de nombres | RB / R1 | F2 |
| Guardar los aspectos en este PC desde la lista de nombres | Start / Options | F8 |
| Abrir la confirmación de envío desde la línea Microsoft, fuera de la cuadrícula | X / cuadrado | F5 |
| Abrir Inicio y gráficos desde la pantalla principal o Ajustes | Clic en L3 o R3 | F6 |
| Ampliar la vista previa del ajuste gráfico seleccionado | Y / triángulo | F2 |
| Ajustar el cuerpo en primera persona o el relieve por jugador | Y / triángulo | F2 |
| Comparar valores en la vista previa sin aplicarlos | Izquierda o derecha | ← o → |
| Guardar los ajustes de Red o Chat de voz | Start / Options | F8 |
| Restablecer solo el renderizado en Inicio y gráficos | X / cuadrado y después A / cruz | F5 y después Intro |
| Comprobar y actualizar el perfil | X / cuadrado | F5 |
| Retirar las extensiones del perfil | Y / triángulo | Supr |
| Cancelar, volver o salir desde la pantalla principal | B / círculo | Esc |

El menú también admite el ratón. Si GTK 3 no está disponible, se utiliza el inicio clásico.

El catálogo incluye el fondo y la fuente [Jersey 10](../interface/OFL.txt). El lanzador lee el logotipo del juego instalado en tu equipo. Si no lo encuentra, muestra el título pixelado que aparece en la captura.

### Supervivencia a la carta

¿Quieres explorar y cocinar en el mismo mundo? Abre **MODO DE JUEGO → Supervivencia a la carta**. Las opciones de granja y mazmorras ya están marcadas.

| Actividad | Extensión | Primeros pasos |
| --- | --- | --- |
| Cocina y huerto | Farmer’s Delight Refabricated | Siembra tus primeros cultivos y prepara una comida. |
| Mazmorras y tabernas | Dungeons and Taverns | Busca una taberna y a su cartógrafo. |
| Nuevos paisajes | Terralith | Explora las montañas y los nuevos biomas. |
| Objetivos por cumplir | BlazeandCave’s Advancements | Abre **Progresos** para elegir un desafío. Los textos están en inglés. |

1. Muévete con **Arriba / Abajo**. **A / cruz** o **Intro** marca o desmarca una actividad. Elige al menos una.
2. Pulsa **Start** o baja hasta el botón de confirmación. El lanzador prepara los mods en conjunto y te devuelve a la ficha correspondiente.
3. Selecciona la ficha con **A** y elige **JUGAR**. Si se abre CLauncher, pulsa **Start**. En **Un jugador**, crea un mundo de supervivencia. Una vez que J1 entra en el mundo, los invitados se unen con **Start**.

**Continuar una partida.** Cada una de las 15 combinaciones tiene sus propios mundos. Selecciona la ficha ya instalada o vuelve a marcar las mismas actividades en cualquier orden. Si eliges una sola actividad, recuperas su ficha original y sus partidas anteriores. Al añadir o quitar una actividad se abre otra selección. En LAN, prepara la misma combinación en cada equipo.

Fabric carga los mods al iniciar el juego. Quitar un mod que añade bloques o modifica la generación del terreno puede dejar un mundo inutilizable. Para cambiar las actividades, sal de Minecraft y vuelve al catálogo. Las campañas tienen reglas propias y se mantienen separadas.

### Elegir skins

**Si tienes una cuenta Microsoft activa**, ve a **Ajustes → Skins**. En la fila **Microsoft** de J1, comprueba tu nombre de usuario de Java, abre la cuadrícula con **A / cruz** o **Intro** y elige un traje. Los demás perfiles conservan sus propios ajustes, aunque tu nombre de usuario de CLauncher sea el mismo.

| ¿Dónde quieres usar esta skin? | Al volver a la fila Microsoft de J1 |
| --- | --- |
| Solo en esta Batocera | Confirma **Aplicar en local** con **Start / Options** o **F8**. Los jugadores en pantalla dividida verán tu traje. Tu perfil de Java se mantiene intacto. |
| En todos tus dispositivos y en los servidores que muestran las skins oficiales | Pulsa **X / cuadrado** o **F5** para abrir **Perfil de Java**. Comprueba la vista previa y el nombre de usuario. Elige el tipo de brazos con **Izquierda / Derecha**. La opción predeterminada es **Cancelar**. Selecciona **Enviar** con **Arriba / Abajo** y confirma con **A / cruz** o **Intro**. |

Guarda el PNG de tu skin anterior por si quieres volver a usarla. **Enviar** modifica el perfil de Java y conserva los ajustes locales. El cambio puede tardar un poco en verse. [Más información sobre el envío (FR)](../COMPTES.md#changer-le-skin-de-j1)

**Para ver la skin oficial en esta Batocera**, abre la cuadrícula de J1, elige la primera casilla, **Skin de la cuenta**, y luego **Aplicar en local**. Es la opción predeterminada. Si habías elegido un traje local, puede ocultar tu nueva skin hasta que vuelvas a seleccionar esta casilla.

#### Elegir los trajes locales de los jugadores

Las skins cambian el aspecto de tu personaje. Las texturas cambian el del mundo. En este PC, **cada nombre de usuario conserva su traje en todos los modos**. Tras la actualización, el lanzador recupera el vestuario de Minecraft clásico. Si no tenías ninguno, utiliza el más reciente de los modos instalados. Los archivos antiguos se mantienen en su sitio.

1. Abre **AJUSTES → Skins** o pulsa **LB / L1** o **F1** en la pantalla de inicio o en **AJUSTES**. El primer nombre de usuario ya está seleccionado. Elige al jugador con **Arriba / Abajo** y abre la cuadrícula con **A / cruz** o **Intro**.
2. Usa la cruceta o las flechas del teclado para recorrer las **24 vistas previas por página** (8 columnas × 3 filas). Cambia de página con **LB / RB** en Xbox, **L1 / R1** en PlayStation o **F1 / F2** en el teclado. **X / cuadrado** o **F5** pasa al siguiente pack.
3. Pulsa **A / cruz** o **Intro** para elegir el traje, activar las skins y volver a la lista. **B / círculo** o **Esc** cierra la cuadrícula sin cambiar el traje. Repite los pasos con los demás jugadores.
4. En la lista de nombres de usuario, pulsa **Start / Options** o **F8** para guardar las elecciones locales de todos los jugadores. **B / círculo** o **Esc** descarta los cambios locales sin guardar. Al activar las skins por primera vez, se descarga CustomSkinLoader.
5. Elige **JUGAR** en la pantalla de inicio y pulsa **Start** si se abre CLauncher. Cada invitado debe elegir el nombre de usuario correcto al unirse a la partida. Una vez en el mundo, pulsa **Arriba en la cruceta** o **F5** para ver a tu personaje de espaldas y otra vez para verlo de frente. Una tercera pulsación recupera la vista habitual.

**Selección rápida sin abrir la cuadrícula** — Sobre un nombre de usuario, **Izquierda / Derecha** cambia el traje y **RB / R1** o **F2** pasa al siguiente pack. En la fila que hay encima del primer nombre, **Izquierda / Derecha** activa o desactiva las skins de todos los jugadores.

El catálogo ofrece **147 modelos en 14 colecciones**. El lanzador instala directamente 129 skins. El vestuario conserva tus elecciones anteriores y tus PNG personales. Para cambiar de Mario a Spider-Man, selecciona el nombre de usuario que lleva la skin de Mario y pulsa **R1 / F2** una vez.

| Colección incluida | Skins |
| --- | --- |
| Videojuegos | Mario, Bowser, Link, Yoshi, Zelda, Toad, Wario, Waluigi, Shy Guy, Donkey Kong, Samus Aran, Mega Man, Sonic, Reimu Hakurei, Ayano Aishi, Yuri (DDLC), Link con escudo, Link de azul |
| Cómics | Spider-Man, Batman, Iron Man, Captain America, Deadpool, Groot, Joker, Miles Morales, Loki, Venom, Cíclope, Wolverine, Captain America 2 |
| Manga y juegos | Goku Super Saiyan, Luffy, Ash, Yoshi retro, Jinete, Mago celeste, Hu Tao, Son Goku, Naruto Uzumaki, Itachi Uchiha, Roronoa Zoro, Zenitsu Agatsuma, Ayanokoji, Escolar de rojo, Traje escarlata, Saber con armadura |
| Dibujos animados | Homer Simpson, Taz, Winnie, Minion, Rick Sanchez, Peter Griffin |
| Aventura | Stormtrooper, Pirata esqueleto, Aviador, Zombie, Herobrine elegante, Armadura de cuero, Rana pirata, Ghostface, Capitán pirata, Rey del Nether, Soldado con máscara, Herrero, Leñador, Sombra dorada, Explorador, Héroe con capa, Zorro mago, Viejo sabio, Sabio con toga, Máscara nocturna, Oficial de caqui |
| Animales y fiestas | Papá Noel, Elfa navideña, Pingüino navideño, Ronald, Panda gigante, Doge, Neko, Neko rosa, Muñeco de nieve, Gorila, Gato negro, Pingüino con bufanda, Pato navideño, Grinch, Steve navideño, Bufanda gris, Gorro navideño, Mono con gafas |
| Estilos | Chaqueta roja, Rosa pastel, Gentleman, Corbata roja, Cadena de oro, Awesome Boy, Galaxy Girl, GamerFleet, Jazzghost, Jenny Belle, Verity, Pajarita, Vestido rosa, Cárdigan beige, Pelo rosa, Delantal negro, Chaqueta crema |
| Curiosidades | Gato con traje, Zombi pollo, Zorro elegante, Pijama de zorro, Zombi rosa, Steve con toga, Calabaza, Pato piloto, Steve pollo, Agente Pollo |
| Moda urbana | Traje negro, Sudadera azul, Gafas oscuras, Camiseta blanca, Sudadera araña, Estilo gótico, Creeper neón, Traje naranja, Trenzas verdes, Portugal n.º 7 |

Si ya has copiado `Skins-26.zip`, puedes dejarlo en su sitio. El vestuario oculta los duplicados conocidos de los ZIP y conserva el traje que ya lleva cada jugador. Si quieres guardar una variante por separado, añade su PNG a `skins/mes-skins/`.

La primera vez que abras el vestuario, descargará los 18 PNG restantes de sus autores, los verificará y los guardará en caché. **Clásicos**, **Fantasía** y **Agentes** utilizan las creaciones de [Alexander Tkachev](https://github.com/sasha-tkachev/minecraft-skins) y el [ingeniero de Melanie Meier](https://github.com/MelanieMeier/minecraft-wardrobe). **Animales** y **Ciudad** proceden de [SkinStash](https://handmadeskins.com/about/). El lanzador carga los trajes con [CustomSkinLoader](https://modrinth.com/mod/customskinloader).

**Añadir tus propios modelos.** Copia tu pack sin descomprimirlo en `/userdata/saves/minecraft/skins.zip`. También puedes copiar PNG o varios ZIP en `/userdata/saves/minecraft/skins/mes-skins/`. Se admiten los PNG de Java de 64 × 64 y los antiguos de 64 × 32. Vuelve a abrir el selector. Cada colección toma el nombre de su ZIP y `skins.zip` aparece como **Mi pack**.

Los archivos antiguos `/userdata/saves/minecraft/skins/<pseudo>.png` siguen disponibles en **PNG personal**. El lanzador guarda copias de los archivos seleccionados en `catalogue/vestiaire/` sin modificar los originales. Si cambias de nombre de usuario en CLauncher o añades un invitado durante la partida, cierra el juego y vuelve a abrir el vestuario para elegir su traje. Cada PC usa sus propios archivos.

### Personajes 3D

Esta opción experimental utiliza [Better Player Model 1.1.6](https://github.com/Zhop0rez/BetterPlayerModel/releases/tag/v1.1.6) para Fabric 26.3. El vestuario ofrece **34 modelos desde la instalación** (cuatro creaciones del proyecto y 30 modelos YSM) y **22 personajes adicionales** en **Wine Fox & Friends**. La cuadrícula y la vista previa ampliada muestran cada personaje de cuerpo entero en una pose fija, sin efectos de shaders.

| Caballero | Montaraz | Mago | Explorador |
| --- | --- | --- | --- |
| ![Caballero](../modeles-3d/chevalier.png) | ![Montaraz](../modeles-3d/rodeuse.png) | ![Mago](../modeles-3d/mage.png) | ![Explorador](../modeles-3d/explorateur.png) |

1. En **Ajustes → Skins**, abre **Personajes 3D** con **Y / triángulo** o **F7**.
2. Para añadir los personajes extra, elige **Wine Fox & Friends** en la esquina inferior derecha de la primera página y confirma con **A / cruz** o **Intro**. El lanzador descarga la colección una sola vez (unos 10 MiB), genera los retratos en este PC y abre la primera página de la colección. Puedes volver a ella desde la misma casilla.
3. Elige una posición de J1 a J4 con **LB / RB**, **L1 / R1** o **F1 / F2**. Recorre las páginas con la cruceta y confirma el personaje con **A / cruz** o **Intro**. Puedes mantener la skin habitual en algunas posiciones. El modelo queda vinculado a la posición en Couchcraft, incluso con una cuenta Microsoft.
4. Guarda con **Start / Options** o **F8**. La primera vez que actives esta opción, se prepararán el mod y Fabric API. Después abre un mundo y mira al personaje en tercera persona con **F5**. El modelo puede tardar unos segundos en cargarse.
5. Para recuperar las skins y los efectos originales, vuelve a la cuadrícula 3D, pulsa **X / cuadrado** o **F5** y guarda. También puedes elegir **Skin clásica** para una sola posición.

**Compatibilidad.** Puedes combinar modelos YSM y skins PNG en una misma partida. En **Ajustes → Inicio y gráficos**, la opción **Animaciones del jugador → Fluidas** mantiene las animaciones fluidas de los jugadores con PNG y adapta las de caminar, correr, golpear con herramientas y picar a los modelos 3D compatibles. El resultado es experimental y varía según el modelo. La opción **Clásicas** recupera las animaciones originales de cada modelo sin cambiar los trajes. La vista del cuerpo en primera persona y el relieve se ajustan por jugador.

Los modelos del vestuario se cargan en el cliente. El lanzador no los envía al servidor ni al perfil de Java. Por eso los demás PC pueden mostrar las skins habituales. El límite de jugadores del mapa sigue vigente.

**Miniatura del jugador durante la partida.** Better Player Model puede mostrar una copia pequeña del personaje en la esquina superior izquierda. El lanzador la oculta de forma predeterminada. Para recuperarla, ve a **Ajustes → Inicio y gráficos → Miniatura del jugador**, elige **Sí** y aplica el cambio. Esta opción afecta a todos los modos con un modelo 3D y se vuelve a aplicar al iniciar el juego. Los FPS, la vista en tercera persona y los retratos del vestuario se ajustan por separado.

**Colección YSM incluida.** En la cuadrícula 3D, pulsa el stick derecho (**R3 / RS** o **F6**) para ver los 30 modelos YSM repartidos en cinco páginas. Vuelve a pulsarlo o usa Volver para ver todos los modelos. El filtro conserva las cuatro selecciones actuales. Al iniciar el juego solo se cargan los personajes elegidos.

- **Para probar con cuatro jugadores**, selecciona Mili, AnAn, Vivi y Gemini Glace. Para distinguir a dos jugadores, prueba los zorros blanco y negro. Gemini Glace usa una textura de 256 px y Gemini Étoiles una de 1024 px.
- **Star Bai (Sta)** está en Wine Fox & Friends, fuera del filtro YSM. Si la colección ya está instalada, las 22 vistas de cuerpo entero se vuelven a generar en el PC la primera vez que la abras, sin volver a descargar los modelos.
- **Sin conexión**, todas las vistas previas incluidas están disponibles desde la instalación. Si en una instalación antigua se ha perdido la miniatura de Changli, Escanor, Sun Wukong o Tokai Teio, se puede cargar una imagen alternativa de 9Minecraft y guardarla en este PC.
- [Las 30 fichas revisadas y las vistas previas (FR)](../modeles-3d/SELECTION.md) · [Créditos y condiciones de redistribución (FR)](../modeles-3d/ysm/CREDITS.md). Varios modelos se reservan para usos no comerciales.

**Importar un modelo personal.** Coloca un archivo `.ysm` de confianza de hasta 16 MiB en `/userdata/saves/minecraft/skins/mes-modeles-3d/`. Para la vista previa, añade un PNG con el mismo nombre. Cierra el vestuario y vuelve a abrirlo. El mod lee el archivo al iniciar la partida. Si no reconoce el formato, se mantiene la skin habitual.

**Wine Fox & Friends.** Los personajes proceden de la versión Pure Java del mod. Los archivos de la colección se quedan en el PC. El lanzador verifica cada parte antes de crear la caché. Conserva los modelos, las texturas, las animaciones, 28 efectos de sonido, los créditos y las licencias de los autores. Los 26 archivos de música se excluyen de la descarga y se desactiva la reproducción de un disco del juego en una animación de MoMo. Se conservan los bailes. Los efectos de sonido dependen del traje y de la acción. Solo se preparan para la sesión los personajes elegidos.

**JAR completo opcional.** Si ya tienes el archivo completo, cópialo en `/userdata/saves/minecraft/catalogue/imports/better-player-model-pure-java-1.1.6-26.3.jar`. El lanzador verifica su SHA-256 y da prioridad a la carga del archivo intacto, aunque la variante automática esté en caché. Así puedes acceder directamente a los personajes con los sonidos del archivo local.

**Prueba en Batocera.** Empieza con un mundo clásico, asigna los cuatro modelos distintos y pulsa Start en cada mando para unirte. Coloca a los jugadores uno al lado del otro, pasa a la vista en tercera persona y haz que cada jugador camine y salte. Comprueba las otras tres vistas y después haz que un invitado salga y vuelva a entrar. Repite la prueba con Omega Iris si lo usas. La simulación de cuatro vistas comprueba las asignaciones y que se conserven las animaciones. Queda por confirmar el resultado gráfico y el rendimiento en el equipo real.

### Gráficos comunes a todos los modos

Abre **AJUSTES → Inicio y gráficos**. También puedes pulsar **L3**, **R3** o **F6** en la pantalla de inicio o en **AJUSTES**. Si la pulsación de un stick funciona como Hotkey, usa el otro. Los ajustes se aplican a todos los modos de este PC. Las vistas comparten el mismo perfil gráfico. Puedes ajustar **Cuerpo en primera persona** y **Skins en 3D** por separado para cada jugador de J1 a J4. Se mantiene el límite de jugadores de cada aventura.

La segunda fila, **Perfil gráfico**, ofrece tres opciones. Confirma con **A / cruz** o **Intro**. Puedes mantener tus ajustes de FPS y VSync en todos los perfiles.

| Perfil | Aspecto | Distancia en solitario | Distancia con 2–4 jugadores | Simulación |
| --- | --- | --- | --- | --- |
| Personalizado | Recupera tus ajustes de motor, texturas y shaders | Según tus ajustes | Según tus ajustes | Según el juego |
| Realista | Texturas a elegir, Derivative 26.5 y OpenGL | 16 chunks | 12 chunks | 8 chunks |
| Ultrarrealista | Texturas a elegir, mayor distancia de visión y efectos de destrucción con Physics Mod | 32 chunks | 16 chunks | 12 chunks |

**Cambiar los árboles, la hierba y los bloques**

1. En **Ajustes → Inicio y gráficos → Perfil gráfico**, elige **Realista** o **Ultrarrealista**.
2. Baja a **Texturas**. Prueba **rotrBLOCKS 128x · 3D** para dar volumen al follaje. Con cuatro jugadores, empieza por **Realista** con **rotrBLOCKS 128x · 2D**, que consume menos recursos. **ModernArch 128x** es una buena opción para las construcciones modernas y **Optimum Realism 64x** para los bloques detallados.
3. Si has elegido un pack distinto de Patrix, ajusta **Criaturas de Patrix** justo debajo de **Texturas**. Deja **Sí** (opción predeterminada) para conservar los animales de Patrix con el follaje de rotrBLOCKS, por ejemplo. **No** mantiene las criaturas del pack elegido o del juego.
4. Confirma con **A / cruz** o **Intro**. Si usas rotrBLOCKS, acepta las condiciones del autor. El lanzador recuerda un pack distinto para **Realista**, **Ultrarrealista** y **Personalizado**.

Los dos perfiles realistas comparten la opción **Criaturas de Patrix**. Si eliges **Sí**, el lanzador da prioridad a los modelos, texturas y variantes de criaturas disponibles en el archivo de Patrix. Los prepara en tu PC y deja intactos los ZIP originales. Los bloques y la vegetación siguen siendo los del pack elegido. Falta comprobar el resultado en el juego. El pack completo [Patrix 32× Basic](https://www.curseforge.com/minecraft/texture-packs/patrix-32x/files/9400829), que se ofrece por defecto, ya incluye sus criaturas. Por eso se oculta la fila cuando lo seleccionas. Para cambiar el traje de tu personaje, abre [**Ajustes → Skins**](#elegir-skins).

Con cualquier pack, los dos perfiles realistas conservan [Derivative](https://www.curseforge.com/minecraft/shaders/derivative-remastered/files/10283166), Lithium, Continuity (corrección de los cristales), Entity Model Features (EMF) y Entity Texture Features (ETF). Las distancias, las animaciones del jugador y la física del perfil se mantienen sin cambios.

Derivative conserva los mapas de normales para los detalles de las superficies. Los mapas especulares y el paralaje se mantienen desactivados para evitar los defectos visuales de color rojo que señaló [Darknior](https://github.com/Darknior/Bato-Minecraft/blob/v0.5.1/docs/ultra-realism.md). El [módulo de distancia](../bridge/distance/RenderDistance.java) reacciona al pasar de una a varias vistas locales y viceversa. Los jugadores en red por sí solos no provocan este cambio. El servidor puede limitar la distancia. Falta medir el rendimiento con cuatro jugadores en Batocera.

**Animaciones del jugador.** Abre **Ajustes → Inicio y gráficos → Animaciones del jugador**, elige **Fluidas** y confirma **Aplicar** con **A / cruz** o **Intro**. Dentro del mundo, pulsa **Arriba en la cruceta** o **F5** y desplázate para ver al personaje en movimiento. Para desactivar el mod, vuelve a **Clásicas** (opción predeterminada) y aplica el cambio.

El lanzador descarga [Smooth Player Animations 2.1.0+26.3 para Fabric](https://modrinth.com/mod/smoothplayeranimations/version/F86g7aQe) (`spa_packs`) y Fabric API si hace falta. El port no distribuye estos JAR. El ajuste se aplica en el cliente a todas las vistas y a todos los modos de este PC, con o sin Patrix.

- **Skin PNG** · Smooth Player Animations anima los pasos, la carrera y los saltos, incluso si otro jugador usa un modelo 3D.
- **Modelo 3D** · Si al menos una posición usa un modelo, con **Fluidas** el lanzador añade también `couchcraft-motion.jar`. Este módulo experimental anima los brazos y las piernas al caminar y correr. También anima el brazo que golpea con una herramienta o pica un bloque, tanto en parado como al caminar. En primera persona, el gesto se aplica también a las manos que Better Player Model dibuja por separado. El resultado depende del modelo. Las acciones especiales, como comer, beber y disparar con arco, conservan sus animaciones originales, al igual que los modelos incompatibles.

Con **Fluidas**, el lanzador carga también [Couchcraft Animations](../bridge/animations/SharedViews.java). Esta corrección conserva los movimientos de cada vista cuando Couchcraft pasa de un jugador a otro. Si ya tenías **Fluidas**, basta con actualizar el lanzador. Para comprobar el resultado, haz correr a J1 mientras J2 usa un pico. Observa ambas vistas, cambia de cámara con **F5** y repite la prueba con los papeles intercambiados. Queda por confirmar el resultado en pantalla dividida en Batocera.

Si Minecraft clásico avisa de un conflicto de animaciones, cierra el juego y aparta los JAR antiguos afectados moviéndolos fuera de `/userdata/saves/minecraft/mods/`. Busca los identificadores `smoothplayeranimations`, `smoothplayeranimations_lv2` y `mc_motion_matching`. Después, vuelve a iniciar el juego.

**Cuerpo en primera persona y skins en 3D.** Los dos efectos son independientes y de forma predeterminada están en **No**. En **Ajustes → Inicio y gráficos**, al pulsar **Izquierda / Derecha** sobre una de estas filas cambias su valor para todos los jugadores. Para personalizar un efecto por posición, sigue estos pasos.

1. Selecciona la fila del efecto y abre **Por jugador** con **Y / triángulo** o **F2**.
2. Elige la posición de **J1** a **J4** con **Arriba / Abajo**. Cambia su valor con **Izquierda / Derecha**. Si usas el ratón, haz clic en la posición que quieras.
3. Vuelve a la lista con **Y / triángulo** o **F2** para ajustar el otro efecto. Dentro del panel, **B / círculo** o **Esc** cancela los cambios de esa fila.
4. Pulsa **A / cruz** o **Intro** para aplicar tus preferencias a todos los modos. Por ejemplo, puedes activar el cuerpo para J1 y J2 y el relieve solo para J2.

**Cuerpo en primera persona** te permite ver a tu personaje al mirar hacia abajo. Con un modelo YSM, el efecto es experimental. Oculta tu cabeza únicamente en tu propia vista en primera persona. Los demás jugadores siguen viendo a tu personaje entero. Si algún accesorio te estorba, desactiva el efecto para tu posición. Falta confirmar el resultado con cuatro jugadores en Batocera.

**Skins en 3D** da volumen a los detalles dibujados en la capa exterior de una skin PNG. Los modelos YSM conservan su volumen original con cualquier valor de este ajuste. Pulsa **Arriba en la cruceta** o **F5** y observa a tu personaje de cerca, de tres cuartos. En **Videojuegos**, compara por ejemplo la túnica de Link con el peto de Mario. La túnica cubre una parte mayor del torso. Una skin sin segunda capa sigue siendo plana.

En Fabric 26.3, CustomSkinLoader 15.2 ya proporciona una textura que 3D Skin Layers 1.12.0 puede leer. Cuando activas **Skins en 3D** y **Animaciones del jugador → Fluidas** a la vez, el lanzador añade automáticamente [Couchcraft Relief](../bridge/relief/AnimatedLayers.java) para que el relieve de las skins PNG siga los movimientos, incluso si otros jugadores usan un modelo 3D. Funciona en el cliente sin modificar los PNG ni los mods originales. Para comparar el resultado, mantén la misma skin y cambia solo las animaciones a **Clásicas**. Falta confirmar el resultado en el juego en Batocera.

**Comparar las vistas previas.** En **Inicio y gráficos**, selecciona **Perfil gráfico**, **Shaders Complementary**, **Texturas**, **Distancia de visión** o, si hay un shader activo, **Calidad de shaders**. Pulsa **Y / triángulo** o **F2** para ampliar la vista previa de la fila. En esta vista, **Izquierda / Derecha** recorre los valores de ese único ajuste sin aplicarlos. **B / círculo** o **Esc** vuelve al formulario.

Las imágenes de los autores y de Darknior dan una idea del resultado, que puede variar en tu PC. El paisaje de ejemplo de **Realista** muestra el shader Derivative. El autor no especifica las texturas que usó en esa imagen. Para la distancia y la calidad hay esquemas que ilustran las diferencias. Los demás ajustes, como el límite de FPS, conservan su explicación sin vista previa.

**Ver tus propias capturas.** En Minecraft, pulsa **F2**. La próxima vez que abras el lanzador, tu última captura ilustrará el perfil, el pack, las animaciones y los efectos del jugador elegidos en este PC. En **Personalizado** también deben coincidir los demás ajustes visuales. Para comparar dos packs, haz las capturas en el mismo sitio.

Los originales se quedan en `screenshots/` y ninguna captura se envía por Internet. El lanzador guarda las copias en `/userdata/saves/minecraft/catalogue/graphismes/` y conserva las ocho más recientes de **Personalizado** (`custom-<empreinte>.png`). La copia anterior `custom.png` permanece en el disco. Vuelve a pulsar F2 durante la partida para asociar una imagen a tus ajustes actuales.

**Olas y física.** Ultrarrealista utiliza [Physics Mod 3.2.8, edición pública](https://modrinth.com/mod/physicsmod/version/jTBmURC6). Para las olas Ocean V3 del ejemplo necesitas tu propia copia de `physics-mod-pro-v190b-fabric-mc-26.3.jar` en `/userdata/saves/minecraft/catalogue/imports/`. Vuelve a aplicar Ultrarrealista. El lanzador comprueba el archivo, prepara la variante Ocean V3 de Derivative en tu PC y conserva el archivo original. Para recuperar la edición pública, retira el JAR Pro de la carpeta de importación y vuelve a confirmar el perfil. El lanzador no distribuye la edición Pro.

**Excepciones.** Anaglyph, Tales of Silta, Rule Zero y City of the Dead conservan sus propios recursos y no activan ninguno de los dos perfiles realistas. En los demás modos, elige **Personalizado** para volver a los ajustes manuales que se detallan a continuación. Los JAR que añaden estos dos perfiles se quedan en las sesiones temporales.

El panel derecho explica el valor seleccionado en cuanto pulsas **Izquierda / Derecha**. Puedes comparar las opciones antes de confirmar. La actualización conserva los ajustes comunes. Si aún usabas ajustes por aventura, el lanzador recupera los de **Minecraft clásico**.

| Contador de FPS | Sincronización vertical |
| --- | --- |
| ![FPS siempre visibles](../interface/fps.jpg) | ![Activación de VSync](../interface/vsync.jpg) |

1. Elige un ajuste con **Arriba / Abajo** y cambia su valor con **Izquierda / Derecha**. Para una primera prueba con cuatro jugadores, selecciona **Reimagined**, **Media**, **12 chunks** y **OpenGL**.
2. Pulsa **A / cruz** o **Intro** para descargar y comprobar los componentes. **B / círculo** o **Esc** cancela los cambios en curso. Si falla la descarga, se conserva la selección anterior.
3. Elige **JUGAR** en la pantalla de inicio. Si se abre CLauncher, mantén **26.3** y **Fabric** y pulsa **Start**. Una vez que J1 haya cargado el mundo, cada invitado pulsa **Start**. Para reducir la carga, prueba con 8 chunks, calidad baja u Omega sin shaders.
4. Para restablecer los gráficos de todos los modos, vuelve a abrir **AJUSTES → Inicio y gráficos** y pulsa **X / cuadrado** o **F5** y luego **A**. Se mantiene tu preferencia de inicio directo. En la ficha de un modo instalado, X / F5 sirve para actualizarlo.

| Ajuste | Opciones y límites |
| --- | --- |
| Motor | Couchcraft clásico usa los gráficos habituales. Omega añade Sodium para el terreno e Iris para los shaders. Prueba Omega sin shaders para comparar el rendimiento con cuatro jugadores. |
| Shaders | [Reimagined](../interface/shaders.jpg) conserva las nubes cúbicas. Unbound da un aspecto más realista al cielo y al agua. Ambos activan Omega. Rule Zero mantiene los shaders desactivados. |
| Calidad | Solo afecta a los shaders. Las sombras llegan hasta 96 bloques en Baja, 128 en Media, 192 en Alta y 224 en Ultra. Alta añade sombras a las criaturas. Ultra añade, entre otros efectos, luces de colores y charcos. |
| Brillo nocturno | **Natural** (opción predeterminada) conserva el brillo del shader. Prueba **Algo más claro**, **Claro** o **Muy claro** para distinguir mejor a los jugadores por la noche. |
| Profundidad de campo | Solo con **Realista** y **Ultrarrealista**. **Primer plano nítido** (opción predeterminada) mide la distancia en nueve puntos de cada vista. El personaje y los cinco primeros bloques permanecen enfocados. El enfoque se adapta suavemente al entorno y el desenfoque de fondo es limitado. **Cinematográfica** enfoca tu objetivo y desenfoca lo que hay delante y detrás. **Suave** mantiene ese enfoque con un 20 % de la intensidad del desenfoque. **Desactivada** quita el efecto. |
| Texturas | Vanilla, Faithful 32x y 64x, Stay True Updated, Optimum Realism 64x, rotrBLOCKS 128x en 2D o 3D y ModernArch 128x. «Packs del juego» mantiene tus packs en Minecraft clásico y aplica Vanilla a los demás modos. Anaglyph, Tales of Silta, Rule Zero y City of the Dead siempre conservan sus propios recursos. |
| Distancia de visión | Ajuste del juego, 8, 12, 16, 24 o 32 chunks. La distancia de simulación se mantiene sin cambios. |
| Animaciones del jugador | **Clásicas** (opción predeterminada) conserva los movimientos del juego y de los modelos 3D. **Fluidas** activa Smooth Player Animations para los PNG y adapta las animaciones de caminar, correr, golpear con herramientas y picar a los modelos 3D compatibles (experimental). |
| Cuerpo en primera persona | [First-person Model 2.8.0](https://modrinth.com/mod/first-person-model/version/habJ03jb) con Not Enough Animations 1.12.8 y Fabric API. Pulsa **Y / triángulo** o **F2** para elegir a los jugadores. En la partida, **F6** actúa en todas las vistas activadas. La compatibilidad con los modelos YSM es experimental. |
| Skins en 3D | [3D Skin Layers 1.12.0](https://modrinth.com/mod/3dskinlayers/version/Dt9uLOmM) da volumen a la capa exterior de las skins PNG. Pulsa **Y / triángulo** o **F2** para elegir a los jugadores. Los modelos YSM ya tienen su propio volumen. |
| API gráfica | Ajuste del juego, OpenGL o Vulkan. Vulkan activa Omega. La elección es una preferencia del juego y depende del equipo y del controlador. El port conserva la gestión de los controles mediante X11 / XWayland. |
| Mostrar FPS | **Siempre** muestra el contador nativo de Minecraft durante la partida. **Con F3** lo muestra solo en el panel de depuración. **Ajuste del juego** recupera la opción del modo. |
| VSync (sinc. vertical) | **Activada** reduce los cortes de imagen al girar la cámara. **Desactivada** puede reducir el tiempo de respuesta. **Ajuste del juego** recupera la preferencia del modo. |
| [Límite de FPS](../interface/limite-fps.jpg) | **30, 60, 90 o 120 FPS** limitan el número de fotogramas que se generan por segundo. **Sin límite** elimina el tope de Minecraft. **Ajuste del juego** recupera el valor anterior de cada modo. |

**Si J2 aparece completamente negro por la noche**, prueba **Ajustes → Inicio y gráficos → Brillo nocturno → Claro** y confirma **Aplicar**. La fila aparece con **Realista** y **Ultrarrealista** (Derivative o Derivative-Pro). En **Personalizado**, activa primero **Complementary Reimagined** o **Unbound**. Todas las vistas comparten este ajuste, que deja intacta la gamma del juego. No tiene efecto en los modos sin shaders, como Rule Zero.

**Si tu arma se ve borrosa en primera persona**, elige **Ajustes → Inicio y gráficos → Profundidad de campo → Primer plano nítido** y confirma **Aplicar**. Puedes mantener First-person Model y tus animaciones. Para este ajuste común a todas las vistas, el lanzador prepara una variante de Derivative en tu PC a partir del ZIP verificado. El original se mantiene intacto y no hace falta descargar nada más. En la vista de espaldas, el shader también usa las distancias a ambos lados del personaje para que el enfoque no se fije en su cabeza. El shader limita el radio de desenfoque a dos píxeles y conserva una parte de la imagen nítida. Para aislar este efecto, reinicia el juego con la opción **Desactivada** y compara el resultado apuntando al mismo bloque.

El contador, la VSync y el límite de FPS son independientes. Los tres utilizan **Ajuste del juego** de forma predeterminada para conservar las preferencias de cada modo. El port utiliza `debug-profile.json` para el contador y las opciones `enableVsync` y `maxFps` de `options.txt` para la sincronización y el límite. Una vez confirmados, los cambios se aplican la próxima vez que inicies el modo.

**En un televisor de 60 Hz**, empieza con [60 FPS](../interface/limite-fps.jpg). Con cuatro jugadores, el límite se aplica a toda la ventana. Si la frecuencia varía mucho entre 30 y 60 FPS, prueba con 30 FPS para conseguir un ritmo más regular. Incluso en el modo **Sin límite**, la VSync o el controlador pueden limitar el número de fotogramas que se muestran.

**Para comparar dos ajustes**, activa **Mostrar FPS → Siempre**. Espera a que se cargue el terreno. Anota los fotogramas por segundo y gira la cámara. Sal del juego, cambia una sola opción y vuelve al mismo sitio con el mismo número de jugadores. En pantalla dividida, los FPS miden la fluidez de toda la ventana. Con Couchcraft clásico, el contador puede repetirse en varias vistas. Con Omega, mira primero la vista de J1.

En **Personalizado**, elige [Faithful 32x](https://modrinth.com/resourcepack/faithful-32x) en la fila **Texturas** para aumentar el nivel de detalle o [Stay True Updated](https://www.curseforge.com/minecraft/texture-packs/stay-true-updated/files/10464448) para cambiar las maderas y la vegetación. En la adaptación de Stay True a 16× de SuwLeBalai, Minecraft 26.3 ignora siete archivos de bloques con espacios en el nombre. El perfil Personalizado no añade OptiFine ni Continuity. Falta probar las texturas conectadas.

#### Texturas detalladas

![Selección del follaje 3D de rotrBLOCKS en Inicio y gráficos](../interface/textures.jpg)

Elige **Ajustes → Inicio y gráficos → Texturas**. Recorre las opciones con **Izquierda / Derecha** y confirma con **A / cruz** o **Intro**. El lanzador descarga el pack elegido desde el sitio del autor, verifica su tamaño y su huella digital y lo guarda en caché. Si activas **Criaturas de Patrix**, también descarga Patrix si hace falta. El cambio se aplica la próxima vez que inicies el juego. No se crea ningún modo de juego ni copia del mundo.

| Pack gratuito para Java 26.3 | Descarga | Consejos |
| --- | ---: | --- |
| [Faithful 64x, Release 15](https://modrinth.com/resourcepack/faithful-64x/version/6QfM0mZq) | 18,5 MiB | Solo para el perfil Personalizado. Conserva el estilo original con detalles más finos. Buena opción para una primera prueba con cuatro jugadores. |
| [Optimum Realism 64x, R4.2.3](https://modrinth.com/resourcepack/optimum-realism/version/7L50ruc8) | 74,5 MiB | Bloques realistas. Algunos [efectos avanzados](https://optimumrealism.com/installation) requieren mods adicionales que el port no instala. |
| [rotrBLOCKS 128x, V89 2D](https://modrinth.com/resourcepack/rotrblocks/version/gYECQJlq) | 188,6 MiB | Follaje plano, recomendable para empezar en pantalla dividida. |
| [rotrBLOCKS 128x, V89 3D](https://modrinth.com/resourcepack/rotrblocks/version/QKS1LuEc) | 189,4 MiB | Follaje con volumen, más exigente en los bosques. Prueba Omega Iris. |
| [ModernArch 128x, v5.0.1](https://modrinth.com/resourcepack/modernarch/version/HeRGAuwe) | 243,7 MiB | Materiales detallados para construcciones modernas. Si el juego no consigue cargar las texturas, vuelve a 64x. |

Las texturas funcionan con independencia de los shaders elegidos. Con **Complementary Reimagined** o **Unbound**, el lanzador selecciona el formato de materiales labPBR para Optimum Realism, rotrBLOCKS y ModernArch. El paralaje se mantiene desactivado en calidad **Baja** y **Media**. Los niveles superiores recuperan tu ajuste de paralaje o el comportamiento predeterminado del shader. Aún hay que comprobar los efectos y la fluidez con cuatro jugadores en tu equipo.

Los ZIP se mantienen en los repositorios de los autores. [Faithful Resource Pack](https://faithfulpack.net/) publica Faithful 64x bajo su propia [licencia](https://faithfulpack.net/license). Usa las ediciones gratuitas a título personal. Antes de instalar una variante de rotrBLOCKS, el lanzador te pide que aceptes las [condiciones de illystray](https://illystray.com/terms/).

#### Motor Omega

El modo Omega utiliza las versiones de [Darknior](https://github.com/Darknior/Bato-Minecraft/tree/v0.5.1) de [CouchcraftOmegaIris lab.8](https://github.com/Darknior/CouchcraftOmegaIris/releases/tag/lab-v0.4.4), [Iris lab.2](https://github.com/Darknior/Iris/releases/tag/lab-v0.2.0) y [Sodium lab.2](https://github.com/Darknior/Bato-Minecraft/releases/tag/v0.2.0). El port carga estos tres JAR junto con Fabric API en la carpeta de la sesión. El JAR original de Couchcraft permanece en su sitio. En Minecraft clásico, los demás JAR personales se incorporan a esta sesión y pueden afectar a la compatibilidad. Evita combinar varios motores o mods de mando.

Ambos estilos utilizan el mismo [ZIP oficial de Complementary Unbound r5.10.1](https://modrinth.com/shader/complementary-unbound/version/6R8q1g3h). Por eso el menú de Iris mostrará ese nombre incluso en el modo Reimagined. El port define `SHADER_STYLE` y los ajustes de calidad en el archivo `.zip.txt` que está junto al ZIP. Los ajustes elegidos expresamente en el lanzador se vuelven a aplicar al iniciar el juego.

La carpeta `/userdata/saves/minecraft/catalogue/graphismes/` contiene las descargas verificadas y, una vez confirmados, tus ajustes comunes en `global.json`. Los archivos `*.origine.json` guardan los valores que se deben recuperar en cada modo. Déjalos en su sitio. Para reparar la caché, abre **Inicio y gráficos** y vuelve a confirmar. Si la pantalla se queda en negro después de algún cambio, prueba OpenGL o restablece los gráficos. Con el juego cerrado, ejecuta este comando por SSH para recuperar los ajustes gráficos predeterminados de todos los modos.

```sh
python3 /userdata/system/minecraft-couchcraft/bibliotheque/catalogue_port.py graphismes classic --defaut
```

### Guía integrada

En la pantalla de inicio, elige **AYUDA** o pulsa **F3**. Verás el mismo diseño y los mismos iconos de mando que en **MODO DE JUEGO**. Usa **Arriba / Abajo** para elegir un apartado e **Izquierda / Derecha** para desplazarte por el texto. El primer apartado explica cómo instalar Minecraft y entrar en tu primer mundo. Los siguientes tratan los controles, la pantalla dividida, la LAN, **Online con VoxLink**, el **Chat de voz**, los archivos, las actualizaciones y la solución de problemas. El apartado **Instalar el port** incluye el comando SSH para otro equipo.

En **MODO DE JUEGO**, pulsa **Izquierda** o **F3** para abrir la guía de la ficha que estás viendo. Puedes consultar los requisitos de instalación, las dependencias, los primeros objetivos y los límites de cada perfil incluso antes de la descarga. El catálogo ofrece contenidos para Minecraft Java 26.3 con Fabric. **B / círculo** o **Esc** vuelve a la pantalla desde la que abriste la guía. Puedes consultarla sin conexión.

### Elegir una aventura para cuatro jugadores

En **MODO DE JUEGO**, haz clic en **Campañas para 4** o usa el atajo de los filtros. Los botones **Un jugador**, **2 jugadores**, **3 jugadores** y **4 jugadores** abarcan todos los géneros. El filtro **Importar** reúne Rule Zero y BetterEnd. Sus fichas también aparecen en **Todos** si ya tienes el archivo necesario o la ficha está instalada. El filtro sigue seleccionado mientras consultas la guía y durante la instalación. No conecta ningún mando.

Cada ficha indica el número de jugadores locales previsto, la compatibilidad con pantalla dividida y LAN, la duración, el idioma del contenido, la dificultad y consejos para jugar en familia. La duración estimada, la dificultad y las recomendaciones para familias son orientativas. La compatibilidad «Sin confirmar» aún requiere una partida real en Batocera. La guía detalla lo que ya se ha comprobado.

| Campaña | Inicio y progreso | Instalación |
| --- | --- | --- |
| **Les lettres de minuit** | FR · Requiere cuatro jugadores. Descifrad las cartas de Léonie asociando objetos a los cuatro puestos de clasificación. Unos 25–50 min. | Automática |
| **La boussole des brumes** | FR · Requiere cuatro jugadores. Seguid el rastro de Nori, cruzad un vado y subid por las galerías hasta la cima. Unos 45–90 min. | Automática |
| [The Last Adventure](https://github.com/jannispkz/mc-the-last-adventure) | EN · Seis puertas, seis pruebas y dos combates contra jefes. El grupo debe avanzar unido. | Automática |
| [New in Town](https://modrinth.com/datapack/new-in-town) | EN · Fundad y defended una colonia. Recoged un tronco y abrid el libro *Town Charter* en un terreno despejado, lejos del agua. | Automática, versión 2.27.1 |
| [Rule Zero](https://www.curseforge.com/minecraft/worlds/rule-zero/files/10306543) | EN · Cinco capítulos, 20–30 min. Destellos y vista invertida. El lanzador desactiva los shaders para este mapa. Esperad a todos los invitados antes de tocar la campana. | ZIP local 1.0.1 |
| [Ultimate Warrior · City of the Dead](https://www.planetminecraft.com/project/ultimate-warrior-city-of-the-dead/) | EN por confirmar · Explorad una ciudad infestada de zombis. Elegid la campaña cooperativa. | Automática, versión 1.1.5 |
| **Le phare de Brume** | FR · Volved a encender el faro. Cada jugador debe completar sus seis objetivos. | Automática |
| **La fête du moulin** | FR · Compartid las cosechas para salvar el banquete. Progreso individual. | Automática |

**Para las dos historias exclusivas para cuatro jugadores**, cread un mundo normal en supervivencia. Podéis usar la dificultad Pacífico. Leed el chat y acercaos los cuatro. Cada jugador debe sostener su pieza en la mano principal. El capítulo se completa cuando se cumplen las cuatro condiciones a la vez. No se consume ningún objeto. La partida espera si el número de jugadores, sin contar a los espectadores, es distinto de cuatro. El capítulo queda guardado en el mundo. Cread otro mundo para volver a empezar después del epílogo.

**City of the Dead** se descarga del Google Drive de UpsetNoodles. Selecciona **Instalar** e inicia la ficha con **Start**. En Un jugador, abre **Ultimate Warrior [1.1.5]** y elige la campaña cooperativa. Si ya tienes el ZIP original, colócalo en `/userdata/saves/minecraft/catalogue/imports/` con el nombre `Ultimate Warrior [1.1.5].zip`. El lanzador también acepta el nombre anterior, `ultimate-warrior-city-of-the-dead-52463-v1.1.5.zip`, si el archivo es idéntico. Antes de extraerlo, verifica el tamaño y la huella SHA-512. Si ya has empezado un mundo, lo conserva.

En **MODO DE JUEGO → Importar**, **Rule Zero** requiere el ZIP original con su banda sonora y sus recursos. Abre la ficha y selecciona **Esperar archivo**. Copia `RuleZero-26.3.zip` desde la página del autor a `/userdata/saves/minecraft/catalogue/imports/`. Si ya está ahí, elige **Instalar**. El lanzador comprueba las rutas, que haya un único mundo de Java 26.3 y que esté incluido el pack para los invitados en LAN. No dispone de una huella de referencia para este ZIP.

### Otros contenidos opcionales

| Perfil | Punto de partida |
| --- | --- |
| [Anaglyph](https://github.com/Ctarron/Anaglyph/releases/tag/v1.1.4) | Mapa para dos jugadores con 30–45 min de puzles. Incluye el pack de recursos necesario en LAN. |
| [BlazeandCave’s Advancements](https://modrinth.com/datapack/blazeandcaves-advancements-pack) | Más de 1000 objetivos. El número 1.21.1 del pack de Cavinator1 corresponde aquí a Minecraft 26.3. |
| [Advancement Recipes](https://modrinth.com/datapack/advancement-recipes) | Desbloquea recetas al completar misiones. |
| [Dungeons and Taverns](https://modrinth.com/datapack/dungeons-and-taverns) | Explora mazmorras y busca tesoros. |
| [Qraftyfied](https://modrinth.com/datapack/qraftyfied) | Descubre estructuras inéditas. |
| [Terralith](https://modrinth.com/mod/terralith) | Explora los biomas con Lithostitched. |
| [BetterNether](https://modrinth.com/mod/betternether) | Atraviesa el portal del Nether. WunderLib, WorldWeaver y BCLib se instalan con el perfil. |
| [Farmer’s Delight Refabricated](https://modrinth.com/mod/farmers-delight-refabricated) | Cultivad y cocinad en grupo. |
| [Tales of Silta 2.2](https://modrinth.com/datapack/tales-of-silta/version/ToS-2.2-for26.3) | Hechizos y combates contra jefes en supervivencia. El lanzador instala Fabric API, el datapack y los recursos visuales necesarios. |
| [The Twilight Forest](#the-twilight-forest) | Instalación automática con efectos de sonido y complemento en francés. Abre un portal a una nueva dimensión, explora sus mazmorras y derrota a los jefes para acceder a otras regiones. |

En **Le phare de Brume** y **La fête du moulin**, sigue las indicaciones del chat y del menú **Progresos**. Si ya tienes un objeto, déjalo en un cofre y vuelve a recogerlo. Fabric API carga los datos de los perfiles correspondientes en cuanto se crea el mundo.

### The Twilight Forest

La [adaptación no oficial Re26 para Fabric 26.3, versión 4.8.4219](https://github.com/Lonmo0208/Twilightforest-Re26/releases/tag/Fabric-26.3-4.8.4219) añade una dimensión a tu mundo. Se accede a ella por un portal que construyes en supervivencia.

1. En **MODO DE JUEGO → Todos → The Twilight Forest**, elige **Instalar** con **A / cruz** o **Intro**. El lanzador prepara el mod con sus efectos de sonido, Fabric API y Fabric Loader **0.20.0 o superior**. Forge Config API Port ya está incluido.
2. Selecciona **Français** en los ajustes de idioma si quieres usar el complemento que traduce al francés el diario de exploración, los objetivos, los menús, los nombres y los subtítulos del mod.
3. En **Un jugador**, crea un mundo en supervivencia. Excava un estanque de **2 × 2** de un bloque de profundidad y llénalo de agua. Planta una flor en cada uno de los **12 bloques de tierra** del borde, incluidas las esquinas. Lanza **un diamante** al agua. Tras el relámpago, entra en el portal.
4. Busca al **Naga** en su patio y sigue los objetivos de **Progresos**. Abre siempre este mundo desde la misma ficha.

**Descarga automática.** El lanzador solo solicita las partes del JAR que excluyen las nueve pistas de música. Si el servidor rechaza la lectura parcial, la instalación se detiene. Vuelve a intentarlo más tarde o usa tu archivo original completo.

**Para conservar la música**, copia el [JAR original](#archivos-de-los-autores) intacto en `/userdata/saves/minecraft/catalogue/imports/` y elige **Instalar**. Si la ficha ya está instalada, elige **Actualizar** con **X / cuadrado** o **F5**. El lanzador comprueba el tamaño y la huella SHA-256 del JAR. Da prioridad a un original válido, aunque le hayas cambiado el nombre manteniendo la extensión `.jar` o ya esté en la carpeta `mods/` del perfil clásico. Al actualizar, se conservan el JAR completo ya instalado y tus mundos.

Falta probar la pantalla dividida, la LAN y VoxLink en Batocera. Para jugar en red, instala la misma versión en cada PC.

El [complemento en francés](../twilightforest-fr.json) adapta y completa los [textos de TeamTwilight y los colaboradores de Re26](https://github.com/Lonmo0208/Twilightforest-Re26/tree/Fabric-26.3-4.8.4219/src/main/resources/assets/twilightforest/lang). Se acoge a la [licencia CC BY-NC-SA 4.0 de los recursos](https://github.com/Lonmo0208/Twilightforest-Re26/blob/Fabric-26.3-4.8.4219/ASSET_LICENSE). Se aplica únicamente a esta ficha, por encima de las texturas seleccionadas.

### Archivos de los autores

**Tales of Silta** se instala desde Modrinth al pulsar A. Para el pack gráfico, el lanzador solo pide las partes que contienen los recursos visuales, sin las pistas de música. Verifica la respuesta parcial del servidor, la versión, las huellas de las partes y el ZIP preparado en Batocera. Si el servidor rechaza la lectura parcial, la instalación se detiene. Vuelve a intentarlo más tarde o usa tu ZIP original.

**[BetterEnd 26.303.0](https://modrinth.com/mod/betterend/version/bJL5FcNQ)** utiliza un JAR que incluye música. Las [condiciones de Team BetterX](https://github.com/quiqueck/BetterEnd/blob/release/26.3/LICENSE.ASSETS) establecen que los recursos deben conservarse en el JAR oficial intacto. La descarga sigue siendo manual.

1. En **MODO DE JUEGO → Importar → BetterEnd**, elige **A · Esperar archivo**. Puedes cancelar con **B** o **Esc**.
2. Copia el JAR indicado más abajo en `/userdata/saves/minecraft/catalogue/imports/`. Puedes acceder desde la carpeta compartida **saves → minecraft → catalogue → imports**. Mantén el archivo intacto. El catálogo también puede reutilizar una copia que ya esté en la carpeta `mods/` del perfil clásico.
3. El lanzador comprueba el tamaño y la huella SHA-512 e instala el perfil con Fabric API, WunderLib, WorldWeaver y BCLib. Si el JAR ya está en su sitio al abrir el menú, basta con pulsar **Instalar**.

| Perfil | Original en `catalogue/imports/` | Uso |
| --- | --- | --- |
| BetterEnd | `better-end-26.303.0-fabric.jar` | Obligatorio. También se reconoce una copia con otro nombre y extensión .jar. |
| The Twilight Forest | `twilightforest.re26-26.3-4.8.4219-fabric.jar` | Opcional para la música. Solo se admite la adaptación Re26 para Fabric. |
| Tales of Silta | `resourcepack_tales_of_silta_26.3.zip` | Opcional. La instalación del datapack sigue siendo automática. |

Si tienes el ZIP completo de Tales of Silta, conserva el nombre indicado y colócalo en la carpeta antes de instalar o actualizar con **X / F5**. Los originales ya instalados se pueden seguir usando. Se rechazan los archivos modificados o de otra versión.

### Datos, actualizaciones y LAN

**Recuperar los mundos antiguos.** La actualización copia una sola vez los mundos de las antiguas fichas Skins locales, Faithful 32x, Stay True Updated y Super Mario Mash-up en **Minecraft clásico → Un jugador**. El nombre de la carpeta de cada copia empieza por el de la ficha antigua entre corchetes. El mundo conserva el nombre que le diste en Minecraft. Si dos carpetas tienen el mismo nombre, se añade un número para distinguirlas. Continúa tu partida en la copia.

Los originales se quedan en `/userdata/saves/minecraft/catalogue/profils/`, dentro de `skins/saves/`, `faithful/saves/`, `staytrue/saves/` y `mario/saves/`. Reserva espacio suficiente para las copias. El programa indica por SSH qué carpetas no ha podido copiar, por ejemplo, si un mundo contiene un enlace simbólico. Cuando lo hayas corregido, vuelve a ejecutar la instalación. La carpeta `catalogue/mondes-repris/` mantiene un registro de las copias completadas para evitar que se repitan en cada actualización.

- Cada perfil utiliza `/userdata/saves/minecraft/catalogue/profils/<id>/`. Los mundos están en `saves/`, los ajustes en `config/` y el registro en `logs/latest.log`. Los perfiles de invitados del juego clásico se copian la primera vez que se prepara el perfil. Los cambios posteriores son independientes.
- Los mapas existentes nunca se sobrescriben al actualizar o reinstalar. Al actualizar, se crea una copia de seguridad de los mundos, los ajustes y el manifiesto en `catalogue/sauvegardes/`. Reserva el espacio necesario. Al quitar las extensiones se conservan los mundos y los ajustes.
- Los archivos descargados proceden de los proyectos originales. Las versiones, las licencias declaradas y las huellas están en [catalogue.lock.json](../catalogue.lock.json). Los ZIP de datos se adaptan localmente para usarlos como módulos de recursos. Los JAR y los mapas de los autores no se redistribuyen en este repositorio.
- Una actualización del lanzador puede ofrecer nuevos contenidos. Usa **X / F5** para aplicar la versión propuesta o reparar un perfil. El catálogo no selecciona automáticamente la última versión publicada de un mod.
- Los ajustes de la JVM de cada perfil aíslan los JAR de `.session/mods` de las optimizaciones de CLauncher. El port gestiona las carpetas `.session` y `.actif` y sus destinos. Guarda tus propios añadidos en el perfil clásico.
- Los [ajustes de la red local](#red-local) se encuentran en `/userdata/saves/minecraft/catalogue/reseau.json`. Los mundos permanecen en el PC anfitrión y cada PC instala sus propios mods.

### Volver al inicio habitual

Cierra Minecraft y CLauncher y ejecuta este comando. Recupera la entrada clásica y conserva los perfiles.

```sh
python3 /userdata/system/minecraft-couchcraft/bibliotheque/catalogue_port.py retirer
```

Para consultar la lista o instalar un perfil por SSH, usa el mismo programa con `lister` o `ajouter anaglyph`. Para abrir un perfil directamente desde SSH, usa `jouer anaglyph` o `jouer classic`.

### Comprobaciones

El comando `python3 -m unittest discover -s tests -v` prueba sin conexión el menú, los filtros, la guía, los eventos del mando, las historias, las dependencias, las huellas, las importaciones y la reversión de cambios. El catálogo incluye 17 perfiles automáticos, 2 de importación y 11 combinaciones adicionales de varias actividades. Las cuatro historias en francés y New in Town han pasado la comprobación de carga de datos en Java Edition 26.3. Los menús y los cambios de idioma se han probado en GTK en los cinco idiomas, a 720p y 1080p, con cuatro mandos simulados. Las pruebas de datos y de resolución de dependencias de Fabric no validan los gráficos, los mixins ni los mandos físicos. Para probar las cuatro vistas, elige Les lettres de minuit y comprueba que el capítulo se reanuda después de que J4 salga y vuelva a entrar.

Con un JDK 21, `python3 bridge/animations/check.py` vuelve a generar el complemento de animaciones, compara el JAR y simula las entradas y salidas de J2 a J4. Añade como argumento la ruta del JAR oficial de Smooth Player Animations para comprobar también su huella y los dos métodos afectados. Tras una modificación, vuelve a generar el complemento con `python3 bridge/animations/build.py` y copia la huella SHA-256 del JAR en `graphismes.py`.

Para el relieve, `python3 bridge/relief/check.py` verifica el JAR y las seis partes de la skin en cuatro vistas simuladas. Pasa como argumento la ruta del JAR de Smooth Player Animations para comprobar también la firma de la segunda pasada de renderizado. Para volver a generar el complemento, usa `python3 bridge/relief/build.py` y actualiza `RELIEF_HASH` en `graphismes.py`.

#### Prueba de voz para dos equipos con Batocera

1. Comprueba el indicador de nivel de cada micrófono y abre una sala privada en **Minecraft clásico** con **Grupo** en el equipo anfitrión. Comprueba que se oye en ambos sentidos al mantener pulsado **Hotkey + L3** y que deja de oírse al soltarlo.
2. Añade un mando en el equipo anfitrión. Verifica que los jugadores de ese PC compartan el mismo micrófono. Aleja a los personajes de ambos equipos entre sí y comprueba que la conversación continúe.
3. Reinicia con **Proximidad** y **Por voz**. Prueba a silenciar el micrófono y comprueba luego que el volumen baja con la distancia. Termina conectándote con el chat de voz desactivado en el PC invitado.

#### Prueba de Online para dos equipos con Batocera

1. Usa dos conexiones a Internet distintas. Selecciona **Minecraft clásico** en ambos PC y crea una sala privada con contraseña en un mundo de prueba. En **Perfiles locales de VoxLink**, comprueba que esté seleccionado **No**, elige **Sí** y confirma con **Permitir y jugar**. Si ambos PC usan `Joueur1`, comprueba que el formulario proponga un nombre de invitado distinto.
2. En el PC invitado, comprueba que la sala no aparezca en la lista pública. Prueba con una contraseña incorrecta y vuelve a iniciar **Online VoxLink** con la correcta. Comprueba que el mod muestre el intento de conexión en Minecraft. Verifica que el juego entre en el mundo del anfitrión y que ambos jugadores se vean. Prueba después con un segundo mando en el equipo anfitrión.
3. Sal del mundo en el equipo anfitrión y comprueba que se desconecte al invitado. Abre otro mundo en la misma sesión y comprueba que el código anterior no permita entrar.
4. Repite la prueba con una combinación de **Supervivencia a la carta** que nunca hayas iniciado en estos PC. Pasa directamente de la ficha a **ONLINE → Online VoxLink**. Comprueba que **Perfiles locales de VoxLink** haya vuelto a **No** antes de seleccionar de nuevo **Sí**. Verifica que se conserve el nombre del invitado y que **JUGAR** mantenga el nombre de usuario local. Comprueba que una sala pública con otra combinación se mantenga oculta y prueba después con la misma selección en ambos equipos.
5. Si quieres probar la lista pública, usa únicamente el mundo de prueba. Cancela la primera publicación y confirma la siguiente. Verifica la copia de seguridad, la aparición de la sala en el segundo PC y su desaparición al cerrarla.

## Controles del mando

| Acción | Control |
| --- | --- |
| Mover el puntero en CLauncher | Stick izquierdo o cruceta |
| Mover el puntero en los menús de Minecraft | Stick izquierdo |
| Hacer clic | **A** en Xbox o **✕** en PlayStation |
| Activar **Play** en CLauncher | **Start / Options** |
| Abrir o cerrar el teclado virtual | **Hotkey + Select** o **Hotkey + R1** si Hotkey y Select están asignados al mismo botón |
| Volver a EmulationStation | **Hotkey + Start / Options** cierra Minecraft y CLauncher |

Para usar el teclado virtual, selecciona primero el campo de texto con J1. Desplázate con la cruceta o el stick izquierdo, confirma con **A / ✕** y cierra con **B / ○**. Couchcraft muestra su propio teclado para los perfiles de invitados.

## Pantalla dividida y LAN

- **En el mismo equipo**. Con J1, crea o abre un mundo en **Un jugador**. Una vez dentro, pulsa **Start / Options** en el mando de J2 y selecciona su perfil. Si necesitas asignar un mando libre a J1, pulsa **View / Create** en ese mando.
- **Si se apaga un mando durante la partida**, vuelve a encenderlo y espera un segundo. Si su vista sigue en pantalla y se reconoce el mando, recuperará su posición. Si no se pueden distinguir dos mandos, es posible que no se recupere la posición automáticamente. Para volver a controlar a J1 con un mando libre, pulsa **Select / View** o **Create**. **Start / Options** puede abrir la selección de un nuevo invitado.
- **Desde otro equipo**. Los mundos de un jugador se abren automáticamente a la LAN. En un equipo de la misma red con una versión compatible de Minecraft, entra en **Multijugador** y únete al mundo. Si el mundo no aparece en la lista, usa **Conexión directa** con la dirección IP del anfitrión y el puerto indicado en el chat.
- **Desactivar la apertura automática a la LAN**. En **Ajustes → Red**, selecciona **Abrir en LAN automáticamente → No** y guarda. Vuelve a activarla para alojar una sala de VoxLink.

## Mundos, mods y packs

Los datos del juego están en **`/userdata/saves/minecraft`**. Puedes acceder a ellos desde la carpeta compartida **saves → minecraft** y añadir tus contenidos con Minecraft cerrado.

| Ruta relativa | Contenido |
| --- | --- |
| `saves/` | Mundos de Minecraft |
| `saves/<monde>/datapacks/` | Datapacks de un mundo |
| `mods/` | Mods compatibles con Fabric y la versión de Minecraft instalada |
| `resourcepacks/` | Packs de recursos para activar en el juego |
| `config/` | Ajustes de los mods |
| `screenshots/` | Capturas de pantalla |

El lanzador y Java se instalan en `/userdata/system/minecraft-couchcraft`. El port utiliza su propia carpeta y su propia instalación de Java.

## Actualizaciones y solución de problemas

El [lanzador y su catálogo](#actualizaciones-del-lanzador) siguen el canal elegido durante la instalación. El port comprueba por separado, como máximo una vez al día, si hay correcciones compatibles para **Couchcraft 0.2.x** y **Temurin 25**. Las versiones de Minecraft y CLauncher están fijadas para cada versión publicada del port.

Para comprobar la instalación o buscar correcciones manualmente, ejecuta los siguientes comandos con Minecraft y CLauncher cerrados.

```sh
python3 /userdata/system/minecraft-couchcraft/install-minecraft-couchcraft.py verifier
python3 /userdata/system/minecraft-couchcraft/install-minecraft-couchcraft.py mettre-a-jour
```

| Registro | Ubicación |
| --- | --- |
| Minecraft | `/userdata/saves/minecraft/logs/latest.log` |
| CLauncher | `/userdata/system/minecraft-couchcraft/home/.clauncher/logs/` |
| Mando en CLauncher | `/userdata/system/minecraft-couchcraft/manette-clauncher.log` |
| Teclado virtual | `/userdata/system/minecraft-couchcraft/clavier-virtuel.log` |

Couchcraft clásico desactiva Sodium e Iris. El modo Omega del catálogo carga sus versiones adaptadas. Si los atajos del mando no responden, comprueba la asignación de **Hotkey**, **Start** y **Select** o **R1** en EmulationStation.

## Proyectos utilizados

- [CLauncher](https://github.com/chepupel123/CLauncher)
- [Couchcraft](https://github.com/zortos293/Couchcraft)
- [VoxLink Fabric](https://modrinth.com/mod/voxlink/version/1yxkyz6M) para las salas de Online VoxLink
- [Fabric](https://fabricmc.net/)
- [Eclipse Temurin](https://adoptium.net/)
