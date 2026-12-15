-- Patch lokal M4A1 Brita - handguard URG-I M-LOK:
--   Base.M4A1 (+_HE/_INC/_Melee) -> model "M4A1_URGI_L" (laras 14.5", handguard panjang)
--   Base.M4A1_115 (item baru)    -> model "M4A1_URGI_S" (laras 11.5", handguard pendek)
-- Matikan patch "Brita M4A1 Block II Handguard" kalau mod ini aktif (sama-sama mengubah model M4A1).
require "BritaB42_MagazineCompatibilityData"
require "BritaB42_AutomaticCadenceData"
require "BritaB42_MaintenanceData"

local LONG  = "M4A1_URGI_L"
local SHORT = "M4A1_URGI_S"
local SPRITE = {
    ["Base.M4A1"] = LONG, ["Base.M4A1_HE"] = LONG, ["Base.M4A1_INC"] = LONG, ["Base.M4A1_Melee"] = LONG,
    ["Base.M4A1_115"] = SHORT,
}

-- daftarkan varian 11.5 ke data Brita (magazine, cadence, maintenance) sama seperti M4A1
local function copyEntry(tbl, from, to)
    if tbl and tbl[from] ~= nil and tbl[to] == nil then tbl[to] = tbl[from] end
end
copyEntry(BritaB42MagazineCompatibility, "Base.M4A1", "Base.M4A1_115")
copyEntry(BritaB42AutomaticCadenceData, "Base.M4A1", "Base.M4A1_115")
copyEntry(BritaB42MaintenanceData, "Base.M4A1", "Base.M4A1_115")

local function patchScripts()
    for id, model in pairs(SPRITE) do
        local s = ScriptManager.instance:getItem(id)
        if s then s:DoParam("WeaponSprite = " .. model) end
    end
    local s = ScriptManager.instance:getItem("Base.M4A1")
    if s then
        s:DoParam("DisplayName = Colt M4A1 URG-I 14.5 M-LOK")
        -- 14.5" + handguard free-float panjang: sedikit lebih jauh/akurat, sedikit lebih berat
        for _, kv in ipairs({ "MaxRange = 36", "MaxDamage = 1.65", "HitChance = 52", "Weight = 3.3", "SoundRadius = 148" }) do
            s:DoParam(kv)
        end
    end
    print("[BritaM4A1_URGI] M4A1 -> " .. LONG .. ", M4A1_115 -> " .. SHORT)
end

-- diagnosa (cek console.txt, cari "URGI diag"): apakah part bisa dipasang ke senjata
local function diag()
    local weapons = { "Base.M4A1", "Base.M4A1_115", "Base.H416", "Base.H416_145" }
    local parts = { "Base.Laser_Red_R", "Base.Laser_Red_T", "Base.Light_Small_Socom_T", "Base.ForeGrip" }
    for _, pid in ipairs(parts) do
        local ok, err = pcall(function()
            local p = instanceItem(pid)
            if not p then print("[BritaM4A1_URGI] URGI diag: " .. pid .. " TIDAK ADA"); return end
            local mo = p:getMountOn()
            for _, wid in ipairs(weapons) do
                print("[BritaM4A1_URGI] URGI diag: " .. pid .. " type=" .. tostring(p:getPartType()) .. " -> " .. wid .. " bisa=" .. tostring(mo and mo:contains(wid)))
            end
        end)
        if not ok then print("[BritaM4A1_URGI] URGI diag error " .. pid .. ": " .. tostring(err)) end
    end
end

local function fixWeapon(weapon)
    if not (weapon and instanceof(weapon, "HandWeapon")) then return false end
    local model = SPRITE[weapon:getFullType()]
    if model and weapon:getWeaponSprite() ~= model then
        weapon:setWeaponSprite(model)
        return true
    end
    return false
end

local function onEquip(player, item)
    if fixWeapon(item) and player and player.resetEquippedHandsModels then
        player:resetEquippedHandsModels()
    end
end

Events.OnGameBoot.Add(patchScripts)
Events.OnGameStart.Add(diag)
Events.OnEquipPrimary.Add(onEquip)
Events.OnEquipSecondary.Add(onEquip)
