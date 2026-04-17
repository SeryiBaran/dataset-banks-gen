import math
import sys
from typing import List

from iDupe_dataset_reader import parse_file_to_array

NUM_ARRAYS = 10000  # eats 754MB RAM if NUM_ARRAYS = 100000
BYTES_PER_ARRAY = 257
PAD_BYTES = 1
BYTES_PER_48BIT = 6
BANK_CAPACITY = 512
GROUPS_PER_COLUMN = 10


def generate_arrays(num: int, size: int) -> List[List[int]]:
    # arrays = []
    # for _ in range(num):
    #     arr = [_ % 256 for _ in range(size)]
    #     arrays.append(arr)
    # return arrays
    return parse_file_to_array("./iDupe/mnist_16x16_with_labels.txt")


def pack_48bit(array: List[int]) -> List[int]:
    padded = array + [0] * PAD_BYTES
    numbers = []
    for i in range(0, len(padded), BYTES_PER_48BIT):
        chunk = padded[i : i + BYTES_PER_48BIT]
        value = 0
        for b in chunk:
            value = (value << 8) | b
        numbers.append(value)
    return numbers


def split_into_banks(data: List[int]) -> List[List[int]]:
    banks = []
    for i in range(0, len(data), BANK_CAPACITY):
        banks.append(data[i : i + BANK_CAPACITY])
    if banks and len(banks[-1]) < BANK_CAPACITY:
        banks[-1] += [0] * (BANK_CAPACITY - len(banks[-1]))
    return banks


