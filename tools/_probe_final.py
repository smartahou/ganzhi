import json, os
files=['research/tang_song_zeri_corpus_20261205.json','research/qimen_chaijie_20261205.json','research/zeri_adjudicator_20261205.json','research/liuren_case_audit_20261205.json']
for f in files:
    d=json.load(open(f,encoding='utf-8'))
    print(f, 'ok', os.path.getsize(f))
print('corpus events', len(json.load(open(files[0],encoding='utf-8'))['events']))
print('qimen validation', json.load(open(files[1],encoding='utf-8'))['validation']['match'], '/', json.load(open(files[1],encoding='utf-8'))['validation']['n'])
print('adjudicator days', len(json.load(open(files[2],encoding='utf-8'))['days_2024']))
print('liuren audit', json.load(open(files[3],encoding='utf-8'))['audit']['v2_match'], '/', json.load(open(files[3],encoding='utf-8'))['audit']['comparable_n'])
