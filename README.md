# Outlook Auto Mail

一个用于在 Windows 上自动发送 Outlook 邮件的桌面工具。提供图形界面填写邮件参数、保存配置，并按设定时间自动执行发送任务。

## 目标
- 简化 Outlook 自动发送邮件的流程
- 提供可视化配置并持久化到 `settings.properties`
- 支持每日定时触发任务，后台按配置循环发送

## 使用步骤
1. 下载发行版压缩包并解压，得到如下结构：
   - `OutlookAutoMail.exe`
   - `settings.properties`
2. 双击运行 `OutlookAutoMail.exe`，在弹出的窗口中填写/修改配置项：
   - 收件人邮箱（多个用逗号或分号分隔）
   - 邮件标题、邮件正文
   - 发送次数（循环次数，0 表示不限）
   - 发送间隔（秒）
   - 发送时间（24 小时制，如 `08:30`）
3. 点击【保存】按钮，配置会写入 `settings.properties`，下次启动自动加载。
4. 到达设定的【发送时间】后，程序会在后台按【发送次数】【发送间隔】执行发送；进度会在界面显示。

## 测试发送
1. 打开 Outlook 客户端
2. 将【发送时间】设置为当前时间的 1 分钟后，点击【保存】
3. 关闭窗口后重新打开 `OutlookAutoMail.exe`
4. 等待发送完成，到 Outlook 发件箱查看是否发送成功

## 定时执行
- 程序启动后会按 `settings.properties` 中的 `sendTime` 每天定时触发一次发送任务；任务在触发时根据配置的主题、正文、收件人、次数和间隔执行。

## 构建（开发者）
- 使用 `build.ps1` 一键打包与产物整理：
  - 生成 `dist/OutlookAutoMail.exe`
  - 复制 `settings.properties` 至 `dist/`
  - 生成 `dist/OutlookAutoMail.zip`

更多使用截图与步骤参考 `docs/USAGE.md`。
