import json
import struct
import sys
import tarfile
import zlib
from pathlib import Path


def fdt_properties(blob):
    magic, total, cursor, strings = struct.unpack_from('>4I', blob)
    if magic != 0xD00DFEED or total > len(blob):
        raise ValueError('Invalid FIT or device tree')
    path = []
    while cursor < total:
        token, = struct.unpack_from('>I', blob, cursor)
        cursor += 4
        if token == 1:
            end = blob.index(0, cursor)
            path.append(blob[cursor:end].decode())
            cursor = (end + 4) & ~3
        elif token == 2:
            path.pop()
        elif token == 3:
            length, offset = struct.unpack_from('>2I', blob, cursor)
            cursor += 8
            start = strings + offset
            yield '/'.join(path), blob[start:blob.index(0, start)].decode(), blob[cursor:cursor + length]
            cursor = (cursor + length + 3) & ~3
        elif token == 9:
            return
        elif token != 4:
            raise ValueError(f'Unexpected FDT token {token}')


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def verify(path):
    data = path.read_bytes()
    require(len(data) < 120 * 1024 * 1024, 'Image exceeds the BootWeb upload buffer')
    magic, crc, kind, length = struct.unpack('>4I', data[-16:])
    require((magic, kind) == (0x46577830, 0x01000000) and 24 < length < len(data),
            'Missing fwtool metadata')
    require(crc == (zlib.crc32(data[:-16]) ^ 0xFFFFFFFF), 'fwtool image CRC mismatch')
    metadata = json.loads(data[-length + 8:-16])
    require('zte,f7005mv3' in metadata['supported_devices'], 'Wrong sysupgrade compatibility')
    require(metadata.get('compat_version', '1.0') == '1.0', 'Unexpected partition compatibility version')

    with tarfile.open(path) as image:
        target = 'sysupgrade-zte_f7005mv3/'
        require(image.extractfile(target + 'CONTROL').read() == b'BOARD=zte_f7005mv3\n',
                'Wrong OpenWrt board ID')
        kernel = image.extractfile(target + 'kernel').read()
        require(image.extractfile(target + 'root').read(4) == b'hsqs', 'Root filesystem is not SquashFS')
    require(len(kernel) <= 16 * 1024 * 1024, 'Kernel exceeds the 16 MiB partition')

    fit = {(node, prop): value for node, prop, value in fdt_properties(kernel)}
    require(fit['/configurations', 'default'] == b'config-1\0', 'Unexpected FIT configuration')
    tree_name = fit['/configurations/config-1', 'fdt'].rstrip(b'\0').decode()
    tree = {(node, prop): value for node, prop, value in fdt_properties(fit[f'/images/{tree_name}', 'data'])}
    require(tree['', 'compatible'].split(b'\0')[0] == b'zte,f7005mv3', 'Wrong FIT device tree')
    partitions = {value.rstrip(b'\0').decode(): node for (node, prop), value in tree.items()
                  if prop == 'label' and '/flash@0/partitions/' in node}
    for label, offset, size in (('u-boot', 0, 3), ('others', 0x300000, 2),
                                ('parameter tags', 0x500000, 2), ('kernel', 0x700000, 16),
                                ('ubi', 0x1700000, 233)):
        node = partitions[label]
        require(tree[node, 'reg'] == struct.pack('>II', offset, size * 1024 * 1024),
                f'Unexpected position or size for {label}')
        if label in ('u-boot', 'others', 'parameter tags'):
            require((node, 'read-only') in tree, f'Missing read-only device-tree flag for {label}')
    print(f'Validated {path.name}: F7005MV3, 16 MiB kernel slot, 233 MiB UBI, valid metadata')


if __name__ == '__main__':
    verify(Path(sys.argv[1]))
