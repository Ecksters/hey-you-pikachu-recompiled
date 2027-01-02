#!/bin/sh
# Apply our patches to pinned submodules (idempotent). Run from the repo root.
#   patches/<submodule>/*.patch  ->  lib/<submodule>
set -e
for dir in patches/*/; do
    sub=$(basename "$dir")
    # The pause patch edits lines added by the audio pacing patch.
    if [ "$sub" = N64ModernRuntime ] &&
       cat "$dir"*.patch | git -C "lib/$sub" apply --reverse --check - 2>/dev/null; then
        echo "already applied: $dir"
        continue
    fi
    for p in "$dir"*.patch; do
        # A checkout upgraded from RC1 already has the overlapping pacing
        # and pause patches, but still needs the new VI initialization.
        if [ "$p" = "patches/N64ModernRuntime/0002-ai-buffer-pacing.patch" ] &&
           cat "$p" "${dir}0003-pause.patch" |
               git -C "lib/$sub" apply --reverse --check - 2>/dev/null; then
            echo "already applied: $p"
            continue
        fi
        # The full F3DAM transform replaces the scale-only hunk from 0002.
        if [ "$p" = "patches/rt64/0002-f3dam-texture-t-scale.patch" ] &&
           git -C lib/rt64 apply --reverse --check ../../patches/rt64/0007-f3dam-texture-transform.patch 2>/dev/null; then
            echo "superseded: $p"
            continue
        fi
        # 0008 revises surface creation inside 0003. Check both as a stack so
        # Git can reverse them in order without touching the working tree.
        if [ "$p" = "patches/rt64/0003-android-cross-build.patch" ] &&
           cat "$p" patches/rt64/0008-android-vulkan-loader.patch |
               git -C lib/rt64 apply --reverse --check - 2>/dev/null; then
            echo "already applied: $p"
            continue
        fi
        if git -C "lib/$sub" apply --reverse --check "../../$p" 2>/dev/null; then
            echo "already applied: $p"
        else
            git -C "lib/$sub" apply "../../$p"
            echo "applied: $p"
        fi
    done
done

# The pinned fmt predates clang-cl 20's consteval checks.
fmt_dir=lib/N64ModernRuntime/N64Recomp/lib/fmt
fmt_patch="$PWD/tools/clang-cl-fmt.patch"
if ! git -C "$fmt_dir" apply --reverse --check "$fmt_patch" 2>/dev/null; then
    git -C "$fmt_dir" apply "$fmt_patch"
fi
