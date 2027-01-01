import json, os, struct, uuid, zlib, zipfile

IRON_ART = [
    ".....AA.........", "...ABCCD........",
    "..ABE..C........", "..DCDE..........",
    ".AC.CFG.........", ".AC..HIGC.......",
    "..DC..HIDC......", "......JKLDJ.....",
    ".......JKLLJ....", ".......MJKLDJ...",
    ".......M.MNLLN..", "........OPQNKKR.",
    ".......HSSSQNNR.", "......HPPSQMMM..",
    "......HQQQM.....", ".......MMM......",
]
IRON_PAL = {
    "A": "c1c1c1", "B": "e0e0e0", "C": "444444", "D": "969696",
    "E": "5d5d5d", "F": "a58648", "G": "513c15", "H": "2e2307",
    "I": "896e35", "J": "2b2b2b", "K": "544f4c", "L": "7e7d79",
    "M": "201209", "N": "2f1f10", "O": "2a1b09", "P": "6e421a",
    "Q": "4e2e10", "R": "282315", "S": "90571f",
}
DIAMOND_ART = [
    ".....AB.........", "...CDEEF........",
    "..CGH..I........", "..JKLE..........",
    ".MH.ENO.........", ".PQ..RSOI.......",
    "..TK..RSUI......", "......VWXFY.....",
    ".......VWXZV....", ".......aVbXUY...",
    ".......acadXZV..", ".......cRefdgXh.",
    ".......Riiifddh.", "......Rjjifaaa..",
    "......Rkkka.....", ".......aaa......",
]
DIAMOND_PAL = {
    "A": "bbebe5", "B": "7ad8ce", "C": "00dccd", "D": "d2fdfc",
    "E": "024748", "F": "b5b4b4", "G": "b4fcfa", "H": "017e7f",
    "I": "444443", "J": "c1fdfc", "K": "025153", "L": "4ef9ed",
    "M": "dffefe", "N": "b38642", "O": "4a3116", "P": "79fbf8",
    "Q": "026c6e", "R": "301f09", "S": "a97e3b", "T": "84fbf4",
    "U": "bab9b9", "V": "2c2c2b", "W": "5a5a5a", "X": "939393",
    "Y": "313130", "Z": "aaa9a9", "a": "261709", "b": "5f5f5e",
    "c": "000000", "d": "372512", "e": "926129", "f": "613f1c",
    "g": "797878", "h": "362b1c", "i": "b27834", "j": "8c5a25",
    "k": "5a3918",
}

def png(art, pal):
    def pixel(c):
        return bytes(4) if c == "." else bytes.fromhex(pal[c]) + b"\xff"
    raw = b"".join(b"\0" + b"".join(pixel(c) for c in row) for row in art)
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 16, 16, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))

items = {"iron": (IRON_ART, IRON_PAL, "Eisen-Greifhaken"),
         "diamond": (DIAMOND_ART, DIAMOND_PAL, "Diamant-Greifhaken")}

os.makedirs("packs", exist_ok=True)
java = zipfile.ZipFile("packs/greifhaken-java.zip", "w")
bedrock = zipfile.ZipFile("packs/greifhaken-bedrock.mcpack", "w")

java.writestr("pack.mcmeta", json.dumps(
    {"pack": {"description": "Greifhaken", "min_format": 84, "max_format": 84}}))

textures, mappings = {}, []
for key, (art, pal, name) in items.items():
    n = key + "_grappling_hook"
    image = png(art, pal)
    java.writestr(f"assets/grapple/items/{n}.json", json.dumps(
        {"model": {"type": "minecraft:model", "model": f"grapple:item/{n}"}}))
    java.writestr(f"assets/grapple/models/item/{n}.json", json.dumps(
        {"parent": "minecraft:item/handheld", "textures": {"layer0": f"grapple:item/{n}"}}))
    java.writestr(f"assets/grapple/textures/item/{n}.png", image)
    bedrock.writestr(f"textures/items/{n}.png", image)
    textures[f"grapple.{key}"] = {"textures": f"textures/items/{n}"}
    mappings.append({"type": "definition", "model": f"grapple:{n}",
                     "bedrock_identifier": f"grapple:{n}", "display_name": name,
                     "bedrock_options": {"icon": f"grapple.{key}", "display_handheld": True}})

bedrock.writestr("textures/item_texture.json", json.dumps(
    {"resource_pack_name": "grapple", "texture_name": "atlas.items", "texture_data": textures}))
bedrock.writestr("manifest.json", json.dumps({
    "format_version": 2,
    "header": {"name": "Greifhaken", "description": "Greifhaken", "uuid": str(uuid.uuid4()),
               "version": [1, 0, 0], "min_engine_version": [1, 21, 0]},
    "modules": [{"type": "resources", "uuid": str(uuid.uuid4()), "version": [1, 0, 0]}]}))

with open("packs/geyser_mappings.json", "w") as f:
    json.dump({"format_version": 2, "items": {"minecraft:fishing_rod": mappings}}, f, indent=2)
java.close()
bedrock.close()
