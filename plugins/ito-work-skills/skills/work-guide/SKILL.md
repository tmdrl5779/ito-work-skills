---
name: work-guide
description: 처음 사용하는 사람이 작업 흐름과 스킬별 입력·생략 규칙을 따라갈 수 있게 안내한다.
---

호출 형식은 `$work-guide [스킬 이름]`이다. 생략하면 아래 전체 사용법을, 지정하면 해당 스킬 관련 행만 골라 같은 형식으로 출력한다. 알 수 없는 이름이면 사용 가능한 스킬을 안내한다. 표시 전에 관련 SKILL.md와 work-start/references/next-step.md를 읽어 현재 동작과 맞는지 확인한다. 안내만 하고 예시 명령은 실행하지 않는다.

## 출력할 가이드

모든 명령은 채팅에 한 줄씩 보낸다. 예시의 `feature/cart`를 자신의 작업 폴더로 바꾼다. 폴더를 생략하면 현재 Git 브랜치를 쓰며, 브랜치를 확인할 수 없으면 중단한다.

**전체 순서**

work-setup(선택) → work-start → work-approve로 검토 → work-approve --confirm으로 승인 → work-dev → work-test → work-review → work-pr(dev)

요구사항을 바꿀 때는 work-update → work-approve로 검토·승인 → work-dev부터 다시 진행한다.

여러 표로 나누지 않는다. 유형과 승인 조합도 다음 표에 함께 보여준다. 예시와 설명은 의미가 유지되도록 구체적으로 작성한다.

| 단계 | Codex 채팅에 입력할 예시 | 동작 및 파라미터 생략 규칙 |
|---|---|---|
| 0. 환경 확인 | `$work-setup --folder feature/cart` | 실행기와 경로를 확인한다. 프로젝트 경로 생략 시 현재 프로젝트, 폴더 생략 시 현재 브랜치를 사용한다. |
| 1. 신규 기능 | `$work-start --folder feature/cart --type feature 장바구니 기능을 추가해줘` | 새 기능의 요구사항과 완료 기준을 작성한다. |
| 1. 기존 기능 변경 | `$work-start --folder fix/cart --type change 장바구니 합계를 고쳐줘` | 기존 동작 수정이나 버그 수정에 사용한다. |
| 1. 구조 개선 | `$work-start --folder refactor/cart --type refactor 저장 로직을 분리해줘` | 외부 동작을 유지하며 내부 구조를 개선할 때 사용한다. |
| 1. 유형 없이 요청 | `$work-start 장바구니 기능 추가해줘` | **문서나 코드를 수정하지 않고 중단한다.** feature, change, refactor 중 유형 선택을 안내한다. 이 요청은 신규 기능이므로 첫 번째 신규 기능 예시처럼 다시 입력한다. |
| 1. 요청 생략 | `$work-start --folder feature/cart` | 요청과 유형이 없으면 빈 DRAFT. 유형만 추가하면 유형이 채워진 DRAFT. 이미 작성한 요구사항은 work-update로 수정한다. |
| 변경 | `$work-update --folder feature/cart 상품 제거 수량을 지정하게 해줘` | 수정 요청은 필수다. 폴더만 생략하면 현재 브랜치를 쓴다. 변경된 요구사항은 다시 승인받는다. |
| 2. 요구사항 검토 | `$work-approve feature/cart` | 전체 요구사항, 동작 예시, 마지막 변경을 확인한다. `$work-approve`만 보내면 현재 브랜치 문서를 검토한다. 두 경우 모두 승인 상태를 바꾸지 않는다. |
| 3. 승인 기록 | `$work-approve feature/cart --confirm` | 표시된 내용이 맞을 때 보낸다. `$work-approve --confirm`은 현재 브랜치 문서를 승인한다. DRAFT나 검토한 버전과 다른 문서는 승인이 차단된다. |
| 4. 개발 | `$work-dev feature/cart` | 승인된 변경을 구현하고 테스트 코드를 준비한다. 폴더 생략 시 현재 브랜치. 미승인 상태면 중단한다. |
| 5. 테스트 | `$work-test feature/cart` | 개발 완료 후 필수 검증을 실행하고 케이스별 결과를 기록한다. 폴더 생략 시 현재 브랜치. 개발 미완료면 중단한다. |
| 6. 최종 검수 | `$work-review feature/cart` | 테스트를 통과한 구현을 요구사항과 대조한다. 폴더 생략 시 현재 브랜치. 테스트를 통과하지 않았으면 중단한다. |
| 7. PR 미리보기 | `$work-pr --folder feature/cart` | 검수 완료 후 dev 대상 로컬 PR 미리보기를 만든다. 폴더 생략 시 현재 브랜치. 대상 브랜치 인자는 없다. |
| 도움말 | `$work-guide work-test` | 한 스킬의 사용법을 보여준다. 이름 생략 시 전체를 보여준다. |

응답 끝에 **다음 단계**를 표시한다. 처음 시작하는 경우 해당하는 완성된 work-start 예시 하나를 제공한다. 기존 작업의 상태를 알고 있으면 실제 폴더명을 사용한 다음 명령을 보여준다.

사용자에게 표시하는 채팅 호출 예시는 Codex에서 $work-형식, Cursor와 Claude Code에서는 /work-형식으로 작성한다. 도구를 확인하기 어려우면 두 호출 형식을 함께 보여준다.

work-start 안내에 현재 Git 브랜치가 dev, stg, main이면 --folder 지정 여부와 관계없이 시작할 수 없다는 점을 포함한다.

## 플러그인 실행 경로

로드된 SKILL.md의 상위 두 디렉터리를 올라가 번들의 skills 폴더를 찾는다. 공용 참조는 이 폴더 기준이다. 예시의 <runner>를 같은 skills 폴더의 work-setup/assets/work.ps1 절대 경로로 바꾼다. 모든 실행기 호출에 --project-root '<사용자가 작업 중인 프로젝트 루트>'를 전달한다. 작업 프로젝트를 현재 디렉터리로 사용한다. 설치 폴더에 작업 파일을 작성하지 않는다. 경로를 확인할 수 없으면 추측하지 않고 중단한다.

Claude Code에서는 /ito-work-skills:work-guide처럼 플러그인 이름을 붙여 안내한다. Codex와 Cursor에서는 해당 클라이언트에 표시된 호출 형식을 사용한다.
