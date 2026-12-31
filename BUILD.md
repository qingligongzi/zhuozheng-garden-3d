# 从建模到漫游

## 网页与离线版

直接在仓库根目录执行 `python3 serve.py`，访问 <http://127.0.0.1:8035/>。服务仅绑定本机，支持按字节读取视频，点击季节即可跳转。按 Ctrl+C 停止。部署时发布整个 `docs/`，保留子目录结构和文件名大小写。

要改动漫游代码，请准备 Node.js 22 或更高版本与 npm，在仓库根目录运行以下命令。

```sh
npm ci
npm test
npm run build
npm run offline
```

- 网页版入口是 `docs/walk/index.html`，资源在 `docs/walk/assets/` 等相邻目录。二进制文件内部已做 gzip 压缩，请原样托管，由前端解压。
- 单文件版输出到 `dist/Zhongyuan.html`。可直接打开，仅包括三维场景和取景影集。分发时请同时保留 [Three.js 许可](viewer/THREE-LICENSE.txt)和[来源说明](CREDITS.md)。
- `TRACE=1 npm test` 会把四条路线写入 `model/`，方便对照新的几何检查通行区域。测试覆盖导览路径、两处楼梯和 34 个取景点。

## Blender 工程与预计算

只想编辑现有场景，可从 [Releases](https://github.com/qingligongzi/zhuozheng-garden-3d/releases) 下载 Blender 包，解压后打开 Zhongyuan.blend。浏览器中的动态天气和水面着色器在 viewer 目录单独实现。

要从构件重新生成场景，建议在新的工作副本中使用独立 Python 3.13 环境和 C++17 编译器。以下命令使用 macOS 或 Linux 的 shell，先从仓库根目录开始。请将 HAN_FONT 设置到本机支持简体中文的字体文件。macOS 如有宋体可省略该变量。

```sh
python3 -m pip install bpy==5.3.1 numpy scipy opencv-python-headless
cd model
# export HAN_FONT=/path/to/NotoSerifCJKsc-Regular.otf
python3 model.py
python3 export.py
sh bake.sh
python3 detail.py
c++ -std=c++17 -O2 scatter.cpp -o scatter
./scatter
python3 field.py
python3 validate.py
```

model.py 读取 Wuzhu_core.blend、maps、raw 和场景脚本，写入 Zhongyuan.blend。请先备份同名工程。如果已经将发布包中的工程放在 model 目录，可跳过 model.py，从 export.py 开始。几何导出和光照预计算会占用较多内存与磁盘，已有网页资源可直接用于前端开发。

检查通过后，如需替换网页中的预计算数据，在 model 目录继续执行。贴图名称或材质有变化时，请同步维护网页中的纹理文件与 assets/maps.json。

```sh
for f in scans climate mesh detail field light
do
  cp "$f.gz" "../docs/walk/assets/$f.bin"
done
cp mesh.json scans.json petal.json lotus.json poses.json ../docs/walk/assets/
cd ..
npm test
npm run build
```

## 拍摄四季短片

先在仓库根目录完成 npm ci，再准备独立拍摄目录。此步骤只提取几何与材质。

```sh
npm run film
cd film/bundle
node scene.cjs
python3 ../../model/validate.py
```

将完整 bundle 目录连同隐藏文件和上一级的 finish.py 按原结构复制到 NVIDIA GPU 环境。需要 Linux、EGL、OpenGL 4.3 以及支持 hevc_nvenc 和 libx264 的 FFmpeg。先用 `ffmpeg -encoders` 检查编码器。设置 HAN_FONT 后在 bundle 中执行以下命令。

```sh
python3 -m pip install numpy Pillow moderngl glcontext
python3 film.py preview
python3 film.py all
python3 ../finish.py
```

先检查 rush.jpg，再决定是否拍摄全部十个镜头。finish.py 在 renders 中输出带题字和无题字两份静音视频。可从已发布的自然声版保留环境音。如果仍使用相同的镜头节奏，在仓库的 film/bundle 目录中执行以下命令即可复用音轨。

```sh
ffmpeg -i renders/FourSeasons.mp4 -i ../../docs/media/seasons.mp4 \
  -map 0:v:0 -map 1:a:0 -c copy -movflags +faststart renders/FourSeasons_Nature.mp4
```
