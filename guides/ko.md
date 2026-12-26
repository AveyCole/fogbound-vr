# Fogbound VR: 단계별 안내

[English](https://github.com/AveyCole/fogbound-vr#step-by-step-from-developer-mode-to-playing) | [Español](es.md) | [Português](pt-BR.md) | [Français](fr.md) | [Deutsch](de.md) | [Italiano](it.md) | [Polski](pl.md) | [Русский](ru.md) | [日本語](ja.md) | **한국어** | [简体中文](zh-CN.md)

[Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)

가지고 있는 디스크로 1999년 PlayStation 게임의 VR 버전을 만들어 자신의 Meta Quest에서 즐기세요.

**게임은 포함되어 있지 않습니다.** 이것은 비공식 팬 프로젝트입니다. Konami와 관련이 없으며 Konami의 승인을 받지 않았습니다. 아직 개발 중이지만 이미 충분히 플레이할 수 있습니다.

**프로그램과 게임은 영어로 되어 있습니다.** 그래서 프로그램의 버튼 이름은 영어 그대로 적었습니다. 휴대폰, 컴퓨터, 헤드셋의 메뉴 이름은 조금 다를 수 있습니다.

## 준비물

- Windows 10 또는 11(64비트) PC나 Mac, 그리고 약 3GB의 여유 공간.
- Meta Quest, **Meta Horizon** 앱이 설치된 휴대폰, 데이터 전송이 되는 USB-C 케이블.
- 직접 준비한 수정되지 않은 미국판 디스크(SLUS-00707) 이미지: 크기가 정확히 616,494,480바이트인 `.bin` 파일 하나. 다른 지역판은 사용할 수 없습니다.

Python, Java, Android Studio는 설치하지 않아도 됩니다.

## 개발자 모드 켜기(한 번만)

1. 헤드셋에서 쓰는 Meta 계정으로 로그인하고 [개발자 조직을 만드세요](https://developers.meta.com/vr/manage/organizations/create/). 무료이며 이름은 아무거나 괜찮습니다. 만 18세 이상이어야 합니다.
2. 전화번호나 결제 카드로 [계정을 인증하세요](https://developers.meta.com/vr/manage/verify/).
3. 휴대폰의 **Meta Horizon** 앱에서 헤드셋 아이콘, 사용 중인 헤드셋, **Headset Settings > Developer Mode**(헤드셋 설정 > 개발자 모드)를 차례로 누르고 켜세요. Meta의 안내는 [여기(영어)](https://developers.meta.com/vr/documentation/native/android/mobile-device-setup/)에 있습니다.

## 헤드셋 연결하기

4. USB-C 케이블로 Quest를 컴퓨터에 연결하고 착용하세요. USB 디버깅을 허용할지 물으면 **이 컴퓨터에서 항상 허용**(Always allow from this computer)을 선택하세요.

## 프로그램 받기

5. [Releases](https://github.com/AveyCole/fogbound-vr/releases/latest)에서 이름이 **Windows** 또는 **Mac**으로 끝나는 최신 zip 파일을 내려받고 폴더 전체의 압축을 푸세요.

## 게임 만들고 설치하기

6. 프로그램을 여세요.
   - **Windows:** **Fogbound Builder.exe**를 여세요. Windows가 알 수 없는 게시자라고 경고하면 **추가 정보 > 실행**을 선택하세요.
   - **Mac:** **터미널**을 열고 `bash`와 공백 한 칸을 입력하세요. **Fogbound Builder.command**를 창으로 끌어다 놓고 Return 키를 누르세요.
7. `.bin` 파일과 완성된 앱을 저장할 폴더를 선택하세요.
8. 만들기를 시작하세요.
   - **Windows:** **Install on Quest via USB**(USB로 Quest에 설치)에 체크한 다음 **Build and install**(만들고 설치)을 누르세요.
   - **Mac:** **Build and install**(만들고 설치)을 선택하세요.
9. 설치가 끝났다고 나올 때까지 창을 닫지 말고 헤드셋도 연결해 두세요. 30분 넘게 걸릴 수 있습니다.

## 플레이하기

10. 헤드셋에서 앱 라이브러리를 열고 필터를 **Unknown Sources**(알 수 없는 출처)로 바꾼 다음 **Fogbound XR Local**을 여세요. 헤드셋에 따라 필터가 조금 다르게 보일 수 있습니다.

## 도움말

**나중에 업데이트할 때:** 같은 컴퓨터를 사용하고 이전 버전을 제거하지 마세요. 제거하면 저장한 게임이 지워집니다.

**Windows가 헤드셋을 찾지 못하나요?** 케이블을 확인하고 헤드셋 안에 USB 디버깅 질문이 떠 있는지 보세요. 그래도 안 되면 [Meta의 USB 드라이버](https://developers.meta.com/vr/downloads/package/oculus-adb-drivers/)를 써 보세요. 압축을 풀고 `android_winusb.inf`를 마우스 오른쪽 버튼으로 클릭한 다음 **설치**를 선택하면 됩니다. 테스트에 사용한 Windows 11 PC는 이 드라이버 없이도 작동합니다.

**문제가 있나요?** [여기에 알려 주세요](https://github.com/AveyCole/fogbound-vr/issues).

**완성된 앱(APK)을 공유하지 마세요.** 디스크에 있던 게임 코드와 데이터가 들어 있습니다.

## 프로젝트 소개

**이 프로젝트는 AI의 도움을 받아 만들고 있습니다.** 코드는 제 지시에 따라 AI 도구(Claude와 Codex)로 작성했고, 제가 직접 플레이하며 테스트합니다. 새로운 효과음은 제가 직접 녹음했습니다. 이 번역도 AI로 만들었으니 어색한 부분이 있으면 [알려 주세요](https://github.com/AveyCole/fogbound-vr/issues).

**도움을 구합니다:** 남은 컷신을 게임 속 캐릭터, 장소, 목소리를 그대로 살린 1인칭 VR 장면으로 바꾸는 일을 도와줄 분을 찾고 있습니다. 애니메이션, 3D, VR 또는 게임의 내부 구조를 잘 아신다면 [여기에 인사를 남겨 주세요](https://github.com/AveyCole/fogbound-vr/issues).

Quest 2에서 테스트했습니다. Mac 버전은 새로 나왔으며, Mac에서 실제 디스크로 끝까지 만들었다는 보고는 아직 없습니다. 나머지 정보는 [영어 페이지](https://github.com/AveyCole/fogbound-vr)에 있습니다.

## 후원하기

언제나처럼 무료입니다. 하지만 제가 만든 것이 정말 마음에 들어 커피 한 잔을 사 주시거나 계속되는 개발을 후원하고 싶으시다면 진심으로 감사하겠습니다. 아래 링크에서 하실 수 있습니다.

[Ko-fi](https://ko-fi.com/aveycole) | [Buy Me a Coffee](https://buymeacoffee.com/aveycole)
