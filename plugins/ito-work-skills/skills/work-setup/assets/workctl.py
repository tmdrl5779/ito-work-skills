import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from uuid import uuid4

ROOT: Path
WORK_ITEMS: Path
START = "<!-- requirements:start -->"
END = "<!-- requirements:end -->"
REPORT = "<!-- report -->"
SECTIONS = ("유형", "요청", "완료 기준")
WORK_TYPES = ("feature", "change", "refactor")
WORKFLOW_STAGES = (
    ("DRAFT", "요구사항 작성 중"),
    ("AWAITING_APPROVAL", "개발자 요구사항 승인 대기"),
    ("READY", "승인 완료 및 개발 준비"),
    ("IN_PROGRESS", "구현 진행 또는 코드·테스트 변경 확인 중"),
    ("DEV_DONE", "개발 완료 및 테스트 대기"),
    ("TEST_PASSED", "테스트 통과 및 최종 검수 대기"),
    ("REVIEW_PASSED", "최종 검수 완료 및 PR 미리보기 생성 가능"),
)


def current_branch():
    try:
        root = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--show-toplevel"],
                              capture_output=True, text=True, encoding="utf-8")
    except FileNotFoundError:
        return None
    if root.returncode:
        detail = root.stderr.strip()
        if detail and "not a git repository" not in detail:
            raise ValueError(f"Git 저장소 확인 실패: {detail}")
        return None
    branch = subprocess.run(["git", "-C", str(ROOT), "symbolic-ref", "--quiet", "--short", "HEAD"],
                            capture_output=True, text=True, encoding="utf-8")
    name = branch.stdout.strip()
    if branch.returncode or not name:
        raise ValueError("현재 Git 브랜치를 확인할 수 없습니다. 작업 브랜치로 전환하세요.")
    return name


def resolve_document(value, branch=None):
    if value is not None:
        folder = Path(value)
        if (not folder.parts or folder.anchor or ".." in folder.parts
                or folder.suffix.lower() == ".md"):
            raise ValueError("Markdown 경로 대신 작업 폴더명을 지정하세요. 예: feature/cart")
        requested = WORK_ITEMS / folder / "requirements.md"
    else:
        name = branch or current_branch()
        if not name:
            raise ValueError("프로젝트의 Git 브랜치를 확인할 수 없습니다. --folder로 지정하세요.")
        requested = WORK_ITEMS / name / "requirements.md"
    document = requested.resolve()
    if (not document.is_relative_to(WORK_ITEMS.resolve())
            or document.name != "requirements.md" or document.parent == WORK_ITEMS.resolve()):
        raise ValueError("work-items 안의 작업 Markdown 문서를 지정하세요.")
    return document

def save(path, content):
    temporary = path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    try:
        temporary.write_text(content, encoding="utf-8")
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def digest(value):
    return hashlib.sha256(value).hexdigest()


def requirements(text):
    if text.count(START) != 1 or text.count(END) != 1 or text.count(REPORT) != 1:
        raise ValueError("요구사항 또는 상태 구분자가 손상되었습니다.")
    top, block = text.split(START, 1)
    body, tail = block.split(END, 1)
    if REPORT not in tail or REPORT in top or REPORT in body:
        raise ValueError("문서 구분자 순서를 확인하세요.")
    return body.strip(), text.split(REPORT, 1)[0]


def ready(body):
    entries = {}
    chunks = re.split(r"(?m)^## (.+?)\s*$", body)
    for key, value in zip(chunks[1::2], chunks[2::2]):
        if key in entries:
            return False
        entries[key] = value.strip()
    criteria = entries.get("완료 기준", "").splitlines()
    return (entries.get("유형") in WORK_TYPES
            and bool(entries.get("요청"))
            and any(re.fullmatch(r"- AC-\d+ .+", line) for line in criteria))


def snapshot(body, test_dir):
    code = {}
    for scope in (ROOT / "src", test_dir):
        for path in sorted(scope.rglob("*")):
            relative = path.relative_to(ROOT)
            if "__pycache__" in relative.parts:
                continue
            if path.is_symlink():
                raise ValueError(f"심볼릭 링크는 지원하지 않습니다. {relative}")
            if path.is_file():
                code[relative.as_posix()] = digest(path.read_bytes())
    return {"requirements": digest(body.encode()), "files": code}


