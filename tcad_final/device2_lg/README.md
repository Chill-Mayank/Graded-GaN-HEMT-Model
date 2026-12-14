# Device 2, gate-length study (L_G = 100 and 200 nm)

Purpose: TCAD reference for Section V of the second conference paper (conf2/). Analysis: conf2/lg_study.py.

Decks: the frozen Device 2 deck (tcad_final/device2/sde_dvs.cmd, md5 2c7b1cbeac46003df1a859685dcaf954) with only the
L_G line changed and a header added, by mk_lg.py on the server (13 Dec 2026). Nothing else was changed.

| L_G | sde_dvs.cmd md5 | mesh vertices | n8 (0.05 V) | n7 (5 V) |
|---|---|---|---|---|
| 50 nm  | 2c7b1cbeac46003df1a859685dcaf954 (frozen) | from the original run (GaN_Dev2) | - | - |
| 100 nm | ba8f8d4c917ee693a011bc7b96e078e8 | 81,927 | 23:17:57 -> 00:21:12 | 00:21:13 -> 03:22:40 |
| 200 nm | 2a8800d4fe1581d40a86ed69e52a2f35 | 92,184 | ends 00:28:06 | ends 03:30:48 |

Runs 13-14 Dec 2026, 8 threads each, T-2022.03-SP2. The .plt files are kept outside the repo (Mac:
~/Studies/Projects/tcad_out_dev1/lg/lgNN/). md5 of the copies used:

    6ec14bda9c7fa066db7a4d0e151f1a42  lg50/IdVg_n8_des.plt
    a92ebbb522b6d5909a780afbcbe28859  lg50/IdVg_n7_des.plt
    5523e033a48e714ebf5f59324fd75a93  lg100/IdVg_n8_des.plt
    63082530ca7408b291445950742f6d0b  lg100/IdVg_n7_des.plt
    af36e68acfd213f73291aa9bcce2f8d1  lg200/IdVg_n8_des.plt
    1a53e77319e08cdb76223b8918f08ead  lg200/IdVg_n7_des.plt

Check: the 50-nm pair reproduces V_th,lin = -0.8422 V and ELR DIBL = -0.3801 V (tcad_final/device2/expected_output.txt).
mk_lg.py (md5 dde27eaaf682784bfeeda2b18df2a153), copied from the server 14 Dec 2026. Usage, in a folder holding a copy
of the frozen deck: `python3 mk_lg.py 100` (overwrites sde_dvs.cmd in place). Checked 14 Dec 2026: run on
tcad_final/device2/sde_dvs.cmd it reproduces both L_G decks byte for byte (ba8f8d4c... and 2a8800d4...).
