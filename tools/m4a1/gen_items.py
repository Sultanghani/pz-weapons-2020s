import re, sys
S = sys.argv[1]   # path to Brita's FIREARMS_WEAPONPACK/M4_PATTERN.txt (not included in this repo)
L = open(S, encoding='latin1').read().split('\n')
i0 = next(i for i, l in enumerate(L) if re.match(r'^\s*item\s+M4A1\s*\{', l))
i1 = next(i for i in range(i0 + 1, len(L)) if re.match(r'^\}', L[i]))
blk = L[i0:i1 + 1]
out = []
for l in blk:
    if re.match(r'^\s*(Melee|HEMode|INCMode)\s*=', l): continue
    out.append(l)
t = '\n'.join(out)
t = re.sub(r'item\s+M4A1\s*\{', 'item M4A1_115\t{', t, 1)
t = re.sub(r'DisplayName\s*=\s*Colt M4A1 Carbine\s*,', 'DisplayName = Colt M4A1 URG-I 11.5 M-LOK,', t)
t = re.sub(r'WeaponSprite\s*=\s*M4A1\s*,', 'WeaponSprite = M4A1_URGI_S,', t)
def setv(k, v):
    global t
    n = len(re.findall(r'(?m)^\s*%s\s*=' % k, t)); assert n == 1, (k, n)
    t = re.sub(r'(?m)^(\s*%s\s*=\s*)[^,\n]*' % k, lambda m: m.group(1) + v, t)
# stat 11.5": lebih ringan, lebih pendek jangkauan, lebih berisik
setv('MaxRange', '30'); setv('MaxDamage', '1.45'); setv('HitChance', '49'); setv('Weight', '2.8'); setv('SoundRadius', '165')
R = ['\tModelWeaponPart = M4_Laser_Red_R_ON\t\tLaser_Red_ON\t\tside_r  side_r\t,',
     '\tModelWeaponPart = M4_Laser_Green_R_ON\tLaser_Green_ON\t\tside_r  side_r\t,',
     '\tModelWeaponPart = M4_Laser_Red_R\t\tLaser_Red\t\t\tside_r  side_r\t,',
     '\tModelWeaponPart = M4_Laser_Green_R\t\tLaser_Green\t\t\tside_r  side_r\t,',
     '\tModelWeaponPart = Laser_Red_R_ON\t\tLaser_Red_ON\t\tside_r  side_r\t,',
     '\tModelWeaponPart = Laser_Green_R_ON\t\tLaser_Green_ON\t\tside_r  side_r\t,',
     '\tModelWeaponPart = Laser_Red_R\t\t\tLaser_Red\t\t\tside_r  side_r\t,',
     '\tModelWeaponPart = Laser_Green_R\t\t\tLaser_Green\t\t\tside_r  side_r\t,']
t = t.replace('\tMuzzleFlashModelKey', '\n'.join(R) + '\n\tMuzzleFlashModelKey', 1)
head = '''/*
  Varian 11.5" (URG-I M-LOK). Salinan item Brita Base.M4A1 (M4_PATTERN.txt) dengan ID, nama, model, stat baru
  dan laser kanan (side_r). Field transform Melee/HEMode/INCMode dibuang (tidak dipakai Lua port Brita).
  Stat vs M4A1 Brita: MaxRange 35->30, MaxDamage 1.6->1.45, HitChance 50->49, Weight 3.0->2.8, SoundRadius 150->165.
*/
module Base
{
'''
open('BritaM4A1_URGI_115_Item.txt', 'w', newline='\n').write(head + t + '\n}\n')
# partial override Base.M4A1 (14.5): hanya tambah entri laser kanan
ov = '''/*
  Override parsial Base.M4A1 (varian 14.5" URG-I M-LOK): hanya menambah entri laser kanan (side_r).
  Override di PZ digabung (merge), jadi entri Brita yang lama tetap ada. Stat/nama/model diatur dari Lua.
*/
module Base
{
\titem M4A1\t{
\t\tItemType = base:weapon,
''' + '\n'.join(R) + '''
\t}
}
'''
open('BritaM4A1_URGI_Item.txt', 'w', newline='\n').write(ov)
print(len(t.split('\n')))
