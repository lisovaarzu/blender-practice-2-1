# Алый лотос — будуар китайской императрицы

Утверждённая диорама практики 2.3. Отдельная ветка `scarlet-lotus-final`; предыдущие работы и ветки сохранены. DOCX по указанию автора не создавался.

## Скачать итоговую сцену

Обновление автономного экспорта: BLEND **555,3 МиБ**, FBX **123,6 МиБ**. Исходные файлы — 580,1 и 151,2 МиБ соответственно; старый FBX не содержал текстур. Новые рендеры/скриншоты/отчёты/архивы для обновления не создавались.

Экспорт FBX: BaseColor JPEG quality 94 без цветовой субдискретизации; технические изображения 8-битные PNG, разрешение 2048²/4096² сохранено. Исходные высококачественные карты в BLEND не заменены. Удалена только служебная PhotoUV из FBX, Tangent/Bitangent вычисляются штатно из UV, массивы FBX сжаты lossless zlib level 9.

- [Scarlet_Lotus_Optimized.blend — оптимизированный BLEND, исходные карты упакованы](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/Scarlet_Lotus_Optimized.blend)
- [Scarlet_Lotus_Optimized_Embedded.fbx — автономный FBX со встроенными текстурами](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/Scarlet_Lotus_Optimized_Embedded.fbx)
- [Дополнительный комплект Substance Painter](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/Substance_Painter_Ready.zip)
- [Полный указатель прямых загрузок](Download_Index.md)

Для оптимизированного BLEND достаточно скачать один файл: 127 файловых изображений упакованы. В нём сохранены исходное разрешение и качество карт; изменена только геометрия дракона и локально перенесена его Normal. Внутри 16 камер, 22 источника света, сцены общих ракурсов, крупных планов и нейтральных материалов.

Для **Scarlet_Lotus_Optimized_Embedded.fbx** достаточно скачать один FBX и выполнить обычный File → Import → FBX. Дополнительные папки, скрипты, архивы и ручное подключение материалов не нужны. Проверено в пустом Blender, из папки с одним FBX, без поиска карт: 68 изображений встроены и читаются, 0 потерянных карт. В FBX детали объединены по 16 коллекциям для уменьшения служебных данных; в BLEND сохранены 2 223 отдельных объекта.

Исходная высокополигональная версия сохранена: [Scarlet_Lotus_Final.blend](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/Scarlet_Lotus_Final.blend). Прежний Scarlet_Lotus_Final.fbx с внешними картами также оставлен для совместимости; для автономного импорта используйте новый файл с суффиксом **Optimized_Embedded**.

Крупные файлы хранятся стандартным Git LFS. Ссылки ниже ведут на фактическое бинарное содержимое, а не на текстовые указатели. Через Git используйте `git lfs install` и клонируйте ветку `scarlet-lotus-final`. Для разовой загрузки установка Git LFS не нужна: достаточно прямых ссылок.

## Исходные PBR-наборы по коллекциям (для нового автономного FBX скачивать не требуется)

