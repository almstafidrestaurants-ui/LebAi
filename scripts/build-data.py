#!/usr/bin/env python3
"""Build a portable browser data bundle from the three ODbL JSON files."""
import pathlib,json
root=pathlib.Path(__file__).resolve().parent.parent
folder=root/'data'
data={k:json.loads((folder/f).read_text(encoding='utf-8')) for k,f in [('places','places.json'),('cities','cities.json'),('meta','metadata.json')]}
assert data['meta']['total']==len(data['places'])
(folder/'data.js').write_text('window.FINDER_DATA='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
print(f"Bundled {len(data['places'])} places and {len(data['cities'])} settlements.")
