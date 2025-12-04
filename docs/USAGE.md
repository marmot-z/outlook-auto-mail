[下载压缩包](https://gitee.com/mamotz/outlook-auto-mail/releases/download/v0.0.1/OutlookAutoMail.zip)进行解压

# 解压后的文件结构
```
|- OutlookAutoMail.exe 可执行程序
|- settings.properties 邮件发送相关的配置信息
```

# 如何配置
点击 OutlookAutoMail.exe 文件，会弹出一个窗口，窗口如下：

![](../images/snapshot.png)

修改对应字段内容，然后点击【保存】按钮。


![](../images/save_settings.png)

**注意：配置保存后重启生效**

# 如何测试
1. 打开 Outlook 文件
2. 修改【发送时间】为当前时间的 1 分钟后，点击【保存】按钮
3. 关闭当前窗口，重新打开 OutlookAutoMail.exe 文件
4. 等待发送完毕，打开 Outlook 查看发件箱检查是否发送

![](../images/sending.png)

**注意：执行完后请关闭窗口，每次执行新的任务都需要打开新的窗口**

# 如何定时执行
使用 windows 系统的定时任务（Task Scheduler）机制进行定时执行

![](../images/step-1.png)

![](../images/step-2.png)

![](../images/step-3.png)

![](../images/step-4.png)

![](../images/step-5.png)

![](../images/step-6.png)

![](../images/step-7.png)

![](../images/step-8.png)

![](../images/step-10.png)

![](../images/step-11.png)