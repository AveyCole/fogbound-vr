# Fogbound VR : guide étape par étape

[English](https://github.com/AveyCole/fogbound-vr#step-by-step-from-developer-mode-to-playing) | [Español](es.md) | [Português](pt-BR.md) | **Français** | [Deutsch](de.md) | [Italiano](it.md) | [Polski](pl.md) | [Русский](ru.md) | [日本語](ja.md) | [한국어](ko.md) | [简体中文](zh-CN.md)

[Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)

Créez une version en réalité virtuelle du jeu PlayStation de 1999 pour votre propre Meta Quest, à partir de votre propre disque.

**Le jeu n’est pas inclus.** Ceci est un projet de fans non officiel. Il n’est ni affilié à Konami ni approuvé par Konami. Il est encore en développement, mais déjà entièrement jouable.

**Le programme et le jeu sont en anglais.** Les boutons du programme sont donc indiqués ici en anglais. Les noms des menus de votre téléphone, de votre ordinateur ou de votre casque peuvent varier un peu.

## Ce qu’il vous faut

- Un PC sous Windows 10 ou 11 (64 bits) ou un Mac, avec environ 3 Go d’espace libre.
- Un Meta Quest, un téléphone avec l’application **Meta Horizon** et un câble USB-C qui transmet les données.
- Votre propre image non modifiée du disque américain (SLUS-00707) : un fichier `.bin` d’exactement 616 494 480 octets. Les versions d’autres régions, comme la version européenne (PAL), ne fonctionnent pas.

Vous n’avez pas besoin d’installer Python, Java ou Android Studio.

## Activer le mode développeur (une seule fois)

1. Connectez-vous avec le compte Meta que vous utilisez sur votre casque et [créez une organisation de développeurs](https://developers.meta.com/vr/manage/organizations/create/). C’est gratuit et n’importe quel nom convient. Vous devez avoir 18 ans ou plus.
2. [Vérifiez votre compte](https://developers.meta.com/vr/manage/verify/) avec un numéro de téléphone ou une carte de paiement.
3. Dans l’application **Meta Horizon** de votre téléphone, touchez l’icône du casque, puis votre casque, puis **Paramètres du casque > Mode développeur·se**, et activez-le. Les instructions de Meta en français sont [ici](https://developers.meta.com/vr/documentation/native/android/mobile-device-setup/?locale=fr_FR).

## Brancher le casque

4. Branchez le Quest à votre ordinateur avec le câble USB-C et mettez-le. Quand il demande d’autoriser le débogage USB, choisissez **Toujours autoriser sur cet ordinateur**.

## Télécharger le programme

5. Téléchargez le zip le plus récent se terminant par **Windows** ou **Mac** dans [Releases](https://github.com/AveyCole/fogbound-vr/releases/latest), puis extrayez le dossier entier.

## Créer et installer le jeu

6. Ouvrez le programme :
   - **Windows :** ouvrez **Fogbound Builder.exe**. Si Windows signale un éditeur inconnu, choisissez **Informations complémentaires > Exécuter quand même**.
   - **Mac :** ouvrez **Terminal**, tapez `bash` et une espace, faites glisser **Fogbound Builder.command** dans la fenêtre et appuyez sur Retour.
7. Choisissez votre fichier `.bin` et un dossier pour l’application terminée.
8. Lancez la création :
   - **Windows :** cochez **Install on Quest via USB** (installer sur le Quest par USB), puis cliquez sur **Build and install** (créer et installer).
   - **Mac :** choisissez **Build and install** (créer et installer).
9. Laissez la fenêtre ouverte et le casque branché jusqu’à ce que le programme indique que l’installation est terminée. Cela peut prendre plus d’une demi-heure.

## Jouer

10. Dans le casque, ouvrez votre bibliothèque d’applications, réglez le filtre sur **Unknown Sources** (sources inconnues) et ouvrez **Fogbound XR Local**. Le filtre peut être un peu différent sur votre casque.

## Aide

**Pour une mise à jour :** utilisez le même ordinateur et ne désinstallez pas l’ancienne version, car cela efface vos sauvegardes.

**Windows ne trouve pas le casque ?** Vérifiez le câble et regardez dans le casque si la question sur le débogage USB s’affiche. Si cela ne suffit pas, essayez le [pilote USB de Meta](https://developers.meta.com/vr/downloads/package/oculus-adb-drivers/) : décompressez-le, faites un clic droit sur `android_winusb.inf` et choisissez **Installer**. Le PC sous Windows 11 utilisé pour les tests fonctionne sans lui.

**Un problème ?** [Signalez-le ici](https://github.com/AveyCole/fogbound-vr/issues).

**Ne partagez pas l’application (APK) terminée.** Elle contient du code et des données du jeu provenant de votre disque.

## À propos du projet

**Ce projet est réalisé avec l’aide de l’IA.** Le code a été écrit avec des outils d’IA (Claude et Codex), sous ma direction, et je teste le jeu moi-même. Les nouveaux sons sont mes propres enregistrements. Cette traduction a aussi été faite avec l’IA : si quelque chose sonne faux, [dites-le-moi](https://github.com/AveyCole/fogbound-vr/issues).

**Aide recherchée :** je cherche des personnes pour transformer les autres cinématiques en scènes de réalité virtuelle à la première personne, avec les personnages, les lieux et les voix du jeu lui-même. Si vous connaissez l’animation, la 3D, la réalité virtuelle ou le fonctionnement interne du jeu, [venez dire bonjour ici](https://github.com/AveyCole/fogbound-vr/issues).

Testé sur un Quest 2. La version Mac est nouvelle et personne n’a encore confirmé une création complète sur un Mac avec un vrai disque. Les autres informations sont [en anglais](https://github.com/AveyCole/fogbound-vr).

## Soutenir le projet

C’est gratuit, comme toujours, mais si vous adorez ce que j’ai fait et que vous voulez m’offrir un café ou soutenir la suite du développement, cela me touchera énormément. Vous pouvez le faire avec ces liens :

[Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)
