#!/usr/bin/env bash
# 切换主页装帧：把 themes/<名字>/README.md 复制成仓库根目录的 README.md。
#
#   ./scripts/switch-theme.sh            列出所有装帧
#   ./scripts/switch-theme.sh bungaku    换成文学版
#   ./scripts/switch-theme.sh moonlit    换成月下工房版
#
# 主题文件里的图片和链接都写成 ../../xxx（相对 themes/<名字>/），
# 这样在 GitHub 上直接打开 themes/<名字>/ 也能预览；复制到根目录时改写成 ./xxx。
set -euo pipefail

cd "$(dirname "$0")/.."

list() {
  echo "可用的装帧："
  for d in themes/*/; do
    name=$(basename "$d")
    [ -f "$d/README.md" ] || continue
    mark=" "
    [ -f themes/ACTIVE ] && [ "$(cat themes/ACTIVE)" = "$name" ] && mark="*"
    echo "  $mark $name"
  done
}

if [ $# -eq 0 ]; then
  list
  exit 0
fi

theme="$1"
case "$theme" in
  *[!a-z0-9_-]*|"") echo "装帧名只能包含小写字母、数字、- 和 _：$theme" >&2; exit 1 ;;
esac
src="themes/$theme/README.md"
if [ ! -f "$src" ]; then
  echo "找不到装帧：$theme" >&2
  list >&2
  exit 1
fi

{
  echo "<!-- 本文件由 scripts/switch-theme.sh 从 themes/$theme/README.md 生成。要修改内容，请改那个文件，再运行切换。 -->"
  echo
  sed -E 's#(src|href)="\.\./\.\./#\1="./#g' "$src"
} > README.md
echo "$theme" > themes/ACTIVE
echo "已换成装帧：$theme"
