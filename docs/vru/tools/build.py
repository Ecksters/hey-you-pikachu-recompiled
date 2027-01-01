"""Rebuild local VRU reference tables from an owner's NPGE image and checked sources."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import struct

from sources import ROOT, CACHE, ARCHIVE, PASTES, verify
from trace import decode, frames, hx, require, table, validate

NPGE = '9a255c6d36177283f1a72e3b2d57750b70f6c0f13c361fd60ae8545ab04aca43'
DELTA = 0x80056e80


def game(rom):
    require(sha256(rom).hexdigest() == NPGE, 'Expected unmodified big-endian NPGE revision 0')
    require(rom[0x9e594:0x9e599] == bytes.fromhex('1e 6e 08 56 03'), 'converter setup')
    require(struct.unpack_from('>II',rom,0x72ee4) == (2000,200), 'game thresholds')
    rows, lists = [], []
    for i in range(640):
        n, v, category, action = struct.unpack_from('>4I', rom, 0xad6ac+i*16)
        n, v = n-DELTA, v-DELTA
        name = rom[n:rom.index(0,n)].decode('ascii')
        count = struct.unpack_from('>H', rom, v+2)[0]
        words = struct.unpack_from(f'>{count+4}H', rom, v)
        require(words[-1] == 0, f'ROM terminator {i}')
        validate(words[:-1])
        rows.append((name, v, category, action, words[:-1]))
    for sid in range(43):
        count, ptr = struct.unpack_from('>II', rom, 0xafeac+sid*8)
        ids = struct.unpack_from(f'>{count}I', rom, ptr-DELTA)
        require(all(i < len(rows) for i in ids), f'bad dictionary {sid}')
        lists.append(ids)
    return rows, lists


def compare(rows, lines):
    changes = []
    require(len(lines[6:]) == len(rows), 'US row count')
    for i, (row, line) in enumerate(zip(rows, lines[6:])):
        name, addr, _, _, data = row
        label, encoded = line.rstrip().rsplit("'",2)[:2]
        require(label.strip() == name, f'name mismatch {i}')
        old = bytes.fromhex(encoded)
        new = bytes.fromhex(hx(data))
        if old != new:
            require(new.startswith(old), f'non-truncation difference {i}')
            changes.append((i+7, i, name, f'{addr:06X}', old.hex(), new[len(old):].hex(), hx(data)))
    require([x[1] for x in changes] == [332,460,469], 'unexpected corrections')
    return changes


def families():
    text = (ROOT/'src/vru/zipformer/us_phones.cpp').read_text('utf8')
    data = re.findall(r'\{(0x[\da-f]+|\d+),\s*(0x[\da-f]+|\d+),\s*"([^"]*)"\}', text)
    require(data, 'could not find Family rows')
    mapped = {}
    for a,b,phone in data:
        for code in range(int(a,0),int(b,0)+1,3):
            require(code not in mapped, 'overlapping ranges')
            mapped[code] = phone or 'skip'
    return mapped


def build(args):
    out = args.out
    out.mkdir(parents=True,exist_ok=True)
    src = {}
    for key in PASTES:
        data = (args.sources/(key+'.txt')).read_bytes()
        verify(data, key)
        src[key] = data.decode('utf-8-sig').splitlines()
    rows, lists = game(args.rom.read_bytes())
    changes = compare(rows, src['JWwSVUS7'])
    table(out/'repairs.csv','source_line id label ROM_hex original_hex append_hex corrected_words',changes)
    by_id = defaultdict(list)
    slots = []
    for sid, ids in enumerate(lists):
        for slot, i in enumerate(ids):
            by_id[i].append(f'{sid}/{slot}')
            slots.append((sid, slot, i, rows[i][0]))
    table(out/'slots.csv','set slot id label',slots)
    def prompt(name):
        return re.sub(r'\d+$','',name).lower()
    table(out/'words.csv','id source_line label prompt ROM_hex category action frames count units checksum set_slot',
          ((i,i+7,name,prompt(name),f'{v:06X}',cat,act,data[0],data[1],hx(data[2:-1]),
            f'{data[-1]:04X}',' '.join(by_id[i])) for i,(name,v,cat,act,data) in enumerate(rows)))
    corrected = [name+'\t'+hx(data) for name,_,_,_,data in rows]
    (out/'NPGE-corrected.tsv').write_text('label\tcomplete_record\n'+'\n'.join(corrected)+'\n', encoding='utf8')
    if args.catalog:
        cat = json.loads(args.catalog.read_text('utf8'))
        for i,(name,_,g,a,rec) in enumerate(rows):
            w=cat['words'][i]
            require((w['id'],w['name'],w['category'],w['action'],tuple(int(x,16) for x in w['voice']))
                    == (i,name,g,a,rec), f'catalog row {i}')
        require(len(cat['words'])==len(rows) and [tuple(x['word_ids']) for x in cat['sets']]==lists,
                'catalog registration order')
    stats = dict(rows=len(rows),names=len({x[0] for x in rows}),records=len({x[-1] for x in rows}),
                 prompts=len({prompt(x[0]) for x in rows}),sets=len(lists),slots=len(slots),
                 registered_ids=len(by_id))
    traces = {}
    for region, key in [('US','5Fr9G36N'),('JP','rNe7CQNf')]:
        stats[region], traces[region] = decode(args.sources/(key+'.txt'),region,out)
    us = [tuple(int(x,16) for x in text.split()) for _,_,_,text in traces['US']]
    jp = [[x[-1] for x in traces['JP'] if x[0]==i] for i in range(2)]
    densha = [x.split()[2] for x in src['z7qbnviN'] if x.startswith('80')]
    stats['JP']['first_reverse_address_order'] = jp[0] == densha[::-1]
    stats['JP']['omission_slots'] = [i for i in range(len(jp[0])) if jp[0][:i]+jp[0][i+1:]==jp[1]]
    require(stats['JP']['first_reverse_address_order'] and stats['JP']['omission_slots']==[7],
            'cannot align second JP registration sequence')
    first_load, second_load = ([r[1] for r in traces['JP'] if r[0]==i] for i in range(2))
    table(out/'JP-load-2-reconstructed.csv','expected_slot kana evidence line reference_line',
          ((i,w,'inferred' if i==7 else 'observed',3729 if i==7 else second_load[i-int(i>7)],
            first_load[i]) for i,w in enumerate(jp[0])))
    stats['JP']['jp_pikachu_lines'] = len(src['kzMQBeTq'])
    stats['JP']['jp_pikachu_distinct'] = len(set(src['kzMQBeTq']))
    table(out/'JP-kana.csv','source_line kana shift_jis_hex',
          ((i,x,x.encode('shift_jis').hex()) for i,x in enumerate(src['kzMQBeTq'],1)))
    table(out/'JP-train.csv','first_slot kana source_line memory ROM observed_second_index',
          ((i,w,len(densha)-i,*src['z7qbnviN'][len(densha)-1-i].split()[:2],
            jp[1].index(w) if w in jp[1] else '') for i,w in enumerate(jp[0])))
    units = Counter(v for row in rows for v in row[-1][2:-1])
    codes = Counter(v for rec in us for v in rec[2:-1])
    mapped = families()
    examples = defaultdict(list)
    for i, row in enumerate(rows):
        for v in sorted(set(row[-1][2:-1])):
            examples[v].append(i)
    notes = {}
    for n,line in enumerate(src['ajLzRLze'],1):
        if re.match(r'^[0-9A-F]{4}\s',line):
            number, duration, *desc = line.split(maxsplit=2)
            code = int(number,16)
            require(code not in notes and frames(code)==int(duration), f'unit line {n}')
            notes[code] = (n, desc[0] if desc else '')
    require(set(notes)==set(range(3,0x43c,3)), 'sound table gap')
    inventory = [(f'{v:04X}',frames(v),mapped.get(v,'unknown'),units[v],codes[v],
                  n, int(bool(note)), ' '.join(map(str,examples[v][:4]))) for v,(n,note) in notes.items()]
    table(out/'units.csv','hex frames project_phone game_uses capture_uses source_line has_note example_ids',inventory)
    table(out/'units-annotated.csv','hex frames project_phone game_uses capture_uses source_line has_note example_ids source_observation all_ids',
          ((*row,note,' '.join(map(str,examples[v]))) for row,(v,(_,note)) in zip(inventory,notes.items())))
    table(out/'unit-contexts.csv','unit previous next occurrences game_ids',
          contexts(rows))
    stats.update(game_codes=len(units),occurrences=sum(units.values()),mapped=len(mapped),
                 missing_notes=sum(not note for _,note in notes.values()),
                 unsupported_game=[f'{v:04X}' for v in sorted(units.keys()-mapped.keys())],
                 unsupported_capture=[f'{v:04X}' for v in sorted(codes.keys()-mapped.keys())])
    stats['US'].update(distinct=len(set(us)),shared=len(set(us)&{x[-1] for x in rows}),
                       supported_entries=sum(all(v in mapped for v in rec[2:-1]) for rec in us))
    table(out/'sets.csv','set slots prompts min_frames max_frames total_frames',
          ((sid,len(ids),len({prompt(rows[i][0]) for i in ids}),min(counts),max(counts),sum(counts))
           for sid,ids in enumerate(lists) for counts in [[rows[i][-1][0] for i in ids]]))
    (out/'summary.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    return stats


def contexts(rows):
    evidence = defaultdict(list)
    for i, (_,_,_,_,record) in enumerate(rows):
        chain = ['START', *hx(record[2:-1]).split(), 'END']
        for a,b,c in zip(chain, chain[1:], chain[2:]):
            evidence[b,a,c].append(i)
    for key, ids in sorted(evidence.items()):
        yield (*key,len(ids),' '.join(map(str,ids)))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom',type=Path,required=True)
    ap.add_argument('--catalog',type=Path)
    ap.add_argument('--sources',type=Path,default=ARCHIVE)
    ap.add_argument('--out',type=Path,default=CACHE/'derived')
    print(json.dumps(build(ap.parse_args()),indent=2))
