---
name: work-review
description: 요구사항과 개발·테스트 증거를 비교해 로컬 최종 검수를 기록한다.
---

현재 프로젝트의 .agents/skills/work-review/SKILL.md를 읽고 그 절차를 수행한다. 파일이 없으면 공용 .agents/skills 폴더를 설치하도록 안내하고 중단한다. 아래 항목은 이 호출에서 사용자가 전달한 인자다. 공용 스킬의 호출 형식대로 해석하고, 실행에 필요한 확인이나 승인 조건을 그대로 적용한다.

인자: $ARGUMENTS

사용자에게 보여주는 스킬 명령은 Claude Code에서 입력할 수 있게 /로 시작하게 쓴다. 공용 실행기와 참조 파일은 프로젝트의 .agents/skills에서 읽는다.
