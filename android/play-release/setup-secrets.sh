#!/bin/bash
# 앱별 서명 키와 Play 서비스 계정을 GitHub Secrets에 등록한다. 비밀번호는 저장하지 않는다.
# 사용법: setup-secrets.sh <owner/repo> <앱 접두사, 예: PLOVE> <keystore.jks> <서비스계정.json>
set -euo pipefail
[ $# -eq 4 ] || { sed -n '3p' "$0"; exit 1; }
REPO=$1 PREFIX=$2 KS=$3 JSON=$4
[[ "$PREFIX" =~ ^[A-Z][A-Z0-9_]*$ ]] || { echo "접두사는 대문자, 숫자, _만 쓸 수 있습니다."; exit 1; }
[ -f "$KS" ] || { echo "키스토어가 없습니다: $KS"; exit 1; }
[ -f "$JSON" ] || { echo "서비스 계정 파일이 없습니다: $JSON"; exit 1; }
python3 -I -c 'import json,sys; sys.exit(json.load(open(sys.argv[1])).get("type")!="service_account")' "$JSON" 2>/dev/null \
  || { echo "서비스 계정 JSON이 아닙니다."; exit 1; }
BIN="/Applications/Android Studio.app/Contents/jbr/Contents/Home/bin"
[ -x "$BIN/keytool" ] || BIN="$(dirname "$(command -v keytool)")"
read -rsp "키스토어 비밀번호: " SP; echo
read -rsp "키 비밀번호 (같으면 Enter): " KP; echo
export SP KP
LIST=$("$BIN/keytool" -J-Duser.language=en -list -v -keystore "$KS" -storepass:env SP 2>/dev/null) \
  || { echo "키스토어를 열지 못했습니다. 비밀번호를 확인해 주십시오."; exit 1; }
sed -n 's/^Alias name: /별칭: /p; s/^[[:space:]]*SHA1: /SHA1: /p' <<<"$LIST"
base64 < "$KS" | gh secret set "${PREFIX}_KEYSTORE_BASE64" -R "$REPO"
printf %s "$SP" | gh secret set "${PREFIX}_KEYSTORE_PASSWORD" -R "$REPO"
[ -z "$KP" ] || printf %s "$KP" | gh secret set "${PREFIX}_KEY_PASSWORD" -R "$REPO"
gh secret set PLAY_SERVICE_ACCOUNT_JSON -R "$REPO" < "$JSON"
echo "등록했습니다: $REPO"
