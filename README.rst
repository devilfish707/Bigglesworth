Bigglesworth
============

.. image:: https://cloud.githubusercontent.com/assets/523596/23536074/e2759486-ffc2-11e6-9350-7b3eb916c389.jpg
   :target: https://cloud.githubusercontent.com/assets/523596/23536073/e25f7e08-ffc2-11e6-9af5-dfd48cd2e906.jpg
   :alt: Screenshot

Bigglesworth is an editor and librarian for the Waldorf Blofeld synthesizer.

Official website: http://bigglesworth.it

*BETA RELEASE*
--------------

A complete rewrite of the code is going on, if you are looking for a
more stable version, have a look at the Releases_ page.

Windows binaries will be published on the official `Facebook page`_.
OSX binaries are not available yet.

Requirements
------------

This version runs on Python 3 (3.8 or newer) with PyQt5; it was ported from the
original Python 2.7/PyQt4 code base, which can't be installed on current systems.

- Python 3.8+
- PyQt5 (5.15)
- numpy
- python-rtmidi
- Unidecode
- soundfile
- pyalsa (Linux only, optional: RtMidi is used if not available)
- samplerate, PyAudio (optional)

All of them (except pyalsa) can be installed with::

    python3 -m pip install -r requirements.txt

then run ``Bigglesworth.py``.


macOS (Big Sur, Monterey, Ventura and newer, Intel and Apple Silicon)
---------------------------------------------------------------------

Python 3 is needed: the one provided with the Xcode Command Line Tools (run
``xcode-select --install`` in the Terminal), the installer from
`python.org <https://www.python.org/downloads/macos/>`_ or Homebrew's ``python`` will do.

To run from source, open the Terminal in the Bigglesworth folder and run::

    ./macos/run.sh

The first time it creates a virtual environment (``.venv``) and installs the
dependencies, then it starts the program.

To build a standalone application (``dist/Bigglesworth.app``, and a ``.dmg``)::

    ./macos/build_app.sh

The application is built for the architecture of the Mac used to build it.
It is not notarized, so the first time it has to be opened with right click
(or ctrl+click) > Open.

The Blofeld is accessed through CoreMIDI: connect it via USB (or through any MIDI
interface) and select its ports in the MIDI connections dialog, if they're not
connected automatically.


.. _Releases: https://github.com/MaurizioB/Bigglesworth/releases
.. _Facebook page: https://fb.com/bigglesworthapp
