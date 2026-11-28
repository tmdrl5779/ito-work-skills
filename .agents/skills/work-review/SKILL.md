---
name: work-review
description: 요구사항과 개발·테스트 증거를 비교해 로컬 최종 검수를 기록한다.
---

프로젝트 루트에서 실행한다.

호출 형식은 `$work-review [작업 폴더]`다. 작업 폴더를 지정하면 `./.agents/skills/work-setup/assets/work.ps1 status --folder '<지정 폴더>'`를 실행하고, 생략하면 `./.agents/skills/work-setup/assets/work.ps1 status`를 실행한다. 오류면 종료한다. TEST_PASSED 또는 REVIEW_PASSED 상태에서만 진행한다. 확정된 문서의 완료 기준을 코드와 테스트 이력에 대조한다. 근거가 충족되면 `./.agents/skills/work-setup/assets/work.ps1 review --folder '<출력된 작업 폴더>' --note '<완료 기준별 근거>'`로 기록한다.

응답 끝에 프로젝트 루트의 `.agents/skills/work-start/references/next-step.md`를 따라 작업 폴더명을 포함한 **다음 단계** 명령 또는 완료 안내를 항상 표시한다.

작업 폴더 인자에는 feature/cart처럼 work-items 아래의 상대 폴더명을 사용한다. Markdown 파일명이나 문서 경로를 인자로 받으면 폴더명 사용 예시를 안내하고 종료한다. 후속 실행에는 작업 문서 경로 대신 도구가 출력한 작업 폴더를 전달한다.

사용자에게 표시하는 채팅 호출 예시는 Codex에서 $work-형식, Cursor와 Claude Code에서는 /work-형식으로 작성한다. 도구를 확인하기 어려우면 두 호출 형식을 함께 보여준다.
