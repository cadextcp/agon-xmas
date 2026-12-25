# Weihnachtsdorf – Weihnachtsdemo für den Agon Light 2

Eine Winterlandschaft, die über etwa eine Stunde Pixel für Pixel zuschneit. Rund 60 kleine Szenen laufen in zufälliger Reihenfolge, viele auch mit zufälligem Ort und zufälliger Richtung. Bei jedem Start ist der Ablauf anders (der Zufallswert liegt in `/xmas/seed.dat`).

## Starten

```
cd /xmas
load xmas.bin
run
```

Benötigt VDP 2.12 oder neuer (entwickelt für VDP 2.16.0 und MOS 3.0.2).

## Tasten

| Taste | Wirkung |
|---|---|
| Leertaste | Weihnachtsmann |
| Buchstaben | einzelne Szenen, z. B. `t` Zug, `y` Yeti, `o` Feuerwerk, `c` Schnee schaufeln |
| `1` | Bescherung am Häuschen |
| `#` oder `5` | Schneefall an oder aus |
| `n` | nächstes Lied |
| `+` | schneller |
| `0` | Finale und Neustart |
| ESC | Ende |

## Optionen (`run . …`)

| Option | Wirkung |
|---|---|
| `-f` | Schnelldurchlauf |
| `-pNN` | mit NN % Schnee beginnen |
| `-sNN` | Testlauf: Szenen der Reihe nach ab Nummer NN |
| `-u` | Tasten über USB-Seriell annehmen |
| `-x` | VDP auf seine andere Firmware zurückschalten (siehe unten) |
| `-b` | Belastungsmessung des Grafikchips, danach Ende |
| `-w` | sofort Schneewetter, im normalen Tempo |
| `-t` | Zeitmessung, Ausgabe beim Beenden |
| `-m` | Kosten einzelner VDP-Befehle messen (nur mit `-t`) |
| `-l` | Zeilenlast je Szene nach `/xmas/load.txt` schreiben |
| `-j` | Firmware-Teile `vdp.1` bis `vdp.4` zu `vdpfast.bin` zusammensetzen, zeigt Länge und CRC32 |

## Bauen und übertragen

```
uv run --with pillow --with numpy python -B tools/pack.py     # Bilder, Schnee, Musik, Klänge
uv run python -B tools/build.py                               # Programm (agondev aus lords-of-chaos-agon)
uv run --with pillow python -B tools/emu.py 40 4 "-f"         # im Emulator fotografieren
uv run --with pyserial python -B tools/upload.py              # geänderte Dateien auf den Agon
```

Der Agon muss zum Übertragen am `*`-Prompt stehen.

## Silvesterfassung

Das verschneite Dorf mit Countdown, Feuerwerk, „PROST NEUJAHR 2027“ und „Auld Lang Syne“. `silvester/build.py` ändert dafür eine Kopie der Demo, das Original bleibt unverändert.

```
uv run --with pillow --with numpy python -B silvester/build.py
```

Das Ergebnis liegt in `build/silvester/sd/` und kommt auf der SD-Karte in einen eigenen Ordner, z. B. `/silvester`. Taste `1` startet den Countdown, Mitternacht ist 12 Sekunden später. Bisher nur im Emulator getestet, nicht auf dem echten Agon.

## Browserfassung

Dasselbe Programm als WebAssembly, für den Retro Computer Dresden e.V. angepasst. `web/vdp.js` bildet Grafik und Klang des VDP nach.

```
uv run --with pillow --with numpy --with ziglang python -B web/build.py               # web/dist/
uv run --with pillow --with numpy --with ziglang python -B web/build.py --silvester   # web/dist-silvester/, vorher silvester/build.py
node web/test.mjs 60000 0 1                                                           # Probelauf ohne Browser
```

Zum Ansehen braucht der Ordner einen Webserver, z. B. `python -m http.server -d web/dist`.

## Videos aufnehmen

`tools/video.py SEKUNDEN "OPTIONEN"` nimmt den Emulator mit Ton auf (nur Windows, braucht ffmpeg mit `gfxcapture`). `tools/log_patch.py` lässt eine Kopie von `main.c` mitschreiben, welche Szene gerade läuft, für Einblendungen im Video.

## Technik

- 320×240, 64 Farben, 60 Hz. Alles, was sich bewegt, ist ein Hardware-Sprite; der Schnee wird direkt ins Bild gezeichnet.
- Die vier großen Tannen gehören zum Bild. Ihre Masken werden nur eingeblendet, wenn jemand dahinter vorbeigeht.
- Der Grafikchip schafft pro Bildzeile nur eine begrenzte Menge Sprite-Pixel. Darüber verschmieren Zeilen, im Extremfall hängt er. Deshalb teilen sich die Wolkenebenen keine Zeile, und unbenutzte Sprites werden abgeschaltet.

## Schnellere Sprites im VDP (optional)

`vdp/vdp-gl-schnelle-sprites-2.patch` ändert die Sprite-Ausgabe der Grafikbibliothek `AgonPlatform/vdp-gl` (Zweig `all-the-plots`, für VDP 2.16.0). Das fertige Abbild ist `vdp/vdp2160-schnelle-sprites-2.bin`.

- Einmal pro Bild werden Lage, Größe und Datenadresse aller sichtbaren Sprites in schnellen Speicher kopiert. Eine Zeile liest danach nur noch die Pixel, die sie zeigt.
- Sprite-Pixel werden zu viert gelesen, durchsichtige Vierergruppen übersprungen.
- Der Zeilen-Interrupt wird am Anfang statt am Ende quittiert. Sonst kann ein Zeilensignal verloren gehen, und der Rest des Bildes springt.
- Wird eine Zeile zu voll, beginnt der Chip kein weiteres Sprite mehr. Dort fehlt dann kurz ein Stück einer Figur.

Gemessen am Agon Light 2 per Kamera: In einem Lauf von knapp neun Minuten (mit Schnee, rund 57 Bilder pro Sekunde) gab es keinen Bildsprung. Mit der ersten Fassung des Patches sprang das Bild, wenn der Schriftzug durch die Wolken flog. Mit der Original-Firmware ist die jetzige Fassung der Demo nicht nachgemessen.

Ohne diese Zeitgrenze ist das Ergebnis pixelgleich mit dem Original (auf dem PC mit 960.000 Zufallszeilen verglichen).

### Aufspielen

Dateien von etwa 1 MB lassen sich nicht am Stück übertragen, weil MOS dabei seinen eigenen Speicher überschreibt. Deshalb das Abbild in Teile zu 270.000 Byte zerlegen, einzeln als `/xmas/vdp.1` bis `vdp.4` übertragen und dann am Agon:

```
cd /xmas
load xmas.bin
run . -j
flash vdp /xmas/vdpfast.bin
```

Nur flashen, wenn Länge und CRC32 mit dem Abbild auf dem PC übereinstimmen. Danach einmal Reset drücken.

Der VDP behält die zuletzt benutzte Firmware in der zweiten Partition, `run . -x` soll dorthin zurückschalten (noch nicht ausprobiert). Nach zweimaligem Flashen ist das nicht mehr das Original.

## Lizenz

- **Firmware im Ordner `vdp/`:** GNU GPL v3 oder später, weil sie auf vdp-gl/FabGL beruht. Bestandteile, Copyright-Angaben und Quelltext stehen in [`vdp/LIZENZEN.md`](vdp/LIZENZEN.md), der Lizenztext in [`vdp/LICENSE`](vdp/LICENSE).
- **Demo (alles übrige):** Hierfür ist bisher keine Lizenz festgelegt.
