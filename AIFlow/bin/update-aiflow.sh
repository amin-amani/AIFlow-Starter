#!/usr/bin/env bash
set -euo pipefail
url=https://github.com/amin-amani/AIFlow-Starter.git
fail() { echo "ERROR: $*" >&2; exit 1; }
cd "$(git rev-parse --show-toplevel)" || fail 'Run inside the target Git project.'
[[ -f AIFlow/bin/aiflow && ! -L AIFlow && ! -L AIFlow/bin ]] || fail 'Expected an installed AIFlow directory.'
status=$(git status --porcelain --untracked-files=all -- AIFlow/bin)
[[ -z $status ]] || fail 'Save changes in AIFlow/bin first.'
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
git clone --quiet --depth 1 --single-branch --branch main "$url" "$tmp/src"
echo "Starter main: $(git -C "$tmp/src" rev-parse --short HEAD)"
files=()
for path in AIFlow/bin/aiflow AIFlow/bin/deliver AIFlow/bin/delivery.py AIFlow/bin/contract.py AIFlow/bin/diagnostics.py AIFlow/bin/VERSION AIFlow/bin/update_check.py; do
    src="$tmp/src/$path"
    [[ $(git -C "$tmp/src" ls-files -s -- "$path") == 100* && -f $src && ! -L $src ]] || fail "Missing or invalid upstream file: $path. Is T-001 merged?"
    [[ ! -L $path ]] || fail "Symlink: $path"
    if [[ -e $path ]]; then
        [[ -f $path ]] && git ls-files --error-unmatch -- "$path" >/dev/null || fail "Not a tracked regular file: $path"
        if cmp -s "$src" "$path"; then continue; fi
    fi
    if git check-ignore -q -- "$path"; then fail "Ignored path: $path"; fi
    files+=("$path")
done
if (( ${#files[@]} == 0 )); then echo 'Already up to date. Run python AIFlow/bin/aiflow migration-preview to check policy.'; exit 0; fi
printf 'Replace or add: %s\n' "${files[@]}"
read -r -p 'Replace these files with Starter main (including any committed customizations)? [y/N] ' answer
[[ $answer == y || $answer == Y ]] || exit 0
for path in "${files[@]}"; do
    cp -p "$tmp/src/$path" "$tmp/replacement"
    mv -f "$tmp/replacement" "$path"
done
git status --short -- AIFlow/bin
echo 'Updated. Review before staging. No commit or push.'
echo 'Existing policy files were preserved. Run python AIFlow/bin/aiflow migration-preview.'
