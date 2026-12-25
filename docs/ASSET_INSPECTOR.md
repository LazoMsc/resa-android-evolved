# Rainbomizer Asset Inspector (Android / Termux)

A read-only Python tool that inventories a locally installed GTA San Andreas data folder. It creates a JSON inventory and CSV model index without extracting or copying DFF, TXD, audio, texture, geometry, executable, or other game asset payloads.

## What version 0.1.0 reads

- Recursive file counts, sizes and extension summaries.
- IMG archives using the VER2 directory format: entry names, stored sizes, offsets and basic bounds checks. Archive payloads are not extracted.
- IDE text definitions: numeric model IDs, model names and section labels (best-effort).
- Presence and size of common GTA SA data files, including gta3.img, gta_int.img, player.img, handling.cfg, timecyc.dat, main.scm and animation files.
- Largest files and a concise inventory suitable for technical review.

It does not decode model geometry, texture pixels, animation data, audio, SCM bytecode, or prove that two models are compatible. Those require additional format-specific parsers and validation.

## Android / Termux setup

1. Install Termux from a trusted distribution source.
2. Open Termux and install the required tools:

   ```sh
   pkg update
   pkg install python git -y
   termux-setup-storage
   ```

3. Clone the project branch:

   ```sh
   git clone -b rainbomizer-next-phase https://github.com/LazoMsc/resa-android-evolved.git
   cd resa-android-evolved
   ```

4. Run the inspector, replacing the example path with the folder that contains the game's models, data, anim and related directories:

   ```sh
   python tools/rainbomizer_asset_inspector.py "/storage/emulated/0/Android/data/com.rockstargames.gtasa/files" --out "$HOME/rainbomizer-report"
   ```

5. Reports are written to:
   - $HOME/rainbomizer-report/rainbomizer_asset_inventory.json
   - $HOME/rainbomizer-report/rainbomizer_model_index.csv

If the game uses a different package or directory, use its actual folder. Android versions may restrict Termux access to Android/data; granting shared-storage permission does not always bypass that restriction. Do not change permissions or use root workarounds blindly. If Termux cannot read the folder, we will need an authorized file-access route or a Storage Access Framework front end.

## Local validation

From the repository root:

```sh
python -m py_compile tools/rainbomizer_asset_inspector.py
python -m unittest discover -s tests -p 'test_asset_inspector.py' -v
```

## Privacy and sharing

The tool writes reports only to the output directory selected by the user. It does not contact GitHub, upload files, calculate hashes, or include the absolute game path. Reports can still contain archive entry filenames and model IDs, so review them before sharing. Never upload original game archives or asset payloads to this repository.
