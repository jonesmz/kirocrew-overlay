# Copyright 2026 Michael Jones
# Distributed under the terms of the GNU General Public License v2
EAPI=8
DISTUTILS_USE_PEP517=hatchling
PYTHON_COMPAT=( python3_{11..14} )
inherit distutils-r1 pypi
DESCRIPTION="Public Suffix List parser implementation, with the list bundled"
HOMEPAGE="
	https://github.com/ko-zu/psl/
	https://pypi.org/project/publicsuffixlist/
"
LICENSE="MPL-2.0"
SLOT="0"
KEYWORDS="amd64 arm64"
