/* Electron 主进程：把单文件界面装进桌面窗口 */
const { app, BrowserWindow, Menu, shell, dialog } = require('electron');
const path = require('node:path');
const fs = require('node:fs');

const TITLE = "Major 模拟器 · CS2 Major 赛程 / Pick'Em";
let win = null;

function htmlPath() {
  return path.join(__dirname, '..', 'dist', 'CS-Major-模拟器.html');
}

function createWindow() {
  win = new BrowserWindow({
    width: 1380,
    height: 940,
    minWidth: 980,
    minHeight: 620,
    backgroundColor: '#0b0f16',
    title: TITLE,
    autoHideMenuBar: true,
    icon: path.join(__dirname, 'icon.ico'),
    webPreferences: {
      contextIsolation: true,
      nodeIntegration: false,
      spellcheck: false
    }
  });
  Menu.setApplicationMenu(null);
  win.loadFile(htmlPath());
  win.webContents.setWindowOpenHandler(({ url }) => {
    if (/^https?:/i.test(url)) shell.openExternal(url);
    return { action: 'deny' };
  });
  win.webContents.on('will-navigate', (ev, url) => {
    if (!url.startsWith('file:')) {
      ev.preventDefault();
      if (/^https?:/i.test(url)) shell.openExternal(url);
    }
  });
  win.on('closed', function () { win = null; });
}

const gotLock = app.requestSingleInstanceLock();
if (!gotLock) {
  app.quit();
} else {
  app.on('second-instance', function () {
    if (win) {
      if (win.isMinimized()) win.restore();
      win.focus();
    }
  });
  app.whenReady().then(function () {
    if (!fs.existsSync(htmlPath())) {
      dialog.showErrorBox('缺少界面文件', '找不到 dist/CS-Major-模拟器.html。\n请先在项目目录运行 npm run build，再启动应用。');
      app.quit();
      return;
    }
    createWindow();
    app.on('activate', function () {
      if (BrowserWindow.getAllWindows().length === 0) createWindow();
    });
  });
  app.on('window-all-closed', function () {
    if (process.platform !== 'darwin') app.quit();
  });
}
