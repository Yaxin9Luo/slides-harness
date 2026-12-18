请为我们的安全团队准备一份10页的HTML格式培训幻灯片，主题是 OAuth 2.0 授权码模式中的安全增强。
请深挖 PKCE（Proof Key for Code Exchange）机制是如何通过 code_challenge 防止授权码被中间人劫持的。
正文中必须详细还原整个请求序列：客户端如何生成 code_verifier，如何使用 SHA-256 计算 code_challenge 并发送给授权服务器，以及在换取 token 时授权服务器是如何进行哈希比对验证的。内容需要非常贴近实战和密码学原理，不使用任何外部图片，纯文本逻辑讲透。