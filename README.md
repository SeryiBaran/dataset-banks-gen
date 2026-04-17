# dataset-banks-gen

![](./screenshot.png)

[>> ОПИСАНИЕ ЛОГИКИ КОНТРОЛЛЕРА <<](./controller_docs.md)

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
