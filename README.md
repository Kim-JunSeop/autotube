# AutoTube — 키즈 + 해외 뉴스, 매일 롱폼·쇼츠 자동 제작·업로드

매일 영상 4개(롱폼 2 + 쇼츠 2)를 사람 손 없이 만들어서 유튜브에 올립니다.

| 시간(KST) | 영상 | 만드는 방법 |
|---|---|---|
| 07:17 | 해외 뉴스 롱폼 (2~3분) + 쇼츠 (40초, 세로) | BBC·NPR·Guardian·Al Jazeera RSS → Claude가 4건을 골라 **직접 다시 쓴 요약** → 배경 영상 + 헤드라인 + 자막 + AI 내레이션. 쇼츠는 그중 3건 압축 |
| 16:43 | 키즈 롱폼 (2~3분) + 쇼츠 (40초, 세로) | 오늘의 주제 → Claude 대본(퀴즈 포함) → Pexels 무료 영상 → 자막 + AI 내레이션 + BGM. 쇼츠는 같은 주제의 질문형 후킹 영상 |

제작 과정: 대본 → 문장별 음성(오프라인 Supertonic 한국어 음성, 무료) → 장면별 렌더(ffmpeg, 문장 단위 자막 싱크) → 이어붙이기 → BGM·음량 표준화 → 썸네일 → YouTube 업로드 → 기록(같은 주제·같은 소재 반복 방지) → 텔레그램 알림(선택)

---

## 1. 준비물 (모두 무료이거나 사용량만큼 과금)

