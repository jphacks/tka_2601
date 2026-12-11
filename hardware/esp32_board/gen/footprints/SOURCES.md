# Footprint sources

- `ESP32-S3-MINI-1.kicad_mod`: Espressif KiCad library, https://github.com/espressif/kicad-libraries (footprints/Espressif.pretty), CC-BY-SA 4.0 with the same design exception as the KiCad libraries.
- All other files: KiCad official footprint library, https://gitlab.com/kicad/libraries/kicad-footprints (master, fetched 2026-10-24), CC-BY-SA 4.0 with the KiCad library exception (designs that use the footprints are not affected).
- The MSM261DCB002 microphone land pattern is drawn in `parts.py` from the MEMSensing datasheet V1.1, page 10.
- `D_SOD-123.kicad_mod`, `CP_EIA-7343-20_Kemet-V.kicad_mod`: KiCad official footprint library (fetched 2026-10-27), same licence, for the XIAO add-on board.
- The LMD3526T261-OAC03 microphone land pattern is drawn in `parts.py` from the LinkMems datasheet (C7587899, section 8.1).
- `C_1206_3216Metric.kicad_mod` (2026-12-06): written here from the 0805 file with the KiCad library's 1206 values (pads 1.05 x 1.75 at +-1.475, courtyard 4.56 x 2.24), not downloaded. Check against the KiCad library before ordering.
