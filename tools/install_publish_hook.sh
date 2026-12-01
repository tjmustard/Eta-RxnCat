#!/usr/bin/env bash
# Opt-in: chain the publish scrub gate after the installed HACF pre-push hook.
# Run it yourself, once, from a checkout that holds tools/publish_scrub.py:
#
#     bash tools/install_publish_hook.sh
#
# It keeps the HACF hook as pre-push.hacf and replaces pre-push with a wrapper that runs it
# first, then `python3 tools/publish_scrub.py --pre-push`, giving both git's stdin lines.
# It changes nothing unless the installed hook is exactly .agents/scripts/pre-push.
# Running it again is safe; run it again after a framework update restores the plain hook.
set -euo pipefail

marker="# eta publish scrub chain"
root=$(git rev-parse --show-toplevel)
cd "$root"
hooks=$(git rev-parse --git-path hooks)
hook=$hooks/pre-push
kept=$hooks/pre-push.hacf
expected=.agents/scripts/pre-push

if [[ -f $hook ]] && grep -qF "$marker" "$hook"; then
    if [[ ! -x $kept || ! -x $hook ]]; then
        echo "The chain is installed in $hook, but $kept is missing or a hook is not executable."
        echo "Restore the HACF hook as $hook and run this again. Nothing was changed."
        exit 1
    fi
    echo "already installed: $hook (runs $kept, then the publish scrub gate)"
    exit 0
fi

if [[ ! -f $hook ]] || ! cmp -s "$hook" "$expected"; then
    echo "Nothing was changed: $hook is not the HACF hook in $expected."
    echo "To add the gate by hand, run this line in your pre-push hook with git's stdin:"
    echo "    python3 tools/publish_scrub.py --pre-push"
    exit 1
fi

cp "$hook" "$kept"
chmod +x "$kept"
new=$(mktemp "$hooks/pre-push.new.XXXXXX")
cat >"$new" <<'HOOK'
#!/usr/bin/env bash
# eta publish scrub chain (installed by tools/install_publish_hook.sh)
set -euo pipefail
input=$(cat)
lines=${input:+$input$'\n'}
printf '%s' "$lines" | "$(dirname "$0")/pre-push.hacf" "$@"
tool=$(git rev-parse --show-toplevel)/tools/publish_scrub.py
if [[ ! -f $tool ]]; then
    echo "PUSH BLOCKED: tools/publish_scrub.py is missing in this checkout." >&2
    echo "Push from a checkout that has it." >&2
    exit 1
fi
printf '%s' "$lines" | python3 "$tool" --pre-push
HOOK
chmod 755 "$new"
mv "$new" "$hook"
echo "kept the HACF hook as $kept"
echo "installed $hook: runs the HACF hook, then python3 tools/publish_scrub.py --pre-push"