| 항목 | 받는 곳 | 용도 |
|---|---|---|
| `ANTHROPIC_API_KEY` | console.anthropic.com | 대본 작성 (영상 1개당 몇십 원 수준) |
| `PIXABAY_API_KEY` | pixabay.com/api/docs (로그인하면 바로 표시) | 무료 스톡 영상/사진 |
| (선택) `PEXELS_API_KEY` | pexels.com/api | Pixabay 키가 없을 때 대신 사용 |
| `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` | Google Cloud (아래 2단계) | 유튜브 업로드 |
| (선택) `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | 텔레그램 @BotFather | 업로드 완료/실패 알림 |

## 2. 유튜브 업로드 권한 만들기 (최초 1회, 약 15분)

1. console.cloud.google.com 에서 새 프로젝트 생성
2. **API 및 서비스 → 라이브러리** → "YouTube Data API v3" 사용 설정
3. **OAuth 동의 화면** → 외부(External) → 앱 이름/이메일 입력 → 범위는 비워도 됨
4. **⚠️ 게시 상태를 "프로덕션으로 푸시"** 하세요. "테스트" 상태로 두면 토큰이 7일마다 만료되어 자동화가 멈춥니다.
   (승인 화면에 "확인되지 않은 앱" 경고가 떠도 본인 채널용이면 *고급 → 이동* 으로 진행하면 됩니다.)
5. **사용자 인증 정보 → OAuth 클라이언트 ID 만들기 → 데스크톱 앱** → JSON 다운로드 → `client_secret.json` 으로 이름 변경
6. 내 PC에서:
   ```bash
   pip install google-auth-oauthlib
   python get_token.py
   ```
   브라우저가 열리면 **업로드할 유튜브 채널 계정**으로 로그인·허용 → 터미널에 3개 값이 출력됩니다.

## 3. GitHub에 올리고 키 등록

1. GitHub에서 **Private 저장소** 생성 → 이 폴더 전체 업로드 (`client_secret.json`은 올리지 마세요. .gitignore에 들어 있음)
2. 저장소 **Settings → Secrets and variables → Actions → New repository secret** 으로 위 키들 등록
3. **Actions** 탭 → 워크플로 사용 허용

## 4. 첫 테스트

Actions → `daily-videos` → **Run workflow** → kind=`kids`, `no_upload` 체크 → 실행
→ 5~10분 후 실행 결과 하단 **Artifacts**에서 영상·썸네일을 내려받아 확인합니다.
괜찮으면 `no_upload` 해제하고 한 번 더 실행 → 채널에 올라갔는지 확인. 이후로는 매일 자동입니다.

내 PC에서 API 키 없이 편집만 시험하려면: `pip install -r requirements.txt` 후 `python run.py kids --offline` (ffmpeg 필요)

## 5. 꼭 알아야 할 점

- **공개 설정:** Google API 감사를 받지 않은 프로젝트로 올린 영상은 `public`으로 설정해도 **유튜브가 '비공개'로 잠급니다.**
  - 완전 자동 공개를 원하면: "YouTube API Services – Audit and Quota Extension Form"으로 감사 신청 → 통과 후 `config.yaml`의 `privacy: public`
  - 그 전까지는 비공개로 올라간 영상을 텔레그램 알림의 Studio 링크로 열어 **공개로 바꾸기만** 하면 됩니다 (검수 겸용, 하루 1분).
- **수익화:** YouTube는 템플릿을 찍어낸 듯한 반복적인 AI 영상을 수익화에서 제외합니다. 대본에 퀴즈·구성 변화를 넣어 두었지만,
  가끔 직접 만든 영상(목소리·얼굴·직접 촬영)을 섞으면 채널 심사에 유리합니다.
- **키즈 영상**은 자동으로 '아동용'으로 지정됩니다(법적 의무). 아동용 영상은 댓글이 꺼지고 맞춤 광고가 붙지 않습니다.
- **뉴스 저작권:** 기사 본문은 가져오지 않고 RSS의 제목·짧은 요약만 Claude에게 줘서 새 문장으로 쓰게 하며, 설명란에 원문 링크를 자동으로 넣습니다. 기사 사진은 쓰지 않고 일반 스톡 영상만 배경으로 씁니다.
- **GitHub Actions 사용량:** Private 저장소 무료 한도(월 2,000분) 안에서 충분합니다 (하루 2회 × 약 5~10분).
- 실행 기록이 매일 커밋되므로 저장소가 비활성화되어 스케줄이 멈추는 일은 없습니다.

## 6. 바꾸고 싶을 때

- 주제·음성·말 속도·기사 수·RSS·공개 설정 → `config.yaml`
- 대본 스타일 → `autotube/kids.py`, `autotube/news.py`의 `SYSTEM` 문구
- 업로드 시간 → `.github/workflows/daily.yml`의 cron (UTC 기준, KST −9시간)
- 배경음악 → `assets/bgm/kids`, `assets/bgm/news` (직접 합성한 저작권 free 곡이 들어 있음. `python tools/make_bgm.py`로 다시 생성하거나 원하는 mp3 추가)
- 목소리 → `config.yaml`의 `voice` (`supertonic:0~4` 여성, `supertonic:5~9` 남성, 또는 edge-tts 음성 이름). 음성 모델은 첫 실행 때 `tools/get_supertonic.py`가 자동으로 받습니다 (라이선스 OpenRAIL-M)
- 글꼴 → `assets/fonts/`에 .ttf/.otf 넣기 (예: 배민 주아체, 나눔스퀘어라운드 — 상업적 사용 가능한 폰트)
- 사용할 Claude 모델 → 저장소 Variables에 `ANTHROPIC_MODEL` (기본 `claude-sonnet-5-5`)

## 폴더 구조

```
run.py                  실행 진입점 (python run.py kids|news [--offline] [--no-upload])
get_token.py            유튜브 권한 토큰 발급 (최초 1회)
config.yaml             모든 설정
autotube/
  llm.py                Claude 대본 생성
  sources.py            Pexels 영상·사진, 뉴스 RSS 수집
  tts.py                한국어 AI 내레이션 (edge-tts)
  graphics.py           자막·헤드라인·타이틀카드·썸네일
  editor.py             ffmpeg 자동 편집 (자막 싱크, 패닝, BGM, 음량)
  uploader.py           YouTube 업로드 + 썸네일
  kids.py / news.py     각 영상 제작 흐름
state/history.json      지난 주제·사용한 소재 기록 (중복 방지)
tools/                  음성 모델 설치, 배경음악 합성
demo/                   샘플 영상 2개를 만든 스크립트 (일러스트 기린 영상, 모션그래픽 뉴스)
.github/workflows/      매일 자동 실행 스케줄
```
