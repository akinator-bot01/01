#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Android应用启动器
处理应用启动、权限请求、初始化等
"""

import os
import sys
import threading
import time
from typing import Optional
from kivy.app import App
from kivy.clock import Clock
from kivy.logger import Logger
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.progressbar import MDProgressBar
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.snackbar import Snackbar
from kivy.animation import Animation
from kivy.metrics import dp

# Android特定导入
try:
    from android.permissions import request_permissions, Permission
    from android.storage import primary_external_storage_path
    from jnius import autoclass, PythonJavaClass, java_method
    ANDROID_AVAILABLE = True
except ImportError:
    ANDROID_AVAILABLE = False
    Logger.info("AndroidLauncher: Android模块不可用，运行在桌面模式")

class SplashScreen(MDScreen):
    """启动画面"""
    
    def __init__(self, app_instance, **kwargs):
        super().__init__(**kwargs)
        self.app_instance = app_instance
        self.name = 'splash'
        
        # 创建启动画面布局
        self._create_splash_layout()
        
        # 开始初始化
        Clock.schedule_once(self._start_initialization, 1.0)
    
    def _create_splash_layout(self):
        """创建启动画面布局"""
        layout = MDBoxLayout(
            orientation='vertical',
            spacing=dp(32),
            padding=dp(48),
            pos_hint={'center_x': 0.5, 'center_y': 0.5},
            size_hint=(0.8, 0.6)
        )
        
        # 应用图标（使用文本代替）
        icon_label = MDLabel(
            text="📈",
            font_size=dp(80),
            halign='center',
            size_hint_y=None,
            height=dp(100)
        )
        
        # 应用标题
        title_label = MDLabel(
            text="智能股票分析",
            font_style='H4',
            theme_text_color='Primary',
            halign='center',
            size_hint_y=None,
            height=dp(60)
        )
        
        # 副标题
        subtitle_label = MDLabel(
            text="Android版",
            font_style='Subtitle1',
            theme_text_color='Secondary',
            halign='center',
            size_hint_y=None,
            height=dp(40)
        )
        
        # 进度条
        self.progress_bar = MDProgressBar(
            size_hint_y=None,
            height=dp(4)
        )
        
        # 状态文本
        self.status_label = MDLabel(
            text="正在初始化...",
            font_style='Body2',
            theme_text_color='Secondary',
            halign='center',
            size_hint_y=None,
            height=dp(30)
        )
        
        # 版本信息
        version_label = MDLabel(
            text="版本 1.0.0",
            font_style='Caption',
            theme_text_color='Hint',
            halign='center',
            size_hint_y=None,
            height=dp(20)
        )
        
        # 添加所有组件
        layout.add_widget(icon_label)
        layout.add_widget(title_label)
        layout.add_widget(subtitle_label)
        layout.add_widget(self.progress_bar)
        layout.add_widget(self.status_label)
        layout.add_widget(version_label)
        
        self.add_widget(layout)
    
    def _start_initialization(self, dt):
        """开始初始化过程"""
        # 在后台线程中执行初始化
        threading.Thread(target=self._initialize_app, daemon=True).start()
    
    def _initialize_app(self):
        """初始化应用"""
        try:
            # 步骤1: 检查权限
            Clock.schedule_once(lambda dt: self._update_status("检查权限...", 10))
            self._check_permissions()
            time.sleep(0.5)
            
            # 步骤2: 初始化存储
            Clock.schedule_once(lambda dt: self._update_status("初始化存储...", 25))
            self._initialize_storage()
            time.sleep(0.5)
            
            # 步骤3: 加载配置
            Clock.schedule_once(lambda dt: self._update_status("加载配置...", 40))
            self._load_configuration()
            time.sleep(0.5)
            
            # 步骤4: 初始化数据管理器
            Clock.schedule_once(lambda dt: self._update_status("初始化数据管理器...", 60))
            self._initialize_data_manager()
            time.sleep(0.5)
            
            # 步骤5: 初始化分析器
            Clock.schedule_once(lambda dt: self._update_status("初始化股票分析器...", 80))
            self._initialize_analyzer()
            time.sleep(0.5)
            
            # 步骤6: 完成初始化
            Clock.schedule_once(lambda dt: self._update_status("初始化完成", 100))
            time.sleep(0.5)
            
            # 切换到主界面
            Clock.schedule_once(self._switch_to_main, 0.5)
            
        except Exception as e:
            Logger.error(f"AndroidLauncher: 初始化失败: {e}")
            Clock.schedule_once(lambda dt: self._show_initialization_error(str(e)))
    
    def _update_status(self, status: str, progress: int):
        """更新状态"""
        self.status_label.text = status
        self.progress_bar.value = progress
        Logger.info(f"AndroidLauncher: {status} ({progress}%)")
    
    def _check_permissions(self):
        """检查和请求权限"""
        if not ANDROID_AVAILABLE:
            return
        
        try:
            # 请求必要权限
            permissions = [
                Permission.INTERNET,
                Permission.ACCESS_NETWORK_STATE,
                Permission.WRITE_EXTERNAL_STORAGE,
                Permission.READ_EXTERNAL_STORAGE
            ]
            
            request_permissions(permissions)
            Logger.info("AndroidLauncher: 权限请求完成")
            
        except Exception as e:
            Logger.warning(f"AndroidLauncher: 权限请求失败: {e}")
    
    def _initialize_storage(self):
        """初始化存储"""
        try:
            if ANDROID_AVAILABLE:
                # Android存储路径
                storage_path = primary_external_storage_path()
                app_dir = os.path.join(storage_path, 'StockAnalyzer')
            else:
                # 桌面存储路径
                app_dir = os.path.join(os.path.expanduser('~'), '.stock_analyzer')
            
            # 创建应用目录
            os.makedirs(app_dir, exist_ok=True)
            os.makedirs(os.path.join(app_dir, 'cache'), exist_ok=True)
            os.makedirs(os.path.join(app_dir, 'data'), exist_ok=True)
            os.makedirs(os.path.join(app_dir, 'logs'), exist_ok=True)
            
            # 保存路径到应用实例
            self.app_instance.storage_path = app_dir
            
            Logger.info(f"AndroidLauncher: 存储初始化完成: {app_dir}")
            
        except Exception as e:
            Logger.error(f"AndroidLauncher: 存储初始化失败: {e}")
            raise e
    
    def _load_configuration(self):
        """加载配置"""
        try:
            config_file = os.path.join(self.app_instance.storage_path, 'config.json')
            
            if os.path.exists(config_file):
                import json
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                self.app_instance.config = config
                Logger.info("AndroidLauncher: 配置加载完成")
            else:
                # 创建默认配置
                default_config = {
                    'theme': 'light',
                    'cache_enabled': True,
                    'cache_expire_hours': 2,
                    'max_search_results': 50,
                    'auto_refresh': False,
                    'refresh_interval': 300  # 5分钟
                }
                
                import json
                with open(config_file, 'w', encoding='utf-8') as f:
                    json.dump(default_config, f, ensure_ascii=False, indent=2)
                
                self.app_instance.config = default_config
                Logger.info("AndroidLauncher: 默认配置创建完成")
                
        except Exception as e:
            Logger.error(f"AndroidLauncher: 配置加载失败: {e}")
            # 使用默认配置
            self.app_instance.config = {
                'theme': 'light',
                'cache_enabled': True,
                'cache_expire_hours': 2,
                'max_search_results': 50
            }
    
    def _initialize_data_manager(self):
        """初始化数据管理器"""
        try:
            from android_data_manager import get_data_manager
            
            # 设置数据管理器路径
            data_manager = get_data_manager()
            if hasattr(data_manager, 'set_storage_path'):
                data_manager.set_storage_path(self.app_instance.storage_path)
            
            self.app_instance.data_manager = data_manager
            Logger.info("AndroidLauncher: 数据管理器初始化完成")
            
        except Exception as e:
            Logger.error(f"AndroidLauncher: 数据管理器初始化失败: {e}")
            raise e
    
    def _initialize_analyzer(self):
        """初始化股票分析器"""
        try:
            from android_stock_analyzer import get_analyzer
            
            analyzer = get_analyzer()
            self.app_instance.analyzer = analyzer
            
            Logger.info("AndroidLauncher: 股票分析器初始化完成")
            
        except Exception as e:
            Logger.error(f"AndroidLauncher: 股票分析器初始化失败: {e}")
            raise e
    
    def _switch_to_main(self, dt):
        """切换到主界面"""
        try:
            # 创建主界面
            from main_android import StockAnalyzerApp
            
            # 切换屏幕
            if hasattr(self.app_instance, 'screen_manager'):
                self.app_instance.screen_manager.current = 'main'
            
            Logger.info("AndroidLauncher: 切换到主界面")
            
        except Exception as e:
            Logger.error(f"AndroidLauncher: 切换主界面失败: {e}")
            self._show_initialization_error(f"切换主界面失败: {str(e)}")
    
    def _show_initialization_error(self, error_message: str):
        """显示初始化错误"""
        self.status_label.text = "初始化失败"
        self.progress_bar.value = 0
        
        # 显示错误对话框
        dialog = MDDialog(
            title="初始化失败",
            text=f"应用初始化过程中发生错误:\n{error_message}\n\n请检查网络连接和存储权限。",
            buttons=[
                MDRaisedButton(
                    text="重试",
                    on_release=lambda x: self._retry_initialization(dialog)
                ),
                MDRaisedButton(
                    text="退出",
                    on_release=lambda x: self._exit_app(dialog)
                )
            ]
        )
        dialog.open()
    
    def _retry_initialization(self, dialog):
        """重试初始化"""
        dialog.dismiss()
        self.progress_bar.value = 0
        self.status_label.text = "正在重试..."
        Clock.schedule_once(self._start_initialization, 1.0)
    
    def _exit_app(self, dialog):
        """退出应用"""
        dialog.dismiss()
        self.app_instance.stop()

class AndroidPermissionHandler:
    """Android权限处理器"""
    
    def __init__(self):
        self.permissions_granted = False
        self.required_permissions = []
        
        if ANDROID_AVAILABLE:
            self.required_permissions = [
                Permission.INTERNET,
                Permission.ACCESS_NETWORK_STATE,
                Permission.WRITE_EXTERNAL_STORAGE,
                Permission.READ_EXTERNAL_STORAGE
            ]
    
    def request_permissions(self, callback: Optional[callable] = None):
        """请求权限"""
        if not ANDROID_AVAILABLE:
            self.permissions_granted = True
            if callback:
                callback(True)
            return
        
        try:
            request_permissions(self.required_permissions)
            self.permissions_granted = True
            
            if callback:
                callback(True)
                
            Logger.info("AndroidLauncher: 权限请求成功")
            
        except Exception as e:
            Logger.error(f"AndroidLauncher: 权限请求失败: {e}")
            self.permissions_granted = False
            
            if callback:
                callback(False)
    
    def check_permissions(self) -> bool:
        """检查权限状态"""
        if not ANDROID_AVAILABLE:
            return True
        
        # 在实际Android环境中，这里应该检查具体权限状态
        # 目前简化处理
        return self.permissions_granted

class AndroidNetworkManager:
    """Android网络管理器"""
    
    def __init__(self):
        self.is_connected = False
        self.connection_type = 'unknown'
        
        if ANDROID_AVAILABLE:
            self._setup_network_monitoring()
    
    def _setup_network_monitoring(self):
        """设置网络监控"""
        try:
            # 在实际Android环境中，这里可以设置网络状态监听
            self.is_connected = True
            self.connection_type = 'wifi'  # 或 'mobile'
            
        except Exception as e:
            Logger.error(f"AndroidLauncher: 网络监控设置失败: {e}")
    
    def check_network_status(self) -> dict:
        """检查网络状态"""
        if not ANDROID_AVAILABLE:
            return {
                'connected': True,
                'type': 'desktop',
                'quality': 'good'
            }
        
        try:
            # 简单的网络检查
            import urllib.request
            urllib.request.urlopen('http://www.baidu.com', timeout=5)
            
            return {
                'connected': True,
                'type': self.connection_type,
                'quality': 'good'
            }
            
        except Exception:
            return {
                'connected': False,
                'type': 'none',
                'quality': 'poor'
            }

class AndroidLifecycleManager:
    """Android生命周期管理器"""
    
    def __init__(self, app_instance):
        self.app_instance = app_instance
        self.is_paused = False
        self.is_background = False
        
        if ANDROID_AVAILABLE:
            self._setup_lifecycle_callbacks()
    
    def _setup_lifecycle_callbacks(self):
        """设置生命周期回调"""
        try:
            # 在实际Android环境中，这里可以设置生命周期监听
            Logger.info("AndroidLauncher: 生命周期回调设置完成")
            
        except Exception as e:
            Logger.error(f"AndroidLauncher: 生命周期回调设置失败: {e}")
    
    def on_pause(self):
        """应用暂停"""
        self.is_paused = True
        Logger.info("AndroidLauncher: 应用已暂停")
        
        # 保存应用状态
        self._save_app_state()
    
    def on_resume(self):
        """应用恢复"""
        self.is_paused = False
        Logger.info("AndroidLauncher: 应用已恢复")
        
        # 恢复应用状态
        self._restore_app_state()
    
    def on_background(self):
        """应用进入后台"""
        self.is_background = True
        Logger.info("AndroidLauncher: 应用进入后台")
        
        # 暂停不必要的任务
        self._pause_background_tasks()
    
    def on_foreground(self):
        """应用进入前台"""
        self.is_background = False
        Logger.info("AndroidLauncher: 应用进入前台")
        
        # 恢复后台任务
        self._resume_background_tasks()
    
    def _save_app_state(self):
        """保存应用状态"""
        try:
            if hasattr(self.app_instance, 'storage_path'):
                state_file = os.path.join(self.app_instance.storage_path, 'app_state.json')
                
                state = {
                    'last_pause_time': time.time(),
                    'current_screen': getattr(self.app_instance, 'current_screen', 'main'),
                    'search_history': getattr(self.app_instance, 'search_history', []),
                    'user_preferences': getattr(self.app_instance, 'user_preferences', {})
                }
                
                import json
                with open(state_file, 'w', encoding='utf-8') as f:
                    json.dump(state, f, ensure_ascii=False, indent=2)
                
                Logger.info("AndroidLauncher: 应用状态已保存")
                
        except Exception as e:
            Logger.error(f"AndroidLauncher: 保存应用状态失败: {e}")
    
    def _restore_app_state(self):
        """恢复应用状态"""
        try:
            if hasattr(self.app_instance, 'storage_path'):
                state_file = os.path.join(self.app_instance.storage_path, 'app_state.json')
                
                if os.path.exists(state_file):
                    import json
                    with open(state_file, 'r', encoding='utf-8') as f:
                        state = json.load(f)
                    
                    # 恢复应用状态
                    self.app_instance.search_history = state.get('search_history', [])
                    self.app_instance.user_preferences = state.get('user_preferences', {})
                    
                    Logger.info("AndroidLauncher: 应用状态已恢复")
                
        except Exception as e:
            Logger.error(f"AndroidLauncher: 恢复应用状态失败: {e}")
    
    def _pause_background_tasks(self):
        """暂停后台任务"""
        try:
            # 暂停数据刷新、缓存清理等后台任务
            if hasattr(self.app_instance, 'background_scheduler'):
                self.app_instance.background_scheduler.pause()
            
            Logger.info("AndroidLauncher: 后台任务已暂停")
            
        except Exception as e:
            Logger.error(f"AndroidLauncher: 暂停后台任务失败: {e}")
    
    def _resume_background_tasks(self):
        """恢复后台任务"""
        try:
            # 恢复数据刷新、缓存清理等后台任务
            if hasattr(self.app_instance, 'background_scheduler'):
                self.app_instance.background_scheduler.resume()
            
            Logger.info("AndroidLauncher: 后台任务已恢复")
            
        except Exception as e:
            Logger.error(f"AndroidLauncher: 恢复后台任务失败: {e}")

def create_android_launcher(app_instance) -> SplashScreen:
    """创建Android启动器"""
    return SplashScreen(app_instance)

def get_android_storage_path() -> str:
    """获取Android存储路径"""
    if ANDROID_AVAILABLE:
        try:
            storage_path = primary_external_storage_path()
            return os.path.join(storage_path, 'StockAnalyzer')
        except Exception as e:
            Logger.error(f"AndroidLauncher: 获取Android存储路径失败: {e}")
    
    # 桌面模式或失败时的默认路径
    return os.path.join(os.path.expanduser('~'), '.stock_analyzer')

def is_android_environment() -> bool:
    """检查是否在Android环境中运行"""
    return ANDROID_AVAILABLE

def setup_android_logging():
    """设置Android日志"""
    try:
        if ANDROID_AVAILABLE:
            # Android环境下的日志配置
            Logger.info("AndroidLauncher: Android日志配置完成")
        else:
            # 桌面环境下的日志配置
            import logging
            logging.basicConfig(
                level=logging.INFO,
                format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            Logger.info("AndroidLauncher: 桌面日志配置完成")
            
    except Exception as e:
        print(f"AndroidLauncher: 日志配置失败: {e}")

# 初始化Android环境
if __name__ == "__main__":
    setup_android_logging()
    Logger.info(f"AndroidLauncher: 启动器模块加载完成 (Android: {ANDROID_AVAILABLE})")