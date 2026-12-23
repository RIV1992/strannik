# Странник 0.3.0 · После сокращения

Убрали из прогулки мост и дальний берег. Перед ними остался абзац о мельнице. Что услышит человек, пока ещё стоит у развилки?

Обычная проверка покажет соседний абзац. В нём нет команды. Добавьте `--nearest` к `--joins`, чтобы увидеть последнюю сохранившуюся команду до пропуска и первую после него. В [учебном примере](../examples/after-edit.md) остаётся выход на север. В конце сокращённого пути второй команды нет.

```sh
python3 locales/ru/skills/strannik/scripts/read_guide.py route examples/shorten.json --skip cross --skip shed --joins --nearest
```

- Поля `before` и `after` сохраняют соседние разделы. Только в новом режиме появляются `nearest_before` и `nearest_after`. Если с этой стороны команд не осталось, значение равно `null`.
- Проверьте короткую версию отдельно. Сможет ли гость выбрать другую деталь или уйти, если ориентир скрыт?
- В оба пакета добавлен журнал изменений. Уточнили, как читать расчёт при опоздании на сеанс. Начало пропущено, но возможность позднего входа зависит от правил площадки.
- Расчёт времени не менялся. Программа не прокладывает обход. Перед выходом нужно перепроверить весь путь, карту, звук и доступность.

Выберите один архив по языку инструкции и распакуйте папку strannik целиком. [Установка](installation.md) · [Что проверено](../evaluations/after-edit.md)

## Strannik 0.3.0 · After the cut

The bridge and far bank have been cut from a walk. A story about the mill remains before the gap. What direction does a visitor at the fork still hear?

The regular check shows the adjacent story, which has no direction. Add `--nearest` to `--joins` to see the last surviving direction before the cut and the first one after it. In the [exercise](../examples/after-edit.md), the north exit remains and there is no further direction.

```sh
python3 skills/strannik/scripts/read_guide.py route examples/shorten.json --skip cross --skip shed --joins --nearest
```

- The original `before` and `after` fields keep their neighbouring sections. Only the new mode adds `nearest_before` and `nearest_after`. A `null` value means there is no surviving direction on that side.
- Read the short screen text by itself. Can the visitor choose another detail or leave if a landmark is hidden?
- Both packages include their own changelog. The instructions distinguish missing the start from being refused late admission.
- Timing calculations are unchanged. The reader does not plan a detour. Check the full route, map, audio and access before setting out.

Choose one language package and extract the entire strannik folder. [Installation](installation.md) · [Evaluation](../evaluations/after-edit.md)
