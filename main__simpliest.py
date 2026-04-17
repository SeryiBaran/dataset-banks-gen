import math
import sys
from typing import List

from iDupe_dataset_reader import parse_file_to_array

NUM_ARRAYS = 10000  # количество матриц (банков)
BYTES_PER_ARRAY = 257  # размер каждой матрицы в байтах
GROUPS_PER_COLUMN = 50  # сколько групп процессоров в одной колонке


def generate_arrays(num: int, size: int) -> List[List[int]]:
    """Создаёт тестовые массивы байтов (каждый массив = size байт)."""
    # arrays = []
    # for _ in range(num):
    #     arr = [i % 256 for i in range(size)]
    #     arrays.append(arr)
    # return arrays
    return parse_file_to_array("./iDupe/mnist_16x16_with_labels.txt")


def generate_schemacode(arrays: List[List[int]], groups_per_column: int) -> str:
    """Генерирует schemacode: для каждого массива создаёт банк и процессор,
    который записывает в него байты один за другим."""
    num_arrays = len(arrays)  # количество банков = количество матриц
    num_groups = math.ceil(num_arrays / 2)  # в каждой группе два банка/процессора
    cols = math.ceil(num_groups / groups_per_column)

    lines = []
    lines.append("schematic")
    lines.append('    name = "Data ROM (1 byte per cell) + Controller"')
    lines.append("")

    group_idx = 0
    bank_counter = 0

    for col in range(cols):
        for row_in_col in range(groups_per_column):
            if group_idx >= num_groups:
                break

            base_x = col * 2
            base_y = row_in_col * 5

            # Первый банк/процессор в группе
            if bank_counter < num_arrays:
                bank_data = arrays[bank_counter]
                bank_counter += 1

                bank_pos = (base_x, base_y + 1)
                lines.append(f"@memory-bank at {bank_pos}")
                lines.append("")
                lines.append(
                    f"proc_g{group_idx}_0: @micro-processor at ({base_x}, {base_y}) processor"
                )
                lines.append("    links")
                lines.append(f"        {bank_pos} as bank1")
                lines.append("    end")
                lines.append('    mlog = """')
                # Записываем каждый байт в отдельную ячейку банка
                for idx, val in enumerate(bank_data):
                    lines.append(f"        write {val} bank1 {idx}")
                lines.append('    """')
                lines.append("end")
                lines.append("")
            else:
                # Пустой процессор (на случай, если банков нечётное количество)
                lines.append(
                    f"proc_g{group_idx}_0: @micro-processor at ({base_x}, {base_y}) processor"
                )
                lines.append("    links")
                lines.append("    end")
                lines.append('    mlog = ""')
                lines.append("end")
                lines.append("")

            # Второй банк/процессор в группе
            if bank_counter < num_arrays:
                bank_data = arrays[bank_counter]
                bank_counter += 1

                bank_pos = (base_x, base_y + 3)
                lines.append(f"@memory-bank at {bank_pos}")
                lines.append("")
                lines.append(
                    f"proc_g{group_idx}_1: @micro-processor at ({base_x + 1}, {base_y}) processor"
                )
                lines.append("    links")
                lines.append(f"        {bank_pos} as bank1")
                lines.append("    end")
                lines.append('    mlog = """')
                for idx, val in enumerate(bank_data):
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

    # Ячейка для обмена данными с контроллером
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

begin
    var memx = memxPARAM;
    var memy = memyPARAM;
    if memx == -1 then
        memx = @thisx + 2;
    end;
    if memy == -1 then
        memy = @thisy;
    end;

    ubind(@flare);
    flag(1);

    while true do
        if @unit == null then
            ubind(@flare);
            flag(1);
        end;

        var matrix = cell1[0];   // индекс матрицы (0 … NUM_ARRAYS-1)
        var byte   = cell1[1];   // индекс байта в матрице (0 … BYTES_PER_ARRAY-1)

        var bank_id = matrix + 1;               // каждый банк соответствует одной матрице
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

        // Читаем байт напрямую из банка
        var value = bank[byte];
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
    print("Generating test byte arrays...", file=sys.stderr)
    arrays = generate_arrays(NUM_ARRAYS, BYTES_PER_ARRAY)

    print(
        f"Generating schemacode for {NUM_ARRAYS} banks (each with {BYTES_PER_ARRAY} cells)...",
        file=sys.stderr,
    )
    schemacode = generate_schemacode(arrays, GROUPS_PER_COLUMN)

    output_file = "data_rom_1byte_per_cell.schemas"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(schemacode)
    print(f"Schemacode written to {output_file}", file=sys.stderr)


if __name__ == "__main__":
    main()
