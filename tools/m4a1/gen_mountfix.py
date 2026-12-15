"""Generate BritaM4A1_URGI_MountFix.lua: every part that mounts on Base.M4A1 also mounts on Base.M4A1_115."""
import re, sys
src = sys.argv[1]; out = sys.argv[2]
t = open(src, encoding='latin1').read()
parts = []
for m in re.finditer(r'(?m)^\s*item\s+(\w+)\b', t):
    name = m.group(1)
    nxt = re.search(r'(?m)^\s*item\s+\w+\b', t[m.end():])
    blk = t[m.end(): m.end() + (nxt.start() if nxt else len(t))]
    mm = re.search(r'MountOn\s*=\s*(.*?)(?=\n\s*[A-Za-z_]+\s*=|\n\s*\}|\Z)', blk, re.S)
    if not mm: continue
    val = re.sub(r'\s+', '', mm.group(1)).rstrip(',;')
    toks = [x for x in val.split(';') if x]
    if any(x in ('M4A1', 'Base.M4A1') for x in toks):
        if 'Base.M4A1_115' not in toks and 'M4A1_115' not in toks: toks.append('Base.M4A1_115')
        parts.append((name, ';'.join(toks)))
lines = ['-- Patch lokal (digenerate): semua part yang bisa dipasang ke M4A1 juga bisa ke M4A1_115 (URG-I 11.5).',
         '-- DoParam diberi daftar mount LENGKAP + M4A1_115, jadi benar baik DoParam menimpa maupun menambah.',
         'local PARTS = {']
for n, v in parts: lines.append('    ["Base.%s"] = "%s",' % (n, v))
lines += ['}', '',
'local function fixMounts()',
'    local ok, gagal, hilang = 0, 0, 0',
'    for id, mounts in pairs(PARTS) do',
'        local s = ScriptManager.instance:getItem(id)',
'        if s then',
'            local r = pcall(function() s:DoParam("MountOn = " .. mounts) end)',
'            if r then ok = ok + 1 else gagal = gagal + 1 end',
'        else hilang = hilang + 1 end',
'    end',
'    print("[BritaM4A1_URGI] MountFix: ok=" .. ok .. ", gagal=" .. gagal .. ", item tidak ketemu=" .. hilang)',
'end', '',
'Events.OnGameBoot.Add(fixMounts)', '']
open(out, 'w', newline='\n').write('\n'.join(lines))
print(len(parts), 'parts')
