# Windows平台Android APK构建指南

## 问题说明

Buildozer工具主要为Linux/macOS平台设计，在Windows上直接安装可能会遇到兼容性问题。以下提供几种在Windows上构建Android APK的解决方案。

## 🔧 解决方案

### 方案一：使用WSL2（推荐）

#### 1. 安装WSL2
```powershell
# 在管理员PowerShell中运行
wsl --install
# 重启电脑后安装Ubuntu
wsl --install -d Ubuntu
```

#### 2. 在WSL2中设置环境
```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装Python和pip
sudo apt install python3 python3-pip python3-venv -y

# 安装Java JDK
sudo apt install openjdk-11-jdk -y

# 安装构建工具
sudo apt install build-essential git unzip -y

# 安装buildozer
pip3 install buildozer

# 安装Cython
pip3 install cython
```

#### 3. 复制项目到WSL2
```bash
# 在WSL2中创建项目目录
mkdir -p ~/android_projects
cd ~/android_projects

# 从Windows复制文件（假设Windows项目在D盘）
cp -r /mnt/d/新项目/股票数据安卓/股票数据安卓01/* .

# 安装Python依赖
pip3 install -r requirements_android.txt
```

#### 4. 构建APK
```bash
# 初始化buildozer（如果需要）
buildozer init

# 构建debug版本
buildozer android debug

# 构建完成后，APK文件在bin/目录下
ls bin/
```

### 方案二：使用Docker

#### 1. 安装Docker Desktop
从官网下载并安装Docker Desktop for Windows

#### 2. 创建Dockerfile
```dockerfile
# 创建文件：Dockerfile
FROM ubuntu:20.04

# 设置环境变量
ENV DEBIAN_FRONTEND=noninteractive
ENV ANDROID_HOME=/opt/android-sdk
ENV PATH=$PATH:$ANDROID_HOME/tools:$ANDROID_HOME/platform-tools

# 安装基础工具
RUN apt-get update && apt-get install -y \
    python3 python3-pip python3-venv \
    openjdk-11-jdk \
    build-essential git unzip wget curl \
    && rm -rf /var/lib/apt/lists/*

# 安装buildozer和依赖
RUN pip3 install buildozer cython

# 设置工作目录
WORKDIR /app

# 复制项目文件
COPY . /app/

# 安装Python依赖
RUN pip3 install -r requirements_android.txt

# 构建命令
CMD ["buildozer", "android", "debug"]
```

#### 3. 构建Docker镜像并运行
```powershell
# 在项目目录下构建镜像
docker build -t stock-android-app .

# 运行容器构建APK
docker run -v ${PWD}/bin:/app/bin stock-android-app
```

### 方案三：使用GitHub Actions（云构建）

#### 1. 创建GitHub仓库
将项目上传到GitHub

#### 2. 创建工作流文件
```yaml
# .github/workflows/build-android.yml
name: Build Android APK

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  build:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install buildozer cython
        pip install -r requirements_android.txt
    
    - name: Build APK
      run: |
        buildozer android debug
    
    - name: Upload APK
      uses: actions/upload-artifact@v3
      with:
        name: android-apk
        path: bin/*.apk
```

### 方案四：使用Python-for-Android（高级用户）

```bash
# 安装python-for-android
pip install python-for-android

# 创建发行版
p4a create --private . --package=com.stockanalysis.app --name="Stock Analysis" --version=1.0 --bootstrap=sdl2 --requirements=python3,kivy,kivymd,pandas,numpy

# 构建APK
p4a apk --private . --package=com.stockanalysis.app --name="Stock Analysis" --version=1.0 --bootstrap=sdl2 --requirements=python3,kivy,kivymd,pandas,numpy
```

## 🚀 推荐流程

### 对于初学者
1. 使用**方案一（WSL2）**，这是最稳定和兼容的方法
2. 按照步骤安装WSL2和必要工具
3. 在WSL2环境中构建APK

### 对于有经验的开发者
1. 使用**方案二（Docker）**，可以确保环境一致性
2. 或使用**方案三（GitHub Actions）**进行云构建

## 📱 测试APK

构建完成后，可以通过以下方式测试：

```bash
# 连接Android设备并启用USB调试
adb devices

# 安装APK
adb install bin/stockanalysis-1.0-debug.apk

# 或者直接部署
buildozer android deploy
```

## 🔍 故障排除

### 常见问题

1. **Java版本问题**
   ```bash
   # 检查Java版本
   java -version
   # 应该是Java 8或11
   ```

2. **Android SDK问题**
   ```bash
   # buildozer会自动下载SDK，但可能需要手动接受许可
   buildozer android debug -v
   ```

3. **依赖问题**
   ```bash
   # 清理并重新构建
   buildozer android clean
   buildozer android debug
   ```

4. **权限问题**
   ```bash
   # 确保有执行权限
   chmod +x buildozer.spec
   ```

## 📋 构建配置优化

在`buildozer.spec`中可以调整以下设置：

```ini
# 减少APK大小
android.add_src = 
android.gradle_dependencies = 

# 优化性能
android.add_compile_options = 
android.add_gradle_repositories = 

# 设置图标和启动画面
icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/presplash.png
```

## 🎯 最终建议

由于Windows平台的限制，建议：

1. **开发阶段**：在Windows上使用Python直接运行和测试
2. **构建阶段**：使用WSL2或Docker进行APK构建
3. **发布阶段**：使用GitHub Actions进行自动化构建

这样可以充分利用Windows的开发便利性，同时确保Android构建的兼容性。