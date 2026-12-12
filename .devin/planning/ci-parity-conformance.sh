#!/usr/bin/env bash
# Info: Audit a repository for CI-parity conformance. Checks that every
# required artifact exists, that unreplicable reasons use only approved
# D7 prefixes, and that the census, mapping, hook, hash script, and
# workflow are all present and consistent.
#
# Usage:
#   ci-parity-conformance.sh <repo-path>           audit one repo
#   ci-parity-conformance.sh --selftest            run the selftest
set -uo pipefail

D7_PREFIXES=(
  'hosted-runner-setup'
  'artifact-upload'
  'registry-publish'
  'native-toolchain: owner decision'
)

SELFTEST=0
if [ "${1:-}" = "--selftest" ]; then
  SELFTEST=1
fi

fail=0
missing=""

check_file () {
  local repo="$1"
  local file="$2"
  if [ ! -f "$repo/$file" ]; then
    missing="${missing}MISSING $file\n"
    fail=1
  fi
}

check_d7_reasons () {
  local repo="$1"
  local unrep="$repo/.ci-unreplicable.tsv"
  if [ ! -f "$unrep" ]; then
    return
  fi
  # Skip header line, check each row's reason field (3rd column)
  tail -n +2 "$unrep" | while IFS=$'\t' read -r match_field pattern reason signed_by signed_on; do
    local found=0
    for prefix in "${D7_PREFIXES[@]}"; do
      if [[ "$reason" == "$prefix"* ]]; then
        found=1
        break
      fi
    done
    if [ "$found" = "0" ]; then
      echo "INVALID unreplicable reason not in D7 set: $reason"
      fail=1
    fi
  done
}

audit_repo () {
  local repo="$1"
  local name
  name="$(basename "$repo")"
  fail=0
  missing=""

  echo "=== Auditing $name ==="

  # Required artifacts
  check_file "$repo" "scripts/ci-census.js"
  check_file "$repo" ".ci-step-map.tsv"
  check_file "$repo" ".ci-unreplicable.tsv"
  check_file "$repo" "scripts/content-hash.sh"
  check_file "$repo" ".githooks/pre-push"
  check_file "$repo" ".github/workflows/ci.yml"

  # Check D7 reasons
  local d7_output
  d7_output="$(check_d7_reasons "$repo")"
  if [ -n "$d7_output" ]; then
    echo "$d7_output"
    fail=1
  fi

  # Check census runs and reports unmapped 0
  if [ -f "$repo/scripts/ci-census.js" ]; then
    local census_output
    census_output="$(cd "$repo" && node scripts/ci-census.js --check-map 2>&1)" || true
    if echo "$census_output" | grep -q 'unmapped 0'; then
      echo "  census: $census_output"
    else
      echo "FAIL census reports unmapped steps:"
      echo "$census_output"
      fail=1
    fi
  fi

  if [ "$fail" = "0" ]; then
    echo "PASS conformant"
  else
    echo "FAIL not conformant"
    printf "$missing"
  fi
}

if [ "$SELFTEST" = "1" ]; then
  echo "=== SELFTEST ==="
  TMP="$(mktemp -d)"
  trap 'rm -rf "$TMP"' EXIT

  # Create a minimal repo structure missing the census script
  mkdir -p "$TMP/scripts" "$TMP/.github/workflows" "$TMP/.githooks"
  echo "test" > "$TMP/.ci-step-map.tsv"
  printf 'match_field\tpattern\treason\tsigned_by\tsigned_on\nname\tfoo\tbad-reason-not-d7\tsign\t2026-09-14\n' > "$TMP/.ci-unreplicable.tsv"
  echo "test" > "$TMP/scripts/content-hash.sh"
  echo "test" > "$TMP/.githooks/pre-push"
  echo "test" > "$TMP/.github/workflows/ci.yml"

  output="$(audit_repo "$TMP" 2>&1)"
  if echo "$output" | grep -q 'MISSING scripts/ci-census.js' && echo "$output" | grep -q 'INVALID unreplicable reason'; then
    echo "SELFTEST PASSED"
    exit 0
  else
    echo "SELFTEST FAILED"
    echo "$output"
    exit 1
  fi
fi

if [ -z "${1:-}" ]; then
  echo "Usage: $0 <repo-path> | --selftest"
  exit 1
fi

audit_repo "$1"
exit $fail
