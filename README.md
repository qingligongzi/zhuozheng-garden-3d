# 中园四时 · 拙政园的四季

**[项目介绍](https://qingligongzi.github.io/zhuozheng-garden-3d/)　·　[进入 3D 漫游](https://qingligongzi.github.io/zhuozheng-garden-3d/walk/)　·　[四季短片](https://qingligongzi.github.io/zhuozheng-garden-3d/media/seasons.mp4)　·　[下载离线版和 Blender 工程](https://github.com/qingligongzi/zhuozheng-garden-3d/releases)**

[![梧竹幽居的月洞门 · 拙政园的四季](docs/media/cover.jpg)](https://qingligongzi.github.io/zhuozheng-garden-3d/)

从远香堂走向荷塘，穿过梧竹幽居，登上见山楼。这个项目把苏州拙政园中园做成可自由行走的三维场景。可以在梅雨、春日、盛夏、秋昏、初雪、蓝调和月夜之间切换，也可以沿预设路线看光线如何在建筑、树叶和水面之间变化。

An independent 3D interpretation of the central section of Suzhou’s Humble Administrator’s Garden. Explore seven lighting and weather presets in WebGL 2 or watch the 50.5-second seasonal film. The garden is an artistic reconstruction, not a surveyed model.

## 入园

推荐在电脑上使用支持 WebGL 2 和 DecompressionStream 的现代浏览器。首页提供 21 张实时取景图，进入三维场景时按需载入约 70 MB 资源。选择「省电」可降低负载。

| 操作 | 控制 |
|---|---|
| 行走、环视 | WASD 或左摇杆，拖动画面转身 |
| 地图、回堂 | M、R |
| 七境切换、风力变化 | 方括号键、英文逗号 |
| 取景、拍照 | H 隐藏界面，空格拍照 |

## 本地运行

仓库包含已构建的静态网站。直接在仓库根目录运行以下命令，在浏览器打开 <http://127.0.0.1:8035/>。部署使用 main 分支的 docs 目录。网页版本依赖相对路径加载资源，请通过 HTTP 访问。

```sh
python3 serve.py
```

开发和离线打包需要 Node.js 22+ 与 npm。无需本地 Blender 或独立 GPU 即可构建网页。

```sh
npm ci
npm test
npm run build
npm run offline
```

- 路线测试检查环池、西岸、见山楼书斋和香洲茶室四条导览、楼梯和 34 个取景点的连通性。它不覆盖所有自由移动和碰撞组合。
- build 更新 [docs/walk/index.html](docs/walk/index.html)，使用仓库内预计算的场景资源。
- offline 生成约 95 MB 的单文件 dist/Zhongyuan.html，可直接打开。离线版只含漫游和沿途影集。
- [建模、光照和短片制作说明](BUILD.md) 包括 Blender 构件库、几何导出、GPU 拍摄与合成步骤。

## 四季短片

| 春 · 远香堂 | 夏 · 荷间 | 秋 · 香洲 | 冬 · 荷风四面亭 |
|---|---|---|---|
| ![春](docs/media/spring.jpg) | ![夏](docs/media/summer.jpg) | ![秋](docs/media/autumn.jpg) | ![冬](docs/media/winter.jpg) |
| 00:00 | 00:15 | 00:25 | 00:35 |

十个镜头，1920 × 1080，24 fps。公开版本保留鸟鸣、风声与水声。实景资料仅作观察参考，封面由首个镜头经 AI 辅助设计。

## 项目结构

| 目录 | 内容 |
|---|---|
| [viewer](viewer) | Three.js 漫游、相机、着色器、风场、光照探针与导览测试 |
| [model](model) | Blender 构件库、Python 场景生成脚本、C++ 光照预计算与原始贴图 |
| [film](film) | 从漫游场景提取几何与材质、ModernGL 离屏拍摄、FFmpeg 转场和字幕 |
| [docs](docs) | 介绍页、四季短片、影集与可直接部署的 WebGL 版本 |

## 范围与来源

本项目专注中园，建筑尺度、园路、室内陈设和季节植被含创作推定。水面和间接光是实时近似。本站与园方无隶属关系，不用于导览测绘。详见[参考资料与许可说明](CREDITS.md)。