| Набор | Загрузка | Размер |
|---|---|---|
| 01_Architecture | [ZIP](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/PBR_Packages/PBR_01_Architecture.zip) | 176.6 МиБ |
| 02_Carved_Cabinet | [ZIP](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/PBR_Packages/PBR_02_Carved_Cabinet.zip) | 55.5 МиБ |
| 03_Three_Fold_Screen | [ZIP](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/PBR_Packages/PBR_03_Three_Fold_Screen.zip) | 52.6 МиБ |
| 04_Rug_And_Pouf | [ZIP](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/PBR_Packages/PBR_04_Rug_And_Pouf.zip) | 31.6 МиБ |
| 05_Dragon_Pedestal | [ZIP](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/PBR_Packages/PBR_05_Dragon_Pedestal.zip) | 59.7 МиБ |
| 06_Vanity_Cosmetics | [ZIP](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/PBR_Packages/PBR_06_Vanity_Cosmetics.zip) | 38.5 МиБ |
| 07_Porcelain_And_Blossoms | [ZIP](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/PBR_Packages/PBR_07_Porcelain_And_Blossoms.zip) | 29.1 МиБ |
| 08_Jewellery_Casket_And_Fan | [ZIP](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/PBR_Packages/PBR_08_Jewellery_Casket_And_Fan.zip) | 82.2 МиБ |
| 09_Personal_Boxes_And_Jade | [ZIP](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/PBR_Packages/PBR_09_Personal_Boxes_And_Jade.zip) | 25.9 МиБ |
| 10_Lotus_Wall_Scroll | [ZIP](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/PBR_Packages/PBR_10_Lotus_Wall_Scroll.zip) | 11.5 МиБ |
| 11_Chinese_Lanterns | [ZIP](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/PBR_Packages/PBR_11_Chinese_Lanterns.zip) | 49.2 МиБ |
| A_Vanity_Rebuilt | [ZIP](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/PBR_Packages/PBR_A_Vanity_Rebuilt.zip) | 70.6 МиБ |
| B_Mirror_Rebuilt | [ZIP](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/PBR_Packages/PBR_B_Mirror_Rebuilt.zip) | 95.9 МиБ |
| C_Curtains_Rebuilt | [ZIP](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/PBR_Packages/PBR_C_Curtains_Rebuilt.zip) | 45.9 МиБ |
| D_Gown_Rebuilt | [ZIP](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/PBR_Packages/PBR_D_Gown_Rebuilt.zip) | 160.5 МиБ |
| E_Dragon_Replacement | [ZIP](https://media.githubusercontent.com/media/lisovaarzu/blender-practice-2-1/scarlet-lotus-final/Scarlet_Lotus/PBR_Packages/PBR_E_Dragon_Replacement.zip) | 34.9 МиБ |

Все ZIP распаковываются в `Baked_PBR/<коллекция>`. Материалы атласные: Base Color sRGB, Normal OpenGL и остальные данные Non-Color. Технические карты 16-битные. Архитектура/платье 4096², остальные 2048². Отдельные каналы сохранены для прозрачности, лака, IOR, свечения и sheen.

## Обычные файлы в этой ветке

- [Подробное применение восьми материалов](Material_Application_RU.txt): источник, реальный предмет, операции, имена карт/шейдеров, точные объекты/части, добавленные эффекты.
- [Техническая проверка](Technical_Check.txt), [реальное открытие упакованного BLEND](Checks/Final_Packed_Reopen_Check.json), [финальный FBX](Checks/Final_FBX_Check.json).
- [Камеры и свет](Cameras_And_Lighting_RU.txt), [SHA256](SHA256SUMS.txt).
- [Исходные фотографии](Source_Photos/), [8 тайловых наборов](Textures/), [многослойные PSD](Layered_PSD/), [стадии и 3×3](Texture_Process/).
- [Рендеры и сравнения до/после](Renders/), [логи и статистика](Checks/), [реальные рабочие скрипты](Processing_Scripts/).

## Фактически выполнено

Все восемь фотографий использованы как основа материалов. Операции Python/Pillow/NumPy/SciPy, PSD ImageMagick; Photoshop не запускался. Финальные эффекты геометрически обусловлены: кривизна сетки и реальный AO управляют потёртостями краёв, загрязнением углублений, редкими царапинами, повреждением покрытия и вариацией шероховатости. Они запечены в карты и не зависят от процедурного графа при переносе FBX.

Substance Painter в окружении недоступен и не использовался. Комплект из трёх уже текстурированных объектов, mesh maps/ID/масок и инструкции прилагается для дополнительного подтверждения именно этой программы, если оно потребуется преподавателю. SPP не заявляется.

Бюджет исходной версии: **1 790 062 треугольника**. Оптимизированная версия: **1 166 061**, 2 223 отдельных объекта комнаты в BLEND. Дракон: 800 000 → 175 999; остальные модели не упрощались. Локально запечена только Normal дракона с сохранением UV, вся комната повторно не запекалась. Существующие технические таблицы ниже относятся к сохранённой исходной высокополигональной версии. Проверка открыто перечисляет замечания топологии; не заявляется, что сетка прошла несуществующий глобальный аудит пересечений.

Готовые изображения — настоящие Cycles-рендеры, подавление шума официальным OIDN с настоящими guides. Для публикации новые рендеры/скриншоты не делались.

Статуэтка дракона — разрешённый CC0 ассет Grab3D, AI-assisted происхождение раскрыто в [лицензии](Licenses/Dragon_CC0.txt).

![Общие ракурсы](Renders/General_Views_Overview.jpg)

![Столик](Renders/04_Vanity.png)
