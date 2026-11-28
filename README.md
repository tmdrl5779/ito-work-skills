# ITO Work Skills

요구사항 작성, 개발자 승인, 구현, 테스트, 검수, PR 미리보기를 단계별로 진행하는 운영 개발용 스킬 모음입니다.

## 플러그인 설치

공용 패키지는 `plugins/ito-work-skills/`입니다. 프로젝트에 직접 복사하는 방법과 플러그인 설치 중 하나를 사용합니다.

- **Codex** — 이 저장소를 신뢰된 프로젝트로 열고 앱을 재시작한 뒤 프로젝트 카탈로그에서 설치합니다. 개인 카탈로그 설치 또는 공개 제출용 ZIP은 [OpenAI 패키징 안내](https://developers.openai.com/plugins/build/plugins)를 참고하세요.
- **Cursor** — 로컬 검증은 패키지 디렉터리를 `~/.cursor/plugins/local/ito-work-skills/`에 복사합니다. 공개 배포는 공개 Git 저장소를 [Cursor 마켓플레이스](https://cursor.com/marketplace/publish)에 제출합니다.
- **Claude Code** — GitHub에 푸시한 뒤 `/plugin marketplace add <소유자>/ito-work-skills`와 `/plugin install ito-work-skills@ito-work`를 실행합니다. 설치 후 `/ito-work-skills:work-guide`로 시작합니다. 로컬 시험에서는 작업 프로젝트에서 `claude --plugin-dir "<패키지 폴더 절대 경로>"`를 사용합니다.

실행 환경에 PowerShell과 Python이 필요합니다. 원본 스킬을 수정한 뒤 PowerShell 7에서 `./scripts/build-plugin.ps1`로 패키지를 다시 만들고 함께 커밋합니다.

## 프로젝트에 직접 복사

이 저장소의 `.agents/`와 `.claude/`를 대상 프로젝트 루트에 복사하세요. 하위 `assets/`와 `references/`도 포함합니다. 두 폴더는 숨김 폴더로 표시될 수 있습니다.

| 도구 | 프로젝트에서 읽는 위치 | 사용법 확인 |
|---|---|---|
| Codex | `.agents/skills/` | `$work-guide` |
| Cursor Agent | `.agents/skills/` | `/work-guide` |
| Claude Code | `.claude/skills/` | `/work-guide` |

`.agents/skills/`가 공용 스킬 원본입니다. Claude Code용 파일은 해당 원본과 공용 실행기를 사용합니다. 세 도구에서 명령 이름은 동일합니다.

## 사용 순서

아래는 Codex 채팅 예시입니다. Cursor Agent와 Claude Code에서는 앞의 `$`를 `/`로 바꿉니다. 한 줄씩 실행하고 검토 결과를 읽은 다음 승인하세요.

```text
$work-setup --folder feature/cart
$work-start --folder feature/cart --type feature 장바구니 기능을 추가해줘
$work-approve feature/cart
$work-approve feature/cart --confirm
$work-dev feature/cart
$work-test feature/cart
$work-review feature/cart
$work-pr --folder feature/cart
```

요구사항을 수정하려면 `$work-update --folder feature/cart <수정 요청>`을 실행하고 다시 검토·승인합니다. 폴더를 생략하면 현재 Git 브랜치를 사용합니다. 브랜치를 확인할 수 없는 프로젝트에서는 작업 폴더를 명시합니다.

## 실행 환경

로컬 터미널에 PowerShell과 Python 3.9 이상이 필요합니다. 공용 실행기는 `src/`와 `tests/<작업 폴더>/` 변경을 추적하고 Python unittest를 실행합니다. 다른 레이아웃이나 테스트 실행기를 쓰는 프로젝트는 공용 실행기의 검사 범위와 테스트 명령을 맞추세요.

`work-pr`은 dev 대상 로컬 미리보기를 만듭니다. 원격 PR 생성, 병합과 배포는 팀의 기존 절차를 따릅니다.

## 공식 문서

- [Codex 프로젝트 스킬 경로](https://developers.openai.com/api/reference/cli)
- [Cursor Agent Skills](https://cursor.com/docs/skills)
- [Claude Code Skills](https://code.claude.com/docs/en/skills)
