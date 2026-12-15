-- Patch lokal H416 Brita:
--   Base.H416 (+_HE/_INC/_Melee) -> model "H416_Short" (D10RS, laras 10.4")
--   Base.H416_145 (item baru)    -> model "H416_Long"  (D14.5RS, handguard panjang)
require "BritaB42_MagazineCompatibilityData"
require "BritaB42_AutomaticCadenceData"
require "BritaB42_MaintenanceData"

local SHORT = "H416_Short"
local LONG  = "H416_Long"
local SPRITE = {
    ["Base.H416"] = SHORT, ["Base.H416_HE"] = SHORT, ["Base.H416_INC"] = SHORT, ["Base.H416_Melee"] = SHORT,
    ["Base.H416_145"] = LONG,
}

-- daftarkan varian 14.5 ke data Brita (magazine, cadence, maintenance) sama seperti H416
local function copyEntry(tbl, from, to)
    if tbl and tbl[from] ~= nil and tbl[to] == nil then tbl[to] = tbl[from] end
end
copyEntry(BritaB42MagazineCompatibility, "Base.H416", "Base.H416_145")
copyEntry(BritaB42AutomaticCadenceData, "Base.H416", "Base.H416_145")
copyEntry(BritaB42MaintenanceData, "Base.H416", "Base.H416_145")

local function patchScripts()
    for id, model in pairs(SPRITE) do
        local s = ScriptManager.instance:getItem(id)
        if s then s:DoParam("WeaponSprite = " .. model) end
    end
    local s = ScriptManager.instance:getItem("Base.H416")
    if s then
        s:DoParam("DisplayName = H&K HK416 D10 M-LOK")
        -- D10RS (laras 10.4"): lebih ringan, jangkauan & damage sedikit turun, lebih berisik
        for _, kv in ipairs({ "MaxRange = 31", "MaxDamage = 1.5", "HitChance = 48", "Weight = 3.1", "SoundRadius = 160" }) do
            s:DoParam(kv)
        end
    end
    print("[BritaH416_ShortBarrel] H416 -> " .. SHORT .. ", H416_145 -> " .. LONG)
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
Events.OnEquipPrimary.Add(onEquip)
Events.OnEquipSecondary.Add(onEquip)
