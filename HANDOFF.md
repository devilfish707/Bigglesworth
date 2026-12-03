# Handoff: Bigglesworth on modern macOS (Python 3 / PyQt5 port)

Branch: `macos-python3`, based on the upstream `dev` branch (version 0.16.5) of
[MaurizioB/Bigglesworth](https://github.com/MaurizioB/Bigglesworth).

## Goal

Upstream Bigglesworth is Python 2 + PyQt4, which can no longer be installed on current macOS
(Ventura and newer, Intel or Apple Silicon). This branch ports it to Python 3 (3.8+) and PyQt5
so it can be run from source or bundled as a `.app`.

## Status

Tested by the user on macOS Ventura with a Blofeld connected over USB:

- Starts, the first-run wizard detects the Blofeld and connects its MIDI ports.
- Librarian: "Dump Blofeld" receives all sounds; editing sounds sends SysEx to the Blofeld.
- Wavetable editor works (an earlier freeze could not be reproduced after the latest fixes).
- Not yet exercised: sending wavetables to the Blofeld, Multi editor dump/send, sequencer,
  firmware dialog, audio import, the PyInstaller `.app` build on the user's machine.

## How to run / build (macOS)

```
./macos/run.sh            # creates .venv, installs requirements.txt, starts the program
./macos/run.sh -s         # also prints outgoing SysEx (debug)
./macos/build_app.sh      # PyInstaller app bundle (macos/Bigglesworth.spec), for the build machine's arch
```

Dependencies: `requirements.txt` (PyQt5, numpy, python-rtmidi, Unidecode, soundfile; optional
samplerate, PyAudio). README.rst has a macOS section.

## How the port is structured

1. **Mechanical conversion**: 2to3 over the whole tree; `old_div()` (`bigglesworth/py3compat.py`)
   keeps Python 2 integer division where both operands are ints.
2. **Qt binding**: the `dev` branch already used the `Qt.py` shim; it now loads PyQt5.
3. **`bigglesworth/compatibility.py`** (imported first, from `bigglesworth/__init__.py`) makes
   PyQt5 behave like PyQt4 instead of touching hundreds of call sites:
   - Qt4 method/class aliases (`setResizeMode`, `QStyleOption*V2/V3/V4`, `QStyleOption.init`, ...).
   - Float tolerance: Qt5 raises on floats passed to int arguments, PyQt4 truncated them.
     Non-virtual methods with int arguments are wrapped (generic, from docstring signatures, plus
     an explicit `_floatTolerantMethods` list); constructors of QPoint/QRect/QSize/QLine/QMargins/
     QColor/QPixmap/QImage/QFont/QRegion/QPolygon/QSpacerItem are replaced by float-tolerant
     subclasses. Because those subclasses replace the module attributes, `pyqtSignal`/`pyqtSlot`/
     `pyqtProperty` are wrapped to map them back to the real Qt classes, and a metaclass forwards
     monkey patches and `isinstance` checks to the original class.
   - Hashing: identity hashing for Qt classes that PyQt5 made unhashable (QStandardItem, ...),
     value hashing where PyQt4 had it.
   - `QDataStream` defaults to `Qt_4_8` so data saved by the PyQt4 version (database blobs,
     settings) is still readable; `pickle.loads` falls back to `latin1` for Python 2 pickles.
   - Shims: `QDesktopServices.storageLocation/displayName`, file dialogs returning tuples,
     `QGraphicsScene.itemAt` without transform, `legacyWheelEvent`, `keyboardInputLocale`.
   - `QProgressDialog`: Qt5 auto-shows it `minimumDuration` ms after construction even when never
     started, so dialogs created in advance (Multi "Dumper") popped up at startup; `reset()` after
     construction.
4. **`Bigglesworth.py`**: PyQt5 aborts on unhandled exceptions in slots, so `sys.excepthook` only
   prints them (PyQt4 behaviour). `faulthandler` is enabled; **Ctrl+\\ in the terminal prints all
   thread stacks** without quitting (use it to diagnose freezes).
5. **MIDI on macOS (RtMidi)**:
   - Incoming RtMidi events come from another thread; the queued signal was never delivered, so
     `seq.midi_event` uses a direct connection.
   - The Blofeld's ports are both called "Blofeld" on macOS: detection, connect and disconnect
     are direction-aware (input vs output); duplicate connections are avoided.
6. **Python 3 semantic fixes** found while testing: bytes in the bundled midifile library,
   metaclass / `__slots__` syntax, `cmp` sorts, `None` comparisons, `__getslice__`/`__setslice__`
   folded into `__getitem__`/`__setitem__` (parameters, sequencer structure, wavetable utils),
   2to3 wrongly renaming `.next` attributes/signals on Qt objects, `e.message`, etc.
7. **UI**: wavetable editor main tabs no longer elide their titles on macOS.
8. **New behaviour**: sounds opened in the sound editor are also sent to the Blofeld Sound Edit
   Buffer (not only a program change), so the hardware plays them. Toggle in the editor's MIDI out
   menu ("Send opened sounds to the Sound Edit Buffer"), stored as `MIDI/soundSend`.
9. **macOS menus**: section labels in native menu bar menus are never shown as widgets
   (that opened them as windows during menu tracking and crashed Cocoa).
10. **Mod matrix**: the amount dials are center-zero (colored arc from the top: blue for negative,
    orange for positive amounts) and the amount is always printed under each dial
    (`ModMixer` in `bigglesworth/widgets/modmatrix.py`).
11. **True division**: four modules (`editorWidgets/dial.py`, `slider.py`, `pianokeyboard.py`,
    `colorvaluewidgethelpers.py`) used `from __future__ import division`, but the conversion still
    wrapped their divisions in the integer `old_div`; there `old_div` is now a true division
    (this broke dial value arcs: they showed minimum for every value except the maximum).
    When porting further, check other `old_div` uses whose operands can both be ints but
    where a fraction is expected.

`git log dev..macos-python3` lists every change with a descriptive message.

## Known issues / next steps

- Debug `print()` calls left by the original author are still there (e.g. clicking in the
  wavetable 3D view prints `<VirtualSlice ...> None`); harmless.
- The remaining untested areas listed above; expect more PyQt4→PyQt5 or Python 3 edge cases of
  the same kinds. Typical symptoms and where to fix them:
  - `TypeError: ... unexpected type 'float'` → add the method to `_floatTolerantMethods` in
    `compatibility.py` or wrap the value in `int()`.
  - `TypeError: unhashable type` → add the class to the identity-hash list in `compatibility.py`.
  - `TypeError: ... slice` → class still relies on `__getslice__`; handle `slice` in `__getitem__`.
- Linux still uses ALSA (pyalsa); Windows untested.
- The Python 2/PyQt4 code paths are no longer supported on this branch.
- Consider proposing the port upstream (upstream `qt5` branch exists but is older/incomplete).
