param(
    [switch]$Clean,
    [string]$Image = 'enviroment-ieee-latex:bookworm-2026-12'
)

$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$project = Join-Path $repo 'reports\ieee\stage6_bootstrap'
$output = Join-Path $repo 'reports\ieee\stage6_bootstrap_build\current'
$containerOutput = '/workspace/reports/ieee/stage6_bootstrap_build/current'
$dockerfile = Join-Path $repo 'docker\ieee-latex\Dockerfile'
$docker = (Get-Command docker.exe -ErrorAction SilentlyContinue).Source
if (-not $docker) {
    $docker = 'C:\Users\Acer\AppData\Local\Programs\DockerDesktop\resources\bin\docker.exe'
}

foreach ($path in @(
    (Join-Path $project 'main.tex'),
    (Join-Path $project 'references.bib'),
    (Join-Path $project 'sections\01_introduction.tex'),
    (Join-Path $project 'sections\02_methodology.tex'),
    (Join-Path $project 'sections\03_results_discussion.tex'),
    (Join-Path $project 'sections\04_limitations_conclusion.tex'),
    (Join-Path $project 'figures\runtime_scaling.pdf'),
    (Join-Path $project 'figures\runtime_scaling.png'),
    (Join-Path $project 'figures\speedup_vs_participant_count.pdf'),
    (Join-Path $project 'figures\speedup_vs_participant_count.png'),
    $dockerfile
)) {
    if (-not (Test-Path -LiteralPath $path)) { throw "Required paper build file is missing: $path" }
}

if (-not (Test-Path -LiteralPath $docker)) { throw "Docker CLI was not found: $docker" }
New-Item -ItemType Directory -Force -Path $output | Out-Null
if ($Clean) {
    Get-ChildItem -LiteralPath $output -Force -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force
}

& $docker build --tag $Image --file $dockerfile (Join-Path $repo 'docker\ieee-latex')
if ($LASTEXITCODE -ne 0) { throw "Docker image build failed with exit code $LASTEXITCODE" }

$mount = "type=bind,source=$repo,target=/workspace"
$buildCommand = "latexmk -pdf -interaction=nonstopmode -halt-on-error -file-line-error -outdir=$containerOutput main.tex"
& $docker run --rm --mount $mount --workdir /workspace/reports/ieee/stage6_bootstrap $Image bash -lc $buildCommand
$compileExit = $LASTEXITCODE
if ($compileExit -ne 0) { throw "LaTeX compilation failed with exit code $compileExit" }

$pdf = Join-Path $output 'main.pdf'
$log = Join-Path $output 'main.log'
if (-not (Test-Path -LiteralPath $pdf) -or -not (Test-Path -LiteralPath $log)) {
    throw 'Compilation did not produce both PDF and log in the build output directory.'
}
$logProblems = Select-String -Path $log -Pattern 'LaTeX Warning:|Package .+ Warning:|pdfTeX warning:|^! |Overfull \\[hv]box|Underfull \\[hv]box|Citation .*undefined|Reference .*undefined|Rerun to get cross-references right'
if ($logProblems) { throw "LaTeX log contains actionable diagnostics:`n$($logProblems -join "`n")" }
$bibLog = Join-Path $output 'main.blg'
if (Test-Path -LiteralPath $bibLog) {
    $bibProblems = Select-String -Path $bibLog -Pattern '^Warning--|I was expecting|There were [0-9]+ error'
    if ($bibProblems) { throw "BibTeX log contains diagnostics:`n$($bibProblems -join "`n")" }
}
Copy-Item -LiteralPath $pdf -Destination (Join-Path $project 'main.pdf') -Force

$inspect = "pdfinfo $containerOutput/main.pdf; pdftotext -layout $containerOutput/main.pdf $containerOutput/main.txt; pdftoppm -r 200 -png $containerOutput/main.pdf $containerOutput/page"
& $docker run --rm --mount $mount $Image bash -lc $inspect
if ($LASTEXITCODE -ne 0) { throw "PDF inspection tools failed with exit code $LASTEXITCODE" }

$infoPath = Join-Path $output 'pdfinfo.txt'
& $docker run --rm --mount $mount $Image pdfinfo "$containerOutput/main.pdf" | Set-Content -Encoding utf8 $infoPath
$info = Get-Content -Raw $infoPath
$match = [regex]::Match($info, '(?m)^Pages:\s+(\d+)\s*$')
if (-not $match.Success) { throw 'Could not read the PDF page count from pdfinfo.' }
$pages = [int]$match.Groups[1].Value
Write-Output "PDF: $(Join-Path $project 'main.pdf')"
Write-Output "Build log: $log"
Write-Output "Page count: $pages"
if ($pages -ne 4) { exit 2 }

foreach ($name in @('main.aux', 'main.bbl', 'main.fdb_latexmk', 'main.fls', 'main.out', 'main.txt')) {
    $temporary = Join-Path $output $name
    if (Test-Path -LiteralPath $temporary) { Remove-Item -LiteralPath $temporary -Force }
}