def status(body, current, state):
    if not ready(body):
        return "DRAFT"
    if state.get("approval", {}).get("requirements") != current["requirements"]:
        return "AWAITING_APPROVAL"
    dev = state.get("dev")
    if not dev or dev["snapshot"]["requirements"] != current["requirements"]:
        return "READY"
    if dev["snapshot"] != current:
        return "IN_PROGRESS"
    if state.get("test") != current:
        return "DEV_DONE"
    if state.get("review") != current:
        return "TEST_PASSED"
    return "REVIEW_PASSED"


def display_observation(raw):
    try:
        value = json.loads(raw)
    except ValueError:
        return raw
    if isinstance(value, bool):
        return "예" if value else "아니요"
    if isinstance(value, list):
        return ", ".join(display_observation(json.dumps(item, ensure_ascii=False))
                         for item in value) or "없음"
    if isinstance(value, dict):
        return " / ".join(
            f"{key} = {display_observation(json.dumps(item, ensure_ascii=False))}"
            for key, item in value.items()
        )
    return str(value)


def test_report(evidence):
    output = evidence["output"]
    cases = re.findall(
        r"\[(PASS|FAIL)\] ([^\r\n]+)\r?\n"
        r"  동작: ([^\r\n]+)\r?\n  기대: ([^\r\n]+)\r?\n  실제: ([^\r\n]+)",
        output,
    )
    outcome = "통과" if evidence["exit_code"] == 0 else "실패"
    lines = ["", "## 최근 자동 테스트", "",
             f"**실행 결과 {outcome}** · {evidence['time']}"]
    if cases:
        passed = sum(result == "PASS" for result, *_ in cases)
        lines += ["", f"관측값이 기록된 세부 케이스 **{passed}/{len(cases)} 통과**"]
    if evidence["scope"]:
        lines += ["", evidence["scope"]]
    for result, name, action, expected, actual in cases:
        badge = "통과" if result == "PASS" else "실패"
        lines += ["", f"### {name} · {badge}", "",
                  f"- **동작** {action}",
                  f"- **기대** {display_observation(expected)}",
                  f"- **실제** {display_observation(actual)}"]
    if not cases:
        lines += ["", "기록된 케이스별 관측값이 없습니다. 원본 로그는 작업 상태 파일에서 확인할 수 있습니다."]
    return lines


def persist(document, state_path, header, state, stage):
    save(state_path, json.dumps(state, ensure_ascii=False, indent=2) + "\n")
    lines = ["## 실행 상태", f"- 현재 단계: {stage}", "- 모드: 로컬 데모",
             "", "### 전체 단계", "",
             "| 순서 | 단계 | 의미 |", "|---|---|---|"]
    for number, (code, description) in enumerate(WORKFLOW_STAGES, 1):
        label = f"**{code} (현재)**" if code == stage else f"`{code}`"
        lines.append(f"| {number} | {label} | {description} |")
    lines += ["", "최종 검수 후 PR 미리보기를 생성할 수 있습니다.",
              "요구사항이나 코드가 바뀌면 다시 확인할 단계로 돌아갈 수 있습니다.",
              "", "## 이력"]
    lines += [f"- {item['time']} | {item['event']}" for item in state["history"]]
    approval = state.get("approval")
    if stage != "DRAFT":
        approved = stage != "AWAITING_APPROVAL"
        lines += ["", "## 요구사항 승인", f"- 상태: {'승인됨' if approved else '승인 대기'}"]
        if approved and approval:
            lines.append(f"- 승인한 요구사항 해시: {approval['requirements']}")
    evidence = state.get("test_evidence")
    if evidence and evidence["snapshot"] == state.get("last_snapshot"):
        lines += test_report(evidence)
    save(document, f"{header.rstrip()}\n\n{REPORT}\n" + "\n".join(lines) + "\n")


def record(state, event):
    now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    state["history"].append({"time": now, "event": event})


