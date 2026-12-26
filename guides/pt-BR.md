# Fogbound VR: guia passo a passo

[English](https://github.com/AveyCole/fogbound-vr#step-by-step-from-developer-mode-to-playing) | [Español](es.md) | **Português** | [Français](fr.md) | [Deutsch](de.md) | [Italiano](it.md) | [Polski](pl.md) | [Русский](ru.md) | [日本語](ja.md) | [한국어](ko.md) | [简体中文](zh-CN.md)

[Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)

Crie uma versão em realidade virtual do jogo de PlayStation de 1999 para o seu próprio Meta Quest, a partir do seu próprio disco.

**O jogo não está incluído.** Este é um projeto não oficial feito por fãs. Não é afiliado à Konami nem endossado por ela. Ainda está em desenvolvimento, mas já é totalmente jogável.

**O programa e o jogo estão em inglês.** Por isso, os botões do programa aparecem aqui em inglês. Os nomes dos menus no seu celular, computador ou headset podem variar um pouco.

## Do que você precisa

- Um PC com Windows 10 ou 11 (64 bits) ou um Mac, com cerca de 3 GB livres.
- Um Meta Quest, um celular com o app **Meta Horizon** e um cabo USB-C que transmita dados.
- Sua própria imagem sem modificações do disco americano (SLUS-00707): um arquivo `.bin` de exatamente 616.494.480 bytes. Versões de outras regiões não funcionam.

Você não precisa instalar Python, Java nem Android Studio.

## Ative o modo de desenvolvedor (uma única vez)

1. Entre com a conta da Meta que você usa no headset e [crie uma organização de desenvolvedores](https://developers.meta.com/vr/manage/organizations/create/). É grátis e qualquer nome serve. Você precisa ter 18 anos ou mais.
2. [Verifique sua conta](https://developers.meta.com/vr/manage/verify/) com um número de telefone ou um cartão de pagamento.
3. No app **Meta Horizon** do celular, toque no ícone do headset, depois no seu headset e em **Configurações do headset > Modo de desenvolvedor**, e ative-o. As instruções da Meta em português estão [aqui](https://developers.meta.com/vr/documentation/native/android/mobile-device-setup/?locale=pt_BR).

## Conecte o headset

4. Conecte o Quest ao computador com o cabo USB-C e coloque-o. Quando ele perguntar se deve permitir a depuração USB, escolha **Sempre permitir a partir deste computador**.

## Baixe o programa

5. Baixe o zip mais recente que termina em **Windows** ou **Mac** em [Releases](https://github.com/AveyCole/fogbound-vr/releases/latest) e extraia a pasta inteira.

## Crie e instale o jogo

6. Abra o programa:
   - **Windows:** abra **Fogbound Builder.exe**. Se o Windows avisar que o fornecedor é desconhecido, escolha **Mais informações > Executar assim mesmo**.
   - **Mac:** abra o **Terminal**, digite `bash` e um espaço, arraste **Fogbound Builder.command** para a janela e pressione Return.
7. Escolha seu arquivo `.bin` e uma pasta para salvar o app pronto.
8. Comece:
   - **Windows:** marque **Install on Quest via USB** (instalar no Quest por USB) e depois pressione **Build and install** (criar e instalar).
   - **Mac:** escolha **Build and install** (criar e instalar).
9. Deixe a janela aberta e o headset conectado até o programa dizer que está instalado. Isso pode levar mais de meia hora.

## Jogue

10. No headset, abra a biblioteca de apps, coloque o filtro em **Unknown Sources** (fontes desconhecidas) e abra **Fogbound XR Local**. O filtro pode ser um pouco diferente no seu headset.

## Ajuda

**Para atualizar depois:** use o mesmo computador e não desinstale a versão antiga, porque isso apaga seus jogos salvos.

**O Windows não encontra o headset?** Verifique o cabo e veja dentro do headset se aparece a pergunta sobre a depuração USB. Se isso não ajudar, tente o [driver USB da Meta](https://developers.meta.com/vr/downloads/package/oculus-adb-drivers/): descompacte-o, clique com o botão direito em `android_winusb.inf` e escolha **Instalar**. O PC com Windows 11 usado nos testes funciona sem ele.

**Algum problema?** [Avise aqui](https://github.com/AveyCole/fogbound-vr/issues).

**Não compartilhe o app (APK) pronto.** Ele contém código e dados do jogo do seu disco.

## Sobre este projeto

**Este projeto é feito com ajuda de IA.** O código foi escrito com ferramentas de IA (Claude e Codex), com a minha direção e os meus testes de jogo. Os sons novos são gravações minhas. Esta tradução também foi feita com IA: se algo soar errado, [me avise](https://github.com/AveyCole/fogbound-vr/issues).

**Procura-se ajuda:** procuro pessoas que ajudem a transformar as outras cenas de vídeo em cenas de realidade virtual em primeira pessoa, com os personagens, lugares e vozes do próprio jogo. Se você entende de animação, 3D, realidade virtual ou de como o jogo funciona por dentro, [diga oi aqui](https://github.com/AveyCole/fogbound-vr/issues).

Testado em um Quest 2. A versão para Mac é nova e ninguém confirmou ainda uma criação completa em um Mac com um disco real. As demais informações estão [em inglês](https://github.com/AveyCole/fogbound-vr).

## Apoie o projeto

É grátis, como sempre, mas se você ama o que eu fiz e quer me pagar um café ou apoiar o desenvolvimento, eu agradeço imensamente. Você pode fazer isso nestes links:

[Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)
