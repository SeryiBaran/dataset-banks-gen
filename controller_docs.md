контроллер для версии без упаковки

```
#set syntax = strict;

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
```

псевдокод

```
строгий mindcode;

отмечаем для mindcode что подключена cell1;

в самом верху скрипта оставляем настройку memxPARAM = -1;
в самом верху скрипта оставляем настройку memyPARAM = -1;
в самом верху скрипта оставляем настройку GROUPS_PER_COLUMN, со значением из питон скрипта;

begin
    создаем переменную memx = memxPARAM;
    создаем переменную memy = memyPARAM;
    если memx == -1, отступаем от проца 2 тайла
    если memy == -1, просто берем thisY проца

    биндим вспышку
    помечаем как отныне нашу

    в бесконечном цикле 1:
        если юнит == null (помер, отвязался, хуй знает шо произошло), биндим и метим другого

        получаем индекс матрицы (0-9999) matrix из памяти контроллера (ячейка 0)
        получаем индекс байта в матрице (0-256) byte из памяти контроллера (ячейка 1)

        берем айдишник банки за номер матрицы (индекс матрицы + 1)
        вычисляем группу (группа из двух банок памяти)
        вычисляем bank offset в группе

        получаем колонку = (group_id \\ GROUPS_PER_COLUMN) * 2 + memx;
        получаем ряд = (group_id % GROUPS_PER_COLUMN) * 5 + memy;

        если банка вторая в группе (индекс 1), её корды = row + 3
        если банка первая в группе (индекс 0), её корды = row + 1

        объявляем переменную для хранения блока банки
        в бесконечном цикле 2:
            получаем юнитом доступ к банке по кордам
            если банка не null, знач юнит её нашел. Выходим из бесконечного цикла 2
            пиздуем к банке на расстояние 25 блоков
            в бесконечном цикле 3:
                ищем банку по кордам в радиусе 30 блоков
                нашли? покидаем бесконечный цикл 3
            end;
        end;

        читаем значение из банки по нндексу байта
        записываем в память контроллера
    end;
end;
```

для версии с упаковкой то же самое, просто вычисление нужной банки похитрее, и чтение значения из пзу не 1 инструкцией, а 5
