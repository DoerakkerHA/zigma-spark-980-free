# AFW format and Linux update encryption

Research date: 2026-11-30. These findings are inferred from static analysis of
vendor `upgrade380` executables, **not from an AFW sample**. No real AFW has been
decoded or used to validate this layout. No updater was executed and no MCU was
read or flashed during this analysis. Compatibility with Xiaomi MJSTG1 images
has not been established.

## Executable and functions

`upgrade380` is an ARM Linux executable. `afw_upgrade` is a function inside it,
not a script or a separate executable. Despite the executable's name, the
analysed build also handles Linux application updates.

The detailed addresses below refer only to this build:

- Size: 36,352 bytes.
- SHA-256: `6e2b7fe3e3c9ef1d2f69a31c77b433f164ca2ad25e2e27a68d4ef719d82b7964`.
- MCU path: `afw_upgrade` → `ParseAFWFile` → `DecryAFW` → `decrypt_data`.
- Linux application path: `app_upgrade` → `xxtea_decrypt_main`.

## Outer AFW file

`ParseAFWFile` (`0x13160`) reads 0x50 bytes followed by 0x1B0 bytes: a total
512-byte header. It then reads the encrypted payload using the length stored
at header offset 0x48. `DecryAFW` (`0x13120`) passes the following fields to
`decrypt_data` (`0x130A0`). Offsets in this table are **file offsets**.

| Offset | Size | Observed use |
| --- | --- | --- |
| `0x20` | 16 bytes | AES-CBC initialization vector |
| `0x30` | 16 bytes | AES key |
| `0x44` | 4 bytes, little-endian | Meaningful decrypted-content length returned to the caller |
| `0x48` | 4 bytes, little-endian | Encrypted-payload length used for allocation, reading and decryption |
| `0x200` | Length from `0x48` | Encrypted payload |

The key and IV are read directly from the header. Other fields have not been
assigned meanings. No outer magic value or padding convention is claimed here.
The embedded AES code expands a 16-byte key into 44 words, uses the AES S-box
and ten rounds, and XORs decrypted 16-byte blocks with the IV or preceding
ciphertext block: **AES-128-CBC**, not XXTEA. This identification comes from code
inspection; it has not been tested with a real AFW or an independent decoder.

## Decrypted main image

The parser at `0x1453C`, called by `afw_upgrade`, interprets the decrypted buffer.
These offsets are relative to the **decrypted payload**, not the outer file or
the updater's internal `firmware_data_t` structure.

| Offset | Size | Observed use |
| --- | --- | --- |
| `0x00` | 4 bytes, little-endian | Main-image length including its 24-byte prefix |
| `0x04` | 4 bytes | Additional metadata; complete meaning unconfirmed |
| `0x08` | 8 bytes | Metadata transferred as block kind 0 |
| `0x10` | 8 bytes | Metadata transferred as block kind 1 and used for the erase request |
| `0x18` | Main-image length minus 24 | Firmware-transfer data |

The sender does not establish the MCU-side meaning of every metadata field.
After the main image, the parser can process a 92-byte descriptor checked
against `0x5AA5`, followed by additional records with CRC checks. This is not
the outer AFW magic. The complete extension format remains unverified.

The downloader uses `/dev/ttyS0` at 115200 baud. Its phases are F1/F2 handshake,
F3/F4 erase, F5/F6 erase-status polling, F7/F8/F9 data and acknowledgements,
and FA/FB completion. F7 packets carry a sequence byte, a kind byte and metadata
or 16-byte firmware data blocks. The utility stops navigation and manipulates
MCU reset signals; a successful handshake can lead automatically to erase.
It is not a firmware-readback tool or a passive image-inspection command.

## XXTEA is the Linux application path

In the reference build, `upgrade_process` sends update type 1 to `afw_upgrade`.
Types 2–5 go to `app_upgrade`; its branches for types 2–4 call
`xxtea_decrypt_main` (`0x160F8`), while type 5 follows a separate move path.
The function name is `xxtea_decrypt_main`, not `xxtea_crypt_main`.

The wrapper handles an individual file:

1. Read and compare the first six bytes with ASCII `amicro`.
2. If the prefix is absent, close the file, leave its bytes unchanged and return 1.
3. If present, pass the bytes after the prefix to `sys_xxtea_decrypt`.
4. On success, write the decrypted bytes back to the same file and return 0;
   errors return -1.

`app_upgrade` accepts both the encrypted and the unwrapped-file paths. Its
return-1 path also performs an MD5 check on the copied file. Thus the existence
of XXTEA support does **not** imply that every distributed executable is encrypted.
The wrapper is not itself a ZIP or tar.gz unpacker.

An OTA archive is a container; an individual member may independently be plain
or encrypted. OTA means delivery over the network, not a particular encryption
scheme. Compression alone is not encryption.

### Observed unencrypted vendor OTA

An actual Redmond OTA captured on 2026-10-02 was rechecked offline:

- Download: ordinary gzip-compressed tar, 532,031 bytes.
- Archive SHA-256: `db5420115d013863e38589be0738d53b3658a28d432fc000d41b8fcaecd6d7bc`.
- Only member: `./ygclient`, 1,038,140 bytes.
- Member SHA-256: `ce73b4c04b012c7ea57d0e46b8bacd20ab4110596093205fa62cce86b5c77d39`.
- Decompressing the archive directly yields an ARM ELF beginning `7F 45 4C 46`,
  not an `amicro` wrapper. No decryption was needed.

This confirms an unencrypted executable in that captured OTA. It does not
establish that every OTA was unencrypted, that every archive format was used,
or that this particular OTA passed through `app_upgrade`. No cloud requests
were made for this recheck. Private offer URLs and device data are omitted.

## Received updater variants

The inventory was checked against 12 received NOR images and the ABIR X8
received filesystem tar. NOR acquisition hashes were verified; executables were
read from SquashFS or reconstructed from CRC-checked active JFFS2 nodes.

| Build | Bytes | Sources |
| --- | --- | --- |
| A | 36,352 | Zigma Ciccio, Ciccia, Caccamora, issue 04; Puron issues 01a and 03; OKAMI issue 09; RoboJet X-Style issue 16; ABIR X8 issue 12 |
| B | 29,172 | Zigma issues 01b and 10; RoboJet X-One issue 08 |
| C | 23,100 | OKAMI issue 15 |

```text
A  6e2b7fe3e3c9ef1d2f69a31c77b433f164ca2ad25e2e27a68d4ef719d82b7964
B  4c1fcc86e9f870afdd643d4854d43f1a5bfcd3182632e1150cb0ecd9397f540e
C  a66fea90f6f5aafc7c5fb7fff6d0b5bf0eeec840f35f7aaa148a9ba3abce618b
```

Equal hashes establish identical updater bytes, not interchangeable MCU firmware
or hardware compatibility. Function addresses and detailed control-flow claims
above are specific to build A.

## Missing evidence

A real AFW sample is needed to validate the inferred format. For contributed
images, please specify whether they came from an OTA package or a direct MCU
readout. If read from the MCU, please document the tools, connections and
readback procedure. A working readback method has not been established by this
project. See [AM380 documentation](README.md) for the available patent and the
limits of the datasheet/SDK search.
