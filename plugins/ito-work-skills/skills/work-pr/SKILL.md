---
name: work-pr
description: 검수 완료 문서의 dev 대상 로컬 PR 미리보기를 생성한다.
---

프로젝트 루트에서 실행한다.

호출 형식은 `$work-pr [--folder <작업 폴더>]`다. 대상 브랜치는 dev로 고정된다. 대상 브랜치 인자 또는 --target을 받으면 올바른 호출 형식을 안내하고 종료한다. 작업 폴더를 지정하면 `& "<runner>" pr --folder '<지정 폴더>'`, 생략하면 `& "<runner>" pr`을 실행한다. 폴더명은 work-items 아래의 상대 폴더명이다.

검수 통과 후 도구가 출력한 로컬 PR 미리보기 파일을 안내한다. Git 변경이나 원격 전송은 하지 않는다. 실패하면 오류를 설명한다. 응답 끝에는 `work-start/references/next-step.md`에 따라 **다음 단계**를 표시한다.

사용자에게 표시하는 채팅 호출 예시는 Codex에서 $work-형식, Cursor와 Claude Code에서는 /work-형식으로 작성한다. 도구를 확인하기 어려우면 두 호출 형식을 함께 보여준다.

## 플러그인 실행 경로

로드된 SKILL.md의 상위 두 디렉터리를 올라가 번들의 skills 폴더를 찾는다. 공용 참조는 이 폴더 기준이다. 예시의 <runner>를 같은 skills 폴더의 work-setup/assets/work.ps1 절대 경로로 바꾼다. 모든 실행기 호출에 --project-root '<사용자가 작업 중인 프로젝트 루트>'를 전달한다. 작업 프로젝트를 현재 디렉터리로 사용한다. 설치 폴더에 작업 파일을 작성하지 않는다. 경로를 확인할 수 없으면 추측하지 않고 중단한다.

Claude Code에서는 /ito-work-skills:work-guide처럼 플러그인 이름을 붙여 안내한다. Codex와 Cursor에서는 해당 클라이언트에 표시된 호출 형식을 사용한다.
