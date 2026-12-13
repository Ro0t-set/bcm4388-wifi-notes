# BCM4388 Wi-Fi field notes

[Italiano](README.it.md) · [Full article in English](https://tommasopatriti.me/research/bcm4388/en/) · [Articolo in italiano](https://tommasopatriti.me/research/bcm4388/it/)

**Can I get raw I/Q from a MacBook Air M4 with stock software?** I found evidence of a per-packet control, and no verified way to collect raw samples or CSI. This repository lets you check the static observations on your own copies and see where the inference stops.

This started while I was messing around with **Astra 6.3 Alto**. I set the question and the constraint of leaving the driver and firmware alone. The AI did much of the work, including running Ghidra, writing the scripts, comparing builds, searching for prior work and drafting the articles. The name above is my label for the session. Treat the results as reproducible research notes. Independent checks are welcome.

## Pick the shortest route

| If you have | Run from this directory | What you get |
|---|---|---|
| Python 3.9+ on any OS | `python3 mask.py` and `python3 -m unittest -v` | A four-index model and five synthetic tests |
| A macOS firmware collection | `python3 inventory.py` and `python3 inventory.py --configs` | Hashes, literal counts, microcode tags, deduplicated configuration counts |
| One reference TRX | `python3 check.py /path/to/your.trx` | A build-specific check of the selection sequence and related calls |
| Ghidra and the matching guam file | [Coverage check](METHODS.md#ghidra) | Which of four destinations have bytes in the import |
| macOS with Swift | `swiftc Radio.swift -o /tmp/bcm4388-radio && /tmp/bcm4388-radio 3` | Three public CoreWLAN readings, one second apart |

Python uses only the standard library. The Python and Ghidra checks work offline. The Swift example reads the current interface without scanning or printing network identifiers. A missing interface or unknown width is inconclusive.

## Reference observations

The study machine reported Mac16,12, macOS 27.2.1 (26B131), BCM4388 C2, firmware 23.10.1042.0.41.51.242, FWID `01-ba1b359c`. This is a snapshot from 13 December 2026. A different machine can ship the same files while loading a different one.

- [Seven reference images](data/images.csv) across B0, C0 and C2. Every image has one matching bit selection sequence. On B0 and C0 the same index function also feeds arithmetic yielding 20, 40, 80 and 160 for indices 0 through 3.
- [255 resolved configuration paths](data/configs.csv) contain 64 distinct byte sequences. Every path has both `enable_ppkt_rxiq=1` and `ppkt_rxiq_bw=12`.
- **Hypothesis** — 12 selects the 80 and 160 MHz classes under that indexing. The C2 index routine is outside the import. The stock channel width reading cannot confirm it.
- `sample_collect_buf_sz` appears in the five earlier images. `phy_rxiqest_sweep` appears in C0 and C2. A string alone cannot tell you what the hardware exports.

[Methods, checks and failure modes](METHODS.md) · [Discussion and corrections](https://github.com/Ro0t-set/bcm4388-wifi-notes/issues)

Please share model, OS build, firmware hash, expected and actual output, and a short explanation of what would falsify the interpretation. Leave out binaries, disassembly dumps, system logs, SSIDs, addresses and serial numbers. This repository contains original analysis code and derived measurements. Obtain any input images separately from your own system.
