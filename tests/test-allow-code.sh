#!/usr/bin/env bash
# allow_code from the CLI: off by default, global with --allow-code, and
# reaching a .vds's inner sheets when sheet-specific (-n).
source tests/testenv.sh
vd_testtmp
FAIL=0

VDS=tests/vds/expr.vds

bcol() { $VD --batch "$@" $VDS -o - | cut -f2 | paste -sd' '; }

check() {
    local desc="$1" expected="$2" got="$3"
    if [[ "$got" != "$expected" ]]; then
        echo "FAIL: $desc (expected '$expected', got '$got')"
        FAIL=1
    fi
}

check "default: saved values" "b 2 4" "$(bcol)"
check "--allow-code: evaluated" "b 100 200" "$(bcol --allow-code)"
check "-n --allow-code: evaluated" "b 100 200" "$(bcol -n --allow-code)"

if [[ $FAIL -ne 0 ]]; then
    echo "FAILED in $(elapsed)s"
    exit 1
fi
echo "all allow-code tests passed in $(elapsed)s"
