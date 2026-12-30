"""Install the F7000MV3 RAM-only profile into the pinned ZWRT source tree."""

import shutil
import sys
from pathlib import Path


def replace_once(path: Path, before: str, after: str) -> None:
    contents = path.read_text()
    if contents.count(before) != 1:
        raise SystemExit(f"Unexpected upstream board setup: {path}")
    path.write_text(contents.replace(before, after))


source = Path(sys.argv[1])
profile = Path(__file__).resolve().parent
target = source / "target/linux/zte"

shutil.copyfile(
    profile / "zx279133-zte-f7000mv3.dts",
    target / "files/arch/arm64/boot/dts/zte/zx279133-zte-f7000mv3.dts",
)
shutil.copyfile(
    profile / "zte_f7000mv3.mk",
    target / "image/boards/community/zte_f7000mv3.mk",
)
shutil.copyfile(profile / "feeds.conf", source / "feeds.conf")
shutil.copyfile(profile / "ram-only.defconfig", source / ".config")

# Use the existing strict-read-only HYF2GQ4UTACAE probe on this board too.
spinand = target / "patches-7.3/191-mtd-g100p-hyf2gq4utacae-readonly.patch"
replace_once(spinand, "@@ -1446,6 +1467,28 @@", "@@ -1446,6 +1467,29 @@")
replace_once(
    spinand,
    '+\t     of_machine_is_compatible("zte,g100s-17n3"))) {',
    '+\t     of_machine_is_compatible("zte,g100s-17n3") ||\n'
    '+\t     of_machine_is_compatible("zte,f7000mv3"))) {',
)

network = target / "zx279133/base-files/etc/board.d/02_network"
replace_once(
    network,
    '\tif dt_node_enabled "$NPPT_DT"; then\n',
    '\tif [ "$(board_name)" != "zte,f7000mv3" ] && dt_node_enabled "$NPPT_DT"; then\n',
)
replace_once(
    network,
    "\nboard_config_flush\n",
    '\nif [ "$(board_name)" = "zte,f7000mv3" ]; then\n'
    "\tjson_select network\n"
    "\tjson_select lan\n"
    '\tjson_add_string ipaddr "192.168.31.1"\n'
    '\tjson_add_string netmask "255.255.255.0"\n'
    "\tjson_select ..\n"
    "\tjson_select ..\n"
    "fi\n\nboard_config_flush\n",
)
