#!/bin/bash
# Stage only public, signed output. A version tag triggers GitHub verification
# and publication. Developer ID, notary credentials and EdDSA stay local.
set -euo pipefail
cd "$(dirname "$0")/.."
repo=nearbycoder/Pomodoro
case "$(git remote get-url origin)" in
    "git@github.com:$repo.git"|"https://github.com/$repo.git"|"https://github.com/$repo") ;;
    *) echo "Expected $repo as origin" >&2; exit 1 ;;
esac
[[ $(git branch --show-current) == main && -z $(git status --porcelain) ]] || {
    echo 'Commit all changes on main before publishing.' >&2; exit 1;
}
python3 -B Tests/verify_release.py
version=$(plutil -extract CFBundleShortVersionString raw -o - Resources/Info.plist)
tag="v$version"
sha=$(git rev-parse HEAD)
if git rev-parse -q --verify "refs/tags/$tag" >/dev/null || git ls-remote --exit-code origin "refs/tags/$tag" >/dev/null; then
    echo "Already tagged $tag" >&2; exit 1
fi
git push -u origin main
gh release create "$tag" --repo "$repo" --draft --target "$sha" --title "Pomodora $version" \
    --notes-file Release/notes.txt dist/{Pomodora.dmg,appcast.xml,SHA256SUMS}
git tag -a "$tag" "$sha" -m "Pomodora $version"
git push origin "refs/tags/$tag"
