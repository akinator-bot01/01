# Android股票分析应用构建指南

本指南将帮助您将Python股票分析系统成功构建为Android APK应用。

## 📋 目录

1. [环境准备](#环境准备)
2. [依赖安装](#依赖安装)
3. [项目配置](#项目配置)
4. [构建APK](#构建apk)
5. [测试部署](#测试部署)
6. [常见问题](#常见问题)
7. [优化建议](#优化建议)

## 🛠️ 环境准备

### 系统要求

- **操作系统**: Linux (推荐 Ubuntu 18.04+) 或 macOS
- **Python**: 3.8-3.10 (推荐 3.9)
- **内存**: 至少 8GB RAM
- **存储**: 至少 20GB 可用空间
- **网络**: 稳定的互联网连接

### 必需软件

1. **Java Development Kit (JDK)**
   ```bash
   # Ubuntu/Debian
   sudo apt update
   sudo apt install openjdk-11-jdk
   
   # macOS (使用 Homebrew)
   brew install openjdk@11
   ```

2. **Android SDK**
   ```bash
   # 下载 Android Command Line Tools
   wget https://dl.google.com/android/repository/commandlinetools-linux-8512546_latest.zip
   unzip commandlinetools-linux-8512546_latest.zip
   
   # 设置环境变量
   export ANDROID_HOME=$HOME/Android/Sdk
   export PATH=$PATH:$ANDROID_HOME/cmdline-tools/latest/bin
   export PATH=$PATH:$ANDROID_HOME/platform-tools
   ```

3. **Android NDK**
   ```bash
   # 通过 sdkmanager 安装
   sdkmanager "ndk;21.4.7075529"
   export ANDROID_NDK_HOME=$ANDROID_HOME/ndk/21.4.7075529
   ```

4. **Python 虚拟环境**
   ```bash
   python3 -m venv stock_android_env
   source stock_android_env/bin/activate  # Linux/macOS
   # 或 stock_android_env\Scripts\activate  # Windows
   ```

## 📦 依赖安装

### 1. 安装 Buildozer

```bash
# 激活虚拟环境
source stock_android_env/bin/activate

# 安装 buildozer
pip install buildozer

# 安装其他构建依赖
pip install cython==0.29.33
pip install kivy kivymd
```

### 2. 安装系统依赖 (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install -y \
    python3-pip \
    build-essential \
    git \
    python3-dev \
    ffmpeg \
    libsdl2-dev \
    libsdl2-image-dev \
    libsdl2-mixer-dev \
    libsdl2-ttf-dev \
    libportmidi-dev \
    libswscale-dev \
    libavformat-dev \
    libavcodec-dev \
    zlib1g-dev \
    libgstreamer1.0 \
    gstreamer1.0-plugins-base \
    gstreamer1.0-plugins-good
```

### 3. 安装 Python 依赖

```bash
# 安装项目依赖
pip install -r requirements_android.txt
```

## ⚙️ 项目配置

### 1. 检查 buildozer.spec 配置

确保 `buildozer.spec` 文件中的以下配置正确：

```ini
[app]
title = 智能股票分析
package.name = stockanalyzer
package.domain = com.stockanalyzer

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,txt,md

version = 1.0
requirements = python3,kivy,kivymd,pandas,numpy,requests,sqlite3,baostock,akshare

[buildozer]
log_level = 2
```

### 2. 创建应用图标

将应用图标文件放置在正确位置：

```bash
# 创建图标目录
mkdir -p assets/images

# 复制图标文件 (推荐 512x512 PNG)
cp your_app_icon.png assets/images/icon.png
```

### 3. 验证文件结构

确保项目文件结构如下：

```
stock_android_project/
├── main_android.py              # 主应用文件
├── android_stock_analyzer.py    # Android分析器
├── android_data_manager.py      # 数据管理器
├── android_ui_components.py     # UI组件
├── android_launcher.py          # 启动器
├── buildozer.spec              # 构建配置
├── requirements_android.txt     # Python依赖
├── assets/
│   └── images/
│       └── icon.png            # 应用图标
└── README.md
```

## 🔨 构建APK

### 1. 初始化构建环境

```bash
# 进入项目目录
cd /path/to/stock_android_project

# 激活虚拟环境
source stock_android_env/bin/activate

# 初始化 buildozer (首次运行)
buildozer init
```

### 2. 构建调试版APK

```bash
# 构建调试版 (首次构建可能需要30-60分钟)
buildozer android debug
```

### 3. 构建发布版APK

```bash
# 生成密钥库 (仅首次)
keytool -genkey -v -keystore my-release-key.keystore -alias alias_name -keyalg RSA -keysize 2048 -validity 10000

# 构建发布版
buildozer android release
```

### 4. 监控构建过程

构建过程中可能出现的正常输出：

```
# 下载依赖
[INFO]:    Downloading ...
[INFO]:    Extracting ...

# 编译过程
[INFO]:    Building ...
[INFO]:    -> running python-for-android ...

# 打包APK
[INFO]:    -> running gradle ...
[INFO]:    -> APK generated successfully
```

## 📱 测试部署

### 1. 安装到设备

```bash
# 通过 ADB 安装 (需要启用开发者选项和USB调试)
adb install bin/stockanalyzer-1.0-debug.apk

# 或者直接复制APK文件到设备安装
cp bin/stockanalyzer-1.0-debug.apk /path/to/device/
```

### 2. 测试功能

在Android设备上测试以下功能：

- ✅ 应用启动和初始化
- ✅ 网络连接检查
- ✅ 股票搜索功能
- ✅ 数据缓存机制
- ✅ 界面响应性
- ✅ 权限请求
- ✅ 后台运行

### 3. 性能测试

```bash
# 查看应用性能
adb shell top | grep stockanalyzer

# 查看内存使用
adb shell dumpsys meminfo com.stockanalyzer.stockanalyzer

# 查看日志
adb logcat | grep python
```

## 🐛 常见问题

### 问题1: 构建失败 - NDK 版本不兼容

**错误信息:**
```
ERROR: NDK version not supported
```

**解决方案:**
```bash
# 安装指定版本的NDK
sdkmanager "ndk;21.4.7075529"
export ANDROID_NDK_HOME=$ANDROID_HOME/ndk/21.4.7075529
```

### 问题2: Python 模块导入失败

**错误信息:**
```
ModuleNotFoundError: No module named 'pandas'
```

**解决方案:**
1. 检查 `buildozer.spec` 中的 requirements
2. 确保所有依赖都在 `requirements_android.txt` 中
3. 清理构建缓存：`buildozer android clean`

### 问题3: APK 安装失败

**错误信息:**
```
FAILURE [INSTALL_FAILED_INSUFFICIENT_STORAGE]
```

**解决方案:**
1. 清理设备存储空间
2. 卸载旧版本应用
3. 检查APK文件完整性

### 问题4: 应用崩溃

**调试步骤:**
```bash
# 查看崩溃日志
adb logcat | grep -E "(python|kivy|stockanalyzer)"

# 查看详细错误
adb logcat *:E
```

### 问题5: 网络权限问题

**解决方案:**
在 `buildozer.spec` 中添加：
```ini
android.permissions = INTERNET,ACCESS_NETWORK_STATE,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
```

## 🚀 优化建议

### 1. 减小APK大小

```ini
# 在 buildozer.spec 中添加
android.gradle_dependencies = 
android.add_src = 
android.add_aars = 

# 排除不必要的文件
source.exclude_dirs = tests, bin, .git
source.exclude_patterns = *.pyc, *.pyo, *~, .DS_Store
```

### 2. 提升启动速度

- 使用异步加载
- 延迟初始化非关键组件
- 优化导入语句
- 使用缓存机制

### 3. 内存优化

```python
# 在代码中添加内存管理
import gc

def cleanup_memory():
    gc.collect()
    
# 定期调用清理函数
Clock.schedule_interval(lambda dt: cleanup_memory(), 300)  # 5分钟
```

### 4. 电池优化

- 减少后台任务
- 使用合理的刷新间隔
- 在应用暂停时停止网络请求

## 📋 发布清单

发布前检查清单：

- [ ] 所有功能正常工作
- [ ] 在多种设备上测试
- [ ] 检查权限请求
- [ ] 验证网络功能
- [ ] 测试离线模式
- [ ] 检查应用图标和名称
- [ ] 验证版本号
- [ ] 生成发布版APK
- [ ] 签名验证
- [ ] 文档更新

## 🔧 高级配置

### 自定义启动画面

在 `buildozer.spec` 中添加：
```ini
android.presplash_color = #FFFFFF
android.presplash_lottie = assets/animations/splash.json
```

### 多架构支持

```ini
android.archs = arm64-v8a, armeabi-v7a
```

### 自定义权限

```ini
android.permissions = INTERNET,ACCESS_NETWORK_STATE,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE,WAKE_LOCK
```

## 📞 技术支持

如果在构建过程中遇到问题，可以：

1. 查看 [Buildozer 官方文档](https://buildozer.readthedocs.io/)
2. 搜索 [Kivy 社区论坛](https://github.com/kivy/kivy/discussions)
3. 查看项目的 GitHub Issues
4. 联系开发团队

## 📝 更新日志

### v1.0.0 (2024-01-XX)
- 初始版本发布
- 支持股票搜索和分析
- Android 适配完成
- 基础UI组件实现

---

**注意**: 构建Android应用需要较长时间和足够的系统资源。首次构建建议在性能较好的机器上进行，并确保网络连接稳定。