# dataset-banks-gen

![](./screenshot.png)

Всякое для "заправки" датасета с 8-битными значениями в банки памяти в Mindustry v7+.

Доки нет и не будет, смотреть код.

- Версия с упаковкой 6 8-битных чисел в ячейку - [здесь](./main.py)
- Версия с 1 матрицей на банку - [здесь](./main__simpliest.py)

[>> ОПИСАНИЕ ЛОГИКИ КОНТРОЛЛЕРА <<](./controller_docs.md)

---

Спасибо [iDupe](https://t.me/idupelife) за идею и помощь. Он создает нейросеть в Mindustry, ради которой и был затеян сей под-проект.

---

## Требования

- python
- uv
- java

## Генерация датасета

```
cd iDupe
uv sync
uv run ./main.py
cd ..
```

## Генерация схем

### С упаковкой

```
python .\main.py
java -jar .\mindcode.jar cs .\data_rom_with_controller.schemas
```

### Банка на матрицу

```
python .\main__simpliest.py
java -jar .\mindcode.jar cs .\data_rom_1byte_per_cell.schemas
```
