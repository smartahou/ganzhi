import json
p=json.load(open('research/tang_song_zeri_corpus_20261205.json',encoding='utf-8'))
S={e['id']:e for e in p['song_events']}
for k in ['SONG-1007-0709','SONG-1017-0914','SONG-1022-1011','SONG-1162-0211','SONG-1227-1103','SONG-1033-0209','SONG-1196-0706']:
    e=S[k]
    print('\n',k)
    for f in ['claimed_gz','gz_calc','gz_search','gz_conflict_note','conversion','jie_record','xingming_month_calc','paper','shensha_calc','huanghei_calc','huanghei_god']:
        print(' ',f,':',e.get(f))
