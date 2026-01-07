#!/usr/bin/env python3
"""
Enable Beta APIs (experiments) in Minecraft Bedrock level.dat

This script is required for WorldEdit Bedrock Edition to function.
WorldEdit uses the Script API which requires Beta APIs to be enabled.

Usage:
    python3 enable_experiments.py <input_level.dat> <output_level.dat>

IMPORTANT: Stop the Minecraft server BEFORE modifying level.dat!
The server will overwrite your changes if it's still running.

Requirements:
    pip3 install nbtlib
"""

import nbtlib
from nbtlib import Byte
import struct
import sys


def enable_experiments(input_file, output_file):
    """
    Enable all necessary experiments in a Bedrock level.dat file.

    Bedrock level.dat format:
    - 8-byte header: 4-byte version (little-endian) + 4-byte NBT length
    - Remaining: NBT data in little-endian format
    """

    # Read the file with 8-byte header
    print(f"Reading {input_file}...")
    with open(input_file, 'rb') as f:
        header = f.read(8)
        nbt_data = f.read()

    version = struct.unpack('<I', header[:4])[0]
    original_length = struct.unpack('<I', header[4:8])[0]
    print(f"Header version: {version}, NBT length: {original_length}")

    # Write NBT data to temp file for parsing
    temp_nbt = '/tmp/level_nbt_temp.dat'
    with open(temp_nbt, 'wb') as f:
        f.write(nbt_data)

    # Load NBT (little-endian for Bedrock)
    nbt = nbtlib.load(temp_nbt, byteorder='little')

    # Ensure experiments compound exists
    if 'experiments' not in nbt:
        print("Creating experiments compound...")
        nbt['experiments'] = nbtlib.Compound()

    # Enable all required experiments
    experiments_to_enable = {
        'experiments_ever_used': 'Marks that experiments have been used',
        'saved_with_toggled_experiments': 'Marks experiments were toggled',
        'gametest': 'Beta APIs - REQUIRED for WorldEdit Script API',
        'data_driven_items': 'Data-driven items support',
        'upcoming_creator_features': 'Upcoming creator features',
        'data_driven_biomes': 'Data-driven biomes support',
    }

    print("\nEnabling experiments:")
    for exp_name, description in experiments_to_enable.items():
        nbt['experiments'][exp_name] = Byte(1)
        print(f"  - {exp_name}: {description}")

    # Save modified NBT
    temp_modified = '/tmp/level_nbt_modified.dat'
    nbt.save(temp_modified, byteorder='little')

    # Read modified NBT data
    with open(temp_modified, 'rb') as f:
        modified_nbt_data = f.read()

    # Reconstruct file with new header (update length)
    new_length = len(modified_nbt_data)
    new_header = struct.pack('<II', version, new_length)

    # Write final file
    with open(output_file, 'wb') as f:
        f.write(new_header)
        f.write(modified_nbt_data)

    print(f"\nNew NBT length: {new_length}")
    print(f"Output written to: {output_file}")
    print("\nNext steps:")
    print("1. Copy the modified level.dat back to the server")
    print("2. Start the Minecraft server")
    print("3. WorldEdit should now work!")


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        print("Error: Please provide input and output file paths")
        print("Usage: python enable_experiments.py <input_level.dat> <output_level.dat>")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]

    try:
        enable_experiments(input_file, output_file)
    except FileNotFoundError:
        print(f"Error: Could not find file {input_file}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
