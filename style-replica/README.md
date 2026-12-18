# style-replica
Replaces the old 1:1 "image-replica" flow. Only the style is copied; the original image, its objects and its composition are never reused.

| Old image-replica | style-replica |
|---|---|
| Reference image drives generation | Reference image is used only to write a style description; generator sees text only |
| Keep composition, framing, mirror direction, props, background | Composition is chosen fresh; nothing from the content is kept |
| Swap only face/clothes/objects, lock everything else | No objects at all from the original |
| 13 categories incl. composition, subject, props | 8 style groups only |
| analyze.py checks left-right brightness, face region, etc. | analyze.py checks style metrics and fails if the output looks like a copy or mirror of the reference |
