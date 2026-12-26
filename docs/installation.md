# Install Strannik

Choose one version of the instructions. Both use `$strannik`, and either can write the guide in the language you request.

| Instructions | Folder |
|---|---|
| English | [skills/strannik](../skills/strannik/) |
| Russian | [locales/ru/skills/strannik](../locales/ru/skills/strannik/) |

Download the [English or Russian ZIP](https://github.com/RIV1992/strannik/releases/latest) or choose a source folder above. Copy the whole `strannik` folder into your assistant’s skills directory. If you downloaded a packaged ZIP, extract it first. You’ll find one folder at the top level. Keep its name, `SKILL.md`, `CHANGELOG.md`, `LICENSE` and all subfolders. Save any local changes before replacing an older copy.

Try a [sample request](../examples/tasks.md) and check that your assistant can open the reference it needs. In a regular chat, paste the [short brief](portable-prompt.md). Your assistant needs separate tools to search the web, find routes or render files. Check conditions on the ground before you take guests out.

## Check the time

You can do the arithmetic by hand. To use the optional script, install Python 3.11 or later and make sure `zoneinfo` can read IANA time zone data. Use your system database or install the Python `tzdata` package.

Prepare a file in the [plan format](../skills/strannik/references/route.md) with fictional stop identifiers. Run this command from the installed folder.

```sh
python3 scripts/check_day.py plan.json
```

The calculator works offline with the times you provide. It doesn’t need a routing account.

<details>
<summary>Installation in Russian</summary>

Скопируйте папку `strannik` целиком в каталог навыков вашего помощника. Оставьте в ней `SKILL.md`, `CHANGELOG.md`, `LICENSE` и все вложенные папки. Обе версии вызываются как `$strannik`. Локализация задаёт язык инструкций, а язык результата выбираете вы. В готовом ZIP уже есть папка `strannik`. Перед заменой сохраните свои изменения.

Расчёт времени можно повторить вручную. Для запуска скрипта нужны Python 3.11+ и база часовых поясов IANA, доступная модулю `zoneinfo`. При её отсутствии настройте системную базу или пакет `tzdata` в среде Python. Скрипт не обращается в сеть. Передавайте условные идентификаторы остановок.

</details>
