# Motion & Timing Report

- Card entrances: `ease_out_back(s=1.1)` over `0.30-0.35s`, `100-110px` vertical travel + `0.94 -> 1.00` scale.
- Stamp slam: `ease_out_cubic` from `2.1x -> 1.0x` over `0.16s`, paired with sub-bass thud + transient click.
- Kinetic word reveals: staggered linearly across `88%` of each speech segment; each word fades `0 -> 255` and rises `16px -> 0` over `0.16s`.
- Character pose switches: `ease_out_back(s=1.4)` `26px` pop-up over `0.24s` + continuous `sin(t * 2.8) * 3.5px` idle bob.
