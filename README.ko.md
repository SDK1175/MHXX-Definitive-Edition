# MHXX Definitive Edition

<p><a href="README.md">English</a> · <b>한국어</b></p>

**MHGU Definitive Edition을 몬스터헌터 더블크로스(Nintendo Switch, 일본판 1.5.1)로 옮긴 버전입니다.**

Scrimas님과 기여자분들의 [MHGU Definitive Edition](https://github.com/Scrimas/MHGU-Definitive-Edition)은
MH4U와 MH3U의 몬스터를 몬스터헌터 더블크로스 영문판(MHGU)에 넣는 모드입니다. 몬스터마다 고유한 패턴과 함께 사냥터,
음악, 퀘스트, 장비, 몬스터 도감이 들어 있습니다. 이 포크는 같은 모드를 덥크 PC 포팅인
[MHXX Recomp](https://github.com/SDK1175/MHXXRecomp)에서 **몬스터헌터 더블크로스(MHXX)** 로 돌아가게 합니다.
MHGU는 MHXX를 바탕으로 만든 게임입니다.

> [!IMPORTANT]
> 이 포크의 문제는 원본 프로젝트에 올리지 말아 주세요. 이 저장소의
> [Issues](https://github.com/SDK1175/MHXX-Definitive-Edition/issues)나 MHXX Recomp의
> [제보 사이트](https://mhxx-port-report.duckdns.org)로 알려 주세요.

## 받기와 설치

릴리스: [MHXX Definitive Edition](https://github.com/SDK1175/MHXX-Definitive-Edition/releases) (`-mhxx`로 끝나는
태그). **MHXX Recomp 0.11.3 이상이 필요합니다.**

1. `MHXX-DE-<버전>.zip`을 받습니다.
2. MHXX Recomp 폴더의 `mods` 폴더에 압축을 풉니다. `mods\MHXX-DE\` 안에 `exefs`, `romfs`, `mod.json`이 있으면
   됩니다.
3. 예전에 영문판(MHGU)용 Definitive Edition 폴더를 직접 넣으셨다면 그 폴더는 지워 주세요. 영문판용은 덥크에서 돌아가지
   않습니다.

**첫 실행은 1분 정도 검은 화면이 이어질 수 있습니다.** MHXX Recomp가 모드의 텍스처 1만여 장을 덥크 파일에 맞춰 넣는
중이며, 다음 실행부터는 바로 켜집니다.

## 들어 있는 것

6.0.1 릴리스에는 원본 6.0.1 모드가 전부 들어 있습니다.

- **4U 몬스터 36종**: Gogmazios, Dalamadur, Shah Dalamadur, Stygian Zinogre, Black Gravios, Monoblos,
  White Monoblos, Rusted Kushala Daora, Dah'ren Mohran, Crimson Fatalis, 극한 개체 8종(Rajang, Deviljho, Zinogre,
  Gravios, Diablos, Tidal Najarala, Tigrex, Seregios), 아종·변종 등
- **4U 맵 10개**: Speartip Crag, Battlequarters(4번째 구역 포함), Heaven's Mount, Great Desert, Everwood,
  Sunken Hollow, Tower Summit 등. 미니맵·전체 지도 포함
- **극한 개체 시스템**: 붉은 기운, 단단한 부위 튕겨냄, 약화(극복), 광룡 바이러스, 4U BGM
- **돌비석**: 아이템 상자 → 장비 관리 → 돌비석 관리에서 2개를 골라 퀘스트에서 사용
- **Apex Deviants 탭**: 집회소 퀘스트 카운터
- **아이템 상자 46페이지**, 장비 상자 확장, 마이 세트 200칸
- 4U 몬스터 장비, 소재, 크기 기록(금관)

알아 두기:

- **퀘스트·장비·아이템 이름은 영어입니다.** 모드에 일본어·한국어 텍스트가 없습니다. 덥크에 원래 있는 몬스터는 게임의
  이름(한글패치 등)으로 나옵니다.
- **G급 퀘스트**(고그마지오스 등)는 덥크 방식대로 **용식선 주점**에서 받습니다.
- **세이브**: 모드가 추가한 것(아이템, 장비, 퀘스트 기록)은 세이브 폴더의 `mhgu_de_1.bin` 등 모드 전용 파일에 따로
  저장됩니다. 세이브를 백업할 때 같이 백업해 주세요. 모드를 빼도 원래 세이브는 그대로 남습니다.
- **멀티**: 같이 하는 사람 모두 같은 버전의 모드와 MHXX Recomp를 써야 합니다.
- **MHGU Utility 계열 플러그인**(Hunter's Compendium 등): 아이템 상자 정리 버튼에서 게임이 꺼질 수 있습니다. 그러면
  그 플러그인을 빼 주세요.
- 아직 확인하지 못한 것: 일부 이벤트 퀘스트.

## 따로 포팅한 이유

MHGU는 MHXX의 업데이트판이라 두 게임 코드의 대부분이 같습니다. 하지만 원본 모드는 MHGU 실행 파일에 맞춰 만들어져 있어
MHXX에서는 그대로 불러올 수 없습니다.

- MHGU 코드의 약 98%가 MHXX와 명령어 단위로 같습니다. 몬스터 포팅의 바탕이 되는 클래스도 두 게임에서 구조가 같습니다
  (예: 몬스터 기본 클래스는 둘 다 0xCAC0 바이트).
- 모드 코드는 원본 노트에 적힌 MHGU 주소를 그대로 씁니다. 빌드가 그 주소를 MHXX 주소로 바꿉니다
  (`tools/gu2xx.tsv`, `tools/xx.py`). MHXX에 대응하는 주소가 없으면 그 줄에서 빌드가 멈추므로 추측으로 넣는 주소는
  없습니다.
- MHGU와 MHXX는 일부 파일(퀘스트·맵 파일, 맵 UI)을 두는 위치가 다릅니다. `tools/mhxx_romfs.py`가 MHXX가 찾는 위치에
  그 파일들을 추가합니다.
- 원본의 변경 사항을 그때그때 합칠 수 있습니다.

## 필요한 것

- [MHXX Recomp](https://github.com/SDK1175/MHXXRecomp) 0.11.3 이상과, 본인 기기에서 뽑은 몬스터헌터 더블크로스
  Nintendo Switch Ver. **일본판 1.5.1**. 다른 실행 방법(에뮬레이터, Atmosphère)은 시험하지 않았습니다.

이 저장소에는 게임 파일, 키, 변환된 에셋이 없으며 앞으로도 넣지 않습니다.

## 빌드

빌드는 원본과 같습니다([CONTRIBUTING.md](CONTRIBUTING.md), 영어): Python 3.11 이상, LLVM(clang, lld), Linux 또는
Windows(MSYS2 UCRT64). MHXX용은 먼저 본인 MHXX 실행 파일을 준비한 다음, 모듈을 빌드하고 압축을 푼 원본 릴리스와 함께
묶습니다.

```sh
python3 tools/setup_xx.py <본인 MHXX ExeFS 폴더>   # dump/xx_main/ 을 만듭니다 (본인 PC에만 남음)
python3 module/build.py
python3 tools/mhxx_package.py <원본 릴리스의 "MHGU Definitive Edition" 폴더> <결과 폴더>
```

극한 개체(Frenzy) 표는 `dump/4u/`에 본인의 MH4U 파일이 있을 때 그것으로 만듭니다. 없으면 빌드가 그렇다고 알리고 표를
비워 둡니다.

## 크레딧

몬스터 포팅, 모드의 엔진과 도구는 모두 **Scrimas님과
[MHGU Definitive Edition](https://github.com/Scrimas/MHGU-Definitive-Edition) 기여자분들**의 작업입니다.
[CREDITS.md](CREDITS.md)를 보세요. 이 포크는 MHXX에 맞게 옮기기만 했습니다.

- [@Rukasu1609](https://github.com/Rukasu1609): Black Gravios부터 Great Jaggi까지 몬스터 24종 포팅
- [@jM5557](https://github.com/jM5557): yuzu, Eden 등 yuzu 기반 에뮬레이터 지원
- [Jeremiah V10](https://fanonmonsterhunter.fandom.com/wiki/User:Jeremiah_V10): Crimson Fatalis 아이콘

## 라이선스

원본과 같은 GNU General Public License v3.0 이상(GPL-3.0-or-later)입니다. 라이선스 3판 또는 (원하시면) 그 이후 판에
따라 이 프로젝트를 재배포하고 수정할 수 있습니다. [LICENSE](LICENSE)를 보세요. 게임 데이터와 에셋은 그 소유자의 것이며
이 라이선스가 적용되지 않습니다.
