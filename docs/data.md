# Input data

## SEG-Y lines (required in `segy` mode)

* 2D post-stack lines, one line per file (or several lines in one file, separated by the header byte given in `SPLIT_BYTE`).
* Depth domain. The sample interval in the binary header is read as meters (`DEPTH_UNIT_FACTOR = 0.3048` for feet).
* The CDP number is read from byte `CDP_BYTE` (default 21). The trace spacing is the median distance between successive CDP_X/CDP_Y coordinates (bytes 181/185 with the scalar of byte 71). If the coordinates are missing, set `DX_M`.
* The finite differences assume regular trace spacing; resample irregular lines first.

The Simian lines (Inline 3342, Xline 2767 and an arbitrary Traverse; 25.00 to 25.36 m trace spacing, 5 m depth sampling) belong to EGPC and are not distributed. Access requests can be directed to the authors, subject to EGPC's permission.

## Optional CSV files (templates in `examples/`)

| File | Columns | Use |
|---|---|---|
| `HORIZON_FILE` | `line, cdp, depth_m` | Window of ±`HALF_WINDOW_M` around a horizon instead of a fixed depth interval |
| `MARGINS_FILE` | `line, cdp` | Interpreted channel margins, for margin scores |
| `WELLS_FILE` | `name, x, y, kb_m` | Well positions in the coordinate system of the SEG-Y headers |
| `WELL_INTERVALS_FILE` | `well, name, kind, top_m, base_m` | Log intervals (`kind`: `sand`, `gas`, `net_res`, `net_pay`) in the seismic depth datum |

Line names in these files must match the SEG-Y file names (without extension). Column names are not case sensitive, and comma, semicolon or tab separators are accepted.
