# Lizenzen der VDP-Firmware

Dieser Ordner enthält eine veränderte Fassung der Agon-VDP-Firmware 2.16.0:

| Datei | Inhalt |
|---|---|
| `vdp2160-schnelle-sprites-2.bin` | fertiges Abbild für den ESP32, gebaut am 24.12.2026 |
| `vdp-gl-schnelle-sprites-2.patch` | Änderungen an vdp-gl (Sprite-Ausgabe, Zeilen-Interrupt) |

**Das Abbild und der Patch für vdp-gl stehen unter der GNU General Public License, Version 3 oder später** (Text in [`LICENSE`](LICENSE)). Es gibt keinerlei Gewährleistung. Dies ist keine offizielle Veröffentlichung von AgonPlatform oder FabGL.

## Bestandteile

| Bestandteil | Stand | Lizenz |
|---|---|---|
| [AgonPlatform/vdp-gl](https://github.com/AgonPlatform/vdp-gl), beruht auf FabGL, Copyright (c) 2019-2022 Fabrizio Di Vittorio | `ac2dd5986daf496c43ae8e7fe41836274aec54a0` | GPL v3 oder später |
| [AgonPlatform/agon-vdp](https://github.com/AgonPlatform/agon-vdp), Copyright (c) 2022 Dean Belfield | `c7ac293d2aa81ddfa693390549bcd909069c8fc3` (v2.16.0) | MIT |
| [fbiego/ESP32Time](https://github.com/fbiego/ESP32Time) | 2.0.6 | MIT |
| [RobTillaart/CRC](https://github.com/RobTillaart/CRC) | 1.0.4 | MIT |
| [Arduino-Kern für ESP32](https://github.com/espressif/arduino-esp32) und [ESP-IDF](https://github.com/espressif/esp-idf) über PlatformIO `espressif32@6.6.0` | siehe dort | LGPL 2.1 bzw. Apache 2.0, einzelne Teile abweichend |

## Quelltext und Nachbau

Der vollständige Quelltext besteht aus den oben genannten Ständen und dem Patch. In `platformio.ini` ist nur eine Zeile geändert, damit der Build die gepatchte Bibliothek daneben benutzt. In diesem Ordner ausführen (Bash):

```
git clone https://github.com/AgonPlatform/vdp-gl.git
git -C vdp-gl checkout ac2dd5986daf496c43ae8e7fe41836274aec54a0
git -C vdp-gl apply ../vdp-gl-schnelle-sprites-2.patch
git clone https://github.com/AgonPlatform/agon-vdp.git
git -C agon-vdp checkout c7ac293d2aa81ddfa693390549bcd909069c8fc3
sed -i 's|https://github.com/AgonPlatform/vdp-gl.git#all-the-plots|symlink://../vdp-gl|' agon-vdp/platformio.ini
cd agon-vdp
pio run
```

## MIT-Lizenztexte

### agon-vdp

```
MIT License

Copyright (c) 2022 Dean Belfield

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### ESP32Time

```
MIT License

Copyright (c) 2021 Felix Biego

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

```

### CRC

```
MIT License

Copyright (c) 2021-2026 Rob Tillaart

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

```

