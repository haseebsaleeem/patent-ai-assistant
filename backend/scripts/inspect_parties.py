import json

with open("epo_ops_sample_response.json", encoding="utf-8") as f:
    data = json.load(f)

doc = data["ops:world-patent-data"]["ops:biblio-search"]["ops:search-result"]["exchange-documents"][0]["exchange-document"]
parties = doc["bibliographic-data"]["parties"]

print(json.dumps(parties, indent=2))

