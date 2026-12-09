# Livecrawl both web and news results
curl -G https://ydc-index.io/v1/search \
  -H "X-API-Key: api_key" \
  --data-urlencode "query=latest AI developments" \
  -d count=5 \
  -d livecrawl=all \
  -d livecrawl_formats=markdown
kaggle competitions submit -c arc-prize-2026-arc-agi-3 \
  -f submission.parquet \
  -k auraecosystem/<NOTEBOOK> \
  -v <VERSION> \
  -m "Submission message"
