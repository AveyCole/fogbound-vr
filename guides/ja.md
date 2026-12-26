# Fogbound VR：手順ガイド

[English](https://github.com/AveyCole/fogbound-vr#step-by-step-from-developer-mode-to-playing) | [Español](es.md) | [Português](pt-BR.md) | [Français](fr.md) | [Deutsch](de.md) | [Italiano](it.md) | [Polski](pl.md) | [Русский](ru.md) | **日本語** | [한국어](ko.md) | [简体中文](zh-CN.md)

[Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)

1999年のPlayStationゲームのVR版を、お持ちのディスクから、ご自分のMeta Quest用に作成できます。

**ゲーム本体は含まれていません。** これは非公式のファンプロジェクトです。コナミとは関係がなく、公認も受けていません。まだ開発中ですが、すでに問題なく遊べる状態です。

**プログラムとゲームは英語です。** そのため、プログラムのボタン名は英語のまま記載しています。スマートフォン、パソコン、ヘッドセットのメニュー名は、少し異なる場合があります。

## 必要なもの

- Windows 10または11（64ビット）のパソコン、またはMac。約3 GBの空き容量が必要です。
- Meta Quest、**Meta Horizon**アプリを入れたスマートフォン、データ通信ができるUSB-Cケーブル。
- ご自分で用意した、改変していない米国版ディスク（SLUS-00707）のイメージ。ちょうど616,494,480バイトの`.bin`ファイル1つです。日本版など、ほかの地域の版は使えません。

Python、Java、Android Studioをインストールする必要はありません。

## 開発者モードをオンにする（最初の1回だけ）

1. ヘッドセットで使っているMetaアカウントでログインし、[開発者の組織を作成](https://developers.meta.com/vr/manage/organizations/create/)します。無料で、名前は何でもかまいません。18歳以上である必要があります。
2. 電話番号または支払い用カードで[アカウントを認証](https://developers.meta.com/vr/manage/verify/)します。
3. スマートフォンの**Meta Horizon**アプリで、ヘッドセットのアイコン、お使いのヘッドセット、**Headset Settings（ヘッドセット設定）> Developer Mode（開発者モード）** の順にタップし、オンにします。Metaの日本語の説明は[こちら](https://developers.meta.com/vr/documentation/native/android/mobile-device-setup/?locale=ja_JP)です。

## ヘッドセットを接続する

4. USB-CケーブルでQuestをパソコンに接続し、装着します。USBデバッグの許可を求められたら、**このパソコンからの USB デバッグを常に許可する**（Always allow from this computer）を選びます。

## プログラムをダウンロードする

5. [Releases](https://github.com/AveyCole/fogbound-vr/releases/latest)から、名前の最後が**Windows**または**Mac**の最新のzipをダウンロードし、フォルダ全体を展開します。

## ゲームを作成してインストールする

6. プログラムを開きます。
   - **Windows：** **Fogbound Builder.exe**を開きます。発行元が不明だという警告が出たら、**詳細情報 > 実行**を選びます。
   - **Mac：** **ターミナル**を開き、`bash`と半角スペースを入力します。**Fogbound Builder.command**をウインドウにドラッグし、Returnキーを押します。
7. `.bin`ファイルと、完成したアプリの保存先フォルダを選びます。
8. 作成を始めます。
   - **Windows：** **Install on Quest via USB**（USBでQuestにインストール）にチェックを入れ、**Build and install**（作成してインストール）を押します。
   - **Mac：** **Build and install**（作成してインストール）を選びます。
9. インストール完了と表示されるまで、ウインドウを閉じず、ヘッドセットも接続したままにします。30分以上かかることがあります。

## 遊ぶ

10. ヘッドセットでアプリのライブラリを開き、フィルターを**Unknown Sources**（不明なソース、提供元不明）にして、**Fogbound XR Local**を開きます。フィルターの表示は、お使いのヘッドセットで少し異なる場合があります。

## 困ったときは

**あとで更新するとき：** 同じパソコンを使い、古い版をアンインストールしないでください。アンインストールするとセーブデータが消えます。

**Windowsがヘッドセットを認識しないとき：** ケーブルを確認し、ヘッドセットの中にUSBデバッグの確認が出ていないか見てください。それでもだめなら、[MetaのUSBドライバー](https://developers.meta.com/vr/downloads/package/oculus-adb-drivers/)を試してください。展開して`android_winusb.inf`を右クリックし、**インストール**を選びます。テストに使ったWindows 11のパソコンでは、このドライバーなしで動いています。

**うまくいかないとき：** [こちらで報告してください](https://github.com/AveyCole/fogbound-vr/issues)。

**完成したアプリ（APK）は共有しないでください。** お持ちのディスクのゲームコードとデータが含まれています。

## このプロジェクトについて

**このプロジェクトはAIの助けを借りて作られています。** コードは私の指示のもとAIツール（ClaudeとCodex）で書かれ、私が実際に遊んでテストしています。新しい効果音は私が録音したものです。この翻訳もAIで作成しました。おかしなところがあれば、[教えてください](https://github.com/AveyCole/fogbound-vr/issues)。

**協力者を募集しています：** 残りのムービーを、ゲーム自体のキャラクター、場所、声を使った一人称のVRシーンに作り変えるのを手伝ってくれる方を探しています。アニメーション、3D、VR、またはゲーム内部の仕組みに詳しい方は、[ぜひ声をかけてください](https://github.com/AveyCole/fogbound-vr/issues)。

Quest 2でテストしました。Mac版は新しく、Macで実際のディスクから最後まで作成できたという報告はまだありません。そのほかの情報は[英語のページ](https://github.com/AveyCole/fogbound-vr)にあります。

## 応援する

いつもどおり無料です。それでも、私の作ったものを気に入って、コーヒーをおごりたい、開発の継続を応援したいと思っていただけたら、とてもうれしいです。次のリンクから応援できます。

[Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)
