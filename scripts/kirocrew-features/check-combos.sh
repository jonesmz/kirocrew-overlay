#!/bin/bash
# Apply the base patch plus every subset of the feature patches, in the ebuild's
# order and the way eapply does, and report a combination that fails or fuzzes.
#
# usage: check-combos.sh <work-repo> <patch-dir> <P>
#   <work-repo>  the git tree gen-patches.sh printed ("work tree: ...")
set -uo pipefail
work=$1 dir=$(realpath "$2") P=$3
cd "${work}" || exit 1
feats=(browser computer-use remote channels voice apps)
bad=0
for ((mask = 0; mask < 64; mask++)); do
	git reset -q --hard && git clean -qfdx
	list=(gentoo-features)
	for i in 0 1 2 3 4 5; do (( mask & (1 << i) )) && list+=("no-${feats[i]}"); done
	log=""
	for p in "${list[@]}"; do
		[[ -s ${dir}/${P}-${p}.deletes ]] && xargs -a "${dir}/${P}-${p}.deletes" rm -r --
		out=$(patch -p1 -f -g0 --no-backup-if-mismatch < "${dir}/${P}-${p}.patch" 2>&1) \
			|| log+="FAIL ${p}: ${out}"$'\n'
		grep -qiE "fuzz|reject|FAILED" <<< "${out}" && log+="WARN ${p}: ${out}"$'\n'
	done
	[[ -n ${log} ]] && { echo "== ${list[*]}"; echo "${log}"; bad=1; }
done
git reset -q --hard && git clean -qfdx
(( bad )) && echo "some combinations failed" || echo "all 64 combinations apply cleanly"
exit "${bad}"
