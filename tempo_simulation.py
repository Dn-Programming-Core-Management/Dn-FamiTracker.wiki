#!/usr/bin/python3
# Simulator of FT's tempo algorithm
# Copyright (C) 2026 Persune
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.


# number of frames to go through
iterations = 256

module_tempo: int = 151
tick_speed: int = 5
engine_speed: int = 60


# init
region_speed_divider: int = engine_speed * 60
accumulator: int = 0
decrement: int = int(module_tempo * 24 / tick_speed)
remainder: int = int(module_tempo * 24 % tick_speed)

rowcount: int = 0

avg_row: int = 0
avg_row_count: int = 0
avg_bpm: int = 0

print(f"tick speed: {tick_speed}\tmodule tempo: {module_tempo}\tengine speed: {engine_speed} Hz")
print(f"decrement: {decrement}\tremainder: {remainder}")
print(f"predicted BPM: {6*module_tempo/tick_speed}")
print("\nrow count\tticks/row\taccumulator before")

while (avg_row_count < iterations):
    if accumulator <= 0:
        if rowcount > 0:
            print(f"{avg_row_count}\t\t{rowcount}\t\t{accumulator}")
            # print(f"{avg_row_count}")
            # cache BPM and ticks
            avg_row += rowcount
            avg_row_count += 1
            avg_bpm += (module_tempo*6/tick_speed)*rowcount
            if accumulator == 0:
                break
        # reset
        accumulator += region_speed_divider - remainder
        rowcount = 0
    accumulator -= decrement
    rowcount += 1

avg_tick_speed = avg_row/avg_row_count

print(f"{avg_row} ticks / {avg_row_count} rows: {avg_tick_speed}")
print(f"BPM based on avg. tick speed: {(region_speed_divider/4/avg_tick_speed)}")
print(f"FT average BPM algorithm: {(avg_bpm/avg_row)}")
