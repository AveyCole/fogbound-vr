# Fogbound VR：分步指南

[English](https://github.com/AveyCole/fogbound-vr#step-by-step-from-developer-mode-to-playing) | [Español](es.md) | [Português](pt-BR.md) | [Français](fr.md) | [Deutsch](de.md) | [Italiano](it.md) | [Polski](pl.md) | [Русский](ru.md) | [日本語](ja.md) | [한국어](ko.md) | **简体中文**

[Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)

用你自己的光盘，为你自己的 Meta Quest 制作 1999 年那款 PlayStation 游戏的 VR 版本。

**不包含游戏本身。** 这是一个非官方的粉丝项目，与科乐美（Konami）没有关联，也未获其认可。项目仍在开发中，但已经完全可以游玩。

**程序和游戏都是英文的。** 因此程序里的按钮在这里保留英文名称。手机、电脑或头显上的菜单名称可能略有不同。

## 你需要准备

- 一台 Windows 10 或 11（64 位）电脑，或一台 Mac，并有约 3 GB 可用空间。
- 一台 Meta Quest、一部装有 **Meta Horizon** 应用的手机，以及一根能传输数据的 USB-C 线。
- 你自己的、未经修改的美版光盘（SLUS-00707）镜像：一个大小正好为 616,494,480 字节的 `.bin` 文件。其他地区的版本不能使用。

不需要安装 Python、Java 或 Android Studio。

## 打开开发者模式（只需一次）

1. 用你在头显上使用的 Meta 账户登录，并[创建一个开发者组织](https://developers.meta.com/vr/manage/organizations/create/)。这是免费的，名称随意。你必须年满 18 岁。
2. 用手机号码或支付卡[验证你的账户](https://developers.meta.com/vr/manage/verify/)。
3. 在手机的 **Meta Horizon** 应用中，依次轻触头显图标、你的头显、**头戴设备设置 > 开发者模式**（Headset Settings > Developer Mode），然后将其打开。Meta 的中文说明在[这里](https://developers.meta.com/vr/documentation/native/android/mobile-device-setup/?locale=zh_CN)。

## 连接头显

4. 用 USB-C 线把 Quest 连接到电脑，然后戴上它。当它询问是否允许 USB 调试时，选择**一律允许使用这台计算机进行调试**（Always allow from this computer）。

## 下载程序

5. 从 [Releases](https://github.com/AveyCole/fogbound-vr/releases/latest) 下载名称以 **Windows** 或 **Mac** 结尾的最新 zip 文件，然后解压整个文件夹。

## 制作并安装游戏

6. 打开程序：
   - **Windows：** 打开 **Fogbound Builder.exe**。如果 Windows 警告发布者未知，请选择**更多信息 > 仍要运行**。
   - **Mac：** 打开**终端**，输入 `bash` 和一个空格，把 **Fogbound Builder.command** 拖到窗口中，然后按 Return 键。
7. 选择你的 `.bin` 文件，以及保存成品应用的文件夹。
8. 开始制作：
   - **Windows：** 勾选 **Install on Quest via USB**（通过 USB 安装到 Quest），然后按 **Build and install**（制作并安装）。
   - **Mac：** 选择 **Build and install**（制作并安装）。
9. 在程序提示安装完成之前，不要关闭窗口，也不要断开头显。这可能需要半个多小时。

## 开始游玩

10. 在头显上打开应用库，把筛选条件设为 **Unknown Sources**（未知来源），然后打开 **Fogbound XR Local**。你的头显上的筛选条件可能看起来略有不同。

## 帮助

**以后更新：** 请使用同一台电脑，并且不要卸载旧版本，否则存档会被删除。

**Windows 找不到头显？** 检查数据线，并看看头显里是否有关于 USB 调试的询问。如果还不行，可以试试 [Meta 的 USB 驱动程序](https://developers.meta.com/vr/downloads/package/oculus-adb-drivers/)：解压后，右键点击 `android_winusb.inf`，选择**安装**。用于测试的 Windows 11 电脑不装它也能正常工作。

**遇到问题？** [请在这里反馈](https://github.com/AveyCole/fogbound-vr/issues)。

**不要分享做好的应用（APK）。** 其中包含来自你光盘的游戏代码和数据。

## 关于本项目

**本项目借助 AI 制作。** 代码由 AI 工具（Claude 和 Codex）在我的指导下编写，并由我亲自试玩测试。新增的音效是我自己录制的。这份翻译也是用 AI 完成的，如果有不通顺的地方，[请告诉我](https://github.com/AveyCole/fogbound-vr/issues)。

**寻求帮助：** 我正在寻找愿意帮忙的人，把其余的过场动画改成第一人称 VR 场景，并使用游戏自身的角色、地点和配音。如果你懂动画、3D、VR 或游戏的内部原理，[欢迎来这里打个招呼](https://github.com/AveyCole/fogbound-vr/issues)。

已在 Quest 2 上测试。Mac 版是新推出的，目前还没有人反馈在 Mac 上用真实光盘完整制作成功。其他信息请看[英文页面](https://github.com/AveyCole/fogbound-vr)。

## 支持本项目

它一如既往地免费。如果你喜欢我做的东西，想请我喝杯咖啡或支持后续开发，我将万分感激。你可以通过以下链接支持：

[Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)
