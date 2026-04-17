def generate_arrays(num: int, size: int):
    arrays = []
    for _ in range(num):
        arr = [_ % 256 for _ in range(size)]
        arrays.append(arr)
    return arrays


print(generate_arrays(1, 257)[0][256])
