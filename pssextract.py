#!/usr/bin/env python3

"""
pssextract.py form the PSM Toolkit
Copyright (C) 2026 CosmicScale

<https://github.com/CosmicScale/TM2Toolkit>

SPDX-License-Identifier: GPL-3.0-or-later

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.
"""

import sys
import struct
import os

PS2S_HEADER_SIZE = 0x70
OFFSET_MAGIC       = 0x00
OFFSET_DATA_OFFSET = 0x08

def extract_pss_from_psm(psm_path, output_path=None):
    with open(psm_path, "rb") as f:
        header = f.read(PS2S_HEADER_SIZE)

        if header[OFFSET_MAGIC:OFFSET_MAGIC+4] != b"PS2S":
            raise ValueError("Not a valid PSM (PS2S) file")

        # Read MPEG data offset
        data_offset = struct.unpack_from("<I", header, OFFSET_DATA_OFFSET)[0]

        if data_offset == 0:
            raise ValueError("Invalid data offset (0)")

        f.seek(0, os.SEEK_END)
        file_size = f.tell()

        if data_offset >= file_size:
            raise ValueError("Data offset beyond file size")

        # Seek to MPEG start
        f.seek(data_offset)
        mpeg_data = f.read()

    # Optional safety check
    if mpeg_data[:4] != b"\x00\x00\x01\xBA":
        print("Warning: Extracted data does not start with MPEG pack header")

    if output_path is None:
        output_path = os.path.splitext(psm_path)[0] + ".pss"

    with open(output_path, "wb") as out:
        out.write(mpeg_data)

    print(f"[+] Extracted PSS: {output_path}")
    print(f"    Data offset: 0x{data_offset:X}")
    print(f"    Size: {len(mpeg_data)} bytes")

if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        print(f"Usage: {sys.argv[0]} <input.psm> [output.pss]")
        sys.exit(1)

    input_file = sys.argv[1]

    if not os.path.isfile(input_file):
        print(f"Error: File '{input_file}' does not exist.")
        sys.exit(1)

    output_file = sys.argv[2] if len(sys.argv) == 3 else None

    try:
        extract_pss_from_psm(input_file, output_file)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
