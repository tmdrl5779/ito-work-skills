# 다음 작업 안내

모든 작업 스킬 응답의 마지막에 **다음 단계**를 표시한다. 성공·실패·차단·미리보기 결과에 모두 적용한다. 도구의 출력 중 작업 폴더와 현재 유효 상태를 사용한다. 문서나 경로가 아직 확인되지 않았으면 오류를 해결할 명령을 안내한다. 작업 폴더명에 공백이 있으면 따옴표로 감싼다. 안내한 명령은 사용자가 요청했을 때 실행한다.

| 현재 결과 | 다음 명령 예시 |
|---|---|
| 요구사항 미완성 또는 DRAFT | `$work-update feature/cart <채울 내용>` |
| AWAITING_APPROVAL | `$work-approve feature/cart` |
| 요구사항 검토만 완료 | `$work-approve feature/cart --confirm` |
| READY 또는 IN_PROGRESS | `$work-dev feature/cart` |
| DEV_DONE | `$work-test feature/cart` |
| TEST_PASSED | `$work-review feature/cart` |
| REVIEW_PASSED | `$work-pr --folder feature/cart` |
| PR 미리보기 생성 완료 | 다음 스킬 없음. 생성한 파일을 확인하도록 안내. |

단계 이름보다 구체적인 차단 사유를 우선한다. 필수 테스트 누락이나 실제 테스트 실패로 코드 수정이 필요하면 work-dev를 안내한다. 환경 장애라면 복구 후 동일 테스트를 다시 실행한다. 요구사항 변경이 필요하면 work-update를 안내한다. 존재하지 않는 문서나 잘못된 인자라면 올바른 인자로 같은 호출을 재시도하는 예시를 준다.

작업 문서의 ## 실행 상태 아래 ### 전체 단계 표에서 전체 흐름과 현재 위치를 확인할 수 있다. 다음 명령을 안내할 때 문서에 표시된 현재 위치와 유효 상태를 기준으로 삼는다. PR 미리보기는 REVIEW_PASSED 이후의 작업으로 안내한다.
