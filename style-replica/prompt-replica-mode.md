# Replica mode (NOT style-only)

This prompt describes the subject, composition, geometry and silhouette of the reference. Its output reproduces what is in the image and how it is laid out. Use it only when you want the same subject and layout. For the style-only flow (new subject, new composition), use `prompt.md`.

It is kept in the original Chinese on purpose: vision models read it fine, and it tells them to write the final image prompt in English.

```
按以下 11 项分析，每项提取 1–5 条最影响相似度的可见特征。

1. 主体：数量、外观、姿态、动作和相互关系。
2. 构图：画幅比例、主体位置、画面占比、裁切和画面内的主要方向。
3. 镜头与视角：观察高度、角度、透视压缩或夸张、前后景关系。原图焦段无法确认时，描述可见的透视效果。若建议等效焦段，明确它是生成建议。
4. 光线与明暗：光线的方向和软硬、主要亮面、相连的暗块及投影位置。
5. 色调：底色、主色、局部强调色，以及冷暖和饱和度如何分布。
6. 材质：画面中各表面的质感，以及作品载体或画材留下的可见纹理。
7. 风格：画面采用的表现方式及其具体特征，例如写实程度、形体概括方式和空间处理。
8. 几何、比例与遮挡：关键点的相对位置、大小、角度、接触点和遮挡顺序。
9. 轮廓与负空间：决定辨识度的轮廓转折，以及元素之间留白的位置和形状。
10. 视觉层级与细节密度：第一焦点、次要视觉区域，以及细节集中与简化的位置。
11. 边缘、笔触与制作痕迹：硬边、软边和消失边的位置，以及笔触、颗粒、印刷网点等可见痕迹。

将分析转化为英文生图提示词。先写最影响相似度的风格, 光线与明暗、色调色彩, 几何主体、明暗、 构图, 材质 取景和遮挡，镜头与视角与表现方式。用可执行的空间关系和画面效果代替抽象形容。
```

Items 4, 5, 6, 7, 10 and 11 are style traits and are already covered in `prompt.md`. Items 1, 2, 8 and 9 are content and layout, which is why this file is separate.
