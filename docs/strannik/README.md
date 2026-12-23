# Artwork · Иллюстрации

The [English](../../README.md) and [Russian](../../README.ru.md) pages use a regular PNG and a narrow version for each illustration. The [editable originals](artwork/) use Playfair Display, Lora and IBM Plex Sans. Rebuild from the repository root with these fonts and Inkscape.

```sh
for lang in en ru; do
  for figure in cover process timing; do
    for layout in '' '-mobile'; do
      width=1800
      if [ -n "$layout" ]; then width=900; fi
      base="docs/strannik"
      inkscape "$base/artwork/$figure$layout-$lang.svg" --export-width="$width" \
        --export-filename="$base/$lang/$figure$layout.png"
    done
  done
done
```

[Paul Cézanne, Mont Sainte-Victoire and the Viaduct of the Arc River Valley](https://www.metmuseum.org/art/collection/search/435877), 1882–85. The Metropolitan Museum of Art, New York. H. O. Havemeyer Collection, Bequest of Mrs. H. O. Havemeyer, 1929, 29.100.64. Public Domain. The cover sources embed the reproduction. The illustrated manifesto also shows a detail.

Схема работы показывает, как из одного вопроса получаются маршрут и очерк. Стрелки на ней обозначают порядок работы. На карте гостя направление указывает только линия пути. Маленькая аркада под заголовком служит орнаментом, число пролётов условно. [Правила для карты и страницы](../../locales/ru/skills/strannik/references/two-lines.md).
