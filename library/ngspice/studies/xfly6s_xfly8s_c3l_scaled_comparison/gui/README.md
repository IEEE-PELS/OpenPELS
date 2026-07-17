# Xfly / C3L Comparison GUI

Run the local web interface from the repository root:

```sh
python3 launch_xfly_compare.py
```

The launcher opens the browser automatically and falls forward from port `8765` if that port is already busy. To make the app reachable by colleagues on a trusted LAN or VPN:

```sh
python3 launch_xfly_compare.py --share
```

Direct launches still work for custom host or port choices:

```sh
python3 library/ngspice/studies/xfly6s_xfly8s_c3l_scaled_comparison/gui/xfly_compare_gui.py --host 127.0.0.1 --port 8765 --open
```

If the browser does not open automatically, open the URL printed by the launcher, usually:

```text
http://127.0.0.1:8765
```

The GUI generates run-specific decks under `output/xfly_gui/<run-id>/`, runs `ngspice`, parses the ASCII raw files, and renders a comparison plot plus metrics.

The plot shows the full Vout/flying-cap startup transient on one shared voltage axis, final-window phase currents, and a zoomed final-window flying-cap voltage view.

Controls:

- Output voltage target: updates `.param VOUT_TARGET` and infers a per-topology `.param DUTY`.
- Total output current: updates `.param IOUT_NOM` and the generated load resistance for the selected operating point.
- Input voltage: updates `.param VIN` and the duty inference reference.
- Self inductance: updates `.param LOUT` for both coupled output inductors.
- Flying capacitance: updates `.param CFLY` for each flying capacitor and the stored-energy correction.
- Switching frequency: separate per-topology effective `FSW` inputs. Xfly6S writes the value directly to `.param FSW`; Xfly8S and C3L write twice the value to `.param FSW_XFLY` so their checked-in `FSW={FSW_XFLY/2}` evaluates to the requested absolute frequency.
  The default effective frequencies are 100 MHz for Xfly6S, 50 MHz for Xfly8S, and 50 MHz for C3L.
- Coupling coefficient: replaces `.param KCOUP`.
- L1/L2 DCR: creates `LDCR1` and `LDCR2` and maps the phase DCR resistors to those values.
- Switch Ron: splits the requested total on-resistance across the generated NMOS model `RD` and `RS`.
- Switch Coss: replaces `.param COFF` for each explicit switch off-capacitance.
- Stop time and max step: replace the `.tran` command for faster or longer studies.
- Topologies: select any subset of Xfly6S, Xfly8S, and C3L.

The inferred duty uses the simplified open-loop relationship from the generated decks plus a nominal per-topology calibration from the checked-in comparison results. The table reports the actual duty written into each generated deck.

Each run reports one operating point. Efficiency is computed from simulated average output load power divided by input power corrected for net stored-energy change over the measurement window.

Default parasitics are 20 mohm for both L1/L2 DCR and 30 mohm total switch Ron.
