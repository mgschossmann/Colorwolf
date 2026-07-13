# Colorwolf

Colorwolf is visual dataflow language for stage lighting control.

Colorwolf only runs on Linux. It is compatible with Wayland and X11.


## Installation


1. Installation of dependencies
    ```
    # Debian and Ubuntu (tested on a live Debian 12 system)
    sudo apt install git gcc libc6-dev make libftdi1-dev libpython3-dev python3-evdev python3-gi-cairo python3-jack-client python3-numpy
    ```

    ```
    # Fedora (tested on a live Fedora 44 system)
    sudo dnf install git gcc glibc-devel make libftdi-devel python3-devel python3-evdev python3-gobject python3-cairo python-jack-client python3-numpy
    ```

2. Download of Colorwolf

    ```
    git clone https://github.com/mgschossmann/Colorwolf.git
    cd Colorwolf
    ```

3. Build

    ```
    # In the Colorwolf directory
    make
    ```


## Running Colorwolf
To run Colorwolf, execute the following command in the Colorwolf directory:

```
./colorwolf.py
```

To open a pipeline in Colorwolf, run:
```
./colorwolf.py path/to/pipeline.json
```

To run Colorwolf without UI, run
```
./colorwolf.py --headless path/to/pipeline.json
```

The initial I/O configuration (except for the evdev driver) can be passed via CLI arguments. To see the list of arguments, run:
```
./colorwolf.py --help
```


## User Interface

The right sidebar allows editing the pipeline and switching views between graphs.

Unticking the `Enabled` checkbox for a step disables it.
Clicking into the circle next to the `Enabled` checkbox shows the corresponding step in the graph view.
If steps fail to compile, an error is indicated in the `Error` column.
The exact reason why a compilation failed is currently only printed to the console.

The `Groups` tab allows modification of groups.
At the bottom of this tab, the list of group inputs and outputs can be adjusted.
You are always editing the inputs and outputs of the group that is shown in the graph view (the group that has a filled circle).
That is not necessarily the group that is selected in the list.

The left sidebar displays widgets for static node inputs.

I/O device settings can be changed from the menubar under `View` → `Input/Output`.
Changing parameters (including changes to the `Enabled` checkbox) only takes effect after pressing `Apply device settings` while the respective device is shown.


## Example Pipelines

Example pipelines can be found in the `/Pipelines` directory:
  - `Rainbow.json` and `SineOut.json` demonstrate some simple effects.
  - `Demo.json` demonstrates how a collection of very basic light effects on an array of ten moving lights with Pan, Tilt and Color parameters can look like.
  - `ExampleFixtureLibrary.json` includes some groups used to map fixture parameters to DMX channel values.
  - `GroupLibrary.json` provides implementations for useful groups unrelated to DMX output.
  - `Lightning.json` demonstrates a more complicated effect.
  - `Oscillator.json` creates a sinusoidal signal without the Sine node by creating a feedback loop. One must trigger the oscillation via the Boolean node.
  - `AttemptedBeatDetection.json` shows that primitive beat detection is possible by differentiating an audio amplitude.
    To use this pipeline, the VUMeter plugin must be enabled in the IO settings and an audio stream must be connected to the program via Jack.


## Copyright and License

Copyright (C) 2026  Markus Gschoßmann

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU Affero General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU Affero General Public License for more details.

You should have received a copy of the GNU Affero General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.