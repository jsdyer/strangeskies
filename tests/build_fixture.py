import csv,tempfile,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from build import build,SCHEMA
from build_results import highlights

# A report with the same event in two fields counts once. Skip the partial year.
report = [[] for _ in range(21)]
report[17] = report[18] = [["Bird strike"]]
picks = highlights({"2024": [report], "2026": [report, report]}, "2026-01-01")
assert '#year=2024&amp;event=Bird+strike' in picks and '1 report.' in picks
assert not highlights({"2026": [report]}, "2026-01-01")
with tempfile.TemporaryDirectory() as temp:
 folder=Path(temp)
 for name,fields in SCHEMA.items():
  with (folder/(name+'.csv')).open('w',newline='') as f:
   out=csv.DictWriter(f,fieldnames=fields);out.writeheader()
   row={k:'' for k in fields};row['cadorsnumber']='2026T0001'
   row.update({k:v for k,v in {'occurrencedate':'2026-01-01','occurrencelocation':'Test airport','aerodromeid':'CYHZ','subdivision_enm':'British Columbia','country_enm':'Canada','occurrencetypedescriptione':'Incident','aircraftnumber':'1','event_name_enm':'Bird strike'}.items() if k in fields})
   out.writerow(row)
   if name == 'Occurrence_Information':
    for i in range(1,26):
     out.writerow(dict(row,cadorsnumber=f'2023T{i:04}',occurrencedate='2023-01-01'))
    out.writerow(dict(row,cadorsnumber='2025T0002',occurrencedate='2024-12-31'))
 build(ROOT/'dist',folder)
 # Exercise a publication regression using a complete, locally retained fixture.
 import json,shutil
 retained=folder/'previous';shutil.copytree(ROOT/'dist/data',retained)
 from unittest.mock import patch
 from io import BytesIO
 def response(request, timeout):
    url = request.full_url
    assert url == 'https://coolcode.ca/strangeskies/data/manifest.json'
    assert request.get_header("User-agent").startswith("CoolCode edition comparison/")
    data=BytesIO((retained/'manifest.json').read_bytes())
    data.status=200
    data.geturl=lambda:url
    return data
 with patch('build.urlopen', side_effect=response) as fetch:
    build(ROOT/'dist',folder,True)
    assert fetch.call_count==1
    assert not json.loads((ROOT/'dist/data/manifest.json').read_text())['comparison']['retained']
    assert 'id="retention"' not in (ROOT/'dist/index.html').read_text()
 source=folder/'Occurrence_Information.csv'
 source.write_text(source.read_text().replace('2026-01-01','2025-10-01'))
 build(ROOT/'dist',folder,retained)
 restored=json.loads((ROOT/'dist/data/manifest.json').read_text())
 assert restored['comparison']['retained'] and restored['comparison']['candidateLatest']=='2025-10-01'
 assert restored['comparison']['candidateTotal']==27
 assert restored['built']==json.loads((retained/'manifest.json').read_text())['built']
 assert '27 reports through 2025-10-01' in (ROOT/'dist/index.html').read_text()
 assert restored['reportYears']=={'2025T0002':'2024'}
 assert restored['latest']=='2026-01-01' and restored['shards'][0]['year']=='2026'
 assert (ROOT/'dist/data/records-2026.json.gz').read_bytes()==(retained/'records-2026.json.gz').read_bytes()
 assert not (ROOT/'dist/data/records-2025.json.gz').exists()
 assert 'Latest recorded occurrence: 2026-01-01' in (ROOT/'dist/index.html').read_text()
