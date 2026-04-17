def parse_file_to_array(file_path):
    result = []
    with open(file_path, "r") as f:
        for line in f:
            line = line.strip()
            if line:  # пропускаем пустые строки
                numbers = [int(x) for x in line.split()]
                result.append(numbers)
    return result
