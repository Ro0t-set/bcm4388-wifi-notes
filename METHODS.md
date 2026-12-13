# Evidence guide

## Reproduce the inventory

Use a fresh output directory to avoid confusing your data with the published reference.

```sh
mkdir -p local
python3 inventory.py > local/images.csv
python3 inventory.py --configs > local/configs.csv
diff -u data/images.csv local/images.csv
diff -u data/configs.csv local/configs.csv
```

A difference is useful. Compare the SHA-256 column first. The default root is the Firmware folder in com.apple.DriverKit-AppleBCMWLAN.dext. For a different collection use `python3 inventory.py --root /path/to/Firmware`. Keep revision directories and aliases intact. Alias resolution is confined to each revision. macOS also has /usr/share/firmware/wifi on the study machine. The second collection had six of these TRX files, all referring to the same underlying files as their DriverKit counterparts. Expect different counts if you use it.

Paths are deduplicated after resolving symlinks. Two separate paths can have the same content. Configuration matches count paths with both exact lines, including potential duplicate files. A pair of lines on disk does not show which values were applied. A UCODE tag is metadata. Two images with the same tag can differ in other parts.

## What check.py actually verifies

Only a whole-file digest in data/images.csv enables byte-level comparisons. The offsets are derived from specific builds. A fingerprint over 16 bytes checks the local selection sequence. On the five earlier images another fingerprint covers eight bytes of arithmetic. The script compares the two preceding Thumb branch targets within each image. The SITES dictionary uses file offsets, not runtime addresses. The control checks the bytes we saw. Its meaning still comes from interpreting the instructions.

On guam the table reader calls the same index function as the bit test. Five literal pointers are eight bytes apart. Read four little-endian unsigned 16-bit integers per pointer in instruction order. Expected output follows.

```text
895 895 832 832
864 864 646 646
150 150 189 189
947 947 647 647
232 232 240 240
```

Grouping the columns by equality gives two pairs. Even a perfect match cannot establish units. On C0 the other arithmetic consumer compares the result with 160. Public [Broadcom channel definitions](https://github.com/torvalds/linux/blob/master/drivers/net/wireless/broadcom/brcm80211/include/brcmu_d11.h#L68-L76) provide context. The public field codes and the inferred zero-based indices have different origins.

## Ghidra

Tested with Ghidra 12.2 on an existing local project. Import your matching C2 guam.trx as raw binary with language `ARM:LE:32:v8T`, little endian, image base `0x200000` and a single initialized block. The language is a working decoding choice. Verify the SHA-256 before interpreting addresses. The [Linux BCM4388 patch](https://lists.openwall.net/linux-kernel/2026/09/25/1163) independently supports this choice of RAM base.

In a local copy, disassemble in Thumb mode starting at 0x25a15a and 0x312cc4. The four call or tail-branch sites are listed in [CheckCoverage.java](ghidra/CheckCoverage.java). Add this repository’s ghidra folder to Script Manager and run CheckCoverage. It reads the imported image only. A missing instruction is an unresolved check. Confirm Thumb mode and function boundaries before drawing conclusions. With the reference file all four results were false. Extra memory blocks are intentionally rejected because they change the question.

The script checks mapped bytes. It neither models physical memory nor identifies the missing routines as ROM. The separate [Linux discussion of ROM banks](https://lists.openwall.net/linux-kernel/2026/09/25/1151) is useful context. The study also inspected an early boot branch, with a different origin for the initial vector only, following the [Linux PCIe driver](https://github.com/torvalds/linux/blob/master/drivers/net/wireless/broadcom/brcm80211/brcmfmac/pcie.c).

## Findings that still require interpretation

The articles describe a separate manual study of the Apple host driver and a candidate descriptor handler. These are not reproduced by check.py. The types were inferred by comparison with [public Broadcom headers](https://android.googlesource.com/kernel/amlogic-tv-modules/dhd-driver/%2B/848138121a6d66498c71dde25d5c6adb34385126/bcmdhd.1.579.77.41.1.cn/include/bcmutils.h#197). The result for the sweep entry is a static prediction about one handler. No live request was made. A different implementation can exist elsewhere.

Independent evidence that would change the conclusion includes a matching build with an identified index routine, a counterexample to the four-width mapping, or documented receive data with a known format and clock. A channel width, RSSI, a packet trace or a capability name does not establish access to a time series.
