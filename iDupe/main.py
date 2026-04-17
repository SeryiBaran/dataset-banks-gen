from sklearn.datasets import fetch_openml
from PIL import Image
import numpy as np

mnist = fetch_openml('mnist_784', version=1, as_frame=False, parser='auto')
x = mnist.data
t = mnist.target

um = set()
dataset = []

for i in range(len(x)):
    matrix = Image.fromarray(x[i].reshape(28, 28).astype(np.uint8))
    resized_matrix = matrix.resize((16, 16), Image.LANCZOS)
    img_bin = (np.array(resized_matrix) > 128).astype(np.uint8).flatten()
    matrix_tuple = tuple(img_bin)

    if matrix_tuple not in um:
        um.add(matrix_tuple)
        label_int = int(t[i])
        row = np.append(img_bin, label_int)
        dataset.append(row)

    if len(dataset) == 10000:
        break

np.savetxt('mnist_16x16_with_labels.txt', dataset, fmt='%d')
