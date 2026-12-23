# After an edit · После правки

The following cases are fictional. Use the same evidence in both languages.
Все ситуации вымышлены. Для обоих языков используй одни и те же условия.

## Path · Путь

A visitor reaches the mill fork. First omit the activity only. Then keep the activity but cancel the trip across the water. Read the last visible direction in each version. The six-minute crossing survives the first edit only. In the second version the guest can leave on the north side. The selected view does not decide whether the directions make sense.

Гость дошёл до развилки у мельницы. Сначала убери только задание. Затем верни задание и отмени поход за канал. Прочти последнюю видимую команду в каждой версии. Шестиминутный переход остаётся только в первой. Во второй выход на северной стороне. Смысл указаний проверяет редактор.

Run from the repository root. Запусти из корня проекта.

```sh
python3 skills/strannik/scripts/read_guide.py route examples/shorten.json --skip look
python3 locales/ru/skills/strannik/scripts/read_guide.py route examples/shorten.json --skip cross --skip shed --joins --nearest
```

The adjacent story has no route cue. Compare `before` with `nearest_before` to find the previous direction.

В соседнем рассказе нет указания пути. Сравни `before` с `nearest_before`, чтобы найти предыдущую команду.

## Picture · Изображение

A photograph shows a handle and two rivets. Only the handle remains on the screen. Update the question, caption, audio and image description. Then restore the wide frame. Ask for the rivets only when both can be seen.

На полном снимке видны ручка и две заклёпки. На экране осталась ручка. Исправь вопрос, подпись, звук и описание, затем верни полный кадр. Проси сравнить заклёпки только там, где видны обе.

## Time · Время

Music starts at 14:00. The guest is ready at the door at 14:02. Consider an unknown policy, a strict start cutoff and late admission through 14:04 inclusive. The opening is missed in each case. Entry is respectively unknown, refused or possible for two more minutes.

Музыка начинается в 14:00. В 14:02 гость готов войти. По очереди проверь неизвестное правило, запрет после начала и допуск до 14:04 включительно. Начало пропущено во всех случаях. В первом надо уточнить допуск, во втором вход закрыт, в третьем остаются две минуты.

## Evidence · Связь между документами

Two ledgers mention a loom called Dawn. Can the caption identify it as the same loom? Repeat with a unique serial number in both records. A shared name alone is insufficient. A unique matching number supports identity but says nothing about who operated it.

В двух книгах записан станок «Заря». Можно ли в подписи назвать его тем самым станком? Повтори с уникальным заводским номером в обеих записях. Имени мало. Совпадающий уникальный номер связывает предмет, но не устанавливает, кто за ним работал.
