# 显卡价格雷达

一个静态网站，展示 NVIDIA GeForce RTX 40 系和 50 系桌面显卡的每日参考价格及历史走势。

## 数据说明

- 站点提供淘宝、京东、拼多多的搜索入口。
- GitHub Actions 每日 08:30（北京时间）运行采集器，从搜索引擎公开索引中查询三个平台的商品页面及标价。
- 搜索索引可能延迟或缺少平台结果，因此某平台没有有效数据时会显示“查看搜索”，不会伪造价格。
- 页面中的价格属于公开索引的参考标价，不能保证是实时到手价；优惠券、地区、商品版本和库存均可能影响实际售价。
- 采集器不登录电商账号、不绕过验证码、不访问私有接口。每日工作流也可在 Actions 页面手动运行。

## 发布到 GitHub Pages

仓库 Settings → Pages → Build and deployment 选择 “Deploy from a branch”，分支选 `main`、目录选 `/(root)`。发布后地址通常是：

`https://1430440609-dev.github.io/23141231321/`

仓库需要确保 Actions 获得写入内容权限（Settings → Actions → General → Workflow permissions → Read and write permissions）。

## 本地预览

从仓库根目录启动任意静态文件服务器，例如：

`python -m http.server 8000`

打开 `http://localhost:8000`。
