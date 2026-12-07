import os
import time
import string
import ctypes
import fnmatch
import subprocess
import xml.etree.ElementTree as ET

import yaml
import win32evtlog
from winotify import Notification


def 执行命令(cmd):
    subprocess.run(['powershell', '-NoProfile', '-Command', cmd], check=True)


def 注册(config):
    允许上网 = yaml.safe_load(open(config, encoding='utf-8'))['允许上网']
    命令列表 = [
        'Set-NetFirewallProfile -Profile Domain,Private,Public -DefaultOutboundAction Block',
        'Remove-NetFirewallRule -DisplayName "白名单-*" -ErrorAction SilentlyContinue',
    ]
    for path in 允许上网:
        name = f'白名单-{os.path.basename(path)}'
        命令列表.append(f'New-NetFirewallRule -DisplayName "{name}" -Direction Outbound -Program "{path}" -Action Allow')
    执行命令('\n'.join(命令列表))
    subprocess.run(['auditpol', '/set', '/subcategory:{0CCE9226-69AE-11D9-BED3-505054503030}', '/failure:enable'], check=True)


def 恢复():
    执行命令('Set-NetFirewallProfile -Profile Domain,Private,Public -DefaultOutboundAction Allow')


def 加组(用户=None):
    用户 = 用户 or os.environ['USERNAME']
    执行命令(f'net localgroup "Event Log Readers" "{用户}" /add')


def 设备路径映射():
    映射 = {}
    buf = ctypes.create_unicode_buffer(1024)
    for c in string.ascii_uppercase:
        盘符 = f'{c}:'
        if ctypes.windll.kernel32.QueryDosDeviceW(盘符, buf, 1024):
            映射[buf.value.lower()] = 盘符
    return 映射


def 转换路径(path, 映射):
    low = path.lower()
    for dev, 盘符 in 映射.items():
        if low.startswith(dev + '\\'):
            return 盘符 + path[len(dev):]
    return path


def 监控上网(config, 冷却=60):
    忽略上网 = yaml.safe_load(open(config, encoding='utf-8'))['忽略上网']
    映射 = 设备路径映射()
    最近提示 = {}

    def 回调(action, context, event):
        if action != win32evtlog.EvtSubscribeActionDeliver:
            return
        xml = win32evtlog.EvtRender(event, win32evtlog.EvtRenderEventXml)
        root = ET.fromstring(xml)
        data = {el.attrib.get('Name'): (el.text or '') for el in root.findall('.//{*}Data')}
        if data.get('Direction') != '%%14593':
            return
        app = 转换路径(data.get('Application', ''), 映射)
        pid = data.get('ProcessId', '')
        target = f"{data.get('DestAddress', '')}:{data.get('DestPort', '')}"
        now = time.time()
        if any(fnmatch.fnmatch(app.lower(), p.lower()) for p in 忽略上网):
            if now - 最近提示.get(app, 0) >= 冷却:
                最近提示[app] = now
                print(f'[忽略] {app} -> {target}')
            return
        if pid:
            subprocess.run(['taskkill', '/F', '/PID', pid], capture_output=True)
        if now - 最近提示.get(app, 0) >= 冷却:
            最近提示[app] = now
            print(f'[砍头] {app} (PID={pid}) -> {target}')
            Notification(app_id='quail', title='防火墙已砍头', msg=f'{os.path.basename(app)} (PID={pid})\n{app}\n-> {target}').show()

    handle = win32evtlog.EvtSubscribe(
        'Security',
        win32evtlog.EvtSubscribeToFutureEvents,
        Callback=回调,
        Query='*[System[(EventID=5157)]]',
    )
    try:
        while True:
            time.sleep(1)
    finally:
        handle.Close()
