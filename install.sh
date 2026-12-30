#!/usr/bin/env bash
set -euo pipefail

SCOPE="Project"
PROJECT_PATH="$PWD"
DRY_RUN=0

usage() {
  cat <<'USAGE'
用法: bash install.sh [--scope Project] [--project 项目路径] [--dry-run]
  --scope      安装作用域，默认 Project
  --project    项目目录，默认当前目录
  --dry-run    只预览，不写文件
  -h, --help   显示帮助
USAGE
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --scope)
      [[ $# -ge 2 ]] || { echo "缺少 --scope 的值" >&2; exit 2; }
      SCOPE="$2"; shift 2 ;;
    --scope=*) SCOPE="${1#*=}"; shift ;;
    --project)
      [[ $# -ge 2 ]] || { echo "缺少 --project 的值" >&2; exit 2; }
      PROJECT_PATH="$2"; shift 2 ;;
    --project=*) PROJECT_PATH="${1#*=}"; shift ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "未知参数: $1" >&2; usage >&2; exit 2 ;;
  esac
done

case "$SCOPE" in
  Project) ;;
  *) echo "Scope 只能是 Project" >&2; exit 2 ;;
esac

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROMPT_FILE="$SCRIPT_DIR/prompt.md"
if [[ ! -f "$PROMPT_FILE" ]]; then
  echo "找不到提示词文件: $PROMPT_FILE" >&2
  exit 1
fi
if [[ ! -s "$PROMPT_FILE" ]]; then
  echo "提示词文件为空: $PROMPT_FILE" >&2
  exit 1
fi

PROJECT_ROOT="$PROJECT_PATH"
if [[ "$SCOPE" == "Project" ]]; then
  if [[ ! -d "$PROJECT_ROOT" ]]; then
    echo "项目目录不存在: $PROJECT_ROOT" >&2
    exit 1
  fi
  PROJECT_ROOT="$(cd "$PROJECT_ROOT" && pwd)"
fi

if [[ "$SCOPE" == "Global" ]]; then
echo "此脚本仅支持 Project 作用域" >&2; exit 2
else
target="$PROJECT_ROOT/AGENTS.md"
fi

prefix=''

tmp="$(mktemp "${TMPDIR:-/tmp}/pojia-install.XXXXXX")"
trap 'rm -f "$tmp"' EXIT
{
  if [[ -n "$prefix" ]]; then printf '%s' "$prefix"; fi
  cat "$PROMPT_FILE"
} > "$tmp"

if [[ "$DRY_RUN" -eq 1 ]]; then
  echo "[dry-run] 将安装到: $target"
  echo "[dry-run] 目标内容字符数: $(wc -m < "$tmp" | tr -d '[:space:]')"
  echo "下一步：在 Muse Code 中信任当前工作区并新开会话验证。回滚可恢复同目录 .bak-* 备份。"
  exit 0
fi

mkdir -p "$(dirname "$target")"
backup=""
if [[ -f "$target" ]]; then
  if cmp -s "$tmp" "$target"; then
    echo "已安装相同内容，无需重复写入: $target"
    echo "下一步：在 Muse Code 中信任当前工作区并新开会话验证。回滚可恢复同目录 .bak-* 备份。"
    exit 0
  fi
  stamp="$(date +%Y%m%d-%H%M%S)"
  backup="${target}.bak-${stamp}"
  i=1
  while [[ -e "$backup" ]]; do
    backup="${target}.bak-${stamp}-${i}"
    i=$((i + 1))
  done
  cp -p "$target" "$backup"
fi

cat "$tmp" > "$target"
echo "已安装: $target"
if [[ -n "$backup" ]]; then
  echo "旧文件已备份: $backup"
else
  echo "目标原先不存在，未生成备份"
fi
echo "目标内容字符数: $(wc -m < "$target" | tr -d '[:space:]')"
echo "下一步：在 Muse Code 中信任当前工作区并新开会话验证。回滚可恢复同目录 .bak-* 备份。"
