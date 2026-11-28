$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
$source = Join-Path $repo '.agents/skills'
$package = Join-Path $repo 'plugins/ito-work-skills/skills'
$guide = @'

## 플러그인 실행 경로

로드된 SKILL.md의 상위 두 디렉터리를 올라가 번들의 skills 폴더를 찾는다. 공용 참조는 이 폴더 기준이다. 예시의 <runner>를 같은 skills 폴더의 work-setup/assets/work.ps1 절대 경로로 바꾼다. 모든 실행기 호출에 --project-root '<사용자가 작업 중인 프로젝트 루트>'를 전달한다. 작업 프로젝트를 현재 디렉터리로 사용한다. 설치 폴더에 작업 파일을 작성하지 않는다. 경로를 확인할 수 없으면 추측하지 않고 중단한다.

Claude Code에서는 /ito-work-skills:work-guide처럼 플러그인 이름을 붙여 안내한다. Codex와 Cursor에서는 해당 클라이언트에 표시된 호출 형식을 사용한다.
'@
foreach ($skill in Get-ChildItem -LiteralPath $source -Directory -Filter 'work-*') {
    foreach ($file in Get-ChildItem -LiteralPath $skill.FullName -Recurse -File) {
        $rel = [IO.Path]::GetRelativePath($source, $file.FullName)
        $target = Join-Path $package $rel
        New-Item -ItemType Directory -Path (Split-Path -Parent $target) -Force | Out-Null
        if ($file.Name -ne 'SKILL.md') {
            Copy-Item -LiteralPath $file.FullName -Destination $target -Force
            continue
        }
        $body = [IO.File]::ReadAllText($file.FullName)
        $body = $body.Replace('./.agents/skills/work-setup/assets/work.ps1', '& "<runner>"')
        $body = $body.Replace('<이 스킬 폴더>/assets/work.ps1', '<runner>').Replace('이 SKILL.md 옆의', '번들의')
        $body = $body.Replace('프로젝트 루트의', '번들 skills 폴더의').Replace('.agents/skills/work-', 'work-')
        $nl = [string][char]10
        $result = ($body.TrimEnd() + $nl + $guide + $nl).Replace([string][char]13,'')
        [IO.File]::WriteAllText($target, $result, [Text.UTF8Encoding]::new($false))
    }
}
