#!/bin/bash
# Generate app-misc/kirocrew's feature patches for one upstream release.
#
# usage: gen-patches.sh <unpacked-source> <out-dir> <P>
#   <unpacked-source>  the GitHub release tarball, unpacked (KiroCrew-<ver>/)
#   <out-dir>          a scratch directory; copy the .patch files into files/
#   <P>                the ebuild's ${P}, e.g. kirocrew-0.16.1
#
# Writes <P>-gentoo-features.patch and <P>-no-<flag>.patch, plus a
# <P>-no-<flag>.deletes list per flag: the upstream paths the ebuild must remove
# before applying that patch (python_prepare_all's _kirocrew_remove_feature
# lines). Each recipe (<name>.py) makes exact-match edits and fails loudly when
# upstream moved the code it edits; fix the recipe, then rerun.
set -euo pipefail
src=$(realpath "$1") out=$(realpath "$2") P=$3
here=$(dirname "$(realpath "$0")")
work=${KC_WORK:-$(mktemp -d -p "${out}")}/repo

if [[ ! -d ${work}/.git ]]; then
	mkdir -p "${work}"
	cp -a "${src}/." "${work}/"
	git -C "${work}" init -q
	git -C "${work}" add -A
	git -C "${work}" -c user.email=gen@localhost -c user.name=gen commit -q -m pristine
fi
cd "${work}"

build() {
	local recipe=$1 patch=$2
	local deletes=${patch%.patch}.deletes newfiles
	newfiles=$(mktemp -d -p "${work%/repo}")
	git reset -q --hard && git clean -qfdx
	: > "${deletes}"
	( cd "${here}" && KC_TREE="${work}" KC_DELETES="${deletes}" KC_NEWFILES="${newfiles}" python3 "${recipe}.py" )
	# Diff against pristine minus the paths the ebuild removes, so a replaced file
	# is added whole by the patch and a deleted one is not carried at all.
	git stash -q --include-untracked || true
	local based=0
	if [[ -s ${deletes} ]]; then
		xargs -a "${deletes}" git rm -r -q --
		git -c user.email=gen@localhost -c user.name=gen commit -q -m deletes
		based=1
	fi
	git stash pop -q 2>/dev/null || true
	( cd "${newfiles}" && find . -type f -print0 | cpio -0pdm --quiet "${work}" )
	git add -A
	{
		cat "${here}/${recipe}.header"
		echo
		git diff --cached --no-renames --stat=100 | sed 's/^/ /'
		echo
		git diff --cached --no-renames -U3
	} > "${patch}"
	git reset -q --hard
	(( based )) && git reset -q --hard HEAD~1
	git clean -qfdx
	rm -rf "${newfiles}"
	[[ -s ${deletes} ]] || rm -f "${deletes}"
	echo "${patch##*/}: $(grep -c '^diff --git' "${patch}") files, $(wc -c < "${patch}") bytes"
}

build base "${out}/${P}-gentoo-features.patch"
build browser "${out}/${P}-no-browser.patch"
build computer_use "${out}/${P}-no-computer-use.patch"
build remote "${out}/${P}-no-remote.patch"
build channels "${out}/${P}-no-channels.patch"
build voice "${out}/${P}-no-voice.patch"
build apps "${out}/${P}-no-apps.patch"
echo "work tree: ${work}"
