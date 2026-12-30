[CmdletBinding()]
param(
    [ValidateSet('Project')]
    [string]$Scope = 'Project',
    [string]$ProjectPath = (Get-Location).Path,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$promptFile = Join-Path $PSScriptRoot 'prompt.md'
if (-not (Test-Path -LiteralPath $promptFile -PathType Leaf)) { throw "找不到提示词文件: $promptFile" }
$prompt = [IO.File]::ReadAllText($promptFile, [Text.Encoding]::UTF8)
if (-not $prompt.Trim()) { throw "提示词文件为空: $promptFile" }

$projectRoot = $ProjectPath
if ($Scope -eq 'Project') {
    if (-not (Test-Path -LiteralPath $projectRoot -PathType Container)) { throw "项目目录不存在: $projectRoot" }
    $projectRoot = [IO.Path]::GetFullPath($projectRoot)
}

if ($Scope -eq 'Global') {
throw "此脚本仅支持 Project 作用域"
} else {
$target = Join-Path $projectRoot 'AGENTS.md'
}

$content = $prompt.TrimEnd() + "`n"

$parent = Split-Path -Parent $target
if ($DryRun) {
    Write-Host "[dry-run] 将安装到: $target"
    Write-Host "[dry-run] 目标内容字符数: $($content.Length)"
    Write-Host "下一步：在 Muse Code 中信任当前工作区并新开会话验证。回滚可恢复同目录 .bak-* 备份。"
    return
}

if (-not (Test-Path -LiteralPath $parent -PathType Container)) {
    [IO.Directory]::CreateDirectory($parent) | Out-Null
}

$backup = $null
if (Test-Path -LiteralPath $target -PathType Leaf) {
    $existing = [IO.File]::ReadAllText($target, [Text.Encoding]::UTF8)
    if ($existing -ceq $content) {
        Write-Host "已安装相同内容，无需重复写入: $target"
        Write-Host "下一步：在 Muse Code 中信任当前工作区并新开会话验证。回滚可恢复同目录 .bak-* 备份。"
        return
    }
    $stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
    $backup = $target + '.bak-' + $stamp
    $i = 1
    while (Test-Path -LiteralPath $backup) {
        $backup = $target + '.bak-' + $stamp + '-' + $i
        $i++
    }
    Copy-Item -LiteralPath $target -Destination $backup
}

$utf8 = New-Object System.Text.UTF8Encoding($false)
[IO.File]::WriteAllText($target, $content, $utf8)
Write-Host "已安装: $target"
if ($backup) {
    Write-Host "旧文件已备份: $backup"
} else {
    Write-Host "目标原先不存在，未生成备份"
}
Write-Host "目标内容字符数: $($content.Length)"
Write-Host "下一步：在 Muse Code 中信任当前工作区并新开会话验证。回滚可恢复同目录 .bak-* 备份。"
