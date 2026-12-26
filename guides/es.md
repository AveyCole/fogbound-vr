# Fogbound VR: guía paso a paso

[English](https://github.com/AveyCole/fogbound-vr#step-by-step-from-developer-mode-to-playing) | **Español** | [Português](pt-BR.md) | [Français](fr.md) | [Deutsch](de.md) | [Italiano](it.md) | [Polski](pl.md) | [Русский](ru.md) | [日本語](ja.md) | [한국어](ko.md) | [简体中文](zh-CN.md)

[Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)

Crea una versión en realidad virtual del juego de PlayStation de 1999 para tu propio Meta Quest, a partir de tu propio disco.

**El juego no está incluido.** Este es un proyecto no oficial hecho por fans. No está afiliado a Konami ni cuenta con su respaldo. Sigue en desarrollo, pero ya es totalmente jugable.

**El programa y el juego están en inglés.** Por eso los botones del programa aparecen aquí en inglés. Los nombres de los menús de tu teléfono, tu computadora o tu visor pueden variar un poco.

## Qué necesitas

- Una PC con Windows 10 u 11 (64 bits) o una Mac, con unos 3 GB libres.
- Un Meta Quest, un teléfono con la app **Meta Horizon** y un cable USB-C que transmita datos.
- Tu propia imagen sin modificar del disco de Estados Unidos (SLUS-00707): un archivo `.bin` de exactamente 616 494 480 bytes. Las versiones de otras regiones, como la europea (PAL), no funcionan.

No necesitas instalar Python, Java ni Android Studio.

## Activa el modo de desarrollador (una sola vez)

1. Inicia sesión con la cuenta de Meta que usas en tu visor y [crea una organización de desarrolladores](https://developers.meta.com/vr/manage/organizations/create/). Es gratis y sirve cualquier nombre. Debes tener 18 años o más.
2. [Verifica tu cuenta](https://developers.meta.com/vr/manage/verify/) con un número de teléfono o una tarjeta de pago.
3. En la app **Meta Horizon** de tu teléfono, toca el ícono del visor, luego tu visor y después **Configuración del visor > Modo desarrollador**, y actívalo. Las instrucciones de Meta en español están [aquí](https://developers.meta.com/vr/documentation/native/android/mobile-device-setup/?locale=es_LA).

## Conecta el visor

4. Conecta el Quest a tu computadora con el cable USB-C y póntelo. Cuando te pregunte si quieres permitir la depuración por USB, elige **Permitir siempre desde esta computadora**.

## Descarga el programa

5. Descarga el zip más reciente que termina en **Windows** o **Mac** desde [Releases](https://github.com/AveyCole/fogbound-vr/releases/latest) y extrae la carpeta completa.

## Crea e instala el juego

6. Abre el programa:
   - **Windows:** abre **Fogbound Builder.exe**. Si Windows avisa que el editor es desconocido, elige **Más información > Ejecutar de todas formas**.
   - **Mac:** abre **Terminal**, escribe `bash` y un espacio, arrastra **Fogbound Builder.command** a la ventana y presiona Retorno.
7. Elige tu archivo `.bin` y una carpeta para guardar la app terminada.
8. Empieza:
   - **Windows:** marca **Install on Quest via USB** (instalar en el Quest por USB) y luego presiona **Build and install** (crear e instalar).
   - **Mac:** elige **Build and install** (crear e instalar).
9. Deja la ventana abierta y el visor conectado hasta que el programa diga que está instalado. Puede tardar más de media hora.

## Juega

10. En el visor, abre tu biblioteca de apps, pon el filtro en **Unknown Sources** (orígenes desconocidos) y abre **Fogbound XR Local**. El filtro puede verse un poco distinto en tu visor.

## Ayuda

**Para actualizar más adelante:** usa la misma computadora y no desinstales la versión anterior, porque eso borra tus partidas guardadas.

**¿Windows no encuentra el visor?** Revisa el cable y mira dentro del visor si aparece la pregunta sobre la depuración por USB. Si eso no ayuda, prueba el [controlador USB de Meta](https://developers.meta.com/vr/downloads/package/oculus-adb-drivers/): descomprímelo, haz clic derecho en `android_winusb.inf` y elige **Instalar**. La PC con Windows 11 que se usó en las pruebas funciona sin él.

**¿Tienes problemas?** [Avisa aquí](https://github.com/AveyCole/fogbound-vr/issues).

**No compartas la app (APK) terminada.** Contiene código y datos del juego de tu disco.

## Sobre este proyecto

**Este proyecto se hace con ayuda de IA.** El código se escribió con herramientas de IA (Claude y Codex), con mi dirección y mis pruebas de juego. Los sonidos nuevos son grabaciones mías. Esta traducción también se hizo con IA: si algo suena mal, [avísame](https://github.com/AveyCole/fogbound-vr/issues).

**Se busca ayuda:** busco personas que ayuden a convertir las demás escenas de video en escenas de realidad virtual en primera persona, con los personajes, lugares y voces del propio juego. Si sabes de animación, 3D, realidad virtual o de cómo funciona el juego por dentro, [saluda aquí](https://github.com/AveyCole/fogbound-vr/issues).

Se probó en un Quest 2. La versión para Mac es nueva y todavía nadie ha confirmado una creación completa en una Mac con un disco real. El resto de la información está [en inglés](https://github.com/AveyCole/fogbound-vr).

## Apoya el proyecto

Es gratis, como siempre, pero si te encanta lo que he hecho y quieres invitarme un café o apoyar el desarrollo, te lo agradeceré muchísimo. Puedes hacerlo en estos enlaces:

[Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)
