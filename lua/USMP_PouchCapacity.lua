-- Patch lokal: kapasitas Military Chest Pouches Large (US Military Pack) 6 -> 12.
-- 1) DoParam saat boot: berlaku untuk item BARU (script).
-- 2) Fixer saat game start / tiap menit / ganti pakaian: item LAMA di save menyimpan kapasitas sendiri,
--    jadi kapasitas instance-nya di-set ulang. Log ke console: "[USMP_PouchCapacity] ...".
local CAPACITY = 12
local IDS = {
    "Base.USMP_BagFront_ChestPouches_Large_UCP",
    "Base.USMP_BagFront_ChestPouches_Large_OCP",
}
local SET = {}
for _, id in ipairs(IDS) do SET[id] = true end

local function patchScripts()
    local n = 0
    for _, id in ipairs(IDS) do
        local s = ScriptManager.instance:getItem(id)
        if s then s:DoParam("Capacity = " .. CAPACITY); n = n + 1 end
    end
    print("[USMP_PouchCapacity] Capacity -> " .. CAPACITY .. " untuk " .. n .. " item")
end

local function fixItem(item)
    if not (item and instanceof(item, "InventoryContainer")) then return 0 end
    if not SET[item:getFullType()] then return 0 end
    local c = item:getInventory()
    if not c then return 0 end
    local cur = c:getCapacity()
    if cur ~= CAPACITY then
        c:setCapacity(CAPACITY)
        print("[USMP_PouchCapacity] fix " .. item:getFullType() .. " " .. tostring(cur) .. " -> " .. CAPACITY)
        return 1
    end
    return 0
end

local function scan(container, depth)
    if not container or depth > 4 then return 0 end
    local n = 0
    local items = container:getItems()
    for i = 0, items:size() - 1 do
        local it = items:get(i)
        n = n + fixItem(it)
        if instanceof(it, "InventoryContainer") then n = n + scan(it:getInventory(), depth + 1) end
    end
    return n
end

local function fixPlayer(player)
    if not player then return end
    local ok, err = pcall(function() scan(player:getInventory(), 0) end)
    if not ok then print("[USMP_PouchCapacity] scan error: " .. tostring(err)) end
end

local function onGameStart()
    for i = 0, getNumActivePlayers() - 1 do
        local p = getSpecificPlayer(i)
        if p then
            fixPlayer(p)
            print("[USMP_PouchCapacity] scan awal selesai (player " .. i .. ")")
        end
    end
end

local function everyMinute()
    for i = 0, getNumActivePlayers() - 1 do fixPlayer(getSpecificPlayer(i)) end
end

Events.OnGameBoot.Add(patchScripts)
Events.OnGameStart.Add(onGameStart)
Events.OnClothingUpdated.Add(fixPlayer)
Events.EveryOneMinute.Add(everyMinute)