def main():
    global ROOT, WORK_ITEMS
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("start", "update", "plan", "dev-done",
                                           "test", "review", "pr", "status", "approve", "setup"))
    parser.add_argument("--note", default="")
    parser.add_argument("--folder", help="Work folder relative to work-items, e.g. feature/cart")
    parser.add_argument("--type", dest="work_type", choices=WORK_TYPES, help="Work type for a new document")
    parser.add_argument("--expected-hash", help="Requirements hash confirmed by the developer")
    parser.add_argument("--project-root", type=Path, required=True, help="Target project directory")
    args = parser.parse_args()
    ROOT = args.project_root.resolve()
    if not ROOT.is_dir():
        parser.error("존재하는 프로젝트 폴더를 지정하세요.")
    WORK_ITEMS = ROOT / "work-items"
    if args.work_type is not None and args.action != "start":
        parser.error("--type은 start에서만 사용할 수 있습니다.")
    branch = current_branch() if args.action == "start" else None
    if branch and branch.lower() in {"dev", "stg", "main"}:
        raise ValueError(f"{branch} 브랜치에서는 work-start를 실행할 수 없습니다. 작업 브랜치로 전환하세요.")
    document = resolve_document(args.folder, branch)
    branch_path = document.parent.relative_to(WORK_ITEMS.resolve())
    tests_root = ROOT / "tests"
    test_dir = tests_root / branch_path
    if not test_dir.resolve().is_relative_to(tests_root.resolve()):
        raise ValueError("테스트 경로가 tests 폴더를 벗어났습니다.")
    print(f"프로젝트 루트: {ROOT}")
    print(f"작업 폴더: {branch_path.as_posix()}")
    print(f"테스트 경로: {test_dir}")
    if args.action == "start":
        document.parent.mkdir(parents=True, exist_ok=True)
        test_dir.mkdir(parents=True, exist_ok=True)
    if args.action == "setup":
        print(f"작업 문서 경로: {document}")
        print(f"작업 문서 존재: {document.is_file()}")
        return
    state_path = document.with_suffix(".state.json")
    preview = document.with_suffix(".pr-preview.md")
    print(f"작업 문서: {document}")
    if args.action != "start" and not document.is_file():
        raise ValueError(f"작업 문서가 없습니다: {document}")
    if args.action != "start" and not state_path.is_file():
        raise ValueError(f"작업 상태 파일이 없습니다: {state_path}")
    if args.action == "start":
        if document.exists() or state_path.exists():
            if document.exists() and state_path.exists():
                print(document)
                return
            raise ValueError("문서와 상태 파일의 쌍이 손상되었습니다.")
        state = {"history": []}
        record(state, "초안 생성")
        sections = [f"## {section}" for section in SECTIONS]
        if args.work_type:
            sections[0] += f"\n{args.work_type}"
        body = "\n\n".join(sections)
        header = f"# 작업 요구사항 · {document.stem}\n\n{START}\n{body}\n{END}\n"
        persist(document, state_path, header, state, "DRAFT")
        print(document)
        return

    body, header = requirements(document.read_text(encoding="utf-8"))
    state = json.loads(state_path.read_text(encoding="utf-8"))
    current = snapshot(body, test_dir)
    stage = status(body, current, state)
    print(f"요구사항 해시: {current['requirements']}")
    last = state.get("last_snapshot")
    if current != last:
        if last:
            if last["requirements"] != current["requirements"]:
                record(state, "요구사항 변경 감지")
            changed = [name for name in sorted(last["files"].keys() | current["files"].keys())
                       if last["files"].get(name) != current["files"].get(name)]
            if changed:
                record(state, "코드·테스트 변경 감지: " + ", ".join(changed))
        state["last_snapshot"] = current
        if last and last["requirements"] != current["requirements"]:
            state.pop("approval", None)
            stage = status(body, current, state)
        if stage in ("DRAFT", "READY", "IN_PROGRESS") or (
                last and last["requirements"] != current["requirements"]):
            state.pop("test", None)
            state.pop("review", None)
    persist(document, state_path, header, state, stage)
    print(f"현재 단계: {stage}")

    if args.action == "approve":
        if not ready(body):
            raise ValueError("유형, 요청, AC 완료 기준을 작성한 뒤 승인하세요.")
        if args.expected_hash != current["requirements"]:
            raise ValueError("확인한 요구사항 해시가 필요합니다. 문서를 다시 확인하고 승인하세요.")
        state["approval"] = {"requirements": current["requirements"]}
        record(state, "개발자 요구사항 승인: " + current["requirements"])
    elif args.action in ("plan", "dev-done") and stage == "AWAITING_APPROVAL":
        raise ValueError("개발자 요구사항 승인이 필요합니다. $work-approve로 문서를 확인하세요.")
    elif args.action == "plan":
        if stage == "DRAFT":
            raise ValueError("유형, 요청, AC 완료 기준을 작성한 뒤 다시 개발하세요.")
        previous = state.get("dev", {}).get("body", "")
        from difflib import unified_diff
        print("\n".join(unified_diff(previous.splitlines(), body.splitlines(),
                                    fromfile="직전 개발 기준", tofile="현재 요구사항", lineterm="")))
    elif args.action == "dev-done":
        if not ready(body) or not args.note.strip():
            raise ValueError("요구사항과 구현 요약(--note)이 필요합니다.")
        state["dev"] = {"snapshot": current, "body": body}
        state.pop("test", None)
        state.pop("review", None)
        record(state, "개발 완료: " + args.note)
    elif args.action == "test":
        if stage not in ("DEV_DONE", "TEST_PASSED", "REVIEW_PASSED"):
            raise ValueError("현재 요구사항·코드의 개발 완료 기록이 필요합니다. $work-dev를 실행하세요.")
        state.pop("test", None)
        state.pop("review", None)
        if not test_dir.is_dir():
            raise ValueError(f"브랜치 테스트 폴더가 없습니다: {test_dir}")
        test_path = test_dir.relative_to(ROOT).as_posix()
        record(state, f"테스트 시작: unittest discover -s {test_path} -v")
        persist(document, state_path, header, state, "DEV_DONE")
        command = [sys.executable, "-B", "-m", "unittest", "discover", "-s", test_path, "-v"]
        result = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
        if result.returncode == 0 and re.search(r"(?m)^Ran 0 tests\b|^OK \(skipped=", result.stdout):
            result.returncode = 1
            result.stdout += "\n테스트가 실행되지 않았거나 건너뛴 케이스가 있습니다.\n"
        print(result.stdout, end="")
        state["test_evidence"] = {
            "snapshot": current,
            "time": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
            "command": "python " + " ".join(command[1:]),
            "exit_code": result.returncode,
            "scope": " ".join(args.note.split()),
            "output": result.stdout,
        }
        new_body, new_header = requirements(document.read_text(encoding="utf-8"))
        if snapshot(new_body, test_dir) != current:
            raise ValueError("테스트 도중 작업 내용이 바뀌었습니다. 공용 실행기의 status로 확인하세요.")
        header = new_header
        if result.returncode:
            record(state, f"테스트 실패: exit {result.returncode}")
            persist(document, state_path, header, state, "DEV_DONE")
            return 1
        state["test"] = current
        record(state, "자동 테스트 통과")
    elif args.action == "review":
        if stage not in ("TEST_PASSED", "REVIEW_PASSED") or not args.note.strip():
            raise ValueError("유효한 테스트 통과와 검수 요약(--note)이 필요합니다.")
        state["review"] = current
        record(state, "검수 완료: " + args.note)
    elif args.action == "pr":
        if stage != "REVIEW_PASSED":
            raise ValueError("검증이 유효한 REVIEW_PASSED가 필요합니다.")
        save(preview, f"# 로컬 PR 미리보기\n\n대상: dev\n\n"
                      f"요구사항 SHA-256: {current['requirements']}\n\n{body}\n")
        record(state, f"로컬 PR 미리보기 생성: dev")
        print(preview)
    elif args.action == "update":
        if args.note.strip():
            record(state, "요구사항 편집: " + args.note)

    final_stage = status(body, current, state)
    persist(document, state_path, header, state, final_stage)
    if stage != final_stage:
        print(f"변경 후 단계: {final_stage}")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError) as error:
        print(f"중단: {error}", file=sys.stderr)
        sys.exit(1)
