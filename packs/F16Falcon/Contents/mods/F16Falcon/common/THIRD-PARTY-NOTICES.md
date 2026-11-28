Source paths mentioned below refer to the separate GitHub Release sources ZIP and the source repository, not to the runtime game package. Licence texts and attribution are included in the game package under common/licenses.

# FlightGear-derived resources

The source-flightgear directory contains selected original files from NikolaiVChr/f16,
revision ef4f192f06243cf4061c2be794511db0576ac2f9:
https://github.com/NikolaiVChr/f16/tree/ef4f192f06243cf4061c2be794511db0576ac2f9

These sources and the adapted VSC_F16Block40 mesh/atlas are licensed under
GPL-2.0-or-later. The original copyright notice, authors list and full license
are in source-flightgear/copyright.txt, authors.txt and LICENSE. Retain them
when redistributing adaptations. This notice does not purport to relicense
Project Zomboid or other third-party resources.

Adaptations made for this project in 2026: static pose selection, omitted modern
and optional parts, GE nozzle placement, AC3D-to-PZ coordinate conversion,
triangulation, normal generation, texture atlas baking, cockpit/seat inclusion
and native PZ text-mesh output. The source-tools converter and configuration,
selected AC3D/XML/texture inputs, and the upstream body Blender source are
included in the same installer. The static cockpit also uses the generic
FlightGear altimeter from the official fgdata 2024.1.6 source: see
source-flightgear/Generic/altimeter/PROVENANCE.json and COPYING (GPL v2 or later).
Nested cockpit offsets and texture aliases are resolved without executing
FlightGear animations, scripts or avionics. Dynamic HUD projection sheets are
omitted. Instrument faces and controls are static; later MLU console artwork
is temporary and is not claimed as an exact July 1993 Block 40 cabin.
This is an editable source subset, not a
standalone working FlightGear aircraft distribution.

Rebuild with Python 3 and Pillow:
python common/source-tools/convert_f16.py
Run that command from the F16Falcon mod directory. No download occurs during
conversion. block40-import.json records revision, input hashes, part ranges
and original motion declarations. PZ does not execute those XML declarations.

External stores (0.0.108): original Armament AC3D/XML/maps, central pylon and fuel/payload reference files from the same pinned revision. block40-stores.json records exact source hashes and material maps. Eleven flat-root AC3D child-count discrepancies are corrected in memory only, guarded by exact source SHA256. Original files remain byte-identical. export_stores.py bakes XML offsets/constant rotations; build_store_parts.py builds detachable inventory slots; export_radome.py partitions original nose triangles without clipping or UV changes. No Nasal/JSBSim code is executed in the game.

## Aircraft audio (0.0.117)

Selected original WAV recordings in source-flightgear/Sounds are from the same pinned revision under its package-wide GPL-2.0-or-later notice. Audio contributors include Carsten Brueggmann (GEED), Timi (MrChillStorm), J Maverick 16 and other authors credited in source-flightgear/authors.txt. See audio-source.json for exact original hashes. Runtime WAVs are resampled to 44.1 kHz PCM with loop crossfades and gain protection; start and canopy clips are trimmed, shutdown is a fading adaptation. Airflow is deterministic procedural noise created for this project. Rebuild with source-tools/build_audio.py; audio-build.json records resulting hashes.

The shared ammunition cart and its Tiltow attribution are now distributed in Project Aces Core. This pack registers its compatible cargo types with that cart.
