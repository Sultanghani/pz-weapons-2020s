# Engineering notes

Problems hit while building this, and what fixed them.

- **Attachment point vs. mesh offset.** A `foregrip` attachment point is not the grip's final position: the grip mesh
  has its own offset inside its model. The mesh's Y range (about 0.10 to 0.23) had to be added to the attachment point.
  Placing the point at the handguard centre pushed the grip past the handguard's end. Fix: attachment point =
  desired centre minus the mesh's own centre (about 0.107 for the D14.5 handguard).
- **Mount lists get overwritten.** `DoParam("MountOn = ...")` replaces the list instead of appending, so a new variant
  needs the *complete* list of every compatible weapon. That is why the mount lists are generated from the pack's data.
  Two patches that each patched the same part silently clobbered each other; merging them into one generated list fixed it.
- **Minus sign in item names.** Scopes such as `1-4x` and `1-6x` were not carried over to the 11.5" variant because of a
  name-handling bug involving the minus sign; the merged mount-list generator fixed it.
- **Model overrides by same path don't work.** Re-using the original mesh's path did not replace it, so the model is
  assigned from Lua (`DoParam("WeaponSprite = ...")` at boot and `setWeaponSprite` on equip).
- **Script parser pitfall.** A comma inside a `DisplayName` breaks the item script parser and crashes on load.
- **Build 42 format changes.** The earlier work on updating older mods for B42.22 (`Type` to `ItemType`, tag and body
  location namespaces) is not included in this repo because it modifies another author's files.
