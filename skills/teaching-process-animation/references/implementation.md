# 场景接口与导出

## 初始化
`python <skill>/scripts/init_project.py <project>`

项目的 `index.html` 可双击打开，库为本地文件。示例是物料检测与分拣，不是强制场景。编辑 `scene.js` 和 `project.js`。

公共接口：
- `window.renderAt(t)`：任意秒定位，可返回Promise。
- `window.animationReady`：模型、字体、贴图准备完成后为true。
- `window.animationSpec`：duration/fps/width/height。
- `?capture=1`：停止自动播放并隐藏工具。

通用 `TeachingAnimation` 接收 update(t)、render(t,stage)、anchor(stage)。业务动作由场景实现，组件只管时间与特写外壳。镜头start/end和设备动作时刻可分别定义。

## 渲染约束
- 用确定性种子；粒子位置根据当前时间推导，不逐帧 +=。
- 时间回退时所有灯、门、人物等必须复原。
- 动画对象的材质应独立；不要用“emissiveIntensity大于0”筛选LED，许多普通材质该属性默认也为1。
- 多个SVG的渐变/滤镜ID应唯一。
- 捕获包含DOM名称和特写的整个画面，不只录主WebGL canvas。
- 标签用textContent；按实际分辨率检查字号和边界。
- 素材本地化、许可可查，不把个人桌面路径写进模板。

## 捕获和编码
```text
python -m http.server 8890 --bind 127.0.0.1 --directory <project>
python <skill>/scripts/capture_frames.py --url http://127.0.0.1:8890/index.html --source-root <project> --output <project>/rendered --duration 12 --fps 30 --width 1920 --height 1080 --browser msedge
python <skill>/scripts/encode_video.py --capture <project>/rendered/capture.json --output <project>/lesson.mp4
```

捕获脚本优先本机playwright-cli，否则通过npx调用。采用独立会话；若宿主有受管理浏览器约束，应遵守约束，必要时按接口手动捕获，不绕过工具限制。

断点续作加 --resume，核对源文件摘要和渲染参数。源变了应创建新输出目录。输出目录位于source-root内部时自动排除它。脚本输出capture.json，记录输入、预期帧数和参数。默认PNG避免重复有损压缩。

duration×fps必须为整数，采样为frame/fps，最后一段应留稳定结束画面。编码器从PATH或imageio_ffmpeg查找FFmpeg，也支持--ffmpeg。默认H.264、yuv420p、BT.709，可选AAC音轨，完成后解码检查。
