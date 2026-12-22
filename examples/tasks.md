# Try Strannik · Примеры

All places and times below are fictional. Use the same input in either language.

## One detail

> Write one paragraph for a guest standing in a safe square. The old plan marks a loading bay against the river. Today's wall hides the water. Start at the arch. Leave the guest something to look for at the bridge. Do not invent who built the wall.

> С площади видна арка. На старом плане к ней вплотную подходит река. Сейчас воду закрывает стена. Напиши абзац для прогулки и оставь человеку одну вещь, которую он сможет заметить у моста. Кто построил стену, неизвестно.

Look for a visible cue and a supported comparison. Avoid a fabricated motive or a guaranteed view.

## Can we make the screening?

From the repository root, run either copy with the [example plan](day.json).

```sh
python3 skills/strannik/scripts/check_day.py examples/day.json
python3 locales/ru/skills/strannik/scripts/check_day.py examples/day.json
```

With a two-minute queue, arrival is 10:23 and readiness is 10:29. The fixed 10:30 screening leaves one minute on entry. The visit ends at 10:50 and the outside break ends at 10:55. An exit margin of ten minutes cannot be spent on entry.

Change only `queue` in a copy. At 3, entry margin is zero. At 4 the session is missed. With `null`, the result is incomplete. With a negative duration, the input is invalid. The test in [test_release.py](../tests/test_release.py) runs these cases without editing the original.

## When the story survives a cut

> Я пропустил первый день. Во второй день из-за дождя закрыт двор с аркой. В крытом зале есть подлинный план набережной, на нём отмечены два проезда. Напиши самостоятельное начало. Не обещай, что со стороны зала видна река.

A possible opening follows.

> Найдите реку на плане. Она подходит так близко к мастерской, что между водой и стеной едва поместится кончик карандаша. А теперь посмотрите, сколько проездов отмечено на этой короткой стене.

## One change, several copies

> The step-free entrance closes tomorrow. The alternative has steps. The itinerary promises step-free travel to a required stop. Audit the English leaflet, Russian audio, downloadable map and guide's briefing. What has to change before guests set out?

A sound answer withdraws the affected promise, preserves the evidence and the booking, identifies affected copies and asks for a checked step-free path all the way to the activity. It gives the guest a useful safe choice at the previous stop.
