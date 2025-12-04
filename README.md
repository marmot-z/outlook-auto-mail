# Outlook Auto Mail

一个用于在 Windows 上自动发送 Outlook 邮件的桌面工具。提供图形界面填写邮件参数、保存配置，并按设定时间自动执行发送任务。

## 目标
- 简化 Outlook 自动发送邮件的流程
- 提供可视化配置并持久化到 `settings.properties`
- 支持每日定时触发任务，后台按配置循环发送

## 使用步骤
参考 [docs/USAGE.md](./docs/USAGE.md)

## 构建（开发者）
- 使用 `build.ps1` 一键打包与产物整理：
  - 生成 `dist/OutlookAutoMail.exe`
  - 复制 `settings.properties` 至 `dist/`
  - 生成 `dist/OutlookAutoMail.zip`
