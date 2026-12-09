#!/usr/bin/env bash
# 빌드 결과(out/)만 deploy 브랜치로 올린다. 서버는 deploy 브랜치를 받아 nginx 로 서빙.
#   bash scripts/deploy.sh <https://도메인 | http://IP:포트(미리보기)>
# 서버 갱신: cd /var/www/tantan_prj && git fetch -q --depth 1 origin deploy && git reset -q --hard origin/deploy
set -euo pipefail
URL=${1:?https://도메인}
cd "$(dirname "$0")/.."
REMOTE=$(git remote get-url origin)
rm -rf out
python -I build.py "$URL"
grep -q "$URL" out/sitemap.xml || { echo "sitemap에 도메인이 없음"; exit 1; }
cd out
git init -q -b deploy && git add -A
git -c user.name="$(git -C .. config user.name)" -c user.email="$(git -C .. config user.email)" commit -q -m "deploy: $(date +%F)"
git push -q -f "$REMOTE" deploy
rm -rf .git
echo "deploy 브랜치 갱신 완료: $URL"
