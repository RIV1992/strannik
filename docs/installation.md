# Install one language · Установка

| Instructions | Folder |
|---|---|
| English | [skills/strannik](../skills/strannik/) |
| Русский | [locales/ru/skills/strannik](../locales/ru/skills/strannik/) |

Copy the entire chosen folder to the skills location supported by your agent. Keep the name `strannik`, including `SKILL.md`, `CHANGELOG.md`, `LICENSE` and all subfolders. A packaged ZIP already has one top-level folder. Check for an existing installation before copying over local changes.

Скопируйте папку `strannik` целиком в каталог навыков вашего помощника. Оставьте в ней `SKILL.md`, `CHANGELOG.md`, `LICENSE` и все вложенные папки. Обе версии вызываются как `$strannik`. Локализация задаёт язык инструкций, а язык результата выбираете вы. В готовом ZIP уже есть папка `strannik`. Перед заменой сохраните свои изменения.

Try [a sample task](../examples/tasks.md) and check that the host can read the referenced file. For chat-only use, paste [a short brief](portable-prompt.md). Web search, routing, file rendering and field observation require their own tools or evidence.

Расчёт времени можно повторить вручную. Для запуска скрипта нужны Python 3.11+ и база часовых поясов IANA, доступная модулю `zoneinfo`. При её отсутствии настройте системную базу или пакет `tzdata` в среде Python. Скрипт не обращается в сеть. Передавайте условные идентификаторы остановок.

For an offline arithmetic check, run this inside the installed folder with your own input conforming to the [plan format](../skills/strannik/references/route.md).

```sh
python3 scripts/check_day.py plan.json
```

If `zoneinfo` cannot find a time zone, provide a system IANA database or the Python `tzdata` package. No routing credentials or account are required for the calculator.
