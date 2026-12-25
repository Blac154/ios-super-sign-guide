# iOS 超级签 / MDM 签 / 企业签 / TestFlight 分发指南

面向企业内测分发、开发者与海外团队的 iOS 应用分发说明：方案怎么选、安装报错怎么排查、TestFlight 常见问题怎么处理。

> 完整教程中心：[signikun.com/guide](https://signikun.com/guide/) ｜ 官网：[signikun.com](https://signikun.com/)
> 新客户免费试用 1 个月，满意再合作。方案与报价请私聊 Telegram 客服 [@fkme800](https://t.me/fkme800)，官方频道 [t.me/benbenqianming](https://t.me/benbenqianming)。

## 签名方案怎么选

| 方案 | 适合场景 | 说明 |
| --- | --- | --- |
| 超级签 | 需要按设备分发、快速上手的内测与正式交付 | 首次打开会提示「未受信任的开发者」，按步骤信任后即可使用；获取 UDID / 安装描述文件不会收集用户隐私数据 |
| MDM 签 | 需要设备管理能力的企业内部分发 | 适合对设备有统一管理需求的团队 |
| 企业签（独享 / 共享） | 企业内部分发、批量交付 | 独享与共享按项目需求和预算对比选择 |
| TestFlight 上架 / IPA 交付 | 走 Apple 官方测试渠道 | 构建有 90 天测试期，外部测试需要审核 |

方案对比详情：[signikun.com/compare](https://signikun.com/compare/)

## 掉签了怎么办

掉签后重新签名、直接覆盖安装可以保留 App 内数据。注意：**不要先删除旧 App**，删了数据就没了。先确认新签名包，再覆盖安装。
处理说明：[signikun.com/resign](https://signikun.com/resign/)

## TestFlight 常见问题

- [TestFlight 审核被拒常见原因与处理](https://signikun.com/guide/testflight-review-rejected/) — 测试信息不全、演示账号登录不了、启动崩溃、占位内容、描述与实际不符
- [TestFlight 链接打不开、名额已满怎么办](https://signikun.com/guide/testflight-link-full/)
- [TestFlight 上传成功，为什么测试员看不到新版本？](https://signikun.com/guide/testflight-build-missing/) — 先用构建号核对上传处理、测试组分配和审核状态
- [TestFlight 测试版到期怎么办？如何接续 90 天测试](https://signikun.com/guide/testflight-build-expired/) — 90 天跟随构建，不跟随加入时间

## 安装报错排查

- [无法安装 App](https://signikun.com/guide/cannot-install-app/)
- [App 启动闪退](https://signikun.com/guide/app-crash-on-launch/)
- [未受信任的开发者](https://signikun.com/guide/untrusted-developer/)
- [描述文件安装失败](https://signikun.com/guide/profile-install-failed/)
- [无法验证 App](https://signikun.com/guide/unable-to-verify-app/)
- [iOS 怎么打包 IPA 并完成内测分发](https://signikun.com/guide/export-ipa-distribution/)

更多教程见 [教程中心](https://signikun.com/guide/)。

## 工具（tools/）

仓库里附带两个只依赖 Python 标准库的小工具，签名分发排查时直接能用：

- [`tools/ipa_inspector.py`](tools/ipa_inspector.py) — 检查 IPA：Bundle ID、版本、最低系统、描述文件到期时间、包含的设备数。掉签、装不上先跑它定位。
  `python3 tools/ipa_inspector.py your-app.ipa`
- [`tools/ota_manifest.py`](tools/ota_manifest.py) — 生成企业签 / 内测 OTA 安装的 `manifest.plist` 和 itms-services 安装链接。

- [`tools/profile_expiry.py`](tools/profile_expiry.py) — 批量检查 .mobileprovision 描述文件到期时间、设备数和 App ID，30 天内到期报警（退出码 1，可挂定时任务提前预警掉签）。

## 关于将军苹果签名

将军苹果签名提供 iOS 超级签、MDM 签、企业签（独享 / 共享）、TestFlight 上架 / IPA 交付服务。

- 官网：[signikun.com](https://signikun.com/)
- 新客户免费试用 1 个月：[signikun.com/free-trial](https://signikun.com/free-trial/)
- 客服 Telegram：[@fkme800](https://t.me/fkme800)
- 官方频道：[t.me/benbenqianming](https://t.me/benbenqianming)

具体方案和报价请私聊客服咨询。
