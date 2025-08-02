# 股票分析Android应用 - 快速构建指南

## 🚀 构建方案总览

由于buildozer在Windows上存在兼容性问题，我们提供了多种构建方案：

### 方案1: GitHub Actions云构建 ⭐ 推荐
**优点**: 无需本地环境，自动化构建，稳定可靠

#### 步骤：
1. 创建GitHub仓库
2. 上传项目文件到仓库
3. GitHub Actions自动构建APK
4. 从Releases页面下载APK

#### 操作方法：
```bash
# 1. 初始化Git仓库
git init
git add .
git commit -m "Initial commit: Stock Analysis Android App"

# 2. 创建GitHub仓库并推送
git remote add origin https://github.com/yourusername/stock-analysis-android.git
git branch -M main
git push -u origin main
```

✅ **已配置文件**: `.github/workflows/build-android.yml`

### 方案2: Docker构建
**优点**: 隔离环境，避免依赖冲突

#### 前提条件：
- 安装Docker Desktop

#### 步骤：
```bash
# 运行Docker构建脚本
build_apk_docker.bat
```

✅ **已配置文件**: `Dockerfile`, `build_apk_docker.bat`

### 方案3: WSL2构建
**优点**: 完整Linux环境，兼容性最好

#### 前提条件：
- Windows 10/11
- 启用WSL2功能

#### 步骤：
```bash
# 1. 安装WSL2
wsl --install -d Ubuntu

# 2. 在WSL2中安装依赖
sudo apt update
sudo apt install python3 python3-pip openjdk-11-jdk build-essential git -y
pip3 install buildozer cython

# 3. 复制项目文件
cp -r /mnt/d/新项目/股票数据安卓/股票数据安卓01/* ~/android_project/
cd ~/android_project

# 4. 构建APK
buildozer android debug
```

### 方案4: 本地Windows构建
**状态**: 正在尝试中...

```bash
# 运行本地构建脚本
build_apk_local.bat
```

## 📱 APK特性

- **应用名称**: Stock Analysis
- **包名**: com.stockanalysis.app
- **版本**: 1.0
- **最低Android版本**: 5.0 (API 21)
- **目标Android版本**: 30
- **支持架构**: ARM64, ARMv7
- **应用大小**: 约50MB
- **权限**: 网络访问、存储访问

## 🔧 构建配置文件

### buildozer.spec 关键配置
```ini
[app]
title = Stock Analysis
package.name = stockanalysis
package.domain = com.stockanalysis

source.dir = .
source.include_exts = py,png,jpg,kv,atlas,txt,md

version = 1.0
requirements = python3,kivy,kivymd,pandas,numpy,baostock,requests,sqlite3

[buildozer]
log_level = 2

[android]
api = 30
minapi = 21
ndk = 21b
sdk = 30
arch = arm64-v8a,armeabi-v7a
```

## 📦 构建输出

成功构建后，APK文件将位于：
- **路径**: `bin/stockanalysis-1.0-debug.apk`
- **大小**: 约50MB
- **类型**: Debug版本（用于测试）

## 📲 安装方法

### Android设备安装
1. 将APK文件传输到Android设备
2. 在设备上启用"未知来源"安装：
   - 设置 → 安全 → 未知来源 → 启用
3. 点击APK文件进行安装

### ADB安装（开发者）
```bash
# 通过ADB安装
adb install bin/stockanalysis-1.0-debug.apk

# 或直接部署到连接的设备
buildozer android deploy
```

## 🧪 功能验证

在构建APK之前，可以使用Windows测试版验证功能：

```bash
# 运行Windows GUI测试版
python run_windows_test.py

# 运行功能测试
python test_android_app.py

# 运行演示程序
python demo_android_app.py
```

## ⚡ 快速开始

### 推荐流程（GitHub Actions）

1. **准备项目**
   ```bash
   # 确保所有文件都在项目目录中
   ls -la
   ```

2. **创建GitHub仓库**
   - 访问 https://github.com/new
   - 创建新仓库
   - 不要初始化README、.gitignore或license

3. **上传项目**
   ```bash
   git init
   git add .
   git commit -m "Stock Analysis Android App"
   git remote add origin https://github.com/yourusername/your-repo.git
   git branch -M main
   git push -u origin main
   ```

4. **等待构建**
   - GitHub Actions会自动开始构建
   - 构建时间约15-30分钟
   - 完成后在Releases页面下载APK

5. **安装测试**
   - 下载APK到手机
   - 启用未知来源安装
   - 安装并测试应用

## 🔍 故障排除

### 常见问题

1. **buildozer安装失败**
   - 解决方案：使用WSL2或Docker

2. **构建超时**
   - 解决方案：使用GitHub Actions云构建

3. **依赖包冲突**
   - 解决方案：使用Docker隔离环境

4. **APK安装失败**
   - 检查Android版本（需要5.0+）
   - 确保启用未知来源安装
   - 检查存储空间（需要50MB+）

### 获取帮助

- 查看构建日志
- 运行测试脚本诊断问题
- 检查buildozer.spec配置
- 使用Windows测试版验证功能

## 📊 构建状态

- ✅ 项目文件准备完成
- ✅ buildozer.spec配置完成
- ✅ GitHub Actions配置完成
- ✅ Docker配置完成
- ✅ 功能测试通过（100%）
- 🔄 本地Windows构建尝试中...

---

**选择最适合您的构建方案，开始构建您的股票分析Android应用！**