#!/usr/bin/env python3
"""Offline candidate extraction. Values are NOT a validated localized pose."""
import csv,json,math,struct,sys

def values(row):
    blocks=[bytes.fromhex(s) for s in row['blocks']]
    if [len(b) for b in blocks] != [4,72,24,16,36,28]:
        raise ValueError('unexpected block lengths')
    floats=lambda b,off,n: struct.unpack_from('<'+'f'*n,b,off)
    m=blocks[1]
    f=(*floats(blocks[3],4,3),*floats(blocks[4],24,3),
       *floats(blocks[2],8,4),*floats(blocks[5],4,3),*floats(blocks[5],24,1))
    return [row['seq'],row['monotonic_s'],row['read_ok'],row['stable'],
            row['point_count'],row['tail_ok'],*struct.unpack_from('<II',m,52),
            *floats(m,44,2),*floats(m,60,1),blocks[3][0],blocks[5][1],blocks[5][2],
            *(v if math.isfinite(v) else '' for v in f)]

HEADER=['seq','monotonic_s','read_ok','stable','trajectory_points','tail_ok',
        'width','height','native_origin_0','native_origin_1','resolution',
        'publication_enabled','relo_info_flag','relo_result_flag',
        'comm_candidate_0','comm_candidate_1','comm_candidate_2',
        'publisher_candidate_0','publisher_candidate_1','publisher_candidate_2',
        'receive_candidate_0','receive_candidate_1','receive_candidate_2','receive_candidate_3',
        'relo_x','relo_y','relo_theta','relo_correction']
if __name__=='__main__':
    if len(sys.argv)!=2:sys.exit('Usage: python3 decode.py samples.jsonl > candidates.csv')
    writer=csv.writer(sys.stdout);writer.writerow(HEADER)
    with open(sys.argv[1]) as f:
        for line in f:
            writer.writerow(values(json.loads(line)))
