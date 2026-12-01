"""Debug-Abschnitte am Ende einer Windows-Programmdatei (PE) entfernen – wie ``strip --strip-debug``.

MinGW-Builds (z. B. Tesseract der UB Mannheim) tragen DWARF-Debug-Informationen in Abschnitten mit Namen „/4“, „/19“ …
am Dateiende; libtesseract-5.dll wird damit 101 statt 3 MB gross. Entfernt wird nur, was sicher wegfallen kann: die
Debug-Abschnitte müssen die letzten sein, verwerfbar markiert und hinter allen übrigen Daten liegen; kein
Datenverzeichnis darf in sie zeigen. Die COFF-Symboltabelle und eine Signatur fallen mit weg (die Signatur gälte nach dem
Kürzen ohnehin nicht mehr). Programmcode und Daten bleiben byte-gleich.

Aufruf: python packaging/pe_strip.py <Quelle> <Ziel>
"""

from __future__ import annotations

import sys

import pefile

SECURITY = pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_SECURITY"]
DISCARDABLE = 0x02000000


def strip_debug(data: bytes) -> bytes:
    pe = pefile.PE(data=data)
    secs = list(pe.sections)
    dbg = [i for i, s in enumerate(secs) if s.Name.startswith(b"/")]
    if not dbg:
        return data
    first = dbg[0]
    if dbg != list(range(first, len(secs))):
        raise ValueError("Debug-Abschnitte stehen nicht am Ende")
    keep, drop = secs[:first], secs[first:]
    if not all(s.Characteristics & DISCARDABLE for s in drop):
        raise ValueError("Debug-Abschnitt nicht verwerfbar")
    end = max(s.PointerToRawData + s.SizeOfRawData for s in keep)
    if any(s.SizeOfRawData and s.PointerToRawData < end for s in drop):
        raise ValueError("Debug-Abschnitte liegen nicht hinter den übrigen Daten")
    for i, dd in enumerate(pe.OPTIONAL_HEADER.DATA_DIRECTORY):
        if i == SECURITY or not dd.VirtualAddress:
            continue
        if any(s.VirtualAddress <= dd.VirtualAddress < s.VirtualAddress + max(s.Misc_VirtualSize, 1) for s in drop):
            raise ValueError(f"Verzeichnis {i} zeigt in einen Debug-Abschnitt")
    last = keep[-1]
    align = pe.OPTIONAL_HEADER.SectionAlignment
    pe.FILE_HEADER.NumberOfSections = len(keep)
    pe.FILE_HEADER.PointerToSymbolTable = 0
    pe.FILE_HEADER.NumberOfSymbols = 0
    pe.OPTIONAL_HEADER.SizeOfImage = -(-(last.VirtualAddress + last.Misc_VirtualSize) // align) * align
    sec = pe.OPTIONAL_HEADER.DATA_DIRECTORY[SECURITY]
    sec.VirtualAddress = sec.Size = 0  # Signatur gilt nach dem Kürzen ohnehin nicht mehr
    out = bytearray(pe.write())
    table = secs[0].get_file_offset()
    for k in range(len(keep), len(secs)):
        out[table + 40 * k: table + 40 * (k + 1)] = bytes(40)
    del out[end:]
    pe2 = pefile.PE(data=bytes(out))
    for entry in getattr(pe2, "DIRECTORY_ENTRY_DEBUG", []):
        if entry.struct.PointerToRawData + entry.struct.SizeOfData > len(out):
            raise ValueError("Debug-Verzeichnis zeigt hinter das Dateiende")
    pe2.OPTIONAL_HEADER.CheckSum = pe2.generate_checksum()
    return bytes(pe2.write())


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    data = open(src, "rb").read()
    out = strip_debug(data)
    open(dst, "wb").write(out)
    print(f"{len(data)} -> {len(out)}")