def generate_schemacode(banks: List[List[int]], groups_per_column: int) -> str:
    num_banks = len(banks)
    num_groups = math.ceil(num_banks / 2)
    cols = math.ceil(num_groups / groups_per_column)

    lines = []
    lines.append("schematic")
    lines.append('    name = "Data ROM + Controller"')
    lines.append("")

    group_idx = 0
    bank_counter = 0
    for col in range(cols):
        for row_in_col in range(groups_per_column):
            if group_idx >= num_groups:
                break
            base_x = col * 2
            base_y = row_in_col * 5

            bank0_data = banks[bank_counter] if bank_counter < num_banks else None
            if bank0_data:
                bank_counter += 1
            bank1_data = banks[bank_counter] if bank_counter < num_banks else None
            if bank1_data:
                bank_counter += 1

            if bank0_data:
                bank0_pos = (base_x, base_y + 1)
                lines.append(f"@memory-bank at {bank0_pos}")
                lines.append("")
                lines.append(
                    f"proc_g{group_idx}_0: @micro-processor at ({base_x}, {base_y}) processor"
                )
                lines.append("    links")
                lines.append(f"        {bank0_pos} as bank1")
                lines.append("    end")
                lines.append('    mlog = """')
                for idx, val in enumerate(bank0_data):
                    lines.append(f"        write {val} bank1 {idx}")
                lines.append('    """')
                lines.append("end")
                lines.append("")
            else:
                lines.append(
                    f"proc_g{group_idx}_0: @micro-processor at ({base_x}, {base_y}) processor"
                )
                lines.append("    links")
                lines.append("    end")
                lines.append('    mlog = ""')
                lines.append("end")
                lines.append("")

            if bank1_data:
                bank1_pos = (base_x, base_y + 3)
                lines.append(f"@memory-bank at {bank1_pos}")
                lines.append("")
                lines.append(
                    f"proc_g{group_idx}_1: @micro-processor at ({base_x + 1}, {base_y}) processor"
                )
                lines.append("    links")
                lines.append(f"        {bank1_pos} as bank1")
                lines.append("    end")
                lines.append('    mlog = """')
                for idx, val in enumerate(bank1_data):
                    lines.append(f"        write {val} bank1 {idx}")
                lines.append('    """')
                lines.append("end")
                lines.append("")
            else:
                lines.append(
                    f"proc_g{group_idx}_1: @micro-processor at ({base_x + 1}, {base_y}) processor"
                )
                lines.append("    links")
                lines.append("    end")
                lines.append('    mlog = ""')
                lines.append("end")
                lines.append("")

            group_idx += 1

    lines.append("cell1: @memory-cell at (-2, 0)")
    lines.append("")
    lines.append("controller: @micro-processor at (-2, 1) processor")
    lines.append("    links")
    lines.append("        cell1")
    lines.append("    end")
    lines.append('    mindcode = """')
    controller_code = f"""#set syntax = strict;

linked cell1;

param memxPARAM = -1;
param memyPARAM = -1;
param GROUPS_PER_COLUMN = {GROUPS_PER_COLUMN};
param BANKS_CAPACITY = {BANK_CAPACITY};

begin
    var memx = memxPARAM;
    var memy = memyPARAM;
    if memx == -1 then
        memx = @thisx + 2;
    end;
    if memy == -1 then
        memy = @thisy;
    end;
    // Привязываем юнита один раз и устанавливаем флаг 1
    ubind(@flare);
    flag(1);

    while true do
        // Если юнит пропал (умер или развязан), перепривязываем
        if @unit == null then
            ubind(@flare);
            flag(1);
        end;

        var matrix = cell1[0];
        var byte = cell1[1];

        var byte6 = byte \\ 6;
        var byte_off = byte % 6;
        var num_idx = matrix * {math.ceil(BYTES_PER_ARRAY / BYTES_PER_48BIT)} + byte6;

        var bank_id = num_idx \\ BANKS_CAPACITY + 1;
        var bank_idx = num_idx % BANKS_CAPACITY;

        var group_id = (bank_id - 1) \\ 2;
        var bank_offset = (bank_id - 1) % 2;

        var col = (group_id \\ GROUPS_PER_COLUMN) * 2 + memx;
        var row = (group_id % GROUPS_PER_COLUMN) * 5 + memy;

        if bank_offset == 1 then
            row = row + 3;
        else
            row = row + 1;
        end;

        var bank = null;
        while true do
            bank = getBlock(col, row);
            if bank != null then
                break;
            end;
            approach(col, row, 25);
            while true do
                var found = within(col, row, 30);
                if found then
                    break;
                end;
            end;
        end;

        var value = bank[bank_idx];
        var bit_shift = (5 - byte_off) * 8;
        value = value >> bit_shift;
        value = value & 0xFF;
        cell1[2] = value;
    end;
end;
"""
    lines.append(controller_code)
    lines.append('    """')
    lines.append("end")

    lines.append("")
    lines.append("tester: @micro-processor at (-3, 0) processor")
    lines.append("    links")
    lines.append("        cell1")
    lines.append("    end")
    lines.append('    mlog = """')
    lines.append("set i 0")
    lines.append("op mul matrix i 1")
    lines.append("write matrix cell1 0")
    lines.append("write 256 cell1 1")
    lines.append("op add i i 1")
    lines.append("wait 0.5")
    lines.append("jump 1 always 0 0")
    lines.append('    """')
    lines.append("end")
    lines.append("")
    lines.append("end")

    return "\n".join(lines)


def main():
    print("Generating random byte arrays...", file=sys.stderr)
    arrays = generate_arrays(NUM_ARRAYS, BYTES_PER_ARRAY)

    print("Packing into 48-bit numbers...", file=sys.stderr)
    flat_numbers = []
    for arr in arrays:
        flat_numbers.extend(pack_48bit(arr))

    print("Splitting into memory banks...", file=sys.stderr)
    banks = split_into_banks(flat_numbers)
    print(f"Total banks needed: {len(banks)}", file=sys.stderr)

    print("Generating Schemacode...", file=sys.stderr)
    schemacode = generate_schemacode(banks, GROUPS_PER_COLUMN)

    output_file = "data_rom_with_controller.schemas"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(schemacode)
    print(f"Schemacode written to {output_file}", file=sys.stderr)


if __name__ == "__main__":
    main()
